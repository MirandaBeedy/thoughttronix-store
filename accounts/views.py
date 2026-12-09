from django.conf import settings
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.messages.views import SuccessMessageMixin
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import (
    AddressForm,
    EmailChangeForm,
    SignInForm,
    SignupForm,
    StyledPasswordChangeForm,
    StyledPasswordResetForm,
    StyledSetPasswordForm,
)
from .models import ADDRESS_KINDS, User


class SignupView(SuccessMessageMixin, CreateView):
    """Create a customer account, then hand off to the login page.

    New users sign in themselves — auto-login after signup is left as a
    student exercise.
    """

    form_class = SignupForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("accounts:login")
    success_message = "Account created — you can now sign in."


# --- Security Center ----------------------------------------------------------


class SecurityHubView(LoginRequiredMixin, TemplateView):
    """The signed-in user's own account: username, email (or a warning
    that none is on file), and the changes they can make."""

    template_name = "accounts/security.html"


class EmailChangeView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    """Set or replace the signed-in user's email.

    The object always comes from the request, never the URL, so no other
    account can be targeted. The session is left alone: an email change
    signs nobody out.
    """

    form_class = EmailChangeForm
    template_name = "accounts/security_email.html"
    success_url = reverse_lazy("accounts:security")
    success_message = "Your email address has been updated."

    def get_object(self, queryset=None):
        # A fresh copy, so a rejected form never leaves unsaved edits on
        # request.user for the rest of the request.
        return User.objects.get(pk=self.request.user.pk)


class PasswordChangeView(SuccessMessageMixin, auth_views.PasswordChangeView):
    """Replace the signed-in user's password with Django's own view.

    Django keeps this browser signed in by updating the session's auth
    hash, and every other session — still carrying the old password's
    fingerprint — is signed out. The view requires sign-in and always
    acts on ``request.user``. Success returns to the hub with a message
    instead of Django's un-namespaced "password change done" page.
    """

    form_class = StyledPasswordChangeForm
    template_name = "accounts/security_password.html"
    success_url = reverse_lazy("accounts:security")
    success_message = "Your password has been changed."


# --- Forgot password ----------------------------------------------------------


def describe_duration(seconds: int) -> str:
    """Spell out a number of seconds for people: 3600 -> "1 hour",
    5400 -> "1 hour and 30 minutes", 172800 -> "2 days"."""
    parts = []
    for unit, size in (("day", 86400), ("hour", 3600), ("minute", 60), ("second", 1)):
        count, seconds = divmod(seconds, size)
        if count:
            parts.append(f"{count} {unit}{'' if count == 1 else 's'}")
    if not parts:
        return "0 seconds"
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


class PasswordResetView(auth_views.PasswordResetView):
    """Ask for an email and, if an eligible account matches, send it a
    branded reset link.

    Every submission lands on the same neutral confirmation, so the store
    never reveals who has an account. The link's lifetime is read from
    ``PASSWORD_RESET_TIMEOUT`` at send time, so the email stays accurate
    when the setting changes.
    """

    form_class = StyledPasswordResetForm
    template_name = "accounts/password_reset.html"
    subject_template_name = "accounts/email/password_reset_subject.txt"
    email_template_name = "accounts/email/password_reset_email.txt"
    from_email = "The ThoughtTronix Store <no-reply@thoughttronix.example>"
    success_url = reverse_lazy("accounts:password_reset_done")

    def form_valid(self, form):
        self.extra_email_context = {
            "valid_for": describe_duration(settings.PASSWORD_RESET_TIMEOUT)
        }
        return super().form_valid(form)


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    """The neutral "if an account exists, we've sent a link" page."""

    template_name = "accounts/password_reset_done.html"


class PasswordResetConfirmView(
    SuccessMessageMixin, auth_views.PasswordResetConfirmView
):
    """Choose a new password from a reset link, with Django's own view.

    Django checks the single-use, time-limited token; changing the password
    signs out every earlier session. The user is not signed in
    automatically: success goes to the sign-in page with a message instead
    of Django's un-namespaced "reset complete" page. An invalid, used, or
    expired link renders the template's invalid-link state.
    """

    form_class = StyledSetPasswordForm
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:login")
    success_message = "Your password has been reset. Sign in with your new password."


class SignInView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = SignInForm


class SignOutView(LogoutView):
    def post(self, request, *args, **kwargs):
        # Flash after super() has flushed the session, or the message
        # would be wiped along with it.
        response = super().post(request, *args, **kwargs)
        messages.info(request, "You have signed out.")
        return response


# --- My addresses -------------------------------------------------------------


class OwnAddressMixin(LoginRequiredMixin):
    """Scope every address lookup to the signed-in customer's own book:
    another customer's address is a 404, never a bare-pk fetch."""

    success_url = reverse_lazy("accounts:addresses")

    def get_queryset(self):
        return self.request.user.addresses.all()


class AddressListView(OwnAddressMixin, ListView):
    template_name = "accounts/address_list.html"
    context_object_name = "addresses"

    def get_queryset(self):
        return super().get_queryset().order_by("name")


class AddressCreateView(OwnAddressMixin, SuccessMessageMixin, CreateView):
    """Add an address; it fills any default slot that is still empty."""

    form_class = AddressForm
    template_name = "accounts/address_form.html"
    success_message = "Address saved."

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        self.request.user.fill_empty_defaults(self.object)
        return response


class AddressUpdateView(OwnAddressMixin, SuccessMessageMixin, UpdateView):
    form_class = AddressForm
    template_name = "accounts/address_form.html"
    success_message = "Address updated."


class AddressDeleteView(OwnAddressMixin, SuccessMessageMixin, DeleteView):
    """Delete an address; a default slot it held is emptied (SET_NULL)."""

    template_name = "accounts/address_confirm_delete.html"
    success_message = "Address deleted."


class SetDefaultAddressView(LoginRequiredMixin, View):
    """POST-only: make an address the default shipping or billing address."""

    def post(self, request, pk, kind):
        if kind not in ADDRESS_KINDS:
            raise Http404
        address = get_object_or_404(request.user.addresses, pk=pk)
        request.user.set_default_address(kind, address)
        messages.success(request, f"Default {kind} address updated.")
        return redirect("accounts:addresses")
