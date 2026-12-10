# Plan: Customer Wishlist

> Source PRD: `prd/wishlist.md` — The ThoughtTronix Store, Customer Wishlist

## Architectural decisions

Durable decisions that apply across all phases:

- **Owning app**: a new `wishlist` app with its own models, views, URLs, templates (`templates/wishlist/`, partials in `templates/wishlist/partials/_<name>.html`), and tests. It depends on `products` for `Product` and reuses `orders`' add-to-cart partial on the wishlist page. The cart, checkout, and add-to-cart availability rules don't change.
- **Models** (following the `Cart` / `CartItem` pattern):
  - `Wishlist`: a one-to-one link to `accounts.User` (cascade), so each user has at most one wishlist, enforced by the database. It is created on first use through `Wishlist.for_user(user)`, like `Cart.for_user`.
  - `WishlistItem`: a foreign key to `Wishlist` (cascade), a foreign key to `products.Product` (cascade, like `CartItem.product`, so deleting a product removes it from every wishlist and never blocks the delete), and an `added_at` timestamp. A unique constraint on (wishlist, product) prevents duplicates.
  - The logic lives on the model: add a product (safe to repeat, and returns the existing item if it's already saved), remove a product (safe to repeat, and does nothing if it isn't saved), check whether a product is saved, and list items newest first with their products loaded.
  - One migration creates both tables. No existing model changes.
- **URLs** (all named, `wishlist` namespace, included from `config/urls.py`):
  - `wishlist/` → `wishlist:list` (GET, the My Wishlist page)
  - `wishlist/add/<int:pk>/` → `wishlist:add` (POST, keyed by **product** pk, returns the button partial in its saved state)
  - `wishlist/remove/<int:pk>/` → `wishlist:remove` (POST, keyed by **product** pk, returns the button partial in its not-saved state)
  - `wishlist/items/<int:pk>/remove/` → `wishlist:remove_item` (POST, keyed by **wishlist item** pk, returns the contents partial)
- **Authentication and ownership (from Phase 1)**: every wishlist endpoint requires sign-in. Every lookup goes through `request.user`'s own wishlist, never a bare pk fetch. This applies equally to customers, staff, and superusers: staff get no special access, and there are no back-office, dashboard, or Django admin wishlist views. Product-page add and remove look the product up among **all** products, available or not. Mutating endpoints accept POST only. CSRF is covered by the HTMX headers already set in `base.html`. Until Phase 4, a signed-out request gets Django's standard sign-in redirect.
- **Signed-out HTMX handling (Phase 4, wishlist endpoints only)**: a small mixin on the mutating views. An HTMX request gets a response with an `HX-Redirect` header pointing to the sign-in page. A non-HTMX request keeps the standard redirect. The `next` value comes from HTMX's current-URL request header, is accepted only if it passes Django's same-site URL check, and otherwise falls back to `wishlist:list`. The cart's HTMX views are not changed.
- **Product detail page**: `ProductDetailView` adds a saved flag to its context for signed-in users. That's one query, on that page only. No context processor is added. The catalog list and its cards don't change.
- **Templates**: the My Wishlist page extends `templates/base.html`, in the DaisyUI `night` theme, using Tailwind and DaisyUI classes only. HTMX partials never extend `base.html`. There's no JavaScript beyond HTMX. The navbar shows a "Wishlist" link to every signed-in user, with no count.
- **Testing**: pytest + pytest-django, plain fixtures in the project-level `conftest.py`, no factory-boy. Tests never invoke `seed`. The suite is green at every phase boundary.
- **AI-usage log**: PROMPTS.md gets an entry at every session or phase boundary (planning sessions and each implementation phase), not deferred to the end. New entries go at the top of the log, under the title and introduction, matching the file's existing newest-first order. Existing history is never edited, reordered, or removed.
- **Database safety**: automated verification uses the test suite's database. Applying the wishlist migration to the development database with `migrate` (additive: it only creates the two wishlist tables) and manual browser verification against it are approved. All existing development data is preserved: the development database is never reset, and the `seed` command is not run as part of this work. Browser checks use existing development accounts and products.

---

## Phase 1: Save and Unsave from the Product Page

**User stories**: 1, 2, 3, 4, 5, 6, 7, 20, 22

### What to build

