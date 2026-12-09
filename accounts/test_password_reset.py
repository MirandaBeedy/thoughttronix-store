"""Security Center, Phase 4: the forgot-password flow."""

import re
from datetime import timedelta
from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.test import Client
from django.urls import reverse

from accounts.views import describe_duration

LOGIN = reverse("accounts:login")
HUB = reverse("accounts:security")
RESET = reverse("accounts:password_reset")
RESET_DONE = reverse("accounts:password_reset_done")
NEW_PASSWORD = "lucid-dreamer-2049"
LINK = re.compile(r"http://testserver(/accounts/reset/[^/\s]+/[^/\s]+/)")


@pytest.fixture
def customer_with_email(customer):
    customer.email = "customer@example.com"
    customer.save()
    return customer


def request_reset(client, email="customer@example.com"):
    return client.post(RESET, {"email": email})


def reset_link(message) -> str:
    """The path of the reset link in a sent email."""
    match = LINK.search(message.body)
    assert match, message.body
    return match.group(1)


def set_new_password(client, link, new=NEW_PASSWORD, confirm=None):
    """Follow a reset link, then submit a new password on the form it
    redirects to (Django moves the token into the session first)."""
    response = client.get(link)
    if response.status_code != HTTPStatus.FOUND:
        return response
    return client.post(
        response.url,
        {"new_password1": new, "new_password2": new if confirm is None else confirm},
    )


# --- The sign-in link and the request page ------------------------------------


def test_sign_in_page_links_to_forgot_password(client, db):
    page = client.get(LOGIN).content.decode()

    assert "Forgot password?" in page
    assert f'href="{RESET}"' in page


def test_request_page_renders_for_anonymous_users(client, db):
    response = client.get(RESET)

    assert response.status_code == HTTPStatus.OK
    assert b'name="email"' in response.content


# --- The neutral confirmation -------------------------------------------------


def test_matching_and_unknown_emails_get_the_same_response(client, customer_with_email):
    matching = request_reset(client)
    unknown = request_reset(client, "nobody@example.com")

    assert matching.status_code == unknown.status_code == HTTPStatus.FOUND
    assert matching.url == unknown.url == RESET_DONE
    assert len(mail.outbox) == 1


def test_confirmation_page_is_neutral_with_a_reminder(client, db):
    page = client.get(RESET_DONE).content.decode()

    assert "If an account exists for that email, we've sent a reset link." in page
    assert "address on your account" in page
    assert "spam folder" in page


# --- Who receives an email ----------------------------------------------------


def test_matching_email_sends_exactly_one_email(client, customer_with_email):
    request_reset(client)

    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["customer@example.com"]


def test_matching_ignores_capitalization(client, customer_with_email):
    request_reset(client, "  Customer@EXAMPLE.com ")

    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["customer@example.com"]


def test_unknown_email_sends_nothing(client, customer_with_email):
    request_reset(client, "nobody@example.com")

    assert mail.outbox == []


def test_blank_email_accounts_never_match(client, customer, other_customer):
    assert customer.email == other_customer.email == ""

    request_reset(client, "")
    request_reset(client, "customer@example.com")

    assert mail.outbox == []


def test_inactive_accounts_receive_nothing(client, customer_with_email):
    customer_with_email.is_active = False
    customer_with_email.save()

    request_reset(client)

    assert mail.outbox == []


def test_unusable_password_accounts_receive_nothing(client, db):
    get_user_model().objects.create_user(
        username="background", email="background@example.com", password=None
    )

    request_reset(client, "background@example.com")

    assert mail.outbox == []


# --- The email ----------------------------------------------------------------


def test_email_is_branded_with_greeting_link_and_ignore_notice(
    client, customer_with_email
):
    request_reset(client)
    message = mail.outbox[0]

    assert message.subject == "Reset your ThoughtTronix password"
    assert "ThoughtTronix" in message.from_email
    assert message.body.startswith("Hello customer,")
    assert reset_link(message).startswith("/accounts/reset/")
    assert "This link is valid for 1 hour" in message.body
    assert (
        "you can safely ignore this\nemail. Your password is unchanged." in message.body
    )
    assert "Your password is unchanged." in message.body
    assert message.alternatives == []  # plain text only


def test_email_expiry_wording_follows_the_setting(
    client, customer_with_email, settings
):
    settings.PASSWORD_RESET_TIMEOUT = 2 * 60 * 60

    request_reset(client)

    assert "This link is valid for 2 hours" in mail.outbox[0].body


def test_email_greeting_is_not_html_escaped(client, db):
    get_user_model().objects.create_user(
        username="o'brien", email="obrien@example.com", password="obrien-2049!"
    )

    request_reset(client, "obrien@example.com")

    assert mail.outbox[0].body.startswith("Hello o'brien,")


def test_email_greets_the_user_exactly_once(client, db):
    """Regression: one reset request sends one email with one greeting."""
    get_user_model().objects.create_user(
        username="tester1", email="tester1@tester.com", password="tester-2049!"
    )

    request_reset(client, "tester1@tester.com")

    assert len(mail.outbox) == 1
    body = mail.outbox[0].body
    assert body.count("Hello tester1,") == 1
    assert body.count("Hello") == 1


