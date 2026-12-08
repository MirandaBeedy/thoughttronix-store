"""Product images: validation, optimization, file lifecycle, display, and
consistency across every path an image can arrive by (back-office form,
Django admin, import command, direct model save).

All images are generated in memory; tests never touch the real
``product-images/`` folder, and the autouse ``media_root`` fixture keeps
uploads in a temporary MEDIA_ROOT.
"""

import io
import os
import re
from decimal import Decimal
from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import CommandError, call_command
from django.db import IntegrityError, transaction
from django.templatetags.static import static
from django.urls import reverse
from PIL import Image

from . import images
from .images import optimize_product_image, validate_product_image
from .models import Product
from .test_backoffice import product_data

STORED_NAME = re.compile(r"^products/seraphine-home-hub-[0-9a-f]{8}\.webp$")


# --- Helpers -----------------------------------------------------------------


def make_image(fmt="PNG", size=(1200, 1500), mode="RGB", color=None, **save_kw):
    """Encode a solid-color image and return its bytes."""
    if color is None:
        color = (40, 160, 220, 128) if mode == "RGBA" else (40, 160, 220)
    buffer = io.BytesIO()
    Image.new(mode, size, color).save(buffer, format=fmt, **save_kw)
    return buffer.getvalue()


def make_animated(fmt):
    """Two-frame animated PNG (APNG) or WebP."""
    frames = [Image.new("RGB", (700, 700), c) for c in ("red", "blue")]
    buffer = io.BytesIO()
    frames[0].save(buffer, format=fmt, save_all=True, append_images=frames[1:])
    return buffer.getvalue()


def upload(data=None, name="photo.png"):
    return SimpleUploadedFile(name, make_image() if data is None else data)


def rejection(data, name="photo.png"):
    """The validation message for a file, asserting it is rejected."""
    with pytest.raises(ValidationError) as excinfo:
        validate_product_image(upload(data, name))
    return excinfo.value.messages[0]


def stored_files(media_root):
    folder = media_root / "products"
    return sorted(p.name for p in folder.iterdir()) if folder.exists() else []


def decode(data):
    return Image.open(io.BytesIO(data))


@pytest.fixture
def admin_user(db):
    return get_user_model().objects.create_superuser(
        username="admin", password="admin123"
    )


