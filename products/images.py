"""Product images — the upload rules and the optimization step.

Every way an image reaches a product (the back-office form, the Django
admin, the ``import_product_images`` command, a direct model save) runs
through the same two functions:

- ``validate_product_image`` rejects anything that isn't a still JPEG,
  PNG, or WebP within the size and dimension limits, with a
  plain-language message. It is attached to ``Product.image`` as a field
  validator, so ModelForms and the admin enforce it, and ``Product.save()``
  calls it again for direct saves.
- ``optimize_product_image`` shrinks the image to fit 800×1000 (never
  enlarging) and re-encodes it as WebP.

Formats are detected from the file's contents by Pillow, never from its
extension.
"""

import io
import math
import warnings
from typing import IO

from django import forms
from django.core.exceptions import ValidationError
from PIL import Image, ImageOps, UnidentifiedImageError

# Pillow format name -> MIME type. Drives both validation and the file
# input's ``accept`` attribute.
ACCEPTED_FORMATS = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}
ACCEPT_ATTRIBUTE = ",".join(ACCEPTED_FORMATS.values())

MAX_FILE_SIZE_MB = 5
MAX_FILE_SIZE = MAX_FILE_SIZE_MB * 1024 * 1024
MIN_DIMENSION = 600
MAX_DIMENSION = 8000

# Optimized images fit within this box (the 4:5 display frame).
OPTIMIZED_SIZE = (800, 1000)
WEBP_QUALITY = 85

IMAGE_HELP_TEXT = (
    "Accepted formats: JPEG, PNG, or WebP (still images only).\n"
    f"Maximum file size: {MAX_FILE_SIZE_MB} MB.\n"
    f"Dimensions: {MIN_DIMENSION}–{MAX_DIMENSION:,} pixels per side."
)

_FORMAT_LIST = "JPEG, PNG, or WebP"


def _open(file: IO[bytes]) -> Image.Image:
    """Open an image lazily (header only), with bomb protection as an error.

    Pillow gets an in-memory copy (the size limit is checked first), so it
    can never close or move the caller's file.
    """
    file.seek(0)
    data = file.read()
    file.seek(0)
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        try:
            return Image.open(io.BytesIO(data))
        except (Image.DecompressionBombError, Image.DecompressionBombWarning):
            raise ValidationError(
                "This image has far too many pixels to process safely. "
                f"Images can be at most {MAX_DIMENSION:,} pixels per side.",
                code="image_bomb",
            ) from None
        except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
            raise ValidationError(
                "This file couldn't be read as an image. "
                f"Upload a {_FORMAT_LIST} file (still images only).",
                code="image_unreadable",
            ) from None


def validate_product_image(file: IO[bytes]) -> None:
    """Reject a file that isn't an acceptable product image.

    Checks, in order: file size, that Pillow can identify it, format
    (JPEG, PNG, WebP), that it isn't animated, minimum and maximum
    dimensions (read from the header, before any pixels are decoded),
    and finally that the pixel data decodes without errors.

    Files already saved to storage (a committed ``FieldFile``) are skipped:
    they were validated when they were uploaded.
    """
    if getattr(file, "_committed", False):
        return

    size = file.size
    if size > MAX_FILE_SIZE:
        # Rounded up, so a file just over the limit never reads "5.0 MB".
        megabytes = math.ceil(size / (1024 * 1024) * 10) / 10
        raise ValidationError(
            f"This file is {megabytes:.1f} MB. "
            f"The maximum file size is {MAX_FILE_SIZE_MB} MB.",
            code="image_file_size",
        )

    image = _open(file)
    try:
        if image.format not in ACCEPTED_FORMATS:
            raise ValidationError(
                f"{image.format} images aren't supported. "
                f"Upload a {_FORMAT_LIST} file.",
                code="image_format",
            )
        if getattr(image, "is_animated", False):
            raise ValidationError(
                "Animated images aren't supported. Upload a still image.",
                code="image_animated",
            )

        width, height = image.size
        if width < MIN_DIMENSION or height < MIN_DIMENSION:
            raise ValidationError(
                f"This image is {width:,} × {height:,} pixels. Images must be "
                f"at least {MIN_DIMENSION:,} × {MIN_DIMENSION:,} pixels.",
                code="image_too_small",
            )
        if width > MAX_DIMENSION or height > MAX_DIMENSION:
            raise ValidationError(
                f"This image is {width:,} × {height:,} pixels. Images can be "
                f"at most {MAX_DIMENSION:,} pixels per side.",
                code="image_too_large",
            )

        try:
            image.load()
        except (OSError, SyntaxError, ValueError):
            raise ValidationError(
                "This image file is damaged or incomplete. "
                "Try exporting it again, then upload the new file.",
                code="image_corrupt",
            ) from None
    finally:
        image.close()


def optimize_product_image(file: IO[bytes]) -> bytes:
    """Return the image re-encoded as WebP, shrunk to fit ``OPTIMIZED_SIZE``.

    Aspect ratio is preserved and small images are never enlarged.
    Transparency is kept; everything else becomes plain RGB. EXIF
    orientation is applied so phone photos display upright. Call
    ``validate_product_image`` first.
    """
    original = _open(file)
    try:
        image = ImageOps.exif_transpose(original)
        mode = "RGBA" if image.has_transparency_data else "RGB"
        image = image.convert(mode)
        image.thumbnail(OPTIMIZED_SIZE, Image.Resampling.LANCZOS)
        output = io.BytesIO()
        image.save(output, format="WEBP", quality=WEBP_QUALITY)
    finally:
        original.close()
    return output.getvalue()


class ProductImageFormField(forms.ImageField):
    """Form field for product images, used by ``ProductForm`` and the admin.

    Django's ``forms.ImageField`` runs its own Pillow check with a generic
    error; this one leaves all image checks to ``validate_product_image``
    (the model field's validator) so every path shows the same messages,
    and limits the browser's file picker to the accepted formats.
    """

    def to_python(self, data):
        return forms.FileField.to_python(self, data)

    def widget_attrs(self, widget):
        attrs = super().widget_attrs(widget)
        attrs["accept"] = ACCEPT_ATTRIBUTE
        return attrs
