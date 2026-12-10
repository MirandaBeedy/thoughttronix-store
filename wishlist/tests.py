from datetime import timedelta
from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test.html import Element, parse_html
from django.urls import reverse
from django.utils import timezone

from orders.models import CartItem
from products.models import Product

from .models import Wishlist, WishlistItem

ADD_LABEL = "Save to wishlist"
REMOVE_LABEL = "Saved — remove"


# --- Model behavior ---------------------------------------------------------


def test_wishlist_str(wishlist):
    assert str(wishlist) == "Wishlist for customer"


def test_for_user_creates_the_wishlist_once(customer):
    assert not Wishlist.objects.exists()

    first = Wishlist.for_user(customer)
    second = Wishlist.for_user(customer)

    assert first == second
    assert Wishlist.objects.count() == 1


def test_one_wishlist_per_user_is_enforced(wishlist, customer):
    with pytest.raises(IntegrityError):
        Wishlist.objects.create(user=customer)


def test_deleting_the_user_deletes_the_wishlist(wishlist, customer, product):
    wishlist.add(product)

    customer.delete()

    assert not Wishlist.objects.exists()
    assert not WishlistItem.objects.exists()


def test_add_saves_the_product(wishlist, product):
    item = wishlist.add(product)

    assert item.product == product
    assert wishlist.items.count() == 1


def test_duplicate_add_keeps_one_item(wishlist, product):
    first = wishlist.add(product)
    second = wishlist.add(product)

    assert first == second
    assert wishlist.items.count() == 1


def test_wishlist_product_pair_is_unique(wishlist, product):
    wishlist.add(product)

    with pytest.raises(IntegrityError):
        WishlistItem.objects.create(wishlist=wishlist, product=product)


def test_add_accepts_unavailable_products(wishlist, unavailable_product):
    wishlist.add(unavailable_product)

    assert wishlist.contains(unavailable_product)


def test_remove_unsaves_the_product(wishlist, product):
    wishlist.add(product)

    wishlist.remove(product)

    assert not wishlist.contains(product)


def test_remove_of_unsaved_product_does_nothing(wishlist, product, unavailable_product):
    wishlist.add(unavailable_product)

    wishlist.remove(product)

    assert wishlist.items.count() == 1


def test_contains(wishlist, product, unavailable_product):
    wishlist.add(product)

    assert wishlist.contains(product)
    assert not wishlist.contains(unavailable_product)


def test_user_has_saved(customer, other_customer, wishlist, product):
    wishlist.add(product)

    assert Wishlist.user_has_saved(customer, product)
    assert not Wishlist.user_has_saved(other_customer, product)


def test_user_has_saved_creates_no_wishlist(other_customer, product):
    assert not Wishlist.user_has_saved(other_customer, product)
    assert not Wishlist.objects.filter(user=other_customer).exists()


def test_items_newest_first(wishlist, product, unavailable_product):
    now = timezone.now()
    older = wishlist.add(product)
    older.added_at = now - timedelta(days=2)
    older.save()
    newer = wishlist.add(unavailable_product)
    newer.added_at = now - timedelta(hours=1)
    newer.save()

    assert list(wishlist.items_newest_first()) == [newer, older]


def test_items_newest_first_loads_products(
    wishlist, product, unavailable_product, django_assert_num_queries
):
    wishlist.add(product)
    wishlist.add(unavailable_product)

    with django_assert_num_queries(1):
        names = [item.product.category.name for item in wishlist.items_newest_first()]

    assert len(names) == 2


def test_deleting_a_product_removes_it_from_every_wishlist(
    wishlist, other_customer, product, unavailable_product
):
    other = Wishlist.for_user(other_customer)
    wishlist.add(product)
    wishlist.add(unavailable_product)
    other.add(product)

    product.delete()

    assert not Product.objects.filter(pk=product.pk).exists()
    assert list(wishlist.items.values_list("product", flat=True)) == [
        unavailable_product.pk
    ]
    assert not other.items.exists()


# --- Product-page endpoints -------------------------------------------------


def add_url(product):
    return reverse("wishlist:add", args=[product.pk])


def remove_url(product):
    return reverse("wishlist:remove", args=[product.pk])


def test_add_returns_the_saved_button(client, customer, product):
    client.force_login(customer)

    response = client.post(add_url(product))

    assert response.status_code == HTTPStatus.OK
    page = response.content.decode()
    assert REMOVE_LABEL in page
    assert remove_url(product) in page
    assert "<html" not in page
    assert Wishlist.user_has_saved(customer, product)


