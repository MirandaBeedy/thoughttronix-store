# Plan: Account Security Center

> Source PRD: `prd/account-security.md` — The ThoughtTronix Store, Account Security Center

## Architectural decisions

Durable decisions that apply across all phases:

- **Guiding principle**: Django built-ins first. Password change, password reset, token generation, session invalidation, and password validation all use Django's own views, forms, and mechanisms. Project code only configures them, styles them in DaisyUI, and adds the email-uniqueness rules. No custom token, session, or throttling logic.
- **Owning app**: `accounts`. No new app.
- **Models**: no new models and no new fields (specifically, no "password last changed" timestamp). `accounts.User` keeps the `email` field inherited from `AbstractUser`, which stays optional at the model level (blank allowed), so older accounts with no email remain valid. Forms make it required.
- **Email normalization**: `User.save()` trims and lowercases the email. This covers every normal save path: signup, email change, Django admin, `createsuperuser`, `seed`, and tests. Bulk queryset updates and raw SQL bypass it (a known, documented gap).
- **Email uniqueness**: a database-level, case-insensitive unique constraint on the lowercased email, conditional on the email not being blank, with a friendly violation message. One migration adds it. It does not change existing data or create placeholder emails, and it fails rather than silently altering accounts if case-insensitive duplicates already exist.
- **URLs** (all named, under the `accounts` namespace; none takes a user pk or other identifier, except the standard reset `uidb64`/`token`):
  - `security/`: `accounts:security` (hub)
  - `security/email/`: `accounts:security_email`
  - `security/password/`: `accounts:security_password`
  - `accounts:password_reset` (request), `accounts:password_reset_done` (neutral confirmation), `accounts:password_reset_confirm` (takes `uidb64` and `token`)
  - Every Django auth-view subclass sets its success URL to the namespaced route explicitly, and the branded reset email builds its link from the namespaced confirm route, because Django's defaults reverse un-namespaced names. Django's "password change done" and "password reset complete" pages are not used; flash messages replace them.
- **Authorization**: Security Center views are login-required and always act on `request.user`, never on an object from the URL. Every authenticated user (customer, employee, superuser) can use them for their own account. Roles, permissions, and back-office rules are unchanged, and signup still creates plain customers.
- **Forms**: `SignupForm` gains a required email. A new email-change model form on `User` has `email` + `current_password`. Password change, reset request, and set-new-password forms are thin subclasses of Django's `PasswordChangeForm`, `PasswordResetForm`, and `SetPasswordForm` that only add DaisyUI widget classes.
- **Password requirements**: shown by rendering the new-password field's help text, which Django generates from `AUTH_PASSWORD_VALIDATORS`, so the displayed rules always match the enforced ones.
- **Settings**: `PASSWORD_RESET_TIMEOUT` is read via environs as an integer number of seconds with a default of 3600 and documented in `.env.example`. The app still runs with no `.env`. The console email backend stays the only backend.
- **Templates**: storefront pages extending `templates/base.html` (not the back-office shell), `night` theme, card-style forms matching sign-in, signup, and addresses. Errors render the same way as on the existing auth pages, and messages come through the base template's messages block. No JavaScript and no HTMX: every interaction is a standard form POST and redirect.
- **Testing**: pytest + pytest-django, plain fixtures in the project-level `conftest.py`, no factory-boy, never invoking `seed`. Reset emails are inspected through Django's in-memory test email backend. The suite is green at every phase boundary.
- **Seed data**: unchanged. The demo `admin`, `employee`, and `customer` accounts have lowercase emails and usable passwords, so every phase can be demoed right after seeding.

---

## Phase 1: Email at Signup

**User stories**: 1, 2, 3, 4, 30, 31, 32

### What to build

Make email a unique, normalized part of every account, and require it at signup. `User.save()` trims and lowercases the email. A migration adds the conditional, case-insensitive unique constraint with a friendly message, leaving existing accounts and order history untouched. `SignupForm` gains a required email field that trims, lowercases, and rejects any address already in use (ignoring capitalization) with a friendly "an account with this email already exists" message. The database constraint is the backstop. The signup page lists the password requirements before the user types. In the Django admin, saving a user lowercases the email, and a case-only duplicate is rejected with a clear message. Older accounts with no email keep signing in normally.

Browser check: sign up with `New@Example.COM ` and see it stored as `new@example.com`. Try signing up again with `NEW@example.com` and see the friendly error. Try the duplicate in the admin and see the same rule. Sign in as an account that has no email.

