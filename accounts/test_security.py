"""Security Center, Phase 2: the hub, the navbar button, and email change."""

from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

User = get_user_model()

HUB = reverse("accounts:security")
EMAIL = reverse("accounts:security_email")
NO_EMAIL_WARNING = "You have no email address on file."


def change_email(client, email, password="customer123"):
    return client.post(EMAIL, {"email": email, "current_password": password})


@pytest.fixture
def signed_in(client, customer):
    """The customer, signed in, with an email on file."""
    customer.email = "customer@example.com"
    customer.save()
    client.force_login(customer)
    return client


# --- Access -------------------------------------------------------------------


@pytest.mark.parametrize("url", [HUB, EMAIL])
def test_anonymous_users_are_sent_to_sign_in(client, db, url):
    response = client.get(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(reverse("accounts:login"))


@pytest.mark.parametrize("user_fixture", ["customer", "staff_user", "admin_user"])
@pytest.mark.parametrize("url", [HUB, EMAIL])
def test_every_role_can_use_the_security_center(client, request, user_fixture, url):
    client.force_login(request.getfixturevalue(user_fixture))

    assert client.get(url).status_code == HTTPStatus.OK


def test_security_urls_take_no_identifier():
    # Both routes are fixed paths: there is nowhere to put another user's pk.
    assert HUB == "/accounts/security/"
    assert EMAIL == "/accounts/security/email/"


def test_staff_can_change_their_own_email(client, staff_user):
    client.force_login(staff_user)

    change_email(client, "Curator@Example.com", password="employee123")

    staff_user.refresh_from_db()
    assert staff_user.email == "curator@example.com"


# --- Navbar -------------------------------------------------------------------


def test_navbar_shows_security_to_signed_in_users(signed_in):
    response = signed_in.get(reverse("products:catalog"))

    assert f'href="{HUB}"' in response.content.decode()


def test_navbar_hides_security_from_visitors(client, db):
    response = client.get(reverse("products:catalog"))

    assert f'href="{HUB}"' not in response.content.decode()


# --- The hub ------------------------------------------------------------------


def test_hub_shows_username_and_email(signed_in):
    response = signed_in.get(HUB)

    assert response.status_code == HTTPStatus.OK
    assert b"customer@example.com" in response.content
    assert b"customer" in response.content
    assert NO_EMAIL_WARNING.encode() not in response.content


def test_hub_warns_when_no_email_is_on_file(client, customer):
    client.force_login(customer)

    response = client.get(HUB)

    assert NO_EMAIL_WARNING.encode() in response.content
    assert b"password" in response.content


def test_hub_links_to_change_email(signed_in):
    response = signed_in.get(HUB)

    assert f'href="{EMAIL}"' in response.content.decode()


# --- Changing email -----------------------------------------------------------


def test_change_email_form_is_prefilled_with_current_email(signed_in):
    response = signed_in.get(EMAIL)

    assert response.context["form"]["email"].value() == "customer@example.com"


def test_successful_change_redirects_to_hub_with_message(signed_in, customer):
    response = change_email(signed_in, "  New.Thinker@Example.COM ")

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == HUB
    customer.refresh_from_db()
    assert customer.email == "new.thinker@example.com"

    hub = signed_in.get(HUB)
    assert b"Your email address has been updated." in hub.content
    assert b"new.thinker@example.com" in hub.content


def test_account_without_email_can_add_one(client, customer):
    client.force_login(customer)

    change_email(client, "first@example.com")

    customer.refresh_from_db()
    assert customer.email == "first@example.com"


def test_wrong_current_password_is_rejected(signed_in, customer):
    response = change_email(signed_in, "new@example.com", password="wrong-guess")

    assert response.status_code == HTTPStatus.OK
    assert response.context["form"].errors["current_password"] == [
        "Your current password was entered incorrectly."
    ]
    customer.refresh_from_db()
    assert customer.email == "customer@example.com"


def test_current_password_is_required(signed_in, customer):
    response = change_email(signed_in, "new@example.com", password="")

    assert "current_password" in response.context["form"].errors
    customer.refresh_from_db()
    assert customer.email == "customer@example.com"


def test_email_is_required(signed_in, customer):
    response = change_email(signed_in, "")

    assert "email" in response.context["form"].errors
    customer.refresh_from_db()
    assert customer.email == "customer@example.com"


@pytest.mark.parametrize("email", ["taken@example.com", "TAKEN@Example.com"])
def test_another_accounts_email_is_rejected_in_any_case(
    signed_in, customer, other_customer, email
):
    other_customer.email = "taken@example.com"
    other_customer.save()

    response = change_email(signed_in, email)

    assert response.context["form"].errors["email"] == [
        "An account with this email already exists."
    ]
    customer.refresh_from_db()
    assert customer.email == "customer@example.com"


@pytest.mark.parametrize("email", ["customer@example.com", "Customer@EXAMPLE.com"])
def test_own_current_email_is_accepted(signed_in, customer, email):
    response = change_email(signed_in, email)

    assert response.status_code == HTTPStatus.FOUND
    customer.refresh_from_db()
    assert customer.email == "customer@example.com"


def test_change_acts_only_on_the_signed_in_user(signed_in, customer, other_customer):
    change_email(signed_in, "mine@example.com")

    other_customer.refresh_from_db()
    assert other_customer.email == ""
    customer.refresh_from_db()
    assert customer.email == "mine@example.com"


def test_changing_email_keeps_every_session_signed_in(signed_in, customer):
    elsewhere = Client()
    elsewhere.force_login(customer)

    change_email(signed_in, "new@example.com")

    assert signed_in.get(HUB).status_code == HTTPStatus.OK
    assert elsewhere.get(HUB).status_code == HTTPStatus.OK
