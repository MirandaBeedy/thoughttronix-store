# PRD: The ThoughtTronix Store — Account Security Center

*Commissioned by ThoughtTronix Product Management. "Your Thoughts, Our Business."*

---

## Problem Statement

Customers can create a ThoughtTronix account, sign in, and sign out, and that is the full extent of their control over it. Signup asks for a username and password but no email, so the store has no way to reach a customer about their own account. A customer who forgets their password has no recovery path at all: the account and its order history are lost to them. A signed-in customer who suspects their password has leaked cannot change it. Staff are in the same position, since the only password screen is in the Django admin and only the superuser can reach it.

Our customers trust us with their thoughts. They should be able to trust us with their passwords too.

## Solution

An **Account Security Center** where every signed-in user can manage their own account's email address and password, plus an email-based **forgot-password** flow for anyone who is signed out.

**Email at signup.** New accounts must provide an email address. Each email belongs to exactly one account, compared without regard to capitalization, and emails are trimmed and stored in lowercase whenever an account is saved normally.

**The Security Center hub.** A **Security** button in the navbar opens a hub page showing the user's username and current email. If no email is on file, as with some older accounts, a warning explains that adding one enables password recovery. From the hub, the user can:

- **Change email.** Set or replace the email address after confirming their current password.
- **Change password.** Enter the current password and a new one. The user stays signed in on this browser, and every other session is signed out.

Each change returns the user to the hub with a success message.

**Forgot password.** A "Forgot password?" link on the sign-in page leads to a form that asks for an email address. Whether or not the address matches an account, the user sees the same neutral confirmation, with a reminder to check the address they entered and their spam folder. A matching, eligible account receives a branded plain-text email containing a single-use reset link that expires after one hour by default. Following the link lets the customer choose a new password. They are then sent to the sign-in page with a success message, and every earlier session for that account is signed out. An expired or already-used link explains the problem and offers to send a new one.

**Visible password rules.** The signup, change-password, and reset forms list the password requirements up front, generated from the store's configured password validators.

Everything is built on Django's own authentication, password-change, and password-reset machinery rather than custom security logic.

## User Stories

**Visitor (not signed in)**

1. As a visitor, I want to provide my email address when I create an account, so that I can recover my account if I forget my password.
2. As a visitor, I want signup to tell me clearly when an account already uses my email address, so that I understand why my signup did not go through.
3. As a visitor, I want an email that differs from an existing one only by capitalization to be treated as the same email, so that nobody can register a near-duplicate of my address.
4. As a visitor, I want to see the password requirements on the signup form before I type, so that I can choose an acceptable password on the first try.

**Signed-out user who forgot their password**

5. As a signed-out user, I want a "Forgot password?" link on the sign-in page, so that I can start recovering my account.
6. As a signed-out user, I want to request a password reset by entering my email address, so that I receive a link to choose a new password.
7. As a signed-out user, I want the reset request to show the same neutral confirmation whether or not my email matched an account, so that the store never reveals who has an account.
8. As a signed-out user, I want the confirmation to remind me to check the email address I entered and my spam folder, so that I know what to do if the email doesn't arrive.
9. As a signed-out user, I want the reset email to come from ThoughtTronix with the subject "Reset your ThoughtTronix password" and greet me by username, so that I can tell it is genuine and meant for me.
10. As a signed-out user, I want the reset email to say how long the link stays valid, so that I know how long I have to use it.
11. As a signed-out user, I want the reset email to tell me I can safely ignore it if I didn't request it and that my password is unchanged, so that an unexpected email doesn't alarm me.
12. As a signed-out user, I want the reset link to work only once and only for a limited time, so that an old or leaked email cannot be used to take over my account.
13. As a signed-out user, I want an expired or already-used reset link to explain the problem and offer to send a new link, so that I'm never stuck.
14. As a signed-out user, I want to see the password requirements when choosing my new password, so that I can pick an acceptable one.
15. As a signed-out user, I want to land on the sign-in page with a success message after resetting my password, so that I know the reset worked and can sign in with the new password.
16. As a signed-out user, I want all of my existing sessions signed out when I reset my password, so that anyone who was in my account loses access.