The thinnest complete path for the feature. Create the `wishlist` app with `Wishlist` and `WishlistItem`, the single migration, and the model logic (`for_user`, add, remove, saved check, newest-first listing). Wire `wishlist:add` and `wishlist:remove` as login-required, POST-only endpoints. Both look the product up among all products, act only on the signed-in user's own wishlist, and return a wishlist button partial that swaps itself in place with HTMX. `ProductDetailView` gets the saved flag, and the detail page shows the button next to add-to-cart for signed-in users: "Save to wishlist" when not saved, or "Saved — remove" when saved. Signed-out visitors see no wishlist button until Phase 4. Update CLAUDE.md's project layout to describe the new app.

Browser check: sign in as an existing customer, open any product, click "Save to wishlist" and watch the button become "Saved — remove" without a page reload. Reload the page and see it still saved. Click remove and watch it switch back. Do the same on an unavailable product. Sign in as a staff account and see a separate, independent wishlist.

### Acceptance criteria

- [ ] The `wishlist` app is installed, and its URLs are included under the `wishlist` namespace.
- [ ] One migration creates `Wishlist` and `WishlistItem`. No existing model or migration changes.
- [ ] Each user has at most one `Wishlist` (one-to-one), created lazily by `Wishlist.for_user`. Deleting the user deletes it.
- [ ] Adding a product twice leaves exactly one item. The unique (wishlist, product) constraint is a database backstop.
- [ ] Removing a product that isn't saved does nothing and raises no error.
- [ ] The saved check reports correctly, and items list newest first by `added_at` with products loaded.
- [ ] Deleting a product removes it from every wishlist without blocking the delete.
- [ ] `wishlist:add` returns the button in the saved state, and repeating it changes nothing.
- [ ] `wishlist:remove` returns the button in the not-saved state, and repeating it (or removing something never saved) changes nothing.
- [ ] Unavailable products can be added and removed.
- [ ] A missing product pk returns a 404.
- [ ] Both endpoints refuse GET.
- [ ] Both endpoints require sign-in: a signed-out request is redirected to sign-in and changes nothing.
- [ ] Both endpoints act only on `request.user`'s wishlist. Another user's wishlist is never touched, and this holds for staff and superusers too.
- [ ] The detail page shows the correct button state for a signed-in user (saved and not saved) and no wishlist button for a signed-out visitor.
- [ ] The button partial is underscore-prefixed and doesn't extend `base.html`. The catalog list and cards are unchanged.
- [ ] CLAUDE.md's project layout describes the `wishlist` app.
- [ ] Tests cover the model rules and the endpoint behaviour listed above, and the full suite is green.
- [ ] A PROMPTS.md entry for this phase is added at the top of the log.

---

## Phase 2: The My Wishlist Page

**User stories**: 8, 9, 10, 11, 12, 13, 14, 16 (empty on arrival), 17, 21

### What to build

The page where customers see what they've saved. `wishlist:list` is a login-required page that extends `base.html` and renders the signed-in user's items, newest first, through a wishlist contents partial that Phase 3 will reuse. Each row shows the product image (through `Product.display_image_url`, with the category placeholder fallback), the name linked to the product's detail page, the price, an "Unavailable" badge when the product isn't for sale, and the existing add-to-cart partial, with its availability rules and navbar cart badge update unchanged. An empty wishlist shows a designed empty state in the `night` style that invites the customer back to the catalog. The navbar shows a "Wishlist" link to every signed-in user, with no count.

Browser check: signed in, click "Wishlist" in the navbar and see the products saved in Phase 1, with the most recent at the top and unavailable ones badged. Add an available one to the cart, watch the cart badge update, and see the product still on the wishlist. Sign in as an account with no saved products and see the empty state. Sign in as a second account and confirm the first account's items don't appear.

### Acceptance criteria

- [ ] The navbar shows a "Wishlist" link to `wishlist:list` for every signed-in user (customer, staff, superuser) and not to signed-out visitors, with no item count.
- [ ] The page requires sign-in. A signed-out GET redirects to sign-in.
- [ ] The page lists only the signed-in user's items, newest first.
- [ ] Each row shows the image (with placeholder fallback), the linked name, and the price.
- [ ] Unavailable products show an "Unavailable" badge and stay listed.
- [ ] Each row uses the existing add-to-cart partial unchanged. Unavailable products follow its existing rules.
- [ ] Adding a wishlist product to the cart leaves it on the wishlist.
- [ ] An empty wishlist shows a designed empty state with a call to action back to the catalog.
- [ ] The rows render through a contents partial (underscore-prefixed, not extending `base.html`) included by the page.
- [ ] Staff and superusers see only their own wishlist, and no back-office or admin view of wishlists exists.
- [ ] Tests cover sign-in, per-user isolation, newest-first order, the Unavailable badge, the empty state, and the navbar link, and the full suite is green.
- [ ] A PROMPTS.md entry for this phase is added at the top of the log.

