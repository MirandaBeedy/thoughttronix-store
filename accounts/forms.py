from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
    UserCreationForm,
)

from orders.forms import US_STATES, zip_validator

from .models import Address, User, normalize_email


class SignupForm(UserCreationForm):
    """Django's stock signup fields — username plus password and
    confirmation — and a required email for password recovery.

    The email is trimmed, lowercased, and rejected with a friendly message
    if any account already uses it in any capitalization; the database
    constraint is the backstop. The widgets carry DaisyUI classes because
    plain Django forms own their own styling here.
    """

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        for field in self.fields.values():
            field.widget.attrs["class"] = "input w-full"

    def clean_email(self) -> str:
        email = normalize_email(self.cleaned_data["email"])
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists.", code="duplicate_email"
            )
        return email


class EmailChangeForm(forms.ModelForm):
    """Set or replace the signed-in user's email, confirmed by their
    current password.

    The email follows signup's rules — required, trimmed, lowercased, and
    unique in any capitalization — except that the user's own account is
    excluded, so re-saving the current email is allowed. The password
    prompt stops someone at an unattended, signed-in browser from
    redirecting password recovery to themselves.
    """

    current_password = forms.CharField(
        label="Current password",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    class Meta:
        model = User
        fields = ("email",)
        labels = {"email": "Email address"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["email"].widget.attrs["autocomplete"] = "email"
        for field in self.fields.values():
            field.widget.attrs["class"] = "input w-full"

    def clean_email(self) -> str:
        email = normalize_email(self.cleaned_data["email"])
        others = User.objects.exclude(pk=self.instance.pk)
        if others.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists.", code="duplicate_email"
            )
        return email

    def clean_current_password(self) -> str:
        password = self.cleaned_data["current_password"]
        if not self.instance.check_password(password):
            raise forms.ValidationError(
                "Your current password was entered incorrectly.",
                code="password_incorrect",
            )
        return password


class StyledPasswordChangeForm(PasswordChangeForm):
    """Django's password-change form — current password, new password,
    confirmation, and the configured validators — dressed in DaisyUI."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input w-full"


class StyledPasswordResetForm(PasswordResetForm):
    """Django's reset-request form, dressed in DaisyUI.

    Django decides who receives an email: active accounts with a usable
    password whose email matches, ignoring capitalization.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input w-full"


class StyledSetPasswordForm(SetPasswordForm):
    """Django's set-new-password form — new password, confirmation, and
    the configured validators — dressed in DaisyUI."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input w-full"


class SignInForm(AuthenticationForm):
    """The stock authentication form, dressed in DaisyUI."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input w-full"


class AddressForm(forms.ModelForm):
    """A saved address, validated by the same declarative rules as checkout:
    a US state from the list and a ZIP like 79016 or 79016-1234."""

    state = forms.ChoiceField(label="State", choices=US_STATES)
    zip = forms.CharField(label="ZIP code", max_length=10, validators=[zip_validator])

    class Meta:
        model = Address
        fields = ["name", "street", "line2", "city", "state", "zip"]
        labels = {
            "name": "Full name",
            "street": "Street address",
            "line2": "Apt, suite, etc. (optional)",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "select w-full"
            else:
                field.widget.attrs["class"] = "input w-full"
