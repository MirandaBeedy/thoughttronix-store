"""Email at signup: normalization, case-insensitive uniqueness, the admin
path, and signup's required email and password-requirements text."""

from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

User = get_user_model()

DUPLICATE_MESSAGE = "An account with this email already exists."


def signup(client, **overrides):
    data = {
        "username": "fresh-thinker",
        "email": "fresh@example.com",
        "password1": "neural-implant-9000",
        "password2": "neural-implant-9000",
        **overrides,
    }
    return client.post(reverse("accounts:signup"), data)


# --- Model: normalization and the constraint ----------------------------------


def test_save_trims_and_lowercases_email(db):
    user = User.objects.create_user(
        username="ada", password="x", email="  Ada@Example.COM "
    )

    user.refresh_from_db()
    assert user.email == "ada@example.com"


def test_create_superuser_lowercases_email(db):
    admin = User.objects.create_superuser(
        username="root", password="x", email="Root@Example.com"
    )

    admin.refresh_from_db()
    assert admin.email == "root@example.com"


def test_database_rejects_case_only_duplicate_email(db):
    User.objects.create_user(username="ada", password="x", email="ada@example.com")

    # Bulk update bypasses save()'s lowercasing, so only the case-insensitive
    # constraint stands between this row and a duplicate.
    bob = User.objects.create_user(username="bob", password="x")
    with pytest.raises(IntegrityError), transaction.atomic():
        User.objects.filter(pk=bob.pk).update(email="ADA@example.com")


def test_many_accounts_may_have_blank_email(db):
    User.objects.create_user(username="one", password="x")
    User.objects.create_user(username="two", password="x")
    User.objects.create_user(username="three", password="x", email="")

    assert User.objects.filter(email="").count() == 3


def test_model_validation_reports_friendly_duplicate_message(db):
    User.objects.create_user(username="ada", password="x", email="ada@example.com")
    bob = User(username="bob", email="Ada@Example.com")

    with pytest.raises(ValidationError) as excinfo:
        bob.validate_constraints()

    assert DUPLICATE_MESSAGE in excinfo.value.messages


def test_account_without_email_can_still_sign_in(client, customer):
    assert customer.email == ""

    response = client.post(
        reverse("accounts:login"),
        {"username": "customer", "password": "customer123"},
        follow=True,
    )

    assert response.context["user"] == customer


# --- Django admin --------------------------------------------------------------


@pytest.fixture
def signed_in_admin(client, db):
    admin = User.objects.create_superuser(
        username="admin", password="admin123", email="admin@example.com"
    )
    client.force_login(admin)
    return client


def admin_change_data(user, email):
    """The POST body for the admin's user change form."""
    return {
        "username": user.username,
        "first_name": "",
        "last_name": "",
        "email": email,
        "is_active": "on",
        "date_joined_0": user.date_joined.strftime("%Y-%m-%d"),
        "date_joined_1": user.date_joined.strftime("%H:%M:%S"),
        "job_title": "",
        "default_shipping_address": "",
        "default_billing_address": "",
        "addresses-TOTAL_FORMS": "0",
        "addresses-INITIAL_FORMS": "0",
        "addresses-MIN_NUM_FORMS": "0",
        "addresses-MAX_NUM_FORMS": "1000",
    }


def test_admin_save_stores_lowercase_email(signed_in_admin, customer):
    url = reverse("admin:accounts_user_change", args=[customer.pk])

    response = signed_in_admin.post(
        url, admin_change_data(customer, "Casey@Example.COM")
    )

    assert response.status_code == HTTPStatus.FOUND
    customer.refresh_from_db()
    assert customer.email == "casey@example.com"


def test_admin_rejects_case_only_duplicate_email(signed_in_admin, customer):
    url = reverse("admin:accounts_user_change", args=[customer.pk])

    response = signed_in_admin.post(
        url, admin_change_data(customer, "ADMIN@example.com")
    )

    assert response.status_code == HTTPStatus.OK
    assert DUPLICATE_MESSAGE in response.content.decode()
    customer.refresh_from_db()
    assert customer.email == ""


# --- Signup ------------------------------------------------------------------


def test_signup_requires_email(client, db):
    response = signup(client, email="")

    assert response.status_code == HTTPStatus.OK
    assert response.context["form"].errors["email"]
    assert not User.objects.filter(username="fresh-thinker").exists()


@pytest.mark.parametrize("email", ["taken@example.com", "TAKEN@Example.com"])
def test_signup_rejects_duplicate_email_in_any_case(client, db, email):
    User.objects.create_user(username="ada", password="x", email="taken@example.com")

    response = signup(client, email=email)

    assert response.status_code == HTTPStatus.OK
    assert response.context["form"].errors["email"] == [DUPLICATE_MESSAGE]
    assert not User.objects.filter(username="fresh-thinker").exists()


def test_signup_stores_trimmed_lowercase_email(client, db):
    response = signup(client, email="  New@Example.COM ")

    assert response.status_code == HTTPStatus.FOUND
    user = User.objects.get(username="fresh-thinker")
    assert user.email == "new@example.com"
    assert not user.is_staff and not user.is_superuser


def test_signup_page_shows_password_requirements(client, db):
    page = client.get(reverse("accounts:signup")).content.decode()

    # Generated by Django from AUTH_PASSWORD_VALIDATORS.
    assert "Your password must contain at least 8 characters." in page
    assert "Your password can’t be entirely numeric." in page