def test_add_is_safe_to_repeat(client, customer, product):
    client.force_login(customer)

    client.post(add_url(product))
    response = client.post(add_url(product))

    assert REMOVE_LABEL in response.content.decode()
    assert WishlistItem.objects.count() == 1


def test_remove_returns_the_unsaved_button(client, customer, wishlist, product):
    wishlist.add(product)
    client.force_login(customer)

    response = client.post(remove_url(product))

    assert response.status_code == HTTPStatus.OK
    page = response.content.decode()
    assert ADD_LABEL in page
    assert add_url(product) in page
    assert not wishlist.contains(product)


def test_remove_is_safe_to_repeat(client, customer, wishlist, product):
    wishlist.add(product)
    client.force_login(customer)

    client.post(remove_url(product))
    response = client.post(remove_url(product))

    assert response.status_code == HTTPStatus.OK
    assert ADD_LABEL in response.content.decode()


def test_remove_of_never_saved_product_is_not_an_error(client, customer, product):
    client.force_login(customer)

    response = client.post(remove_url(product))

    assert response.status_code == HTTPStatus.OK
    assert ADD_LABEL in response.content.decode()


def test_unavailable_products_can_be_added_and_removed(
    client, customer, unavailable_product
):
    client.force_login(customer)

    added = client.post(add_url(unavailable_product))
    assert added.status_code == HTTPStatus.OK
    assert Wishlist.user_has_saved(customer, unavailable_product)

    removed = client.post(remove_url(unavailable_product))
    assert removed.status_code == HTTPStatus.OK
    assert not Wishlist.user_has_saved(customer, unavailable_product)


@pytest.mark.parametrize("name", ["wishlist:add", "wishlist:remove"])
def test_missing_product_is_404(client, customer, name):
    client.force_login(customer)

    response = client.post(reverse(name, args=[999999]))

    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize("name", ["wishlist:add", "wishlist:remove"])
def test_get_is_refused(client, customer, product, name):
    client.force_login(customer)

    response = client.get(reverse(name, args=[product.pk]))

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
    assert not WishlistItem.objects.exists()


def test_signed_out_add_redirects_to_sign_in_and_saves_nothing(client, product):
    response = client.post(add_url(product))

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse("accounts:login"))
    assert not WishlistItem.objects.exists()


def test_signed_out_remove_redirects_and_changes_nothing(client, wishlist, product):
    wishlist.add(product)

    response = client.post(remove_url(product))

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse("accounts:login"))
    assert wishlist.contains(product)


@pytest.mark.parametrize("actor", ["other_customer", "staff_user", "admin_user"])
def test_actions_touch_only_the_signed_in_users_wishlist(
    request, client, wishlist, product, unavailable_product, actor
):
    """Nobody — customer, staff or superuser — reaches another's wishlist."""
    wishlist.add(product)
    user = request.getfixturevalue(actor)
    client.force_login(user)

    client.post(remove_url(product))
    client.post(add_url(unavailable_product))

    assert wishlist.contains(product)
    assert not wishlist.contains(unavailable_product)
    own = Wishlist.objects.get(user=user)
    assert list(own.items.values_list("product", flat=True)) == [unavailable_product.pk]


def test_adding_to_the_wishlist_leaves_the_cart_alone(client, customer, product):
    client.force_login(customer)

    client.post(add_url(product))

    assert not CartItem.objects.exists()


# --- Product detail page ----------------------------------------------------


def test_detail_shows_save_button_when_not_saved(client, customer, product):
    client.force_login(customer)

    page = client.get(product.get_absolute_url()).content.decode()

    assert ADD_LABEL in page
    assert add_url(product) in page
    assert REMOVE_LABEL not in page


def test_detail_shows_saved_button_when_saved(client, customer, wishlist, product):
    wishlist.add(product)
    client.force_login(customer)

    page = client.get(product.get_absolute_url()).content.decode()

    assert REMOVE_LABEL in page
    assert remove_url(product) in page
    assert ADD_LABEL not in page


def test_detail_saved_state_is_per_user(client, other_customer, wishlist, product):
    wishlist.add(product)
    client.force_login(other_customer)

    page = client.get(product.get_absolute_url()).content.decode()

    assert ADD_LABEL in page
    assert REMOVE_LABEL not in page


def test_detail_shows_button_for_unavailable_product(
    client, customer, unavailable_product
):
    client.force_login(customer)

    page = client.get(unavailable_product.get_absolute_url()).content.decode()

    assert add_url(unavailable_product) in page


