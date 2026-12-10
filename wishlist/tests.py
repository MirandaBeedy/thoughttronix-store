from datetime import timedelta
from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError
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

    assert ADD_LABEL not in page
    assert "/wishlist/" not in page


def test_staff_has_an_independent_wishlist(staff_user, customer, product):
    Wishlist.for_user(customer).add(product)

    assert not Wishlist.user_has_saved(staff_user, product)
    assert Wishlist.for_user(staff_user) != Wishlist.for_user(customer)


def test_user_model_has_one_wishlist_accessor(customer):
    """Sanity check that the reverse accessor is ``user.wishlist``."""
    wishlist = Wishlist.for_user(customer)

    assert get_user_model().objects.get(pk=customer.pk).wishlist == wishlist