### Acceptance criteria

- [ ] Saving a `User` trims surrounding whitespace from the email and lowercases it.
- [ ] A database constraint rejects two accounts whose emails differ only by capitalization.
- [ ] Any number of accounts may have a blank email.
- [ ] The migration adds only the constraint: no data changes, no placeholder emails. It applies cleanly to the seeded database.
- [ ] The constraint's violation message is human-readable, and the Django admin shows it when a case-only duplicate is saved.
- [ ] Saving a user through the Django admin stores the email in lowercase.
- [ ] Signup requires an email. Submitting without one shows a field error.
- [ ] Signup rejects a duplicate email in any capitalization with the friendly "already exists" message.
- [ ] A successful signup stores the trimmed, lowercased email and still creates a plain customer, redirecting to sign-in with the existing success message.
- [ ] The signup page shows the password requirements generated from the configured validators.
- [ ] Existing accounts without an email can still sign in, and their purchase history is unchanged.
- [ ] Existing signup tests post an email and pass. Fixtures without emails remain valid.
- [ ] New tests cover normalization, the constraint (case-only duplicates rejected, multiple blanks allowed), the admin path, and signup's required, duplicate, and lowercase behavior and password-requirements text.

---

## Phase 2: Security Center Hub and Email Management

**User stories**: 17, 18, 19, 20, 21, 22, 23, 28, 29

### What to build

Give every signed-in user a Security Center where they can manage their email. A **Security** button next to **Addresses** in the navbar (signed-in users only, same DaisyUI button styling) opens the hub at `accounts:security`. The hub shows the user's username and current email. If no email is on file, it shows a warning that adding one enables password recovery. The hub's only action in this phase is a working **Change email** button.

The change-email page at `accounts:security_email` is a login-required update view whose object is always the signed-in user, never taken from the URL. Its form asks for the email (required) and the current password. It applies the same trim, lowercase, and duplicate rules as signup, excluding the user's own account so re-saving the current email is allowed. It verifies the current password with Django's built-in check and shows a field error if the password is wrong. On success the user returns to the hub with a success message. Other sessions are not touched.

Browser check: sign in as the seeded customer, click Security, and see the username and email. Change the email (with a wrong password first, then the right one) and land back on the hub with a message. Sign in as an account without an email and see the warning.

### Acceptance criteria

- [ ] The navbar shows a Security button next to Addresses for signed-in users only.
- [ ] The hub and change-email pages redirect anonymous users to sign-in.
- [ ] The hub shows the signed-in user's username and current email.
- [ ] The hub shows the "no email on file" warning, explaining that an email enables password recovery, when the email is blank.
- [ ] The hub has a working Change email button. No placeholder or nonfunctional controls are shown.
- [ ] Changing email requires the correct current password. A wrong password shows a field error and leaves the email unchanged.
- [ ] The new email is required, trimmed, stored in lowercase, and rejected if another account uses it in any capitalization.
- [ ] Re-saving the user's own current email (in any capitalization) is accepted.
- [ ] Success redirects to the hub with a success message.
- [ ] Changing email leaves the user's other sessions signed in.
- [ ] No Security Center URL accepts a user pk or other identifier, so the view can only change the signed-in user's own account.
- [ ] Customers, employees, and superusers can all use the hub and change-email page.
- [ ] Pages extend the project base template and match the existing card-style auth forms.
- [ ] Tests cover access, the navbar, the hub's email display and warning, the wrong-password, duplicate, and own-email cases, session preservation, and the success redirect and message.

---

## Phase 3: Change Password

**User stories**: 24, 25, 26, 27, 28, 29

### What to build