@pytest.fixture
def product_with_image(product, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        product.image = upload()
        product.save()
    return product


# --- Validation --------------------------------------------------------------


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_accepted_formats_pass(fmt):
    validate_product_image(upload(make_image(fmt), name="photo.bin"))


def test_format_is_detected_from_contents_not_extension():
    # A GIF named .png is still a GIF.
    message = rejection(make_image("GIF"), name="sneaky.png")
    assert "GIF images aren't supported" in message
    assert "JPEG, PNG, or WebP" in message


def test_svg_is_rejected_as_unreadable():
    svg = b'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900"/>'
    message = rejection(svg, name="logo.svg")
    assert "couldn't be read as an image" in message


def test_heic_and_garbage_are_rejected_as_unreadable():
    heic_header = b"\x00\x00\x00\x18ftypheic" + b"\x00" * 200
    assert "couldn't be read as an image" in rejection(heic_header, "photo.heic")
    assert "couldn't be read as an image" in rejection(b"not an image at all")


def test_corrupted_image_is_rejected():
    noise = Image.frombytes("RGB", (700, 700), os.urandom(700 * 700 * 3))
    buffer = io.BytesIO()
    noise.save(buffer, format="PNG")
    truncated = buffer.getvalue()[: len(buffer.getvalue()) // 2]

    assert "damaged or incomplete" in rejection(truncated)


@pytest.mark.parametrize("fmt", ["PNG", "WEBP"])
def test_animated_images_are_rejected(fmt):
    assert "Animated images aren't supported" in rejection(make_animated(fmt))


def test_file_over_5_mb_is_rejected_with_its_size():
    padded = make_image() + b"\0" * images.MAX_FILE_SIZE
    message = rejection(padded)
    assert "This file is 5.1 MB" in message
    assert "maximum file size is 5 MB" in message


def test_image_below_minimum_dimensions_is_rejected():
    message = rejection(make_image(size=(599, 800)))
    assert "599 × 800 pixels" in message
    assert "at least 600 × 600 pixels" in message


def test_minimum_dimensions_are_inclusive():
    validate_product_image(upload(make_image(size=(600, 600))))


def test_image_above_maximum_dimensions_is_rejected():
    message = rejection(make_image(size=(8001, 600)))
    assert "8,001 × 600 pixels" in message
    assert "at most 8,000 pixels per side" in message


@pytest.mark.parametrize("limit", [100_000, 300_000])
def test_decompression_bombs_are_rejected(monkeypatch, limit):
    # 700×700 = 490,000 pixels: over 2× the first limit (Pillow's error),
    # between 1× and 2× the second (Pillow's warning). Both are rejected.
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", limit)
    message = rejection(make_image(size=(700, 700)))
    assert "far too many pixels" in message


def test_help_text_matches_the_agreed_wording():
    assert images.IMAGE_HELP_TEXT == (
        "Accepted formats: JPEG, PNG, or WebP (still images only).\n"
        "Maximum file size: 5 MB.\n"
        "Dimensions: 600–8,000 pixels per side."
    )


# --- Optimization ------------------------------------------------------------


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_every_accepted_format_becomes_webp(fmt):
    result = decode(optimize_product_image(upload(make_image(fmt))))
    assert result.format == "WEBP"


@pytest.mark.parametrize(
    ("original", "expected"),
    [
        ((1600, 2000), (800, 1000)),  # exactly 4:5
        ((2000, 1000), (800, 400)),  # wide: width-bound
        ((1122, 1402), (800, 1000)),  # the real artwork's shape
        ((700, 650), (700, 650)),  # already small: never enlarged
    ],
)
def test_optimization_shrinks_only_and_keeps_aspect_ratio(original, expected):
    result = decode(optimize_product_image(upload(make_image(size=original))))
    assert result.size == expected


def test_transparency_is_preserved():
    rgba = decode(optimize_product_image(upload(make_image(mode="RGBA"))))
    rgb = decode(optimize_product_image(upload(make_image(mode="RGB"))))
    assert rgba.mode == "RGBA"
    assert rgb.mode == "RGB"


# --- Model save and file lifecycle ---------------------------------------------


def test_direct_model_save_validates_optimizes_and_names_by_hash(
    product_with_image, media_root
):
    name = product_with_image.image.name
    assert STORED_NAME.match(name)
    assert stored_files(media_root) == [name.removeprefix("products/")]
    with product_with_image.image.open("rb") as stored:
        assert Image.open(stored).format == "WEBP"


def test_direct_model_save_rejects_an_invalid_image(product, media_root):
    product.image = upload(make_image(size=(300, 300)))
    with pytest.raises(ValidationError, match="at least 600 × 600"):
        product.save()

    product.refresh_from_db()
    assert not product.image
    assert stored_files(media_root) == []


def test_replacing_deletes_the_old_file_after_commit(
    product_with_image, media_root, django_capture_on_commit_callbacks
):
    old = product_with_image.image.name

    with django_capture_on_commit_callbacks(execute=False) as callbacks:
        product_with_image.image = upload(make_image(color=(255, 0, 0)))
        product_with_image.save()
    new = product_with_image.image.name
    assert new != old
    # Not deleted until the transaction commits.
    assert (media_root / old).exists()

    for callback in callbacks:
        callback()
    assert not (media_root / old).exists()
    assert (media_root / new).exists()


def test_clearing_deletes_the_file(
    product_with_image, media_root, django_capture_on_commit_callbacks
):
    old = product_with_image.image.name
    with django_capture_on_commit_callbacks(execute=True):
        product_with_image.image = None
        product_with_image.save()

    assert not (media_root / old).exists()
    product_with_image.refresh_from_db()
    assert not product_with_image.image


def test_deleting_the_product_deletes_the_file(
    product_with_image, media_root, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        product_with_image.delete()

    assert stored_files(media_root) == []


def test_failed_validation_keeps_the_existing_image(product_with_image, media_root):
    old = product_with_image.image.name

    product_with_image.image = upload(make_animated("PNG"))
    with pytest.raises(ValidationError):
        product_with_image.save()

    product_with_image.refresh_from_db()
    assert product_with_image.image.name == old
    assert (media_root / old).exists()


def test_failed_database_save_keeps_the_old_image_and_drops_the_new_file(
    product_with_image, unavailable_product, media_root
):
    old = product_with_image.image.name

    product_with_image.slug = unavailable_product.slug  # unique clash
    product_with_image.image = upload(make_image(color=(0, 255, 0)))
    with pytest.raises(IntegrityError), transaction.atomic():
        product_with_image.save()

    assert stored_files(media_root) == [old.removeprefix("products/")]
    assert Product.objects.get(pk=product_with_image.pk).image.name == old


def test_identical_image_reuses_the_same_file(
    product_with_image, media_root, django_capture_on_commit_callbacks
):
    first = product_with_image.image.name
    with django_capture_on_commit_callbacks(execute=True):
        product_with_image.image = upload()
        product_with_image.save()

    assert product_with_image.image.name == first
    assert stored_files(media_root) == [first.removeprefix("products/")]


def test_shared_file_is_not_deleted_while_another_product_uses_it(
    product_with_image,
    unavailable_product,
    media_root,
    django_capture_on_commit_callbacks,
):
    name = product_with_image.image.name
    unavailable_product.image = name
    unavailable_product.save()

    with django_capture_on_commit_callbacks(execute=True):
        product_with_image.image = None
        product_with_image.save()
    assert (media_root / name).exists()

    with django_capture_on_commit_callbacks(execute=True):
        unavailable_product.delete()
    assert not (media_root / name).exists()


def test_other_field_changes_do_not_reprocess_the_image(
    product_with_image, monkeypatch
):
    name = product_with_image.image.name

    def explode(file):
        raise AssertionError("image was reprocessed")

    monkeypatch.setattr("products.models.optimize_product_image", explode)
    product_with_image.price = Decimal("1.00")
    product_with_image.save()

    assert product_with_image.image.name == name


# --- Fallback and alt text ---------------------------------------------------


def test_display_image_with_a_valid_image(client, product_with_image):
    assert product_with_image.has_display_image
    assert product_with_image.display_image_url == product_with_image.image.url

    response = client.get(product_with_image.get_absolute_url())
    html = response.content.decode()
    assert f'src="{product_with_image.image.url}"' in html
    assert 'alt="Seraphine Home Hub"' in html


def test_display_image_without_an_image_uses_the_placeholder(client, product):
    placeholder = static("images/placeholders/home-assistants.svg")
    assert not product.has_display_image
    assert product.display_image_url == placeholder

    html = client.get(product.get_absolute_url()).content.decode()
    assert f'src="{placeholder}"' in html
    assert 'alt=""' in html


def test_display_image_with_a_missing_file_uses_the_placeholder(client, product):
    product.image = "products/seraphine-home-hub-deadbeef.webp"
    product.save()

    assert not product.has_display_image
    assert product.display_image_url == static(product.category.placeholder_image)
    html = client.get(product.get_absolute_url()).content.decode()
    assert "deadbeef" not in html
    assert 'alt=""' in html


def test_existence_check_hits_storage_once_per_instance(
    product_with_image, monkeypatch
):
    storage = product_with_image.image.storage
    original = storage.exists
    calls = []

    def counting_exists(name):
        calls.append(name)
        return original(name)

    monkeypatch.setattr(storage, "exists", counting_exists)
    product = Product.objects.get(pk=product_with_image.pk)
    for _ in range(3):
        assert product.has_display_image
        assert product.display_image_url == product.image.url

    assert len(calls) == 1


def test_catalog_images_are_lazy_and_framed(client, product_with_image):
    html = client.get(reverse("products:catalog")).content.decode()
    assert 'loading="lazy"' in html
    assert 'decoding="async"' in html
    assert 'width="800" height="1000"' in html
    assert "aspect-[4/5]" in html
    assert "object-contain" in html


def test_detail_image_loads_eagerly(client, product_with_image):
    html = client.get(product_with_image.get_absolute_url()).content.decode()
    assert 'loading="lazy"' not in html
    assert 'width="800" height="1000"' in html


# --- Back office ---------------------------------------------------------------


def test_form_is_multipart_and_limits_the_file_picker(client, staff_user):
    client.force_login(staff_user)
    html = client.get(reverse("products:manage_product_create")).content.decode()

    assert 'enctype="multipart/form-data"' in html
    assert 'accept="image/jpeg,image/png,image/webp"' in html
    assert "Dimensions: 600–8,000 pixels per side." in html


def test_staff_can_create_a_product_with_an_image(client, staff_user, category):
    client.force_login(staff_user)
    data = product_data(category, image=upload())

    response = client.post(reverse("products:manage_product_create"), data)

    assert response.status_code == HTTPStatus.FOUND
    product = Product.objects.get(slug="mindsync-sleep-halo")
    assert re.match(
        r"^products/mindsync-sleep-halo-[0-9a-f]{8}\.webp$", product.image.name
    )
    assert product.has_display_image


def test_edit_page_previews_the_image_and_offers_removal(
    client, staff_user, product_with_image
):
    client.force_login(staff_user)
    url = reverse(
        "products:manage_product_update", kwargs={"pk": product_with_image.pk}
    )
    html = client.get(url).content.decode()

    assert f'src="{product_with_image.image.url}"' in html
    assert "Remove image" in html


def test_staff_can_replace_an_image(
    client,
    staff_user,
    product_with_image,
    media_root,
    django_capture_on_commit_callbacks,
):
    client.force_login(staff_user)
    old = product_with_image.image.name
    url = reverse(
        "products:manage_product_update", kwargs={"pk": product_with_image.pk}
    )
    data = product_data(
        product_with_image.category,
        name=product_with_image.name,
        slug=product_with_image.slug,
        image=upload(make_image(color=(9, 9, 9))),
    )

    with django_capture_on_commit_callbacks(execute=True):
        response = client.post(url, data)

    assert response.status_code == HTTPStatus.FOUND
    product_with_image.refresh_from_db()
    assert product_with_image.image.name != old
    assert stored_files(media_root) == [
        product_with_image.image.name.removeprefix("products/")
    ]


def test_staff_can_remove_an_image(
    client,
    staff_user,
    product_with_image,
    media_root,
    django_capture_on_commit_callbacks,
):
    client.force_login(staff_user)
    url = reverse(
        "products:manage_product_update", kwargs={"pk": product_with_image.pk}
    )
    data = product_data(
        product_with_image.category,
        name=product_with_image.name,
        slug=product_with_image.slug,
        **{"image-clear": "on"},
    )

    with django_capture_on_commit_callbacks(execute=True):
        response = client.post(url, data)

    assert response.status_code == HTTPStatus.FOUND
    product_with_image.refresh_from_db()
    assert not product_with_image.image
    assert product_with_image.display_image_url == static(
        "images/placeholders/home-assistants.svg"
    )
    assert stored_files(media_root) == []


def test_failed_submission_after_choosing_an_image_warns_and_keeps_the_old_one(
    client, staff_user, product_with_image, media_root
):
    client.force_login(staff_user)
    old = product_with_image.image.name
    url = reverse(
        "products:manage_product_update", kwargs={"pk": product_with_image.pk}
    )
    data = product_data(
        product_with_image.category,
        name=product_with_image.name,
        slug=product_with_image.slug,
        price="0",  # invalid for a reason unrelated to the image
        image=upload(make_image(color=(1, 2, 3))),
    )

    response = client.post(url, data)

    assert response.status_code == HTTPStatus.OK
    html = response.content.decode()
    assert "The image you chose was not saved" in html
    # The preview still shows the saved image, not the rejected upload.
    assert f'src="{product_with_image.image.url}"' in html
    product_with_image.refresh_from_db()
    assert product_with_image.image.name == old
    assert stored_files(media_root) == [old.removeprefix("products/")]


def test_invalid_image_in_the_back_office_shows_the_message(
    client, staff_user, category, media_root
):
    client.force_login(staff_user)
    data = product_data(category, image=upload(make_image(size=(400, 900))))

    response = client.post(reverse("products:manage_product_create"), data)

    assert response.status_code == HTTPStatus.OK
    html = response.content.decode()
    assert "400 × 900 pixels" in html
    assert "The image you chose was not saved" in html
    assert not Product.objects.filter(slug="mindsync-sleep-halo").exists()
    assert stored_files(media_root) == []


def test_failed_submission_without_an_image_shows_no_notice(
    client, staff_user, category
):
    client.force_login(staff_user)
    response = client.post(
        reverse("products:manage_product_create"), product_data(category, price="0")
    )
    assert "The image you chose was not saved" not in response.content.decode()


# --- Django admin --------------------------------------------------------------


def admin_data(category, **overrides):
    data = product_data(category, is_featured="")
    data.update(overrides)
    return data


def test_admin_upload_is_validated_and_optimized(client, admin_user, category):
    client.force_login(admin_user)
    data = admin_data(category, image=upload(make_image("JPEG", size=(2000, 2500))))

    response = client.post(reverse("admin:products_product_add"), data)

    assert response.status_code == HTTPStatus.FOUND
    product = Product.objects.get(slug="mindsync-sleep-halo")
    with product.image.open("rb") as stored:
        result = Image.open(stored)
        assert (result.format, result.size) == ("WEBP", (800, 1000))


def test_admin_rejects_invalid_images_with_the_same_message(
    client, admin_user, category
):
    client.force_login(admin_user)
    data = admin_data(category, image=upload(make_animated("WEBP")))

    response = client.post(reverse("admin:products_product_add"), data)

    assert response.status_code == HTTPStatus.OK
    assert "Animated images aren&#x27;t supported" in response.content.decode()
    assert not Product.objects.filter(slug="mindsync-sleep-halo").exists()


# --- import_product_images command --------------------------------------------


@pytest.fixture
def import_products(category):
    """The three products the import tests attach images to."""
    return {
        slug: Product.objects.create(
            name=name, slug=slug, price=Decimal("10.00"), category=category
        )
        for name, slug in [
            ("Hush", "hush"),
            ("MindSync", "mindsync"),
            ("SoulSear Mark II", "soulsear-mark-ii"),
        ]
    }


@pytest.fixture
def source_folder(tmp_path):
    folder = tmp_path / "source"
    folder.mkdir()
    (folder / "Hush GPT No Text.png").write_bytes(make_image())
    (folder / "SoulSear No Text.png").write_bytes(make_image("JPEG", size=(1055, 1491)))
    return folder


def run_import(folder):
    out, err = io.StringIO(), io.StringIO()
    call_command("import_product_images", str(folder), stdout=out, stderr=err)
    return out.getvalue(), err.getvalue()


def test_import_attaches_optimized_images(import_products, source_folder, media_root):
    out, _ = run_import(source_folder)

    hush = Product.objects.get(slug="hush")
    soulsear = Product.objects.get(slug="soulsear-mark-ii")
    assert re.match(r"^products/hush-[0-9a-f]{8}\.webp$", hush.image.name)
    assert re.match(
        r"^products/soulsear-mark-ii-[0-9a-f]{8}\.webp$", soulsear.image.name
    )
    assert "2 imported" in out


def test_import_reports_missing_files_and_products(import_products, source_folder):
    _, err = run_import(source_folder)

    assert "MindSync: file missing — MindSync GPT 2.png" in err
    assert "Seraphine: no product with slug “seraphine”" in err


def test_import_reports_invalid_files_and_continues(import_products, source_folder):
    (source_folder / "MindSync GPT 2.png").write_bytes(make_image(size=(300, 300)))

    out, err = run_import(source_folder)

    assert "MindSync: MindSync GPT 2.png rejected" in err
    assert "300 × 300 pixels" in err
    assert not Product.objects.get(slug="mindsync").image
    assert Product.objects.get(slug="hush").image
    assert "2 imported" in out


def test_import_rerun_is_idempotent(
    import_products, source_folder, media_root, django_capture_on_commit_callbacks
):
    with django_capture_on_commit_callbacks(execute=True):
        run_import(source_folder)
    before = stored_files(media_root)
    names = dict(Product.objects.values_list("slug", "image"))

    with django_capture_on_commit_callbacks(execute=True):
        out, _ = run_import(source_folder)

    assert stored_files(media_root) == before
    assert dict(Product.objects.values_list("slug", "image")) == names
    assert "0 imported, 2 unchanged" in out


def test_import_rejects_a_missing_folder(db, tmp_path):
    with pytest.raises(CommandError, match="Folder not found"):
        run_import(tmp_path / "nope")
