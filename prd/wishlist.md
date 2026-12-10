# PRD: The ThoughtTronix Store — Customer Wishlist

*Commissioned by ThoughtTronix Product Management. "Your Thoughts, Our Business."*

---

## Problem Statement

A customer who finds a product they like but aren't ready to buy has nowhere to keep it. The only "save for later" tool the store offers is the cart, and the cart is built for buying: it holds quantities, feeds checkout, and won't accept products that are currently unavailable. Customers are left to remember product names, keep browser tabs open, or put things in the cart they have no intention of buying yet. When a product they wanted goes out of stock, they have no way to keep track of it until it comes back.

## Solution

Every signed-in customer gets one personal wishlist.

**On the product detail page.** A "Save to wishlist" button sits next to add-to-cart. Clicking it saves the product, and the button changes in place to show that the product is saved, with an option to remove it. Nothing else on the page reloads. Clicking again removes the product, and the button changes back. The button always does what it says, so a double-click or a click in an old browser tab never reverses what the customer asked for. Products can be saved whether or not they're currently available. Signed-out visitors see the same button as a link to sign in, which returns them to the product afterwards.

**On a "My Wishlist" page.** A navbar link opens the customer's wishlist, with the most recently saved products first. Each row shows the product image, its name (linking to the product page), its price, an "Unavailable" badge when it isn't for sale, the store's usual add-to-cart button, and a Remove button. Removing a row updates the list in place. Removing the last row shows a designed empty state that invites the customer to browse the catalog. Adding a wishlist product to the cart leaves it on the wishlist.

A customer's wishlist is private. No other customer, and no staff member, can see or change it through the store or the back office.

## User Stories

**Customer (signed in)**

1. As a customer, I want a "Save to wishlist" button on a product's detail page, so that I can keep track of a product I'm interested in without buying it.
2. As a customer, I want the button to update in place when I save a product, so that I can see straight away that it's saved without the page reloading.
3. As a customer, I want the button on an already-saved product to show that it's saved and let me remove it, so that I can change my mind from the same place.
4. As a customer, I want removing a product from the detail page to update the button in place, so that I can see it's no longer saved.
5. As a customer, I want the button to always do what it says, even if I double-click or use an old tab, so that my wishlist never ends up the opposite of what I intended.
6. As a customer, I want a product to appear only once on my wishlist however many times I save it, so that my list stays clean.
7. As a customer, I want to save products that are currently unavailable, so that I can keep track of something I'm waiting for.
8. As a customer, I want a "Wishlist" link in the navbar, so that I can reach my saved products from any page.
9. As a customer, I want my wishlist page to list my saved products with the most recently saved first, so that what I was just looking at is at the top.
10. As a customer, I want each saved product to show its image, name, price and availability, so that I can compare my saved items at a glance.
11. As a customer, I want each saved product's name to link to its detail page, so that I can read more about it.
12. As a customer, I want saved products that have become unavailable to stay on my wishlist with an "Unavailable" badge, so that I know why I can't buy them and don't lose track of them.
13. As a customer, I want to add a saved product to my cart from the wishlist page using the same add-to-cart button as everywhere else, so that I can buy what I saved with fewer clicks.
14. As a customer, I want a product to stay on my wishlist after I add it to my cart, so that the two lists stay independent.
15. As a customer, I want to remove any saved product, available or not, from the wishlist page without a page reload, so that I can tidy my list quickly.
16. As a customer, I want a designed empty state when my wishlist is empty, including right after I remove the last item, so that I know the page is working and where to go next.
17. As a customer, I want my wishlist to be private, so that no one else can see or change what I've saved.
18. As a customer, I want to be sent to sign in and then returned to the page I was on if my session has expired when I click a wishlist button, so that I never see a broken page fragment.

**Visitor (signed out)**

19. As a visitor, I want the wishlist button on a product page to take me to sign in and then back to that product, so that I can start a wishlist once I have an account.

**Staff and administrators**

20. As a staff member or administrator, I want my own personal wishlist when I use the storefront, so that I can use and check the feature the same way customers do.
21. As the business, I want staff to have no special access to customers' wishlists, so that customers' saved products stay private.

**Store operations**

22. As the business, I want deleting a product in the back office to also remove it from every wishlist, so that wishlists never block a delete or point at a missing product.
23. As a developer or demonstrator, I want the seed command to create demo wishlists (with available and unavailable products, plus a customer with an empty wishlist), so that every state of the feature can be shown right after a reset.

## Implementation Decisions

**A new `wishlist` app**

- The feature lives in its own Django app, `wishlist`, with its own models, views, URLs under the `wishlist` namespace, templates, and tests. It depends on `products` for the `Product` model and reuses `orders`' add-to-cart partial on the wishlist page. CLAUDE.md's project layout is updated to describe the new app.

**Models (following the `Cart` / `CartItem` pattern)**

- `Wishlist`: a one-to-one link to the user, which guarantees one wishlist per user at the database level. It is created on first use through a `for_user(user)` class method, like `Cart.for_user`. It cascades when its user is deleted.
- `WishlistItem`: belongs to a wishlist (cascade), references a product (cascade, like `CartItem.product`, so deleting a product removes it from wishlists without blocking the delete), and stores an `added_at` timestamp. A unique constraint on the wishlist and product pair prevents duplicates.
- The wishlist logic lives on the model, as CLAUDE.md requires: add a product (safe to repeat, and returns or keeps the existing item when it's already saved), remove a product (safe to repeat, and does nothing if it isn't saved), check whether a product is saved, and list items newest first with their products loaded.
- One migration creates both tables. No existing models change.

**Endpoints and views (thin, class-based)**