**Signed-in user (customer, employee, or admin)**

17. As a signed-in user, I want a Security button next to Addresses in the navbar, so that I can find my account security settings easily.
18. As a signed-in user, I want a Security Center hub that shows my username and current email address, so that I can confirm how my account is set up.
19. As a signed-in user with no email on file, I want the hub to warn me that adding an email enables password recovery, so that I understand why I should add one.
20. As a signed-in user, I want to add or change my email address from the Security Center, so that my recovery address stays current.
21. As a signed-in user, I want to confirm my current password before my email changes, so that someone using my unattended, signed-in browser cannot redirect my password recovery to themselves.
22. As a signed-in user, I want my new email checked with the same rules as signup (required, unique regardless of capitalization, stored in lowercase), so that my account stays uniquely recoverable.
23. As a signed-in user, I want changing my email to leave my other sessions signed in, so that a routine update doesn't sign me out everywhere.
24. As a signed-in user, I want to change my password by entering my current password and a new one, so that I can replace a password I think may be compromised.
25. As a signed-in user, I want my new password checked against the store's password rules, with the rules shown on the form, so that I choose a strong password.
26. As a signed-in user, I want to stay signed in on my current browser after changing my password, so that I can carry on with what I was doing.
27. As a signed-in user, I want every other session signed out when I change my password, so that anyone else in my account loses access.
28. As a signed-in user, I want to return to the Security Center hub with a success message after changing my email or password, so that I know the change was saved.
29. As a signed-in user, I want the Security Center to manage only my own account, so that nobody can use it to change someone else's email or password.

**Existing account holder**

30. As a customer whose account predates this feature, I want my account and purchase history kept exactly as they are, so that the upgrade costs me nothing.
31. As a customer whose account has no email, I want to keep signing in normally and add an email whenever I choose, so that I'm never locked out or given a made-up address.

**Admin**

32. As an admin editing users in the Django admin, I want emails stored in lowercase and duplicates (ignoring capitalization) rejected with a clear message, so that the uniqueness rule holds no matter where an account is edited.

**Developer**

33. As a developer, I want reset emails printed to the console in development, so that I can test the reset flow without a mail server.
34. As a developer, I want the reset-link lifetime read from the environment settings with a one-hour default, so that I can adjust it without editing code and the app still runs with no environment file present.

## Implementation Decisions

**Guiding principle: Django built-ins first.** Password change, password reset, token generation, session invalidation, and password validation all use Django's own views, forms, and mechanisms. Project code is limited to configuring them, styling them in DaisyUI, and adding the email-uniqueness rules. No custom token, session, or throttling logic is introduced.

**Model: email normalization and uniqueness on `accounts.User`.**

- The `email` field inherited from `AbstractUser` remains optional at the model level (blank allowed), so existing accounts with no email stay valid without changes. Signup and the email-change form make it required.
- The `User` model's save trims surrounding whitespace from the email and lowercases it. Normalization applies to normal model saves only: signup, email change, the Django admin, `createsuperuser`, `seed`, and tests all save this way. Bulk queryset updates and raw SQL bypass the model's save and are not normalized (see Further Notes).
- A database-level, case-insensitive unique constraint applies to email, based on the lowercased value, conditional on the email not being blank. Blank emails are exempt, so any number of older accounts may have none. The constraint carries a friendly violation message, so Django's model validation reports a readable error in the admin.
- One migration adds the constraint. It does not alter existing data and generates no placeholder emails. If existing data already contains case-insensitive duplicate emails, the migration fails rather than silently changing anyone's account. The current seed data (all lowercase, unique `@example.com` addresses) satisfies the rule.
- No new fields. Specifically, no "password last changed" timestamp.

**Forms (in `accounts`, following the existing DaisyUI-widget pattern).**