def test_each_request_sends_its_own_single_greeting_email(client, db):
    """Repeated requests send one email apiece, never one email with
    repeated greetings."""
    get_user_model().objects.create_user(
        username="tester1", email="tester1@tester.com", password="tester-2049!"
    )

    for _ in range(3):
        request_reset(client, "tester1@tester.com")

    assert len(mail.outbox) == 3
    assert all(message.body.count("Hello") == 1 for message in mail.outbox)


def test_email_prose_fits_one_console_line(client, customer_with_email):
    # Lines over 78 characters make the console print the email as
    # quoted-printable, with soft breaks a developer would have to undo.
    request_reset(client)
    body = mail.outbox[0].body

    long_lines = [line for line in body.splitlines() if len(line) > 78]
    assert all(line.startswith("http") for line in long_lines)
    assert body.isascii()


@pytest.mark.parametrize(
    ("seconds", "words"),
    [
        (3600, "1 hour"),
        (7200, "2 hours"),
        (1800, "30 minutes"),
        (5400, "1 hour and 30 minutes"),
        (86400, "1 day"),
        (90061, "1 day, 1 hour, 1 minute and 1 second"),
        (0, "0 seconds"),
    ],
)
def test_describe_duration(seconds, words):
    assert describe_duration(seconds) == words


# --- Setting a new password ---------------------------------------------------


def test_valid_link_shows_form_with_password_requirements(client, customer_with_email):
    request_reset(client)
    response = client.get(reset_link(mail.outbox[0]), follow=True)
    page = response.content.decode()

    assert response.context["validlink"] is True
    assert "Choose a new password" in page
    assert "Your password must contain at least 8 characters." in page
    assert "Your password can’t be entirely numeric." in page


def test_successful_reset_redirects_to_sign_in_without_signing_in(
    client, customer_with_email
):
    request_reset(client)
    response = set_new_password(client, reset_link(mail.outbox[0]))

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == LOGIN
    customer_with_email.refresh_from_db()
    assert customer_with_email.check_password(NEW_PASSWORD)

    sign_in = client.get(LOGIN)
    assert not sign_in.context["user"].is_authenticated
    assert (
        b"Your password has been reset. Sign in with your new password."
        in sign_in.content
    )


def test_new_password_signs_in_after_reset(client, customer_with_email):
    request_reset(client)
    set_new_password(client, reset_link(mail.outbox[0]))

    assert client.login(username="customer", password=NEW_PASSWORD)
    assert not client.login(username="customer", password="customer123")


def test_validators_are_enforced_on_reset(client, customer_with_email):
    request_reset(client)
    response = set_new_password(client, reset_link(mail.outbox[0]), new="password123")

    assert response.status_code == HTTPStatus.OK
    assert "This password is too common." in response.content.decode()
    customer_with_email.refresh_from_db()
    assert customer_with_email.check_password("customer123")


def test_reset_signs_out_earlier_sessions(client, customer_with_email):
    elsewhere = Client()
    elsewhere.force_login(customer_with_email)
    assert elsewhere.get(HUB).status_code == HTTPStatus.OK

    request_reset(client)
    set_new_password(client, reset_link(mail.outbox[0]))

    response = elsewhere.get(HUB)
    assert response.status_code == HTTPStatus.FOUND
    assert response.url.startswith(LOGIN)


# --- Links that no longer work ------------------------------------------------


def assert_invalid_link_page(response):
    assert response.status_code == HTTPStatus.OK
    assert response.context["validlink"] is False
    page = response.content.decode()
    assert "invalid" in page
    assert "expired" in page
    assert f'href="{RESET}"' in page


def test_used_link_shows_invalid_state(client, customer_with_email):
    request_reset(client)
    link = reset_link(mail.outbox[0])
    set_new_password(client, link)

    assert_invalid_link_page(Client().get(link))


def test_tampered_link_shows_invalid_state(client, customer_with_email):
    request_reset(client)
    link = reset_link(mail.outbox[0])
    tampered = link[:-2] + ("a" if link[-2] != "a" else "b") + "/"

    assert_invalid_link_page(client.get(tampered))


def test_unknown_user_link_shows_invalid_state(client, db):
    assert_invalid_link_page(client.get("/accounts/reset/zzzz/abc-123/"))


def test_expired_link_shows_invalid_state(client, customer_with_email, monkeypatch):
    request_reset(client)
    link = reset_link(mail.outbox[0])

    later = default_token_generator._now() + timedelta(hours=1, seconds=1)
    monkeypatch.setattr(default_token_generator, "_now", lambda: later)

    assert_invalid_link_page(client.get(link))
    customer_with_email.refresh_from_db()
    assert customer_with_email.check_password("customer123")


# --- Namespaced routes only ---------------------------------------------------


def test_routes_are_namespaced():
    assert RESET == "/accounts/password-reset/"
    assert RESET_DONE == "/accounts/password-reset/sent/"
    assert (
        reverse("accounts:password_reset_confirm", args=["uid", "tok"])
        == "/accounts/reset/uid/tok/"
    )