def test_detail_shows_no_wishlist_button_when_signed_out(client, product):
    page = client.get(product.get_absolute_url()).content.decode()

    assert ADD_LABEL not in page
    assert REMOVE_LABEL not in page
    assert "/wishlist/" not in page


def test_detail_does_not_create_a_wishlist(client, customer, product):
    client.force_login(customer)

    client.get(product.get_absolute_url())

    assert not Wishlist.objects.exists()


def test_catalog_has_no_wishlist_buttons(client, customer, product):
    client.force_login(customer)

    page = client.get(reverse("products:catalog")).content.decode()

    # The navbar links to the wishlist page; product cards have no buttons.
    assert ADD_LABEL not in page
    assert REMOVE_LABEL not in page
    assert reverse("wishlist:add", args=[product.pk]) not in page
    assert reverse("wishlist:remove", args=[product.pk]) not in page


def test_staff_has_an_independent_wishlist(staff_user, customer, product):
    Wishlist.for_user(customer).add(product)

    assert not Wishlist.user_has_saved(staff_user, product)
    assert Wishlist.for_user(staff_user) != Wishlist.for_user(customer)


def test_user_model_has_one_wishlist_accessor(customer):
    """Sanity check that the reverse accessor is ``user.wishlist``."""
    wishlist = Wishlist.for_user(customer)

    assert get_user_model().objects.get(pk=customer.pk).wishlist == wishlist


# --- The My Wishlist page ---------------------------------------------------


def list_url():
    return reverse("wishlist:list")


def test_wishlist_page_lists_only_own_items_newest_first(
    client, customer, other_customer, wishlist, product, unavailable_product, category
):
    others_only = Product.objects.create(
        name="Murmur Earbuds",
        slug="murmur-earbuds",
        price="89.00",
        category=category,
    )
    now = timezone.now()
    for saved, days_ago in [(product, 3), (unavailable_product, 1)]:
        item = wishlist.add(saved)
        item.added_at = now - timedelta(days=days_ago)
        item.save()
    Wishlist.for_user(other_customer).add(others_only)
    client.force_login(customer)

    response = client.get(list_url())

    assert response.status_code == HTTPStatus.OK
    page = response.content.decode()
    assert others_only.name not in page
    assert unavailable_product.name in page
    assert product.name in page
    assert page.index(unavailable_product.name) < page.index(product.name)


def find_element(node, predicate):
    """The first element in a parsed HTML tree matching ``predicate``."""
    if isinstance(node, str):
        return None
    if isinstance(node, Element) and predicate(node):
        return node
    for child in node.children:
        found = find_element(child, predicate)
        if found is not None:
            return found
    return None


def wishlist_row(page, item):
    """The parsed row element for one wishlist item."""
    row_id = f"wishlist-item-{item.pk}"
    row = find_element(
        parse_html(page), lambda el: dict(el.attributes).get("id") == row_id
    )
    assert row is not None, f"no row for {item}"
    return row


def has_unavailable_badge(row):
    """Whether the row holds a DaisyUI badge whose text is "Unavailable"."""

    def is_badge(el):
        classes = (dict(el.attributes).get("class") or "").split()
        text = "".join(c for c in el.children if isinstance(c, str)).strip()
        return "badge" in classes and text == "Unavailable"

    return find_element(row, is_badge) is not None


def test_wishlist_page_badges_unavailable_products(
    client, customer, wishlist, product, unavailable_product
):
    available_item = wishlist.add(product)
    unavailable_item = wishlist.add(unavailable_product)
    client.force_login(customer)

    page = client.get(list_url()).content.decode()

    unavailable_row = wishlist_row(page, unavailable_item)
    available_row = wishlist_row(page, available_item)
    assert unavailable_product.name in str(unavailable_row)
    assert product.name in str(available_row)
    assert has_unavailable_badge(unavailable_row)
    assert not has_unavailable_badge(available_row)


def element_by_id(page, element_id):
    """The parsed element with the given id (asserting it exists)."""
    element = find_element(
        parse_html(page), lambda el: dict(el.attributes).get("id") == element_id
    )
    assert element is not None, f"no element with id {element_id!r}"
    return element