- **`SignupForm`** adds a required `email` field alongside Django's stock username and password fields. Its email validation trims and lowercases the value, then rejects it with a friendly "an account with this email already exists" message if any account already uses it, compared case-insensitively. The form's own validation catches duplicates. The database constraint is the backstop.
- **Email-change form** (new): a model form on `User` with an `email` field (required) and a `current_password` field. It applies the same trim, lowercase, and duplicate check as signup, excluding the user's own account so that re-saving the current email is allowed. It verifies the current password with Django's built-in password check and reports a field error if it is wrong.
- **Password change, reset request, and set-new-password forms** are thin subclasses of Django's `PasswordChangeForm`, `PasswordResetForm`, and `SetPasswordForm` that only add DaisyUI classes to the widgets.
- **Password requirements** are shown by rendering the new-password field's help text in the signup, change-password, and set-new-password templates. Django generates that help text from the configured password validators, so the displayed rules always match the enforced ones.

**Views (class-based, thin).**

- **Security Center hub:** a login-required `TemplateView`. It shows the signed-in user's username and email, or the "no email on file" warning, plus Change email and Change password buttons. This is a storefront page extending the project base template, not the back-office shell.
- **Change email:** a login-required `UpdateView` whose object is always the signed-in user, taken from the request and never from a URL parameter. That makes it impossible to target another account. It uses the success-message pattern the app already follows and redirects to the hub. It does not touch the session.
- **Change password:** a subclass of Django's `PasswordChangeView` with the success-message pattern, redirecting to the hub. Django's built-in behavior keeps the current session signed in (it updates the session's auth hash) and invalidates every other session, because they carry the old password's fingerprint. Django's separate "password change done" page is not used.
- **Reset request:** a subclass of Django's `PasswordResetView`, using the project's styled form and branded email templates. On submit it always redirects to the neutral confirmation page. Django's built-in behavior decides who receives an email: only active accounts with a usable password whose email matches, case-insensitively. Blank-email accounts never match.
- **Reset requested (neutral confirmation):** a subclass of Django's `PasswordResetDoneView`. Its fixed wording reads: "If an account exists for that email, we've sent a reset link." It reminds the user to check the address they entered and their spam folder.
- **Set new password (from the link):** a subclass of Django's `PasswordResetConfirmView`. Automatic sign-in after reset stays at Django's default of off. On success it redirects to the sign-in page with a success message telling the customer to sign in with their new password. When the link is invalid or expired, the template's invalid-link state explains this and links back to the reset request page. Django's separate "reset complete" page is not used; the flash message replaces it.
- **Sign-in page:** gains a "Forgot password?" link to the reset request page.

**URLs (all named, under the `accounts` namespace).**

- Hub, change email, and change password live together under a `security/` prefix within the accounts URLs, with names along the lines of `accounts:security`, `accounts:security_email`, and `accounts:security_password`. None of them take a user pk or other identifier.
- Reset request, reset-requested confirmation, and set-new-password (taking Django's standard `uidb64` and `token` parameters) are named along the lines of `accounts:password_reset`, `accounts:password_reset_done`, and `accounts:password_reset_confirm`.
- Django's auth views and default email template reverse un-namespaced URL names (`password_reset_done`, `password_reset_confirm`, `password_reset_complete`, `password_change_done`). Every subclass sets its success URL to the namespaced route explicitly, and the branded email template builds its link from the namespaced confirm route.

**Password reset email.**

- Branded plain text only, with a custom subject template and body template replacing Django's defaults.
- Subject: "Reset your ThoughtTronix password". Django requires the subject to render as a single line.
- The body greets the account by username, contains the absolute reset link, states how long the link remains valid, and says that if the recipient didn't request a reset they can safely ignore the email and their password is unchanged.
- The validity period is derived from the `PASSWORD_RESET_TIMEOUT` setting at send time and passed into the email's context. It is never hard-coded, so changing the setting keeps the email accurate.

**Settings.**

- `PASSWORD_RESET_TIMEOUT` is read from the environment via environs, following the project's existing settings convention, as an integer number of seconds defaulting to 3600 (one hour). It is documented alongside the project's other example environment settings. The app still runs with no environment file present.
- The console email backend remains the only email backend.

**Navigation and templates.**

- A **Security** button sits next to **Addresses** in the navbar for every signed-in user, using the same DaisyUI button styling.
- All new pages extend the project base template and follow the existing ThoughtTronix look: the `night` theme and the card-style forms used by sign-in, signup, and addresses. Field errors and non-field errors render the same way as on the existing auth pages. Messages appear through the base template's existing messages block.
- No JavaScript and no HTMX are needed for this feature. Every interaction is a standard form POST and redirect.

**Access and roles.**

- Every authenticated user (customers, employees, and the superuser) can use the Security Center for their own account, and every eligible account can use password reset.
- Roles, permissions, and back-office access rules are unchanged. Signup still creates plain customers.

## Out of Scope

- Email verification links, both at signup and when the email changes.
- Security notification emails (for example, "your email was changed" or "your password was changed").
- HTML email and real email delivery. Only the console backend is used.
- A "password last changed" date or any new field to support it.
- A show/hide password toggle, which would need JavaScript.
- Sign-in attempt throttling or lockout. This is recommended as a future enhancement; see Further Notes.
- A separate "sign out all other devices" button. Changing the password already has this effect.
- Staff-specific password recovery policies (for example, blocking email reset for staff).
- Signing in with email instead of username. The username stays the sign-in credential.
- Automatic sign-in after signup or after password reset.
- Changing the username.

## Further Notes

- **Bulk-update gap.** Email normalization happens only in normal model saves, so bulk queryset updates and raw SQL bypass it. Nothing in the app updates users that way today. The case-insensitive database constraint still prevents case-only duplicates on those paths; the only risk is a stored value that isn't lowercase.
- **Existing tests need updating.** The current signup tests post only username and password. They must add an email once the field becomes required. Fixtures that create users without an email remain valid, because blank emails are exempt from the constraint.
- **Test approach.** Same as the rest of the project: pytest and pytest-django, plain shared project-level fixtures, no factory-boy, never invoking `seed`. Django's test runner swaps in an in-memory email backend, so tests can inspect sent reset emails directly. Priorities:
  1. Email normalization and the constraint: saving lowercases and trims; case-only duplicates are rejected; multiple blank emails are allowed; the admin path normalizes too.
  2. Signup: email is required; a duplicate email in any capitalization is rejected with the friendly message; a successful signup stores the lowercased email.
  3. Email change: a wrong current password is rejected; a duplicate (including another user's email in different capitalization) is rejected; the user's own current email is accepted; other sessions stay signed in; success redirects to the hub with a message.
  4. Password change: a wrong current password is rejected; validators are enforced; the current session stays signed in and other sessions are signed out; success redirects to the hub with a message.
  5. Reset request: matching and non-matching emails produce the same response; a matching email sends exactly one email with the branded subject, the username greeting, the link, the timeout-derived expiry wording, and the ignore notice; blank-email, inactive, and unusable-password accounts receive nothing; matching ignores capitalization.
  6. Reset confirm: a valid link sets the new password and redirects to sign-in with a message without signing the user in; a used, tampered, or expired link shows the invalid-link state with a way to request a new one; earlier sessions are invalidated.
  7. Access: the hub, email change, and password change pages redirect anonymous users to sign in; staff and superusers can use them; no URL accepts another user's identifier.
  8. Templates: the navbar shows Security to signed-in users only; the hub shows the no-email warning when appropriate; the sign-in page links to "Forgot password?"; password requirements text appears on the signup, change-password, and set-new-password pages.
- **Seed data** needs no changes. The demo `admin`, `employee`, and `customer` accounts have usable passwords and lowercase emails, so password reset can be demonstrated against them end to end in the console. Background customers have unusable passwords and are skipped by reset automatically.
- **Recommended next release: sign-in throttling.** Once recovery exists, repeated password guessing is the largest remaining gap. It would need a third-party package and its own PRD.