Let a signed-in user replace their password from the Security Center. The hub gains a **Change password** button linking to `accounts:security_password`, a subclass of Django's `PasswordChangeView` that uses a DaisyUI-styled subclass of `PasswordChangeForm`. The page shows the password requirements up front. Django's built-in behavior keeps the current browser signed in (by updating the session's auth hash) and signs out every other session. On success the user returns to the hub with a success message. Django's "password change done" page is not used.

Browser check: sign in in two browsers, change the password in one, and confirm the first browser stays signed in on the hub with a message while the second is signed out.

### Acceptance criteria

- [ ] The hub shows a working Change password button alongside Change email.
- [ ] The change-password page redirects anonymous users to sign-in.
- [ ] A wrong current password shows a field error and leaves the password unchanged.
- [ ] The configured password validators are enforced, and their requirements text appears on the page.
- [ ] Success redirects to the hub (not Django's "password change done" page) with a success message.
- [ ] The current session stays signed in after the change.
- [ ] Every other session for that account is signed out.
- [ ] The view acts only on the signed-in user, and its URL takes no identifier.
- [ ] Customers, employees, and superusers can all change their own password.
- [ ] Tests cover access, a wrong current password, validator enforcement, current-session retention, other-session invalidation, the success redirect and message, and the requirements text.

---

## Phase 4: Forgot Password: The Full Reset Flow

**User stories**: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 33, 34

### What to build

Give signed-out users a complete, email-based recovery path, from the sign-in page to signing in with a new password.

The sign-in page gains a **Forgot password?** link to `accounts:password_reset`, a subclass of Django's `PasswordResetView` with a DaisyUI-styled form. Submitting any email always redirects to `accounts:password_reset_done`, which reads "If an account exists for that email, we've sent a reset link." and reminds the user to check the address they entered and their spam folder. Django's built-in matching decides who gets an email: active accounts with a usable password whose email matches, case-insensitively. Blank-email accounts never match.

The reset email is branded plain text with custom subject and body templates. The subject is "Reset your ThoughtTronix password" (a single line). The body greets the account by username and contains the absolute reset link, built from the namespaced confirm route. It states how long the link is valid, derived at send time from `PASSWORD_RESET_TIMEOUT` and never hard-coded. It also says that if the recipient didn't request a reset they can safely ignore the email and their password is unchanged. `PASSWORD_RESET_TIMEOUT` is read from the environment via environs (integer seconds, default 3600) and documented in `.env.example`. In development, the email is printed to the console.

Following the link opens `accounts:password_reset_confirm`, a subclass of Django's `PasswordResetConfirmView` with a DaisyUI-styled `SetPasswordForm`. The page shows the password requirements. On success the user is not signed in automatically. They are redirected to the sign-in page with a success message telling them to sign in with their new password, and every earlier session for the account is invalidated. A used, tampered, or expired link shows an invalid-link state that explains the problem and links back to the reset request page.

Browser check: sign out, click "Forgot password?", and enter the seeded customer's email in mixed case. Copy the link from the console, set a new password, land on sign-in with the message, and sign in with the new password. Revisit the same link and see the invalid-link state with a way to request a new one. Request a reset for an unknown email and see the identical confirmation.

### Acceptance criteria

- [ ] The sign-in page shows a "Forgot password?" link to the reset request page.
- [ ] Submitting a matching email and a non-matching email produces the same redirect and the same neutral confirmation page.
- [ ] The confirmation reads "If an account exists for that email, we've sent a reset link." and reminds the user to check the address entered and their spam folder.
- [ ] A matching email (in any capitalization) sends exactly one email.
- [ ] Blank-email, inactive, and unusable-password accounts receive no email.
- [ ] The email's subject is "Reset your ThoughtTronix password". The body greets the user by username and contains an absolute link to the namespaced confirm route.
- [ ] The email states the link's validity period derived from `PASSWORD_RESET_TIMEOUT`, and changing the setting changes the wording.
- [ ] The email says the recipient can safely ignore it if they didn't request a reset and that their password is unchanged.
- [ ] `PASSWORD_RESET_TIMEOUT` is read from the environment with a default of 3600 seconds and documented in `.env.example`. The app runs with no `.env`.
- [ ] In development the reset email appears in the console. The console backend is still the only backend.
- [ ] A valid link shows a set-new-password form with the password requirements, and the validators are enforced.
- [ ] A successful reset sets the new password, does not sign the user in, and redirects to sign-in with a success message. The user can then sign in with the new password.
- [ ] After a reset, every earlier session for the account is signed out.
- [ ] A used, tampered, or expired link shows the invalid-link state with a link back to the reset request page.
- [ ] No step relies on Django's un-namespaced default routes. Every success URL and the email link use the `accounts:` routes.
- [ ] Tests cover the sign-in link, identical responses for matching and non-matching emails, email content (subject, greeting, link, timeout-derived expiry wording, ignore notice), the excluded accounts, case-insensitive matching, a successful reset with no auto sign-in, used/tampered/expired links, session invalidation, and the requirements text.

---

## Out of scope (from the PRD)

Email verification links, security notification emails, HTML email and real delivery, a "password last changed" field, a show/hide password toggle, sign-in throttling or lockout (recommended as the next release), a separate "sign out all other devices" button, staff-specific recovery policies, email-based sign-in, automatic sign-in after signup or reset, and changing the username.