def test_empty_wishlist_shows_the_empty_state(client, customer):
    client.force_login(customer)

    page = client.get(list_url()).content.decode()

    contents = element_by_id(page, "wishlist-contents")
    catalog_link = find_element(
        contents,
        lambda el: (
            el.name == "a"
            and dict(el.attributes).get("href") == reverse("products:catalog")
        ),
    )
    no_rows = find_element(
        contents,
        lambda el: (dict(el.attributes).get("id") or "").startswith("wishlist-item-"),
    )
    assert "Your wishlist is empty" in str(contents)
    assert catalog_link is not None
    assert no_rows is None


def test_wishlist_page_requires_sign_in(client):
    response = client.get(list_url())

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse("accounts:login"))


def test_wishlist_row_shows_image_linked_name_and_price(
    client, customer, wishlist, product
):
    item = wishlist.add(product)
    client.force_login(customer)

    row = wishlist_row(client.get(list_url()).content.decode(), item)

    image = find_element(row, lambda el: el.name == "img")
    name_link = find_element(
        row,
        lambda el: (
            el.name == "a"
            and dict(el.attributes).get("href") == product.get_absolute_url()
            and product.name in str(el)
        ),
    )
    assert image is not None
    assert dict(image.attributes)["src"] == product.display_image_url
    assert name_link is not None
    assert "$349.99" in str(row)


def test_wishlist_rows_use_the_add_to_cart_button(
    client, customer, wishlist, product, unavailable_product
):
    available_item = wishlist.add(product)
    unavailable_item = wishlist.add(unavailable_product)
    client.force_login(customer)

    page = client.get(list_url()).content.decode()

    available_row = str(wishlist_row(page, available_item))
    unavailable_row = str(wishlist_row(page, unavailable_item))
    assert reverse("orders:add", args=[product.pk]) in available_row
    assert "Add to cart" in available_row
    # Unavailable products follow the button's existing rule: disabled.
    assert reverse("orders:add", args=[unavailable_product.pk]) not in unavailable_row
    assert "disabled" in unavailable_row


def test_wishlist_row_shows_the_quantity_already_in_the_cart(
    client, customer, wishlist, product, cart_item
):
    item = wishlist.add(product)
    client.force_login(customer)

    row = str(wishlist_row(client.get(list_url()).content.decode(), item))

    assert "In cart (2)" in row


def test_adding_to_the_cart_leaves_the_product_on_the_wishlist(
    client, customer, wishlist, product
):
    item = wishlist.add(product)
    client.force_login(customer)

    response = client.post(
        reverse("orders:add", args=[product.pk]), headers={"HX-Request": "true"}
    )

    assert response.status_code == HTTPStatus.OK
    assert CartItem.objects.filter(cart__user=customer, product=product).exists()
    assert wishlist.contains(product)
    wishlist_row(client.get(list_url()).content.decode(), item)


@pytest.mark.parametrize("role", ["staff", "superuser"])
def test_staff_and_superusers_see_only_their_own_wishlist(
    client, wishlist, product, unavailable_product, role
):
    User = get_user_model()
    if role == "staff":
        user = User.objects.create_user(username="clerk", password="x", is_staff=True)
    else:
        user = User.objects.create_superuser(username="boss", password="x")
    wishlist.add(product)
    Wishlist.for_user(user).add(unavailable_product)
    client.force_login(user)

    page = client.get(list_url()).content.decode()

    assert unavailable_product.name in page
    assert product.name not in page


def test_wishlist_is_not_in_the_django_admin():
    from django.contrib import admin

    assert Wishlist not in admin.site._registry
    assert WishlistItem not in admin.site._registry


def navbar(page):
    """The parsed navbar element of a full page."""
    return find_element(parse_html(page), lambda el: el.name == "nav")


@pytest.mark.parametrize("role", ["customer", "staff", "superuser"])
def test_navbar_links_to_the_wishlist_for_signed_in_users(client, product, role):
    User = get_user_model()
    if role == "customer":
        user = User.objects.create_user(username="shopper", password="x")
    elif role == "staff":
        user = User.objects.create_user(username="clerk", password="x", is_staff=True)
    else:
        user = User.objects.create_superuser(username="boss", password="x")
    client.force_login(user)

    nav = navbar(client.get(reverse("products:catalog")).content.decode())

    link = find_element(
        nav,
        lambda el: el.name == "a" and dict(el.attributes).get("href") == list_url(),
    )
    assert link is not None
    # No item count: the link's text is just its label.
    assert "".join(c for c in link.children if isinstance(c, str)).strip() == (
        "Wishlist"
    )