- **Product-page add:** POST, keyed by the product's pk. It looks up the product among all products (not only available ones), adds it to the signed-in user's wishlist, and returns the wishlist button partial in its "saved" state.
- **Product-page remove:** POST, keyed by the product's pk. It removes the product from the signed-in user's wishlist if present and returns the button partial in its "not saved" state. A product that isn't saved is not an error.
- **List-page remove:** POST, keyed by the wishlist item's pk. It looks the item up only within the signed-in user's own wishlist, so an item belonging to someone else is a 404. It deletes the item and re-renders the wishlist contents partial, which shows the empty state when nothing is left. This mirrors the cart's split: add is keyed by product and returns the button, and the line action is keyed by item and returns the contents.
- **My Wishlist page:** GET. It renders the signed-in user's items, newest first, using the same contents partial the list-page remove returns.
- Every endpoint requires sign-in. Every lookup goes through the signed-in user's own wishlist, never a bare pk fetch. That's how ownership is enforced, and it applies equally to staff and superusers.
- All mutating endpoints are POST only. CSRF is already covered by the HTMX headers set in the base template.

**Signed-out HTMX handling (wishlist endpoints only)**

- A small mixin on the wishlist's mutating views overrides the "not signed in" response. For an HTMX request it returns a response with an `HX-Redirect` header pointing to the sign-in page, so HTMX does a full-page navigation instead of swapping the login page into the button. For a non-HTMX request it keeps the standard sign-in redirect.
- The `next` value is the page the customer clicked from, taken from HTMX's current-URL request header. It is accepted only if it passes Django's same-site URL check, and otherwise falls back to the My Wishlist page.

**Product detail page**

- `ProductDetailView` adds whether the product is saved (for a signed-in user) to its context. It costs one query, only on that page. No global context processor is added.
- A wishlist button partial covers every state: signed out (a plain link to sign in with `next` back to the product), not saved ("Save to wishlist", which posts to add), and saved ("Saved — remove", which posts to remove). It swaps itself with HTMX, like the add-to-cart button.
- The catalog list and its cards are unchanged.

**My Wishlist page**

- Extends the project base template. It is linked from the navbar for every signed-in user, with no item count.
- Each row shows the product image (the same image helper the catalog uses, with its category placeholder fallback), the name linked to the product's detail page, the price, an "Unavailable" badge when applicable, the existing add-to-cart partial (with its availability rules and navbar cart badge update unchanged), and a Remove button that posts to the list-page remove endpoint.
- The page has a designed empty state in the existing DaisyUI `night` style, with a call to action back to the catalog.
- Styling uses Tailwind and DaisyUI classes only. There's no JavaScript beyond HTMX, and HTMX partials use the underscore-prefixed partials convention and never extend the base template.

**Seed command**

- The reset step clears wishlists explicitly, alongside carts.
- The demo world gives the demo customer a wishlist with several saved products, at least one of them unavailable, with spread-out `added_at` times so the newest-first ordering is visible. At least one demo customer is left with an empty wishlist. The seed's documentation string and its completion message mention the wishlists.

**Testing**

- Plain fixtures in the project-level conftest, with no factory-boy. Tests never invoke the seed command.
- Model tests: one wishlist per user and lazy creation; duplicate adds don't create duplicates; removing a product that isn't saved does nothing; the saved check; newest-first ordering; cascade when a product is deleted.
- View tests: add and remove each return the correct button state and are safe to repeat; unavailable products can be added and removed; list-page remove of another user's item is a 404 and leaves it intact; removing the last item renders the empty state; the wishlist page shows only the current user's items, newest first, with the Unavailable badge where applicable; a signed-out GET redirects to sign-in; a signed-out HTMX POST receives `HX-Redirect` with a valid `next`, and an off-site current URL falls back to the wishlist page; GET requests to mutating endpoints are refused; the detail page shows the right button state for signed-in and signed-out users.
- Seed coverage goes through the seed's wishlist helper, not by running the command.

## Out of Scope

- Multiple, named, or shared wishlists, and any public or shareable wishlist URL.
- Wishlist buttons on catalog cards or anywhere other than the product detail page.
- A wishlist item count in the navbar, or any site-wide wishlist context processor.
- A "Move to cart" action, or removing items from the wishlist automatically when they're added to the cart or ordered.
- Any staff, back-office, dashboard, or Django admin view of customers' wishlists, and any wishlist analytics.
- Notifications (email or otherwise) when a saved product comes back into stock or changes price.
- Changes to cart, checkout, or add-to-cart availability rules.
- Fixing the cart's signed-out HTMX behaviour (see Further Notes).
- Notes, quantities, or priorities on wishlist items.

## Further Notes

- **Known issue in the cart (follow-up, not changed here):** the cart's HTMX endpoints have the same signed-out behaviour that this feature fixes for the wishlist. An expired session causes HTMX to swap the full sign-in page into the add-to-cart button. The wishlist's `HX-Redirect` mixin could later be applied to the cart's HTMX views.
- **Unavailable products:** the wishlist deliberately treats "not for sale" differently from the cart. The cart refuses unavailable products because its next step is payment. A wishlist is a list of things the customer is interested in, so saving an unavailable product is allowed.
- **Repeat-safety:** the product-page add and remove endpoints are safe to repeat on purpose (two endpoints, no toggle), so the server always does what the button the customer saw said. The list-page remove is keyed by item and isn't safe to repeat in the same way, but its row leaves the page once removed, so a second click can't happen from that row.
- **Database safety during development:** automated verification uses the test suite's own database. Applying this feature's migration to the development database (`migrate`, which only adds the wishlist tables) and manual browser verification against it are approved. All existing development data must be preserved: the development database is not reset, and the seed command is not run as part of this work.
- **Planning record:** this PRD came out of a grill-me design session and will be followed by a phased implementation plan, as with earlier features. The session should be added to PROMPTS.md.
