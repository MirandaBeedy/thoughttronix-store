"""Project-wide pytest fixtures.

Shared test data lives here as plain fixtures — no factories. The suite
grows with the project; tests never invoke the seed command.
"""

from datetime import UTC, datetime
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model

from accounts.models import Address
from orders.models import Cart, CartItem, Coupon
from products.models import Category, Product, Tag
from wishlist.models import Wishlist


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    """Every test stores uploads in its own temporary MEDIA_ROOT.

    Autouse, so no test can ever write into the real ``media/`` folder.
    """
    settings.MEDIA_ROOT = tmp_path / "media"
    return settings.MEDIA_ROOT


@pytest.fixture
def customer(db):
    return get_user_model().objects.create_user(
        username="customer", password="customer123"
    )


@pytest.fixture
def other_customer(db):
    return get_user_model().objects.create_user(
        username="other-customer", password="other123"
    )


@pytest.fixture
def address(customer):
    """A saved address in the customer's book — not yet a default."""
    return Address.objects.create(
        user=customer,
        name="Casey Monroe",
        street="214 Synapse Street",
        line2="Suite 3",
        city="Canyon",
        state="TX",
        zip="79015",
    )


@pytest.fixture
def staff_user(db):
    return get_user_model().objects.create_user(
        username="employee",
        password="employee123",
        is_staff=True,
        job_title="Junior Thought Curator",
    )


@pytest.fixture
def category(db):
    return Category.objects.create(name="Home Assistants", slug="home-assistants")


@pytest.fixture
def product(category):
    return Product.objects.create(
        name="Seraphine Home Hub",
        slug="seraphine-home-hub",
        tagline="She's always listening. In a good way.",
        description="The flagship Seraphine hub with a seven-microphone array.",
        price=Decimal("349.99"),
        category=category,
    )


@pytest.fixture
def unavailable_product(category):
    return Product.objects.create(
        name="EchoPatch",
        slug="echopatch",
        tagline="Never miss a word. Anyone's.",
        price=Decimal("139.00"),
        is_available=False,
        category=category,
    )


@pytest.fixture
def tag(db):
    return Tag.objects.create(name="bestseller", slug="bestseller")


@pytest.fixture
def cart(customer):
    return Cart.for_user(customer)


@pytest.fixture
def cart_item(cart, product):
    return CartItem.objects.create(cart=cart, product=product, quantity=2)


@pytest.fixture
def coupon(db):
    """An order-wide coupon that never expires."""
    return Coupon.objects.create(code="THOUGHTS10", percent_off=10)


@pytest.fixture
def product_coupon(product):
    """Half off the fixture product (Seraphine Home Hub) only."""
    return Coupon.objects.create(code="SERAPHINE50", percent_off=50, product=product)


@pytest.fixture
def expired_coupon(db):
    return Coupon.objects.create(
        code="SUMMER25",
        percent_off=25,
        expires_at=datetime(2025, 10, 31, 12, 0, tzinfo=UTC),
    )


@pytest.fixture
def retired_coupon(db):
    return Coupon.objects.create(code="LEAKED20", percent_off=20, is_active=False)


@pytest.fixture
def wishlist(customer):
    return Wishlist.for_user(customer)