def test_navbar_has_no_wishlist_link_when_signed_out(client, product):
    page = client.get(reverse("products:catalog")).content.decode()

    assert list_url() not in str(navbar(page))


def test_wishlist_contents_partial_does_not_extend_base(rf, customer):
    from django.template.loader import render_to_string

    request = rf.get("/")
    request.user = customer

    html = render_to_string(
        "wishlist/partials/_wishlist_contents.html", {"items": []}, request=request
    )

    assert "<html" not in html
    assert "Your wishlist is empty" in html


# --- Removing from the My Wishlist page -------------------------------------


def remove_item_url(item):
    return reverse("wishlist:remove_item", args=[item.pk])


def test_remove_item_deletes_it_and_returns_the_rest_newest_first(
    client, customer, wishlist, product, unavailable_product, category
):
    oldest = Product.objects.create(
        name="Murmur Earbuds", slug="murmur-earbuds", price="89.00", category=category
    )
    now = timezone.now()
    items = {}
    for saved, days_ago in [(oldest, 3), (product, 2), (unavailable_product, 1)]:
        items[saved] = wishlist.add(saved)
        items[saved].added_at = now - timedelta(days=days_ago)
        items[saved].save()
    client.force_login(customer)

    response = client.post(remove_item_url(items[product]))

    assert response.status_code == HTTPStatus.OK
    assert not wishlist.contains(product)
    page = response.content.decode()
    assert f'id="wishlist-item-{items[product].pk}"' not in page
    assert product.name not in page
    assert page.index(unavailable_product.name) < page.index(oldest.name)
    assert "{% extends" not in page and "<html" not in page


@pytest.mark.parametrize("actor", ["other_customer", "staff_user", "admin_user"])
def test_remove_item_outside_own_wishlist_is_404_and_changes_nothing(
    request, client, wishlist, product, actor
):
    """Nobody — customer, staff or superuser — removes another's item."""
    item = wishlist.add(product)
    client.force_login(request.getfixturevalue(actor))

    others_item = client.post(remove_item_url(item))
    missing_item = client.post(reverse("wishlist:remove_item", args=[item.pk + 1000]))

    assert others_item.status_code == HTTPStatus.NOT_FOUND
    assert missing_item.status_code == HTTPStatus.NOT_FOUND
    assert WishlistItem.objects.filter(pk=item.pk).exists()
    assert wishlist.contains(product)


def test_removing_the_last_item_returns_the_empty_state(
    client, customer, wishlist, product
):
    item = wishlist.add(product)
    client.force_login(customer)

    page = client.post(remove_item_url(item)).content.decode()

    catalog_link = find_element(
        parse_html(page),
        lambda el: (
            el.name == "a"
            and dict(el.attributes).get("href") == reverse("products:catalog")
        ),
    )
    assert not wishlist.items.exists()
    assert "Your wishlist is empty" in page
    assert catalog_link is not None
    assert "wishlist-item-" not in page


def test_every_row_has_a_remove_button(
    client, customer, wishlist, product, unavailable_product
):
    """Available or not, each row posts its own item to remove_item."""
    items = [wishlist.add(product), wishlist.add(unavailable_product)]
    client.force_login(customer)

    page = client.get(list_url()).content.decode()

    for item in items:
        url = remove_item_url(item)
        remove = find_element(
            wishlist_row(page, item),
            lambda el, url=url: (
                el.name == "button" and dict(el.attributes).get("hx-post") == url
            ),
        )
        assert remove is not None, f"no Remove button for {item}"
        assert dict(remove.attributes).get("hx-target") == "#wishlist-contents"
        assert "Remove" in str(remove)


def test_remove_item_refuses_get(client, customer, wishlist, product):
    item = wishlist.add(product)
    client.force_login(customer)

    response = client.get(remove_item_url(item))

    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
    assert wishlist.contains(product)


def test_signed_out_remove_item_redirects_and_changes_nothing(
    client, wishlist, product
):
    item = wishlist.add(product)

    response = client.post(remove_item_url(item))

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse("accounts:login"))
    assert wishlist.contains(product)


def test_remove_item_keeps_the_rows_add_to_cart_buttons(
    client, customer, wishlist, product, unavailable_product
):
    """The swapped-in list renders the same rows as the page itself."""
    wishlist.add(product)
    doomed = wishlist.add(unavailable_product)
    client.force_login(customer)

    page = client.post(remove_item_url(doomed)).content.decode()

    assert reverse("orders:add", args=[product.pk]) in page
    assert "Add to cart" in page