---

## Phase 3: Remove from the Wishlist Page

**User stories**: 15, 16 (after removing the last item), 17

### What to build

Each row on the My Wishlist page gets a Remove button that posts to `wishlist:remove_item` with HTMX. The endpoint is login-required and POST-only. It looks the item up only within the signed-in user's own wishlist, so another user's item is a 404. It deletes the item and re-renders the contents partial in place. When the last item goes, the same response shows the empty state.

Browser check: on the wishlist page, remove an available item and an unavailable item and watch each row disappear without a reload. Remove the last one and see the empty state appear in place.

### Acceptance criteria

- [ ] Every row, available or not, has a Remove button that posts to `wishlist:remove_item`.
- [ ] Removing an item deletes it and returns the re-rendered contents partial with the remaining items, newest first.
- [ ] Removing the last item returns the empty state.
- [ ] An item pk that isn't in the signed-in user's wishlist (another user's item, or one that doesn't exist) returns a 404 and changes nothing, including when a staff member or superuser is signed in.
- [ ] The endpoint refuses GET and requires sign-in.
- [ ] Tests cover the above, and the full suite is green.
- [ ] A PROMPTS.md entry for this phase is added at the top of the log.

---

## Phase 4: Signed-Out Visitors and Expired Sessions

**User stories**: 18, 19

### What to build

Close the signed-out gaps. On the product detail page, signed-out visitors now see the wishlist button as a plain link to sign in, with `next` set back to that product. A small mixin on the wishlist's mutating views (`wishlist:add`, `wishlist:remove`, `wishlist:remove_item`) overrides the not-signed-in response. An HTMX request gets an `HX-Redirect` header pointing to sign-in, so HTMX does a full-page navigation instead of swapping the login page into the button. A non-HTMX request keeps the standard redirect. The `next` value comes from HTMX's current-URL header if it passes Django's same-site URL check, and otherwise falls back to `wishlist:list`. The cart's views are not changed.

Browser check: signed out, open a product, click the wishlist link, sign in, and land back on that product. Then, with a product page open, sign out in another tab and click the wishlist button in the first tab. Instead of a sign-in page appearing inside the button, the whole page goes to sign in, and after signing in you're back on the product page.

### Acceptance criteria

- [ ] Signed-out visitors see the wishlist button on the detail page as a link to sign in, with `next` set to that product's URL.
- [ ] A signed-out HTMX POST to any wishlist mutating endpoint returns an `HX-Redirect` to sign-in, with `next` set to the HTMX current URL when it is same-site.
- [ ] An off-site or missing current URL falls back to `next` pointing at `wishlist:list`.
- [ ] A signed-out non-HTMX request still gets the standard sign-in redirect.
- [ ] No signed-out request changes any wishlist.
- [ ] GET requests to the mutating endpoints are still refused.
- [ ] The cart's HTMX views and their behaviour are unchanged.
- [ ] Tests cover the visitor button, the `HX-Redirect` with a valid `next`, the off-site fallback, and the non-HTMX path, and the full suite is green.
- [ ] A PROMPTS.md entry for this phase is added at the top of the log.

---

## Phase 5: Demo World and Wrap-Up

**User stories**: 23

### What to build

Make every state of the feature demoable after a reset. The seed's reset step clears wishlists explicitly, alongside carts. A seed wishlist helper gives the demo customer a wishlist of several products, at least one of them unavailable, with spread-out `added_at` times so the newest-first order is visible, and leaves at least one demo customer with an empty wishlist. The seed's documentation string and completion message mention wishlists.

Verification is through the test suite only. The `seed` command is **not** run as part of this work, so the development database is left alone. The user can run it afterwards to see the demo.

### Acceptance criteria

- [ ] The seed reset clears `WishlistItem` and `Wishlist` explicitly, alongside carts.
- [ ] The seed wishlist helper gives the demo customer several saved products, at least one unavailable, with distinct, spread-out `added_at` values.
- [ ] At least one demo customer is left with an empty wishlist.
- [ ] Running the helper twice produces the same result (it is idempotent like the rest of the seed).
- [ ] The seed's documentation string and completion message mention wishlists.
- [ ] Tests exercise the seed's wishlist helper directly, never by invoking the command.
- [ ] `uv run ruff check .` is clean, and the full suite is green.
- [ ] A PROMPTS.md entry for this phase is added at the top of the log.
