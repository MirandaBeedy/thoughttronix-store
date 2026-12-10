# PROMPTS.md — AI Usage Log

This file is the record of AI use on this codebase. At the end of every
agent session, direct the agent to write the session log with this prompt:

> Append a session log to PROMPTS.md at the repo root, under today's date,
> newest entry at the top. Record every prompt I gave you this session, in
> order, including any corrections. End the entry with a short summary:
> the outcome, any places where I deviated from a recommended answer or
> asked follow-up questions, and anything that went sideways.

Two rules:

- Entries are added only by that prompt, never unprompted.
- New entries go at the top. Never rewrite or delete an old entry — the
  log is part of your work, and an honest log of a session that went
  sideways is worth more than a tidy one.

Each entry has this shape:

    ## YYYY-MM-DD — <one-line summary>

    ### Prompts
    1. ...

    ### Summary
    - **Outcome:** what was built and what was kept
    - **Deviations:** recommendations overridden, follow-up questions asked
    - **Sideways:** failures, wrong turns, and how they were caught

## 2026-12-10 — Customer wishlist: Phase 5, demo world and wrap-up (with `/implement` and `/tdd`)

One Claude Code session on Dec 10, 2026, started after `/clear`. Prompts
are quoted word for word, with paragraph breaks joined. The session ran the
`implement` skill, which handed off to the `tdd` skill, and built Phase 5,
the last phase of `plans/wishlist.md`. No `seed`, no `migrate`, and no
database reset were run against the development database.

### Prompts
1. "/implement @prd/wishlist.md @plans/wishlist.md implement phase 5"
2. "Yes, I approve the empty set of TDD candidates and the proposed Phase 5
   implementation. Proceed as planned. Ensure all seed-related testing uses
   an isolated test database and do not run seed or reset against our
   existing db.sqlite3. Leave the unrelated existing tests unchanged."
3. "Phase 5 verification passed. All four seed tests passed independently.
   I approve Phase 5. Update PROMPTS.md following the established format,
   including the approved empty TDD candidate set, implementation, feedback
   loops, verification results, and database safety precautions. Allow me
   to review the entry before committing and pushing."

### Summary
- **Outcome:**
  - TDD: the agent proposed an empty candidate set. The `tdd` skill rules
    out seed data, copy and documentation, and Phase 5 is all three. The
    user approved the empty set along with the implementation plan, so
    there were no RED or GREEN checkpoints. The helper's behavior was still
    covered by ordinary tests.
  - `products/management/commands/seed.py`:
    - `_wipe` deletes `WishlistItem` and `Wishlist` explicitly, right after
      carts.
    - A new `CUSTOMER_WISHLIST` list (product slug, days ago) and a
      `_create_customer_wishlist()` helper, called from `handle`, give the
      demo `customer` four saved products: MindSync Duo (1 day ago),
      EchoPatch (4 days, unavailable), MoodSet (11 days) and MindSync Gen 1
      (26 days, unavailable). None are in the customer's cart.
    - The helper clears and rebuilds the list, so repeating it gives the
      same result.
    - Every other account keeps an empty wishlist. That covers the
      background customers and the `employee` and `admin` logins, so the
      empty state can be shown by signing in as `employee`.
    - The module docstring, the `help` text and the completion message
      mention wishlists. The message now reports the wishlist item count
      and "a live cart and wishlist for 'customer'".
  - `wishlist/tests.py` got four tests. They call the seed's helpers
    (`_create_tags`, `_create_catalog`, `_create_customer_wishlist`,
    `_wipe`) on a `Command()` instance and never invoke the command:
    - the demo customer has several items, newest first, at least one
      unavailable, with distinct `added_at` values at least a day apart
    - other accounts, staff included, stay empty
    - running the helper twice gives the same items, with one wishlist
    - the wipe clears every wishlist and item
  - Feedback loops: `uv run ruff format .` and `uv run ruff check .` were
    clean, and the full suite passed (582 tests).
  - Verification: the plan keeps `seed` away from the development
    database, so the manual check was non-destructive. It covered
    `manage.py help seed`, reading the docstring and `CUSTOMER_WISHLIST`,
    and running the seed tests on their own. The user reported that
    verification passed and that all four seed tests passed independently.
    The demo itself can be seen after the user chooses to run `seed`.
  - Database safety: every seed test ran in pytest-django's isolated test
    database. The agent ran no `seed`, `migrate`, reset or shell command
    against `db.sqlite3`, and `git status` showed `db.sqlite3` unchanged
    from its committed copy. So unlike Phases 3 and 4, no cleanup or
    restore was needed.
- **Deviations:**
  - The user overrode no recommendations. They added three requirements
    with their approval: seed testing must use an isolated test database,
    `seed` and resets must never touch `db.sqlite3`, and unrelated tests
    must stay unchanged.
  - The agent pointed out that two existing tests in `products/tests.py`
    call `call_command("seed")`, against CLAUDE.md's "tests never invoke
    the seed command". As the user asked, they were left unchanged. They
    run only in the test database.
  - No follow-up questions from the agent.
- **Sideways:**
  - The first lint run failed on ruff B905 (`zip()` without `strict=`) in
    the new spread-out check. The agent added `strict=False` and re-ran.
  - The first full suite run had one error. The wipe test used the shared
    `product` fixture, whose "Home Assistants" category clashed with the
    seed catalog's category slug (`IntegrityError`). The agent switched the
    test to the seed's own `seraphine` product. This was a mechanical
    fixture change, and what the test checks didn't change. The re-run
    passed.
  - The full suite is slow (about four minutes on the first run and nine on
    the second). The agent ran it in the foreground with a 10-minute
    timeout, so nothing had to be fetched from a background run.

## 2026-12-10 — Customer wishlist: Phase 4, signed-out visitors and expired sessions (with `/implement` and `/tdd`)

One Claude Code session across Dec 9 and 10, 2026, started after `/clear`.
Prompts are quoted word for word, with paragraph breaks joined. The session
ran the `implement` skill, which handed off to the `tdd` skill for three
behaviors. It built Phase 4 of `plans/wishlist.md`, guided the user's manual
browser check, cleaned the verification data out of the development
database, and restored `db.sqlite3` from git. No `seed`, no database reset,
and Phase 5 was not started.

### Prompts
1. "/implement @prd/wishlist.md @plans/wishlist.md implement phase 4"
2. "I approve all three TDD candidates. Proceed with behavior 1, following
   the TDD skill and stopping at each required approval checkpoint."
3. "I approve this test as the definition of behavior 1, including the HTTP
   200 response and relative next path. Proceed with the minimum
   implementation needed to make the test pass, rerun the test and relevant
   regression tests, and stop for approval before moving to behavior 2."
4. "Behavior 1 is approved. The implementation correctly handles signed-out
   HTMX requests while preserving standard non-HTMX redirects. Proceed with
   behavior 2 and stop at the RED approval checkpoint."
5. "I approve this test as the definition of behavior 2. Proceed with the
   minimum implementation needed to make the test pass using Django's URL
   validation utility. Ensure malformed URLs safely fall back to the
   wishlist page. Rerun the test and relevant regression tests, and stop
   for approval before moving to behavior 3."
6. "Tool loaded."
7. "Report the completed regression test results for behavior 2 and stop at
   the GREEN approval checkpoint."
8. "Behavior 2 is approved. The implementation correctly validates
   same-site URLs and safely handles missing, external, and malformed URLs.
   Proceed with behavior 3 and stop at the RED approval checkpoint."
9. "I approve this test as the definition of behavior 3, including the Save
   to wishlist label and canonical product URL for next. Proceed with the
   minimum implementation needed to make the test pass, rerun the test and
   relevant regression tests, and stop at the GREEN approval checkpoint."
10. "Report the completed regression test results for behavior 3 and stop
    at the GREEN approval checkpoint."
11. "Behavior 3 is approved. Proceed with the remaining Phase 4 acceptance
    criteria using the normal implementation and testing process. Follow
    the implement skill and stop for manual browser verification before
    logging or committing. Do not begin Phase 5."
12. "All Phase 4 manual browser verification tests passed. Clean up the
    temporary data created during manual verification and compare the
    database against the Phase 3 committed version. Preserve all
    preexisting data and verify all rows and ID counters match before
    restoring db.sqlite3 to the committed version. Do not run seed or reset
    the database. Report the cleanup results before logging or committing."
13. "Yes. Phase 4 is approved. Write the Phase 4 PROMPTS.md entry following
    the established format, including every prompt in order, any
    corrections, TDD results, manual verification, and database cleanup.
    Allow me to review the entry before committing and pushing."

### Summary
- **Outcome:**
  - The agent proposed three TDD behaviors and the user approved all three:
    1. A signed-out HTMX POST gets an `HX-Redirect` to sign-in, with `next`
       taken from a same-site `HX-Current-URL`. Before writing the test,
       the agent checked the vendored `htmx.min.js` and confirmed htmx acts
       on `HX-Redirect` before it looks at the status or swaps anything.
       The test fixed two choices the user approved explicitly: status 200
       (the django-htmx convention) and `next` cut down to a relative path.
       It went RED on `assert 302 == 200`: plain `LoginRequiredMixin`
       redirected, the XHR would follow that redirect, and `next` pointed at
       the POST endpoint. GREEN added `HtmxLoginRequiredMixin`, which
       overrides `handle_no_permission`. Non-HTMX requests keep the standard
       redirect, and HTMX requests get an empty 200 whose `HX-Redirect` is
       built with Django's `redirect_to_login`. The regression run of
       `wishlist`, `products` and `orders` passed (402 tests).
    2. A missing, off-site or scheme-relative `HX-Current-URL` falls back to
       `next=/wishlist/`. The test is parametrized over the three cases and
       went RED on the `next` assertion in all three: an empty `next` for
       the missing header, and the foreign URL's path kept for the other
       two. GREEN added `get_htmx_next_url()`, which uses Django's
       `url_has_allowed_host_and_scheme`. The user asked for malformed URLs
       to fall back safely, so the agent added two guards beyond Django's
       check. The URL must be absolute, because Django accepts `not a url`
       as a relative path. The reduced path must pass the check too, because
       `http://testserver/\evil.example/` reduces to a path browsers treat
       as another host. A separate ordinary test covers six malformed cases
       (empty, relative, `javascript:`, a broken IPv6 host, no path,
       backslash), so the approved test wasn't changed. The regression run
       of `wishlist`, `products`, `orders` and `accounts` passed (551
       tests).
    3. Signed-out visitors see the detail-page button as a "Save to
       wishlist" link to sign in, with `next` set to the product's URL. The
       test replaced Phase 1's `test_detail_shows_no_wishlist_button_when_signed_out`,
       which asserted the opposite. It checks for a plain `<a>` with no
       `hx-*` attributes and a `next` equal to `get_absolute_url()`. It went
       RED because no link existed. GREEN added an `{% else %}` branch to
       `_wishlist_button.html`. The same regression run passed (551 tests);
       the count didn't change because one test replaced another.
  - The rest was built and tested the normal way:
    - `RemoveWishlistItemView` moved onto `HtmxLoginRequiredMixin`, so all
      three mutating endpoints are covered. `WishlistView` keeps the
      standard redirect. The module docstring now describes the mixin.
    - New tests: a signed-out HTMX POST to each of the three endpoints gets
      the `HX-Redirect`, and the wishlist doesn't change; a signed-out GET
      to each one gets the standard redirect and changes nothing; and the
      cart's `orders:add` still gives a signed-out HTMX request its old
      302, which confirms the cart wasn't changed.
  - `ruff format` and `ruff check` were clean, and the full suite passed
    (578 tests).
  - Before handing over the browser steps, the agent checked that signing
    out doesn't replace the CSRF cookie. It doesn't: CSRF is cookie-based,
    so the expired-session clicks reach the wishlist views instead of
    failing with a 403.
  - The user ran the manual browser check, and every step passed:
    - the signed-out "Save to wishlist" link returning to the product after
      sign-in, including on an unavailable product
    - an expired-session click on "Save to wishlist" and on "Saved —
      remove" sending the whole page to sign-in and back, with nothing
      changed
    - an expired-session click on Remove on My Wishlist returning to
      `/wishlist/` with the row still there
    - the cart still showing the old behavior (left as a follow-up)
    - signed-in save, unsave and remove still working
  - Database cleanup:
    - The agent backed up the working database to the scratchpad, extracted
      `HEAD:db.sqlite3` (unchanged since the Phase 1 commit), and diffed the
      schema and every table row by row, including `sqlite_sequence`.
    - The schema was identical, and every committed row was still present.
      The only changes came from verification: an empty wishlist (id 2,
      user 3), one session, user 3's `last_login`, and the counters for
      `orders_cartitem` (8 → 9), `wishlist_wishlist` (1 → 2) and
      `wishlist_wishlistitem` (3 → 10). The wishlist and cart items created
      during verification had already been removed in the browser.
    - As the user asked, the agent cleaned up first and restored second. In
      one transaction it deleted the wishlist and the session, set
      `last_login` back, and set the three counters back. A re-diff showed
      zero differences in any table or counter. Then it restored
      `db.sqlite3` with `git restore`. The file's SHA-256 matches the
      committed copy, `pragma integrity_check` is `ok`, the wishlist
      migration is still recorded as applied, and `git status` no longer
      lists the file.
- **Deviations:**
  - The user overrode no recommendations. Every TDD checkpoint was approved
    as presented, including the agent's choices of status 200, a relative
    `next`, the "Save to wishlist" label for visitors, and the canonical
    product URL for `next`.
  - The user added two requirements: behavior 2 had to use Django's URL
    validation utility and send malformed URLs safely to the wishlist page.
    Cleanup had to verify rows and ID counters after cleaning and before
    restoring, which Phase 3 hadn't done.
  - No follow-up questions from the agent.
- **Sideways:**
  - Both of the larger regression runs went past the 120-second tool
    timeout, and the agent ended its turn while they ran in the background.
    Twice the user had to ask for the results (prompts 7 and 10). The first
    time, the output file held only the targeted run's line ("10 passed"),
    and the agent waited for the full summary instead of reporting that
    line as the regression result.
  - Prompt 6, "Tool loaded.", arrived after the agent loaded the `Monitor`
    tool to wait on that background run. It wasn't an instruction, and the
    agent kept waiting.
  - The agent first wrote a signed-in GET test over all three endpoints,
    then saw that it duplicated `test_get_is_refused` and
    `test_remove_item_refuses_get` and deleted it before running the full
    suite.
  - Cleaning the database removed the verification session, so the user's
    browser was signed out.

## 2026-12-09 — Customer wishlist: Phase 3, remove from the wishlist page (with `/implement` and `/tdd`)

One Claude Code session on Dec 9, 2026, started after `/clear`. Prompts are
quoted word for word, with paragraph breaks joined. The session ran the
project's new `implement` skill (`.claude/skills/implement/SKILL.md`), which
handed off to the `tdd` skill for three behaviors. It built Phase 3 of
`plans/wishlist.md`, guided the user's manual browser check, compared the
development database against the Phase 2 commit, and restored `db.sqlite3`
from git. No `seed`, no database reset, and Phase 4 was not started.

### Prompts
1. "/implement @prd/wishlist.md @plans/wishlist.md implement phase 3"
2. "I approve all three TDD candidates. Proceed with the first behavior,
   following the TDD skill and stopping at each required approval
   checkpoint."
3. "I approve this test as the definition of behavior 1. Proceed with the
   minimum implementation needed to make it pass, rerun the test and
   relevant regression tests, and stop for approval before moving to
   behavior 2."
4. "Behavior 1 is approved. The implementation correctly deletes the
   requested item and returns the remaining wishlist items in newest-first
   order. Proceed with behavior 2 and stop at the RED approval checkpoint."
5. "I approve this test as the definition of behavior 2. It correctly covers
   unauthorized removal attempts by customers, staff, and superusers,
   nonexistent item IDs, and preservation of the owner's saved item.
   Proceed with the minimum implementation needed to make the test pass,
   rerun the test and relevant regression tests, and stop for approval
   before moving to behavior 3."
6. "Behavior 2 is approved. The ownership-scoped lookup correctly enforces
   authorization and returns 404 for unauthorized or nonexistent items.
   Proceed with behavior 3. If the test passes immediately, retain it as a
   regression test and explain why no RED cycle was necessary. Do not
   artificially introduce a failure."
7. "Behavior 3 is approved. Retaining it as a regression test is
   appropriate because the existing implementation already satisfies the
   requirement. Proceed with the remaining Phase 3 acceptance criteria using
   the normal implementation and testing process. Follow the implement
   skill and stop for manual browser verification before logging or
   committing. Do not begin Phase 4."
8. "All Phase 3 manual browser verification tests passed. Clean up the
   temporary data created during manual verification and compare the
   database against the Phase 2 committed version. Preserve all preexisting
   data and verify all rows and ID counters match before restoring
   db.sqlite3 to the committed version. Do not run seed or reset the
   database. Report the cleanup results before logging or committing."
9. "Phase 3 is approved. Write the Phase 3 session entry at the top of
   PROMPTS.md following the existing format. Include all prompts,
   corrections, TDD results, manual verification, and database cleanup.
   When committing, include the new .claude/skills/implement/ folder because
   it was created for this lab. Allow me to review the log before
   committing."

### Summary
- **Outcome:**
  - The agent proposed three TDD behaviors and the user approved all three:
    1. Removing an item deletes it and returns the contents partial with the
       remaining items, newest first. The first run was a real RED: the
       scaffolded view re-rendered the list but didn't delete anything, so
       the test failed with `assert not True`. Minimal GREEN was one line,
       `wishlist.items.filter(pk=pk).delete()`, and the regression run of
       `wishlist` and `orders` passed (300 tests).
    2. An item outside the signed-in user's wishlist returns 404 and changes
       nothing. The test is parametrized over `other_customer`,
       `staff_user` and `admin_user` and also posts a missing pk. It went
       RED on `assert 200 == 404` for all three users, because the
       filter-and-delete from behavior 1 silently accepted a foreign pk. The
       agent had flagged that gap when it reported behavior 1. GREEN replaced
       it with the cart's pattern,
       `get_object_or_404(WishlistItem, pk=pk, wishlist__user=request.user)`,
       which also stops a rejected request from creating a wishlist. The
       regression run passed (303 tests).
    3. Removing the last item returns the empty state. The agent predicted
       before writing the test that it would pass immediately, and it did:
       the view re-renders `_wishlist_contents.html`, whose empty-state
       branch Phase 2 built and tested. As the user instructed, there was
       no RED and no artificial failure, and the test was kept as a
       regression guard.
  - The rest was built and tested the normal way:
    - `wishlist:remove_item` at `wishlist/items/<pk>/remove/`, served by
      `RemoveWishlistItemView`, which requires sign-in and accepts POST only.
    - A Remove button on every row, next to the unchanged add-to-cart
      button. It posts to `remove_item`, targets `#wishlist-contents`, uses
      `hx-disabled-elt="this"`, and is styled like the cart's Remove.
    - New tests: a Remove button on every row (available or not), GET
      refused with 405, a signed-out POST redirected to sign-in with nothing
      changed, and the swapped-in list keeping its add-to-cart buttons
      (`cart_quantities` comes from the context processor).
  - `ruff format` and `ruff check` were clean, and the full suite passed
    (561 tests).
  - The user ran the manual browser check, and every step passed: removing
    an available row and an unavailable row in place, add-to-cart still
    working, the empty state after the last removal, a reload, and staff
    isolation.
  - Database cleanup:
    - The agent backed up the working database, extracted
      `HEAD:db.sqlite3` (unchanged since the Phase 1 commit), and diffed the
      schema and every table row by row.
    - The schema was identical. Every committed row was still present.
      The only changes came from verification: `last_login` for `customer`
      and `employee` (no other column changed), one session, cart item 10
      (one EchoPaw in `customer`'s cart), two empty wishlists (ids 2 and
      3), and the counters for `orders_cartitem` (8 → 10),
      `wishlist_wishlist` (1 → 3) and `wishlist_wishlistitem` (3 → 6).
    - Because the current data was the committed data plus verification
      leftovers, the agent restored `db.sqlite3` from git rather than
      editing rows. The file's git hash matches `HEAD`, a re-diff showed no
      differences in any table or counter, and `git status` no longer lists
      it.
- **Deviations:**
  - The user overrode no recommendations. Every TDD checkpoint was approved
    as presented.
  - The user decided up front how to handle a test that passed on its first
    run: keep it as a regression test and explain, rather than force a RED.
  - The user asked for the database to be checked row by row and counter by
    counter before restoring, and for the cleanup report before logging.
  - The user asked for the untracked `.claude/skills/implement/` folder to
    go into the Phase 3 commit, because it was created for this lab.
  - No follow-up questions. The `implement` skill had the agent offer the
    browser-check steps without being asked.
- **Sideways:**
  - The agent repeated Phase 2's encoding mistake. A Python edit to
    `wishlist/urls.py` used Windows' default cp1252 encoding, wrote the new
    comment's em dash as byte `0x97`, and the first test run hit a
    `SyntaxError` instead of a RED. The agent fixed the byte, confirmed both
    files decode as UTF-8, and re-ran to get a real RED.
  - The first regression run exceeded the 120-second tool timeout and
    finished in the background (300 passed). The agent waited for it before
    reporting GREEN.
  - `ruff check` flagged the Remove-button test twice: B023 (a lambda
    capturing the loop variable), then B008 (a function call in an argument
    default). The agent fixed both mechanically without changing what the
    test asserts.
  - Restoring the database logged out any open browser session, because the
    session row was removed.

## 2026-12-09 — Customer wishlist: Phase 2, the My Wishlist page (with `/tdd`)

One Claude Code session on Dec 9, 2026, started after `/clear`. Prompts are
quoted word for word, with paragraph breaks joined. The session built Phase 2
of `plans/wishlist.md` with the project's `tdd` skill for three behaviors,
guided the user's manual browser check, cleaned up the data it left behind,
and restored `db.sqlite3` to the Phase 1 commit. No `seed`, no database reset,
no commits, and Phase 3 was not started.

### Prompts
1. "/tdd @prd/wishlist.md @plans/wishlist.md implement phase 2"
2. "I approve all three TDD candidates. Proceed with the first behavior,
   following the TDD skill and stopping at each required approval
   checkpoint."
3. "I approve this test as the definition of behavior 1. Proceed with the
   minimum implementation needed to make it pass, rerun the test, and run
   the relevant regression tests. Stop for approval before moving to
   behavior 2."
4. "Behavior 1 is approved. The implementation correctly provides per-user
   isolation and newest-first ordering rather than simply satisfying the
   test. The temporary markup and lazy wishlist creation are acceptable.
   Proceed with behavior 2 and stop at the RED approval checkpoint."
5. "The test is a good candidate, but please strengthen the assertions to
   verify that the Unavailable badge appears specifically in the unavailable
   product's row and not in the available product's row. Keep the test
   focused on observable behavior. Rerun the test and show me the RED result
   before implementation." *(correction)*
6. "I approve the revised test as the definition of behavior 2. The per-row
   ID is acceptable. Proceed with the minimum implementation needed to make
   the test pass, rerun the test and relevant regression tests, and stop for
   approval before moving to behavior 3."
7. "Behavior 2 is approved. The implementation correctly reflects the
   product's actual availability and satisfies the business requirement.
   Proceed with behavior 3 and stop at the RED approval checkpoint."
8. "I approve this test as the definition of behavior 3. The heading text
   and element IDs are acceptable. Proceed with the minimum implementation
   needed to make the test pass, rerun the test and relevant regression
   tests, and stop for approval before completing the remaining Phase 2
   requirements."
9. "Behavior 3 is approved. The implementation correctly handles the empty
   wishlist state. Proceed with the remaining Phase 2 acceptance criteria
   using the normal implementation and testing process. The catalog test
   adjustment is approved, provided it still verifies that product cards
   have no wishlist buttons. Run the formatter, linter, and full test suite.
   Wait for manual browser verification before logging or committing the
   phase. Do not begin Phase 3."
10. "How can I manually verify this phase in the browser?"
11. "All Phase 2 manual browser verification tests passed. Clean up the
    temporary wishlist items, cart changes, and sessions created during
    manual verification. Compare the database against the Phase 1 committed
    version and preserve all preexisting data. Do not run seed or reset the
    database. Report the cleanup results before committing."
12. "Restore db.sqlite3 to the Phase 1 committed version. Confirm the
    database is no longer listed as modified and that all Phase 2
    implementation files remain intact."
13. "Append a session log to PROMPTS.md at the repo root, under today's
    date, newest entry at the top. Record every prompt I gave you this
    session, in order, including any corrections. End the entry with a short
    summary: the outcome, any places where I deviated from a recommended
    answer or asked follow-up questions, and anything that went sideways."

### Summary
- **Outcome:**
  - The agent proposed three TDD behaviors and the user approved all three.
    Each went RED on an assertion, was approved, got minimal code to go
    GREEN, and had a regression run:
    1. The page lists only the signed-in user's items, newest first.
       `WishlistView` (login-required `TemplateView`) puts
       `Wishlist.for_user(request.user).items_newest_first()` in the context.
    2. Unavailable products stay listed with an "Unavailable" badge, checked
       per row. Rows carry `id="wishlist-item-<pk>"`, and the test parses the
       page with Django's `django.test.html.parse_html` (no new dependency).
    3. An empty wishlist shows "Your wishlist is empty" and a catalog link,
       checked inside `#wishlist-contents` only, because the navbar already
       links to the catalog.
  - The rest was built and tested the normal way:
    - `wishlist:list` at `/wishlist/`, `templates/wishlist/wishlist.html`
      (extends `base.html`), and
      `templates/wishlist/partials/_wishlist_contents.html`.
    - Each row has the image (`_product_image.html`, with the placeholder
      fallback), the linked name, the price, the badge, and the unchanged
      `orders/partials/_add_button.html`.
    - The empty state matches the cart's style.
    - A plain "Wishlist" navbar link for signed-in users, with no count.
  - Opening the page creates the user's wishlist if needed, like `CartView`.
    The user accepted this.
  - New tests: the sign-in redirect, the row's image, link and price, the
    add-to-cart button (disabled when unavailable, showing the in-cart
    quantity), the product staying saved after add-to-cart, staff and
    superuser isolation, no Django admin registration, the navbar link for
    each role and its absence when signed out, and the partial not
    extending `base.html`.
  - `ruff format` and `ruff check` were clean, and the full suite passed
    (552 tests).
  - The user ran the manual browser check, and every step passed.
  - Cleanup:
    - The agent backed up the database and diffed every table against
      `HEAD:db.sqlite3`. Only verification changes showed up: one session,
      cart item 9, wishlist 2 with items 5 and 6, and `customer`'s
      `last_login`.
    - One guarded transaction removed those rows, restored `last_login`, and
      reset the `sqlite_sequence` counters.
    - A re-diff showed identical rows and counters, and `integrity_check`
      returned `ok`.
    - The user then had `db.sqlite3` restored from git. It is byte-identical
      to the Phase 1 commit, and checksums confirmed the Phase 2 files were
      untouched.
- **Deviations:**
  - The user rejected the agent's first behavior 2 test, which counted badge
    spans across the whole page, and asked for row-scoped assertions
    instead.
  - The user approved the Phase 1 catalog test change on one condition: it
    must still verify that product cards have no wishlist buttons. The test
    now checks for both button labels and both add and remove URLs, instead
    of banning `/wishlist/` from the page.
  - The user held logging and committing until after the manual browser
    check.
  - The user asked one follow-up question, how to verify the phase in the
    browser.
  - The agent offered two options for `db.sqlite3`: leave it out of the
    commit or restore it. The user chose restore.
- **Sideways:**
  - The agent's first Python edit to `wishlist/views.py` used Windows'
    default cp1252 encoding and wrote the new docstring's em dash as byte
    `0x97`. The first test run hit a `SyntaxError`. The agent fixed the byte
    and wrote all later edits as explicit UTF-8.
  - The first run of the revised behavior 2 test failed with "no row for
    EchoPatch". That was missing scaffolding, not a real RED. The agent added
    the row ids and re-ran before presenting RED.
  - Phase 1's `test_catalog_has_no_wishlist_buttons` asserted that
    `/wishlist/` never appears on the catalog page, which the new navbar
    link breaks. The agent flagged this before building the navbar, and it
    was adjusted with approval.
  - The full suite ran past the 120-second tool timeout and finished in the
    background (552 passed).
  - After the cleanup, the data matched Phase 1, but the file still differed
    from it byte for byte because SQLite had rearranged pages. Git kept
    listing it as modified until the user had it restored from git.

## 2026-12-09 — Customer wishlist: Phase 1, save and unsave from the product page

One Claude Code session on Dec 9, 2026, started after `/clear`. Prompts are
quoted word for word, with paragraph breaks joined. The session built Phase 1
of `plans/wishlist.md`, applied the wishlist migration to the development
database, guided the user's manual browser check, and cleaned up the data
that check left behind. No `seed`, no database reset, and no commits.

### Prompts
1. "@prd/wishlist.md @plans/wishlist.md Implement phase 1"
2. "How can I manually verify this phase in the browser?"
3. "All six manual browser verification scenarios passed. Phase 1 is
   approved. Clean up any temporary wishlist, cart, and session data created
   during verification while preserving all pre-existing development data
   and the new wishlist migration. Verify that the existing data remains
   intact. Do not run seed or reset the database."
4. "Append a session log to PROMPTS.md at the repo root, under today's date,
   newest entry at the top. Record every prompt I gave you this session, in
   order, including any corrections. End the entry with a short summary: the
   outcome, any places where I deviated from a recommended answer or asked
   follow-up questions, and anything that went sideways."

### Summary
- **Outcome:**
  - Before writing code, the agent read the `Cart` / `CartItem` models, the
    cart views and URLs, the add-to-cart partial, `ProductDetailView` and
    `products/detail.html`, `conftest.py`, and the existing cart tests for
    conventions.
  - New `wishlist` app: `Wishlist` (one-to-one with the user, `for_user`,
    `add`, `remove`, `contains`, `items_newest_first`, and a
    `user_has_saved` class method that makes one query and creates nothing)
    and `WishlistItem` (cascade on wishlist and product, unique per wishlist
    and product). `added_at` defaults to now instead of using
    `auto_now_add`, so the Phase 5 seed can spread items out over time. One
    migration, `wishlist/migrations/0001_initial.py`.
    `makemigrations --check` confirmed that no other model changed. No
    Django admin registration, in line with the PRD's privacy rule.
  - `wishlist:add` and `wishlist:remove` share a small base view. Both
    require sign-in, accept POST only (GET gets 405), look the product up
    among all products, act only on `request.user`'s wishlist, and return
    `templates/wishlist/partials/_wishlist_button.html`. The button swaps
    itself with `hx-swap="outerHTML"` and uses `hx-disabled-elt="this"` while
    a request is in flight.
  - `ProductDetailView` adds `is_saved` to its context, and the detail page
    shows the wishlist button next to add-to-cart. Signed-out visitors see
    no wishlist button until Phase 4. The catalog list and its cards are
    unchanged.
  - A `wishlist` fixture was added to `conftest.py`. `wishlist/tests.py`
    holds 41 tests covering the model rules, the button states, repeat
    safety, unavailable products, 404s, GET refusal, signed-out redirects,
    isolation between a customer, staff, and a superuser, and the detail
    page states. The full suite passed (536 tests), and `ruff check` and
    `ruff format --check` were clean.
  - CLAUDE.md's project layout now describes the `wishlist` app.
  - The agent applied only `wishlist.0001_initial` to the development
    database, after showing `migrate --plan`. Its only check against
    development data was read-only: the EchoPatch page rendered the "Save to
    wishlist" button for an existing customer, and no wishlist rows were
    created.
  - For prompt 2, the agent read the demo credentials from the seed
    command (without running it) and listed real product slugs. It then
    gave six browser scenarios: save and remove, an unavailable product,
    repeated clicks and an old tab, separate wishlists per account, signed
    out, and an unchanged catalog. The user reported that all six passed.
  - Cleanup: the agent backed up `db.sqlite3` to the session scratchpad and
    recorded row counts for every table. Inside a transaction with checks on
    the expected counts, it deleted `customer`'s empty wishlist (the
    development database had no wishlists before verification) and the two
    sessions created after the migration. A row-by-row comparison of all 22
    tables against the backup showed only those deletions. The migration
    stayed applied, `migrate --check` found nothing pending, and
    `manage.py check` reported no issues.
- **Deviations:**
  - The plan lists a PROMPTS.md entry as a Phase 1 acceptance criterion,
    but this file's rule says entries are added only by the session-log
    prompt. The agent followed the file's rule and waited for prompt 4
    instead of writing the entry itself.
  - Prompt 2 was a follow-up question asking how to verify the phase in a
    browser.
  - Prompt 3 asked for cart data to be cleaned up as well. The agent left
    both carts alone. `customer`'s cart was created by seed and was already
    empty. `employee`'s cart holds 1 × Dreamweaver, but cart items have no
    timestamps and `employee` last signed in on Dec 8, so the item most
    likely existed before verification. The agent offered to remove it if
    the user added it during scenario 4. That question is still open.
- **Sideways:**
  - The first full test run passed, but `ruff format --check` flagged
    `wishlist/tests.py`. Running `ruff format` fixed it, and the wishlist
    tests were run again (41 passed).
  - The first attempt to record row counts piped a script into
    `manage.py shell`, which opened an interactive console and produced no
    counts. The agent reran it with `shell -c`, which worked. Nothing had
    been deleted at that point.
  - `employee`'s `last_login` didn't change during verification, although
    scenario 4 involves signing in as `employee`. The agent didn't guess why
    and left the employee cart untouched.
  - The migration's header says it was generated on 2026-12-10 because
    Django stamps it in UTC. The local date was Dec 9.

## 2026-12-09 — Customer wishlist: `/prd-to-plan` implementation plan

One Claude Code session on Dec 9, 2026, started after `/clear`. Prompts are
quoted word for word, with paragraph breaks joined. The session turned
`prd/wishlist.md` into `plans/wishlist.md` and clarified the PRD's
database-safety note. No code, no migrations run, no database changes, and
no commits.

### Prompts
1. "/prd-to-plan @prd/wishlist.md"
2. "The five-phase breakdown is approved. Keep add and remove together in
   Phase 1 so the product detail button is fully functional. Keep signed-out
   button handling and expired-session improvements in Phase 4, but ensure
   authentication and ownership restrictions are enforced from the first
   phase. Each phase should have clear acceptance criteria and be
   independently verifiable in the browser where applicable. Save the plan
   to plans/wishlist.md. Do not begin implementation or execute the seed
   command."
3. "Running migrations on the development database and performing manual
   browser verification are approved. Preserve all existing data, do not run
   seed, and do not reset the database. Update the PRD's database safety
   wording to reflect this clarification. The repeatable seed helper
   criterion is also approved. Show me the complete contents of
   plans/wishlist.md for review. Do not begin implementation yet."
4. "The plan is approved with two minor corrections. Remove the duplicated
   acceptance criteria in Phase 3. Clarify that PROMPTS.md entries are
   recorded at each session or phase boundary, newest entries at the top,
   rather than deferred until Phase 5. Preserve all existing history. Do not
   begin implementation yet."
5. "Append a session log to PROMPTS.md at the repo root, under today's date,
   newest entry at the top. Record every prompt I gave you this session, in
   order, including any corrections. End the entry with a short summary: the
   outcome, any places where I deviated from a recommended answer or asked
   follow-up questions, and anything that went sideways."

### Summary
- **Outcome:**
  - Before drafting, the agent read the `orders` URLs and the `Cart` /
    `CartItem` model methods, the root and `products` URL configs, the app
    and template layout, and `plans/account-security.md` for this repo's
    plan conventions.
  - Proposed five phases: (1) save and unsave from the product page, (2) the
    My Wishlist page, (3) remove from the wishlist page, (4) signed-out
    visitors and expired sessions, (5) demo world and wrap-up. All 23 user
    stories are assigned. Story 16 is split across Phases 2 and 3, and story
    17 appears in Phases 2 and 3.
  - The header records the shared decisions: the new `wishlist` app,
    `Wishlist` (one-to-one with the user) and `WishlistItem` (cascade on
    product, unique per wishlist and product), the four `wishlist:` URLs
    (add and remove keyed by product, `remove_item` keyed by item), sign-in
    and own-wishlist lookups from Phase 1, the Phase 4 `HX-Redirect` mixin,
    testing, database safety, and the AI-usage log rule.
  - Each of Phases 1–4 has a browser check. Every phase has acceptance
    criteria ending in its tests and a PROMPTS.md entry. Phase 5 is checked
    by tests only and never runs `seed`.
  - `prd/wishlist.md`'s "Database safety during development" note now says
    that `migrate` on the development database (additive) and manual browser
    checks are approved, that all existing data is kept, and that there is
    no reset and no `seed`.
  - The plan was shown in full for review and then approved with two
    corrections. Not committed. No code.
- **Deviations:**
  - The user accepted both of the agent's choices: add and remove stay
    together in Phase 1, and signed-out handling stays in Phase 4. The user
    asked for sign-in and ownership to be enforced from Phase 1. The plan
    already had this, and the plan's header now states it explicitly.
  - The agent pointed out that browser checks need `migrate` on the
    development database, which the PRD's wording didn't allow. The user
    approved it and asked for the PRD to be updated to match.
  - The user approved the agent's added criterion that the seed's wishlist
    helper is repeatable.
  - The user asked for the full plan to be shown for review (prompt 3).
  - The user changed how this log is kept for the feature: an entry at every
    session or phase boundary, newest at the top, instead of all entries
    left to Phase 5.
- **Sideways:**
  - The first draft put the PROMPTS.md work in Phase 5 and said "appending
    only". That was wrong twice: it left logging to the end, and this file
    puts new entries at the top. The user caught it in prompt 4.
  - Phase 3's acceptance criteria had overlapping 404 items (another user's
    item, and a nonexistent item) and repeated the sign-in rule. The user
    caught it in prompt 4. The 404 items were merged into one.
  - The first draft of the plan said the development database is never
    touched, but its own browser checks needed a migration. The agent
    flagged this before implementation, and the user resolved it in
    prompt 3.
  - Open tension, not yet resolved: the plan makes a PROMPTS.md entry an
    acceptance criterion of every phase, but this file's rules say entries
    are added only by the session-log prompt, never unprompted. In practice,
    each phase boundary needs that prompt from the user.
  - `PROMPTS.md` already had the PRD session's entry uncommitted. This entry
    was added above it without changing it.

## 2026-12-09 — Customer wishlist: `/grill-me` design interview and PRD

One Claude Code session on Dec 9, 2026. Prompts are quoted word for word,
with paragraph breaks joined. Prompts 2–12 answer the `/grill-me` interview;
the question each one answered is noted in brackets. Prompt 13 produced the
PRD and prompt 14 displayed it. No implementation plan, no code, no database
changes, and no commits.

### Prompts
1. "/grill-me ThoughtTronix wants to add a customer wishlist. Each signed-in
   customer should have one personal wishlist, with no option to create
   multiple, named, or shared wishlists. Customers should be able to add and
   remove products from their wishlist directly from the product detail page
   without reloading the entire page. The button should update to reflect
   whether the product is currently saved. Customers should only be able to
   access and modify their own wishlist data."
2. [Q1, whether there is a My Wishlist page] "Option 1. Add a dedicated My
   Wishlist page accessible from the navbar for signed-in customers. Display
   saved products with links to their product detail pages and a Remove
   button for each item. Include an empty state consistent with the existing
   ThoughtTronix design."
3. [Q2, data model] "Option 1. Use a Wishlist model and a WishlistItem model
   following the existing Cart and CartItem pattern. Create the wishlist on
   first use, enforce one wishlist per customer, prevent duplicate products,
   and store added_at so saved products can be displayed newest first. Keep
   the wishlist logic in the models, consistent with the existing project
   conventions."
4. [Q3, which app] "Option 1. Create a separate wishlist app with its own
   models, views, namespaced URLs, templates, and tests. Follow the existing
   project conventions and update CLAUDE.md to reflect the new app."
5. [Q4, product-page endpoints: two repeat-safe endpoints or one toggle]
   "Option 1. Use separate POST endpoints for adding and removing products.
   Both actions should be safe to repeat without creating duplicates or
   unintentionally reversing the customer's intended action. Return the
   updated button partial using HTMX without reloading the page. Follow the
   existing cart patterns and enforce ownership through request.user."
6. [Q5, unavailable products] "Option 1. Allow customers to save both
   available and unavailable products. Keep saved products visible if their
   availability changes, display an Unavailable badge when applicable, and
   allow customers to remove any saved product regardless of its
   availability. The existing cart availability restrictions should remain
   unchanged."
7. [Q6, Remove on the My Wishlist page] "Option 1. Use a separate POST
   endpoint for removing items from the My Wishlist page. Restrict the item
   lookup to the signed-in customer's wishlist and return a 404 if the item
   does not belong to them. Use HTMX to update the wishlist contents without
   reloading the page, and display the empty state when the last item is
   removed."
8. [Q7, where the button appears and how saved state is computed] "Option 1.
   Display the Save/Remove wishlist button on the product detail page only.
   Determine the saved status through ProductDetailView rather than adding a
   global context processor. Leave the catalog unchanged and include a My
   Wishlist link in the navbar without an item count."
9. [Q8, staff and admin wishlists] "Option 1. Allow all signed-in users,
   including staff and administrators, to maintain their own personal
   wishlist, consistent with the existing cart and checkout behavior. Staff
   should not receive special access to other users' wishlists through the
   storefront or back office. Do not add wishlist management to Django admin
   or the staff dashboard, as administrative wishlist management is outside
   the scope of this feature."
10. [Q9, wishlist page rows and add-to-cart] "Option 2. Display the product
    image, name linked to the product detail page, price, availability
    status, Remove button, and existing Add to Cart button. Reuse the
    existing cart partial and availability rules. Adding a product to the
    cart should not remove it from the wishlist. Keep the two features
    independent and do not introduce a separate Move to Cart workflow."
11. [Q10, signed-out HTMX clicks] "Option 2. Handle signed-out HTMX requests
    to wishlist endpoints using HX-Redirect so the customer is redirected to
    the sign-in page and returned to the appropriate storefront page after
    signing in. Apply this handling only to the wishlist endpoints. Document
    the existing cart behavior as a potential future improvement without
    modifying it."
12. [Q11, demo wishlists in seed] "Option 1. Update the seed command to
    populate demo wishlists, including available and unavailable products,
    while leaving at least one demo customer with an empty wishlist. Ensure
    the seed command handles wishlist data correctly during a reset. Do not
    execute the seed command or reset the existing database. Preserve all
    existing data and products."
13. "/to-prd" (no arguments; this answered the agent's last question, which
    recommended running `/to-prd` next.)
14. "Show me the complete contents of prd/wishlist.md."
15. "Append a session log to PROMPTS.md at the repo root, under today's date,
    newest entry at the top. Record every prompt I gave you this session, in
    order, including any corrections. End the entry with a short summary:
    the outcome, any places where I deviated from a recommended answer or
    asked follow-up questions, and anything that went sideways."

### Summary
- **Outcome:**
  - Before asking anything, the agent read the code to settle what it could:
    `Cart` is one per user and created on first use, the add-to-cart button
    is an HTMX partial that swaps itself, CSRF is sent through `hx-headers`
    in `base.html`, ownership comes from lookups scoped to `request.user`
    that return 404 otherwise, and signed-out visitors get a sign-in link
    with `?next=`. Later reads settled two more points without asking:
    `CartItem.product` cascades (so `WishlistItem.product` will too), and
    seed's reset deletes carts explicitly (so wishlists will be cleared the
    same way).
  - The design: a new `wishlist` app with `Wishlist` (one per user, created
    by `for_user()`) and `WishlistItem` (product and `added_at`, unique per
    wishlist). Repeat-safe add and remove POSTs keyed by product return the
    detail-page button. A list-page remove keyed by item, scoped to the
    owner, re-renders the contents and empty state. A navbar link with no
    count, the button on the detail page only (`is_saved` from
    `ProductDetailView`), unavailable products allowed, staff treated like
    any user with no admin or back-office access, and the existing
    add-to-cart partial on each row. `HX-Redirect` to sign-in for signed-out
    HTMX requests, with `next` taken from `HX-Current-URL` and checked as a
    same-site URL. Seed creates demo wishlists.
  - PRD written to `prd/wishlist.md` (23 user stories) and shown in full in
    prompt 14. No plan, code, migrations or commits. The seed command was not
    run and the development database was not touched.
- **Deviations:**
  - Every recommended option was chosen (1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1,
    then `/to-prd`). No follow-up questions were asked during the interview.
  - Q8: the agent proposed staff access to customers' wishlists as the next
    question. The user settled it in the same answer (no access through the
    storefront, back office, Django admin or dashboard), so that question was
    never asked.
  - The user added constraints beyond the options:
    - Navbar link with no item count (Q7; the agent had only said it would
      ask about a count if wanted).
    - The cart's signed-out HTMX behaviour documented as a future
      improvement (Q10).
    - Do not run seed or reset the existing database, and preserve all
      existing data (Q11).
- **Sideways:**
  - The PRD's Further Notes first said "The session is logged in
    PROMPTS.md" before any log existed. The agent caught this right after
    writing the file and changed it to "should be added", then told the user
    the log had not been written.
  - Some statements made during the interview were inferred, not verified:
    - That HTMX would swap the full login page into the button on an expired
      session (Q10). This is reasoned from how `LoginRequiredMixin` and
      HTMX's redirect handling work, not reproduced in a browser.
    - That the add-to-cart button appears on catalog cards (Q7). This was
      inferred from the cart context processor's docstring; `catalog.html`
      was not opened.
    - That other seeded features "presumably" show up populated (Q11). The
      agent did read seed's reset and demo-cart code before writing the PRD.

    Phase 1 should confirm the first two.
  - The PRD names `CLAUDE.md`, `PROMPTS.md` and several classes
    (`ProductDetailView`, `Cart.for_user`). The to-prd template forbids file
    paths and code snippets, and the PRD contains neither, but these are
    file and class names that could go stale.

## 2026-12-09 — Account Security Center: Phase 4, forgot-password reset flow, final review

One Claude Code session on Dec 9, 2026. Prompts are quoted word for word,
with paragraph breaks and list items joined. The session built Phase 4 of
`plans/account-security.md`, wrote a manual browser walkthrough, looked
into a repeated-greeting report and added regression tests for it,
reviewed the whole feature against the PRD and plan, checked off the
plan's acceptance criteria, and cleaned the browser-test changes out of
the tracked `db.sqlite3`. Nothing was committed, and the reflection was
not written.

### Prompts
1. "@prd/account-security.md @plans/account-security.md Do Phase 4."
2. "How can I manually verify this phase in the browser?"
3. "Phase 4 is not complete. I found this problem: the password reset
   email generated during manual browser verification repeats the
   greeting "Hello tester1," eight times. The email should greet the user
   only once. Fix the problem and verify Phase 4 again. Add a regression
   test confirming the greeting appears exactly once. Preserve the
   existing database and test account. Do not commit anything yet."
4. "Phase 4 manual browser verification is complete and approved. The
   repeated email greeting issue did not recur after restarting the
   development server, and the regression tests passed. I completed the
   final end-to-end browser review using a newly registered customer,
   tester1, including email collection and persistence, password change,
   forgotten password reset through the console email, password
   validation, session invalidation, successful sign-in with the new
   password, rejection of a reused reset link, and navigation back to the
   reset request form from the invalid-link page. A modified, previously
   used token was also rejected. Independent tampering and expiration are
   covered by automated tests. Review @prd/account-security.md and
   @plans/account-security.md against the completed implementation.
   Verify all 34 user stories, accepted additional features, and phase
   acceptance criteria. Provide a concise checklist identifying any
   missing or incomplete requirements. Identify the exact files and
   relevant code that use Django's built-in authentication and password
   management components so I can compare them against the course
   lessons. Do not make changes, clean up the database, commit, or write
   my reflection yet."
5. "The final comprehensive implementation review is approved. All 34
   user stories and 53 acceptance criteria are satisfied. Mark the
   completed acceptance criteria in plans/account-security.md as checked
   without changing the plan's original requirements. Safely clean up the
   browser-test database changes, including the tester1 account and test
   sessions. Compare the database against the committed snapshot and
   verify that all original accounts, products, orders, and other data
   are preserved. Do not run seed. Run the required final checks: - uv run
   ruff format - uv run ruff check . - uv run pytest Append a session log
   to PROMPTS.md at the repo root, under today's date, newest entry at the
   top. Record every prompt I gave you this session, in order, including
   any corrections. End the entry with a short summary: the outcome, any
   places where I deviated from a recommended answer or asked follow-up
   questions, and anything that went sideways. Include the repeated email
   greeting observation, the regression tests, the successful browser
   retest, the final end-to-end browser review, and the comprehensive
   implementation review. Do not commit anything or write my reflection."

### Summary
- **Outcome:**
  - Settings: `PASSWORD_RESET_TIMEOUT` is read through environs as an
    integer with a default of 3600 seconds (`config/settings.py`), and
    documented in `.env.example`. The console backend is still the only
    email backend.
  - Forms (`accounts/forms.py`): `StyledPasswordResetForm` and
    `StyledSetPasswordForm`, thin subclasses of Django's
    `PasswordResetForm` and `SetPasswordForm` that only add DaisyUI
    classes.
  - Views (`accounts/views.py`): subclasses of Django's
    `PasswordResetView`, `PasswordResetDoneView`, and
    `PasswordResetConfirmView`. Every success URL is an `accounts:` route.
    The reset view passes `valid_for` into the email context at send
    time, using a new `describe_duration()` helper (3600 becomes "1 hour").
    The sender is "The ThoughtTronix Store
    <no-reply@thoughttronix.example>", set on the view. The confirm view
    keeps Django's default of no sign-in after reset and redirects to
    sign-in with "Your password has been reset. Sign in with your new
    password."
  - URLs (`accounts/urls.py`): `accounts:password_reset`
    (`password-reset/`), `accounts:password_reset_done`
    (`password-reset/sent/`), and `accounts:password_reset_confirm`
    (`reset/<uidb64>/<token>/`).
  - Templates: a "Forgot password?" link on `accounts/login.html`; new
    `password_reset.html`, `password_reset_done.html` (the neutral wording
    plus the address and spam-folder reminder), and
    `password_reset_confirm.html` (password requirements from the help
    text, and an invalid-link state with a "Send me a new link" button).
    The branded plain-text email lives in `accounts/email/`: the subject
    "Reset your ThoughtTronix password", the username greeting, the link
    from the namespaced confirm route, the validity period, and the
    ignore notice.
  - Tests: new `accounts/test_password_reset.py` (33 tests) covers the
    sign-in link, identical responses for matching and unknown emails,
    the neutral page, exactly one email for a match in any
    capitalization, no email for blank-email, inactive, and
    unusable-password accounts, the email's content, expiry wording that
    follows the setting, a username that isn't HTML-escaped, the console
    line-length guard, `describe_duration`, the requirements text,
    validator enforcement, a successful reset with no sign-in, signing in
    with the new password, earlier sessions signed out, used, tampered,
    unknown-user, and expired links (the token clock is moved forward),
    and the namespaced routes.
  - Repeated greeting (prompt 3): the agent could not reproduce it.
    Against the live database, a reset request for `tester1@tester.com`
    sent exactly one email with one "Hello". The template has one
    greeting and no loop, and only one account matches that email. The
    agent's best explanation was that the terminal was showing eight
    separate emails, one per request. It changed no feature code. It
    added two regression tests: `test_email_greets_the_user_exactly_once`
    (one email, "Hello tester1," once) and
    `test_each_request_sends_its_own_single_greeting_email` (three
    requests, three emails, one greeting each). The suite passed with 495
    tests.
  - Browser retest (user): after the dev server was restarted, the
    repeated greeting did not recur and the regression tests passed.
    Phase 4 approved.
  - Final end-to-end browser review (user), using a newly registered
    customer, `tester1`: email collection and persistence, password
    change, forgotten-password reset through the console email, password
    validation, session invalidation, signing in with the new password,
    rejection of a reused reset link, navigation from the invalid-link
    page back to the reset form, and rejection of a modified,
    previously used token. Separate tampering and expiry are covered by
    the automated tests.
  - Comprehensive implementation review (prompt 4, read-only): all 34
    user stories and every Phase 1–4 acceptance criterion were mapped to
    code and tests, with no requirements missing. A search found no use
    of Django's un-namespaced auth routes. The review listed the
    additions beyond the PRD: the "Add email" hub label, the sender's
    display name, `describe_duration`, the ASCII and 78-character email
    lines, autoescape off in the email, the "Try another email" link, and
    the greeting regression tests. Open items were housekeeping only:
    unchecked plan boxes, the deferred cleanup, log, and commit, the
    admin's stock "Add user" form not asking for an email (not
    required), and no direct test of the timeout's default. The review
    also listed every file and line that uses Django's built-in auth and
    password components. Approved by the user in prompt 5.
  - Plan: all 53 acceptance-criteria boxes in
    `plans/account-security.md` changed from `[ ]` to `[x]`. The diff
    touched only those 53 lines, and no requirement text changed.
  - Database cleanup: the agent backed up the live DB to the session
    scratchpad and diffed every table, row by row, against
    `HEAD:db.sqlite3`. Only two differences existed: the `tester1` account
    (user 14) and one browser session. The other 18 tables were
    identical, so nothing else (orders, carts, addresses, groups,
    permissions, admin log) referenced `tester1`. `sqlite_sequence` also
    differed (14 against the snapshot's 13). Inside one transaction, with
    foreign-key checks on, it deleted the session and `tester1` and reset
    the sequence to 13. Afterwards all 20 tables and `sqlite_sequence`
    matched the snapshot. Integrity check: ok. Foreign-key check: no
    violations. Through Django: 12 users, 35 products, 6 categories, 12
    tags, 56 orders, 4 coupons, and 2 addresses. `admin`, `employee`, and
    `customer` all authenticate with their seeded passwords, and the
    `0003_user_email_unique_ci` migration is still applied. Seed was not
    run.
  - Final checks: `uv run ruff format` left 65 files unchanged,
    `uv run ruff check .` passed, and `uv run pytest` passed 495 tests.
    `manage.py check` reported no issues.
  - Log: this entry added to `PROMPTS.md`.
- **Deviations:** the user asked one follow-up question (prompt 2). The
  walkthrough used the seeded `customer` account. For both the browser
  review and the final review, the user registered a new customer,
  `tester1`, instead, which also exercised signup, email change, and
  password change end to end. Because `customer` was never changed, no
  password restore was needed, unlike Phase 3. For the repeated
  greeting, the user asked for a fix. The agent found no defect to fix,
  added the requested regression tests without changing the email code,
  and asked for the raw console block if the problem came back. The user
  resolved it by restarting the dev server. The user tested expiry and
  independent tampering through the automated tests rather than in the
  browser, which skipped the walkthrough's optional `.env` timeout step.
- **Sideways:**
  - The cause of the repeated greeting was never confirmed. It did not
    recur after a server restart, and the code cannot produce it.
  - While checking the console output, the agent found that Python's
    mail library encodes the body as quoted-printable, with `=` soft
    line breaks, whenever a line is longer than 78 characters. Its first
    fix, replacing an em dash with ASCII, did not help. Wrapping the
    email text did, and a test now guards it. The reset link itself is
    about 80 characters on `localhost:8000`, so the console still splits
    it. The walkthrough told the user to delete the `=` and join the
    lines.
  - The first full test run hit the two-minute tool timeout and moved to
    the background. It passed 492 tests but failed `ruff format --check`
    on two new files, which were then formatted.
  - `db.sqlite3` still shows as modified in `git status` because
    SQLite rewrote pages, even though every row matches the snapshot.

## 2026-12-09 — Account Security Center: Phase 3, change password

One Claude Code session on Dec 9, 2026. Prompts are quoted word for word,
with paragraph breaks joined. The session built Phase 3 of
`plans/account-security.md`, walked through manual browser verification,
and cleaned the browser-test changes out of the tracked `db.sqlite3`.
Nothing was committed, and Phase 4 was not started.

### Prompts
1. "@prd/account-security.md @plans/account-security.md Do Phase 3."
2. "How can I manually verify this phase in the browser?"
3. "I completed manual browser verification for Phase 3. All checks
   passed, including signed-out access restrictions, password
   requirements, incorrect current password rejection, password
   validation errors, mismatched password confirmation, successful
   password change, preservation of the current session, invalidation of
   the other session, rejection of the old password, and successful
   sign-in with the new password. Phase 3 is approved. Safely restore the
   customer's original password hash from the committed database snapshot
   and clean up all browser-test database changes. Verify that all
   original data is preserved. Do not run seed. Append a session log to
   PROMPTS.md at the repo root, under today's date, newest entry at the
   top. Record every prompt I gave you this session, in order, including
   any corrections. End the entry with a short summary: the outcome, any
   places where I deviated from a recommended answer or asked follow-up
   questions, and anything that went sideways. Do not commit anything or
   begin Phase 4 yet."

### Summary
- **Outcome:**
  - Form (`accounts/forms.py`): new `StyledPasswordChangeForm`, a thin
    subclass of Django's `PasswordChangeForm` that only adds the DaisyUI
    `input w-full` class to each widget.
  - View (`accounts/views.py`): new `PasswordChangeView`, a subclass of
    Django's `PasswordChangeView` with `SuccessMessageMixin`. Its
    `success_url` is `accounts:security` and its message is "Your password
    has been changed.", so Django's un-namespaced "password change done"
    page is never used. Django's own code requires sign-in, acts on
    `request.user`, keeps the current session (`update_session_auth_hash`),
    and invalidates every other session.
  - URL (`accounts/urls.py`): `accounts:security_password`
    (`security/password/`), with no identifier.
  - Templates: the hub (`accounts/security.html`) gains a Change password
    button beside Change email. New `accounts/security_password.html`, a
    card form matching signup that renders each field's help text, so the
    validator-generated password requirements appear on the page.
  - Tests: new `accounts/test_password_change.py` (18 tests) covers
    sign-in redirects for anonymous GET and POST, customer, staff, and
    superuser each changing their own password, the URL taking no
    identifier, changes acting only on the signed-in user, the hub link,
    the requirements text, a wrong current password, the too-short,
    too-common, and all-numeric validators, a mismatched confirmation, the
    redirect and message, the current session staying signed in, a second
    session being signed out, and signing in with the new password but not
    the old one. Full suite: 462 passed. `ruff check` and
    `ruff format --check` clean.
  - Manual verification (user): all checks passed, as listed in prompt 3.
    Phase 3 approved.
  - Database cleanup: the agent backed up the live DB to the session
    scratchpad and diffed every table, row by row, against
    `HEAD:db.sqlite3`. Only two differences existed: the `customer` row's
    password hash and `last_login`, and one browser session (the snapshot
    has none). Inside one transaction it copied the snapshot's password
    hash and `last_login` back onto `customer` and deleted the session.
    A second diff showed every table identical to the committed snapshot.
    Integrity check: ok. `manage.py check`: no issues. `customer` /
    `customer123` authenticates again. All 12 accounts, 35 products, and
    56 orders are intact. A final diff after the sign-in check was still
    identical. Seed was not run.
  - Log: this entry added to `PROMPTS.md`.
- **Deviations:** the user asked one follow-up question (prompt 2). For
  restoring the password, the walkthrough recommended a `manage.py shell`
  command calling `set_password("customer123")`. The user chose instead to
  restore the original hash from the committed snapshot. That leaves the
  row byte-for-byte identical to the snapshot, which `set_password` would
  not do because it generates a new salt. The diff showed no changes to the
  `employee` or `admin` accounts, so the walkthrough's optional other-role
  step left nothing to clean up.
- **Sideways:** no failures in the build, tests, or cleanup. While writing
  the walkthrough, the agent noticed that the seeded passwords
  (`customer123` and similar) fail Django's username-similarity validator.
  That means a user can't change a password back to them through the new
  form, so the walkthrough warned about this and gave a restore path.
  `db.sqlite3` still shows as modified in `git status` because SQLite
  rewrote pages, even though every row matches the snapshot.

## 2026-12-09 — Account Security Center: Phase 2, Security Center hub and email change

One Claude Code session on Dec 9, 2026. Prompts are quoted word for word,
with paragraph breaks joined. The session built Phase 2 of
`plans/account-security.md`, walked through manual browser verification,
and cleaned the browser-test changes out of the tracked `db.sqlite3`.
Nothing was committed, and Phase 3 was not started.

### Prompts
1. "@prd/account-security.md @plans/account-security.md Do Phase 2."
2. "How can I manually verify this phase in the browser?"
3. "I completed manual browser verification for Phase 2. All checks
   passed, including signed-out access restrictions, Security Center
   navigation, incorrect password rejection, required email validation,
   duplicate email rejection, saving an existing email with different
   capitalization, successful email changes, preservation of other
   signed-in sessions, the missing-email warning, adding an email, and
   administrator access. Phase 2 is approved. The original customer and
   employee email addresses have been restored. Safely clean up temporary
   browser sessions and test-related database changes while preserving all
   existing data. Do not run seed. Append a session log to PROMPTS.md at
   the repo root, under today's date, newest entry at the top. Record every
   prompt I gave you this session, in order, including any corrections. End
   the entry with a short summary: the outcome, any places where I deviated
   from a recommended answer or asked follow-up questions, and anything
   that went sideways. Do not commit anything or begin Phase 3 yet."

### Summary
- **Outcome:**
  - Form (`accounts/forms.py`): new `EmailChangeForm`, a `ModelForm` on
    `User` with a required `email` and a `current_password`. It applies
    signup's normalize-and-reject-duplicates rule, excluding the user's
    own account, so re-saving the current email in any capitalization is
    allowed. It checks the password with `check_password` and shows
    "Your current password was entered incorrectly." on a mismatch.
  - Views (`accounts/views.py`): `SecurityHubView` (login-required
    `TemplateView`) and `EmailChangeView` (login-required `UpdateView` with
    `SuccessMessageMixin`, redirecting to the hub with "Your email address
    has been updated."). `get_object()` always loads the signed-in user
    fresh from the database, never from the URL. The fresh copy means a
    rejected form can't leave unsaved edits on `request.user`. The session
    is not touched.
  - URLs (`accounts/urls.py`): `accounts:security` (`security/`) and
    `accounts:security_email` (`security/email/`). Neither takes an
    identifier.
  - Templates: new `accounts/security.html` (username, email or "None on
    file", a warning alert when no email is on file, and a Change
    email / Add email button) and `accounts/security_email.html` (card
    form, same error rendering as signup). `base.html` gains a Security
    button after Addresses for signed-in users. Phase 3's Change password
    button was not added, so the hub shows no placeholder controls.
  - Tests: new `accounts/test_security.py` covers sign-in redirects for
    anonymous users, access for customer, staff, and superuser, the
    URLs taking no identifier, the navbar for signed-in users and
    visitors, the hub's email display and no-email warning, a prefilled
    form, successful change with trim and lowercase, redirect and message,
    adding a first email, wrong and missing current password, a required
    email, another account's email rejected in any capitalization, own
    email accepted in any capitalization, changes acting only on the
    signed-in user, and a second session staying signed in. Full suite:
    444 passed. `ruff check` and `ruff format --check` clean.
  - Manual verification (user): all checks passed, as listed in prompt 3.
    Phase 2 approved. The user restored the original customer and
    employee emails themselves.
  - Database cleanup: the agent backed up the live DB to the session
    scratchpad and diffed every table against `HEAD:db.sqlite3`. The only
    differences came from the browser checks. Inside one transaction it
    deleted the two browser sessions (the snapshot has none) and the one
    admin log entry for clearing the employee's email (also resetting
    that table's autoincrement counter to the snapshot's value). It also
    restored the snapshot's `last_login` values on `admin`, `employee`, and
    `customer`. A row-by-row diff afterward showed every table identical to
    the committed snapshot. Integrity check: ok. `manage.py check`: no
    issues. Products, orders, addresses, coupons, and all 12 accounts are
    intact. Seed was not run.
  - Log: this entry added to `PROMPTS.md`.
- **Deviations:** none. The user asked one follow-up question (prompt 2)
  and followed the verification walkthrough. Unlike Phase 1, the cleanup
  also restored the browser-test `last_login` timestamps, because the
  prompt asked for all test-related database changes to be cleaned up.
- **Sideways:** no failures in the build or tests. The cleanup diff turned
  up one change the user hadn't mentioned. The verification walkthrough
  had the user clear the employee's email through the Django admin, and
  re-saving that form also stripped the microseconds from the employee's
  `date_joined` (`23:26:15.548671` became `23:26:15`). The agent restored
  the original value. `db.sqlite3` still shows as modified in `git status`
  because SQLite rewrote pages, even though every row matches the
  snapshot.

## 2026-12-09 — Account Security Center: Phase 1, email at signup

One Claude Code session on Dec 9, 2026. Prompts are quoted word for word,
with paragraph breaks joined. The session built Phase 1 of
`plans/account-security.md`, walked through manual browser verification,
and cleaned the test data out of the tracked `db.sqlite3`. Nothing was
committed.

### Prompts
1. "@prd/account-security.md @plans/account-security.md Do Phase 1."
2. "How can I manually verify this phase in the browser?"
3. "I completed the manual browser verification for Phase 1. All checks
   performed passed. I created tester1 with tester1@tester.com, verified
   required email validation, visible password requirements, successful
   signup and login, lowercase email normalization through Django Admin,
   duplicate email rejection through both admin and signup, successful login
   after clearing tester1's email, and preservation of the existing
   customer's six orders. Phase 1 is approved. Before committing, help me
   safely clean up the temporary test data and handle the tracked
   db.sqlite3 without losing existing products, images, accounts, or
   orders. Do not run seed or begin Phase 2. Append a session log to
   PROMPTS.md at the repo root, under today's date, newest entry at the
   top. Record every prompt I gave you this session, in order, including
   any corrections. End the entry with a short summary: the outcome, any
   places where I deviated from a recommended answer or asked follow-up
   questions, and anything that went sideways. Do not commit anything yet."

### Summary
- **Outcome:**
  - Model (`accounts/models.py`): a `normalize_email()` helper, plus
    `User.save()` now trims and lowercases the email. A case-insensitive
    `UniqueConstraint(Lower("email"))`, named `unique_user_email_ci`,
    applies only to non-blank emails. Its violation message is "An account
    with this email already exists." `Meta` inherits from
    `AbstractUser.Meta` so the model's existing options don't change.
  - Migration: `accounts/migrations/0003_user_email_unique_ci.py`, which
    only adds the constraint.
  - Form (`accounts/forms.py`): `SignupForm` gains a required `email`
    between username and password, and a `clean_email` that normalizes it
    and rejects case-insensitive duplicates with the friendly message.
  - Templates: no change. `signup.html` already renders field help text,
    so the validator-generated password requirements were already shown.
  - Admin: no code change. Model validation of the constraint gives the
    friendly duplicate message, and `save()` lowercases.
  - Tests: the two existing signup tests in `accounts/tests.py` now post
    an email. The new `accounts/test_email.py` (15 tests) covers
    normalization, the constraint (including via bulk update), multiple
    blank emails, the friendly validation message, sign-in without an
    email, the admin path (real POSTs), and signup's required, duplicate,
    lowercase, and password-requirements behavior. Full suite: 417 passed.
    `ruff check` clean.
  - Migration check: the agent applied 0003 to a scratch copy of the
    committed snapshot first (clean, all 12 users unchanged), leaving the
    real `db.sqlite3` for the user to migrate. The user then ran
    `migrate` for the browser check.
  - Manual verification (user): all checks passed, as listed in prompt 3.
    Phase 1 approved.
  - Database cleanup: before any change, the agent backed up the live DB
    and diffed every table against `HEAD:db.sqlite3`. Inside one
    transaction it deleted `tester1` (no orders, addresses, or carts), the
    two admin log entries for tester1's email edits, and one leftover
    browser session (the snapshot has none). A row-by-row diff afterward
    showed the DB matching the snapshot except for the 0003 migration row,
    the new unique index, and `last_login` timestamps on `admin` and
    `customer` from the browser test, which were left as they were.
    Integrity check: ok. Products (35, 13 with images), orders (56),
    order items, coupons, addresses, and all 12 seeded accounts are
    intact. `media/` is unchanged. Seed was not run.
  - Log: this entry added to `PROMPTS.md`.
- **Deviations:**
  - Prompt 2 was a follow-up question. The agent's walkthrough suggested
    `New@Example.COM` as the signup email. The user signed up with
    `tester1@tester.com` and checked lowercasing through the admin.
  - The walkthrough also suggested blanking the `employee` email to show
    that several blank emails can coexist. The user instead cleared
    tester1's email and confirmed sign-in still worked. Multiple blank
    emails are still covered by an automated test, and `employee` kept its
    seeded email.
  - The walkthrough offered `git checkout db.sqlite3` or `seed` as ways to
    reset afterward. The user ruled out `seed` and asked for a targeted
    cleanup instead. That keeps the snapshot migrated to match the new
    code, rather than reverting it to a pre-0003 database.
- **Sideways:**
  - The full test run hit the 2-minute foreground timeout and moved to
    the background. The agent then tried to watch it with the Monitor
    tool without loading its schema first, and the call failed. It waited
    for the completion notification instead, and the suite passed.
  - `ruff format` reformatted `accounts/test_email.py` once. There were
    no lint errors.
  - No code corrections were needed after review.

## 2026-12-08 — Account Security Center: `/prd-to-plan` implementation plan

One Claude Code session on Dec 8, 2026, started after `/clear`. Prompts are
quoted word for word, with paragraph breaks and list items joined. The
session turned `prd/account-security.md` into `plans/account-security.md`.
No code, and no commits.

### Prompts
1. "/prd-to-plan @prd/account-security.md"
2. "I think the proposed seven phases are too fine-grained in some places and
   do not consistently deliver complete working vertical slices. Please
   revise the breakdown into four phases: 1. Merge phases 1 and 2: email
   normalization, database uniqueness, and required email at signup,
   including visible password requirements. 2. Merge phases 3 and 4: the
   Security Center hub, navbar navigation, and fully functional email
   management. 3. Keep password change as its own phase. Add the Change
   password button to the hub during this phase rather than introducing a
   nonfunctional placeholder in Phase 2. 4. Merge phases 6 and 7: the
   complete password reset flow, from requesting the reset email through
   successfully signing in with the new password. Every phase should deliver
   independently working, browser-verifiable functionality with no broken
   links or nonfunctional placeholders. Preserve all 34 user stories and the
   agreed PRD requirements. Include clear acceptance criteria for each phase.
   I approve this revised four-phase breakdown. Save the final plan to
   plans/account-security.md using the prd-to-plan skill's required format.
   Do not begin implementation or commit anything yet."
3. "Display the complete contents of plans/account-security.md for final
   review. Do not modify any files, commit anything, or begin
   implementation."
4. "Append a session log to PROMPTS.md at the repo root, under today's date,
   newest entry at the top. Record every prompt I gave you this session, in
   order, including any corrections. End the entry with a short summary: the
   outcome, any places where I deviated from a recommended answer or asked
   follow-up questions, and anything that went sideways."

### Summary
- **Outcome:**
  - Before drafting, the agent read the accounts app (model, forms, views,
    URLs, admin), the settings (environs, `AUTH_PASSWORD_VALIDATORS`, console
    email backend), the navbar's Addresses button, the `conftest.py`
    fixtures, and `plans/coupons.md` for this repo's plan conventions.
  - Proposed seven phases: (1) email normalization and constraint, (2)
    signup email, (3) Security Center hub, (4) change email, (5) change
    password, (6) reset request and email, (7) reset confirm.
  - Final plan: four phases saved to `plans/account-security.md` in the
    skill's template. (1) Email at Signup, (2) Security Center Hub and Email
    Management, (3) Change Password, which adds its hub button, and (4) the
    full reset flow. Every phase has a browser check and acceptance criteria
    ending in its tests. All 34 user stories are assigned. Stories 28 and 29
    appear in Phases 2 and 3. The header records the shared decisions: URL
    names, Django built-ins first, email rules, the `PASSWORD_RESET_TIMEOUT`
    setting, access rules, and testing. The plan was shown in full for
    review. Not committed. No code.
- **Deviations:**
  - The user overrode the seven-phase breakdown and chose four phases. The
    agent had named 1+2 and 6+7 as the likely merges and recommended keeping
    6 and 7 apart. The user made both merges and also merged the hub with
    change email (3+4).
  - The user added a rule: no placeholders and no broken links in any
    phase. So the Change password button moved into Phase 3.
  - No follow-up questions were needed after the user approved the revised
    breakdown in prompt 2.
- **Sideways:**
  - The seven-phase proposal broke the skill's own rule that every slice is
    complete and demoable. Phase 3 shipped the hub with placeholder buttons,
    and Phase 6 sent an email whose link pointed at a route built only in
    Phase 7. The agent flagged the second problem and offered the 6+7 merge,
    but still recommended against it. It did not flag the placeholder
    buttons. The user caught both in prompt 2.
  - `PROMPTS.md` already had the previous session's entry uncommitted. This
    entry was added above it without changing it.

## 2026-12-08 — Account Security Center: `/grill-me` design interview and PRD

One Claude Code session on Dec 8, 2026, started after `/clear`. Prompts are
quoted word for word, with paragraph breaks and list items joined. Prompts
2–13 answer the `/grill-me` interview; the question each one answered is
noted in brackets. Prompts 14–16 produce and revise the PRD. No
implementation plan, no code, and no commits.

### Prompts
1. "/grill-me I want to create an Account Security Center for ThoughtTronix.
   Currently, customers can create an account, sign in, and sign out, but
   they have limited options for managing their account security. I want
   customers to be able to: - Provide their email address when creating an
   account. - Change their password while signed in. - Reset their forgotten
   password through email. I'm open to recommendations for additional
   security features if they would be beneficial, but I want to keep the
   scope manageable. Interview me to establish the requirements and design
   decisions. Explore the existing codebase as needed. Do not create the PRD,
   implementation plan, or implement anything yet."
2. [Q1, required and unique email] "A. Email should be required when
   creating a new account and unique to each account. Email uniqueness should
   be case-insensitive so that capitalization cannot be used to register
   duplicate email addresses. Existing accounts and their purchase history
   should be preserved."
3. [Q2, where uniqueness is enforced and legacy blank emails] "A. Enforce
   case-insensitive email uniqueness through both database constraints and
   form validation, with a friendly validation message for duplicate emails.
   Allow existing accounts with blank emails to remain unchanged and preserve
   their purchase history. Store email addresses in lowercase for
   consistency. Do not generate placeholder email addresses."
4. [Q3, changing email while signed in] "A. Allow signed-in customers to add
   or change their email address through the Account Security Center.
   Require confirmation of their current password before saving the change
   and apply the same email validation, lowercase formatting, and uniqueness
   rules used at signup. Keep email verification links and security
   notification emails out of scope for this release."
5. [Q4, sessions after a password change] "A. Keep the customer signed in on
   their current browser after a successful password change and invalidate
   their other existing sessions. Require the current password and use
   Django's existing password validation rules. Display a success message
   after the password is changed. Changing an email address should not
   invalidate existing sessions. Use Django's built-in authentication and
   password management functionality wherever possible rather than
   introducing custom security logic."
6. [Q5, account enumeration on the reset form] "A. Display the same neutral
   confirmation message regardless of whether the email address matches an
   account. Include a helpful reminder to check the email address entered and
   the spam folder if a reset email is not received. Use Django's built-in
   password reset behavior, including its handling of inactive accounts and
   accounts without usable passwords."
7. [Q6, reset link lifetime] "C. Set the password reset timeout to one hour
   by default and allow it to be configured through the .env file, following
   the project's existing settings conventions. Continue using Django's
   built-in single-use reset tokens. Expired or invalid links should allow
   customers to request a new reset link."
8. [Q7, after a successful reset] "A. After successfully resetting their
   password, customers should be redirected to the sign-in page with a
   success message instructing them to sign in using their new password. Do
   not automatically sign them in. All previous authenticated sessions should
   become invalid through Django's built-in behavior. Use the project's
   existing messaging conventions rather than creating an unnecessary
   separate confirmation page."
9. [Q8, Security Center layout] "A. Create a dedicated Account Security
   Center hub with separate pages for changing the email address and changing
   the password. The hub should display the customer's username and current
   email address. If no email is on file, display a helpful warning
   explaining that adding an email enables password recovery. Include
   buttons for changing the email and password. After a successful change,
   return the customer to the hub with a success message. Add a Security
   button next to Addresses in the navbar for signed-in customers. Maintain
   the existing ThoughtTronix styling and design conventions. Leave the
   password last-changed date out of scope to avoid unnecessary database
   changes. ." (The prompt ended with a stray "." on its own line.)
10. [Q9, staff and admin access] "A. Allow all authenticated users, including
    customers, employees, and administrators, to access the Account Security
    Center and manage their own email address and password. Password recovery
    should also be available to all eligible accounts through Django's
    built-in password reset functionality. Users should only be able to
    manage their own account through the Security Center. Existing roles,
    permissions, and back-office access restrictions should remain
    unchanged. Staff-specific password recovery policies are out of scope for
    this release."
11. [Q10, reset email format] "B. Use a branded plain-text password reset
    email. The subject should be "Reset your ThoughtTronix password." The
    email should include: - A personalized greeting using the account's
    username. - A password reset link. - The expiration period based on the
    configured timeout setting rather than a hard-coded value. - A message
    explaining that if the customer did not request a password reset, they
    can safely ignore the email and their password remains unchanged. Keep
    Django's existing console email backend for development and homework
    verification. HTML emails and production email delivery are out of scope
    for this release."
12. [Q11, extra security features] "A. Display password requirements on the
    signup, password change, and password reset forms using Django's existing
    password validators. The displayed requirements should remain consistent
    with the configured validation rules. Keep password visibility toggles,
    sign-in attempt throttling, and a separate "sign out all other devices"
    feature out of scope for this release. Throttling can be documented as a
    potential future enhancement, not a current requirement. I am satisfied
    with the agreed feature scope and do not want to introduce additional
    security features."
13. [Q12, where lowercasing happens] "A. Normalize email addresses at the
    model level by trimming whitespace and converting them to lowercase
    during normal saves. Apply the same normalization during signup and
    email-change form validation to provide friendly duplicate email errors.
    Maintain the case-insensitive database uniqueness constraint for
    non-blank email addresses. Preserve existing accounts and purchase
    history. I am satisfied with our design decisions and consider the design
    interview complete. Please confirm our agreed scope without creating the
    PRD, implementation plan, or modifying any files yet."
14. "/to-prd"
15. "Rename prd/account-security-center.md to prd/account-security.md to
    match the homework's required filename. Display the complete PRD so I can
    review it against our agreed design decisions. Do not change its
    contents, create an implementation plan, commit anything, or begin
    implementation yet."
16. "I have reviewed the PRD against our design interview and the five review
    questions from the lesson. The agreed functionality, user stories, and
    scope are accurately represented. Please make the following minor
    corrections: - Remove the vague sentence about setting a section-style
    context entry only if useful. - Remove unnecessary specific file path
    references from the PRD to follow the to-prd skill instructions, while
    preserving the underlying implementation decisions. - Check the
    reset-confirm testing entry in Further Notes for duplicated or malformed
    text and correct it if present in the actual file. - Clarify that email
    normalization applies to normal model saves, consistent with the
    documented bulk-update limitation. Keep the additional out-of-scope
    exclusions concerning username changes, email-based sign-in, and
    automatic sign-in after signup. The email subject without a final period
    is also acceptable. Keep the Account Security Center title and the
    filename prd/account-security.md. Do not expand the feature scope, create
    an implementation plan, commit anything, or begin implementation. Confirm
    the corrections when finished."
17. "Append a session log to PROMPTS.md at the repo root, under today's date,
    newest entry at the top. Record every prompt I gave you this session, in
    order, including any corrections. End the entry with a short summary: the
    outcome, any places where I deviated from a recommended answer or asked
    follow-up questions, and anything that went sideways."

### Summary
- **Outcome:**
  - Design (`/grill-me`, prompts 1–13): 12 one-at-a-time questions, each
    with options and a recommendation. Before asking, the agent read the
    accounts app, settings, navbar, seed users and admin. It found that
    signup used the stock `UserCreationForm` with no email, that
    `AbstractUser.email` was optional and not unique, that the console email
    backend was already configured, and that seeded emails were already
    lowercase and unique.
  - The design: email required at signup, unique ignoring case, enforced
    by the form and by a conditional database constraint that exempts blank
    emails, and trimmed and lowercased on normal model saves. A Security
    Center hub with separate change-email (current password required) and
    change-password pages, open to every signed-in user for their own
    account only. Django's built-in password change and reset views
    throughout: a neutral reset confirmation, single-use links that expire
    after one hour by default (set in `.env`), no automatic sign-in after
    reset, and a branded plain-text email. Password requirements shown from
    the configured validators. Throttling recorded as a recommended next
    release.
  - PRD (prompts 14–16): written to `prd/account-security-center.md`,
    renamed to `prd/account-security.md`, shown in full for review, then
    lightly corrected. Not committed. No plan or code.
- **Deviations:**
  - Every recommended option was chosen (A, A, A, A, A, C, A, A, A, B, A, A).
    No follow-up questions were asked during the interview.
  - Q3: the agent mentioned a later question on security notification emails
    and Option C (email verification) as a possible later addition. The user
    ruled both out of scope instead, so that question was never asked.
  - The user added requirements beyond the options:
    - Use Django built-ins wherever possible, with no custom security logic
      (Q4). This became the PRD's guiding principle.
    - Expired or invalid links offer a new reset link (Q6).
    - Users manage only their own account (Q9).
    - The exact contents of the reset email (Q10).
    - Displayed password requirements must stay consistent with the
      validators (Q11).
  - PRD review (prompt 16): the user kept the out-of-scope items the agent
    had added on its own, the Account Security Center title, and the subject
    line without a final period. The user asked for the vague `section`
    sentence and the file path references to be removed (both flagged by the
    agent), a check of the reset-confirm test entry, and a clearer "normal
    model saves" statement.
- **Sideways:**
  - The first PRD draft included file paths (`.env.example`, `conftest.py`,
    `User.save()`) even though the to-prd template says not to. The agent
    noted this when delivering the draft, and the user had them removed in
    prompt 16.
  - The first draft also contained a sentence that committed to nothing (the
    hub setting a `section`-style context entry "only if useful"). The agent
    flagged it during review, and it was removed.
  - The PRD was first saved under a filename that didn't match the
    homework's requirement, so prompt 15 renamed it.
  - The first draft stated "emails are always stored in lowercase" in the
    Solution, which overstated the guarantee given the documented bulk-update
    gap. Prompt 16 corrected it to normal saves.
  - The reset-confirm test entry the user asked about in prompt 16 turned
    out to be clean in the file. No change was needed.

## 2026-12-08 — Product images: implementation, import, verification, commit, and reflection

One Claude Code session on Dec 8, 2026, started after `/clear` from the
`HANDOFF.md` written at the end of the design interview (same transcript,
`1fd5a0cf-260b-4764-b99e-aa393069ce91`). Prompts are quoted word for word,
with paragraph breaks, list items, and code lines joined; the two HTML
`<form>` tags in prompts 11–12 are wrapped in backticks so they display.
Prompts 6–12 cover the Homework 5 reflection: code lookups, two accidental
edits, and adding the user's own answers to `REFLECTION.md`.

### Prompts
1. "@HANDOFF.md Implement this feature"
2. "Apply the database migration and run the import_product_images command
   using the existing product-images folder. Do not run seed or reset the
   database. Confirm that all 12 mapped product images were successfully
   imported. Delete the temporary HANDOFF.md now that implementation is
   complete. Provide me with a manual browser verification plan for the
   product image feature, including how to start the development server. Do
   not commit, push, or make any additional enhancements yet."
3. "Manual browser verification is complete. I verified the catalog, product
   detail pages, portrait and landscape images, category placeholders, and
   the back-office image upload form. I also attempted to upload a 300 × 300
   pixel image and confirmed that the application rejected it with a clear
   error message while retaining the original product image. Commit and push
   the completed product image feature with the commit message "Add product
   image feature". Do not include PROMPTS.md, REFLECTION.md, db.sqlite3,
   media/, product-images/, or HANDOFF.md in this commit. The documentation
   and grading snapshot will be committed separately as required by the
   assignment. Do not run seed or make additional changes. Confirm the commit
   hash and successful push."
4. "Read the standard session logging prompt in the header of PROMPTS.md and
   follow it to record our product images implementation session. Include
   the implementation, 404 passing tests, database migration, successful
   import of all 12 provided product images, manual browser verification,
   rejection of the 300 × 300 pixel test image, and successful feature commit
   and push. Also record that I manually created a new product named EchoPaw
   through the back office, uploaded an AI-generated image, and verified that
   it displays correctly in both the catalog and product detail page. Do not
   commit, push, run seed, or modify any application code. Confirm when the
   session log is complete."
5. "Add the following AI image generation information to the Product Images
   implementation session entry in PROMPTS.md. **AI Image Generation —
   EchoPaw** Tool used: ChatGPT Image Generation Purpose: Generate a product
   image for EchoPaw, my newly invented ThoughtTronix product. **Image
   generation prompt:** Create a photorealistic futuristic product
   advertisement for EchoPaw, an advanced smart dog collar that translates
   canine vocalizations and emotional signals into human language. Feature a
   dog wearing a sleek black technological collar with subtle glowing sensors.
   The dog should look happy, alert, expressive, and looking at its human
   owner who is using a cellular futuristic device to retrieve the message the
   dog is relaying to them. Set the dog and its human in a futuristic home
   with cinematic lighting and a softly blurred background. Keep the entire
   collar clearly visible. Use premium commercial photography, realistic
   details, and a dark science-fiction aesthetic. Portrait 4:5 composition. No
   text, lettering, logos, or watermarks. **Image revision prompts (if
   applicable):** Create a photorealistic futuristic product advertisement for
   EchoPaw, an advanced smart dog collar that translates canine vocalizations
   and emotional signals into human language. Feature a dog wearing a sleek
   black technological collar with subtle glowing sensors. The dog should look
   happy, alert, expressive, and looking at its human owner who is using a 
   device to receive the message the dog is relaying to them. Include the
   message the human is receiving from the dog. Set the dog and its human in a
   futuristic home with cinematic lighting and a softly blurred background.
   Keep the entire collar clearly visible. Use premium commercial photography,
   realistic details, and a dark science-fiction aesthetic. Portrait 4:5
   composition. No text, lettering, logos, or watermarks. Preserve my exact
   prompt wording. Do not modify previous session logs, commit, or push
   anything yet."
6. "Yes, add my previous request as prompt 5 in the implementation session
   log. Remove the duplicate AI Image Generation heading while preserving the
   exact wording of both image generation prompts. Next, I am working on
   Question 2 of my Homework 5 reflection. Locate the following in the current
   implementation: 1. The ImageField added to the Product model. Provide the
   exact code, filename, line numbers, and the definition of any constant used
   for upload_to. 2. The opening form tag used to upload a product image
   through the back office. Provide the exact code, filename, and line number.
   Explain in beginner-friendly terms what upload_to does and why
   enctype="multipart/form-data" is necessary. Do not write my reflection for
   me. Do not modify any files other than the requested PROMPTS.md update. Do
   not commit, push, or run seed."
7. "I accidentally changed the indentation of the ImageField in
   products/models.py while reviewing the code. I have corrected it and saved
   the file. Verify that products/models.py matches the previously committed
   version and that PROMPTS.md is the only modified file in the repository. Do
   not modify any files, commit, push, or run seed. Report the results."
8. "I accidentally deleted the contents of
   templates/products/manage_product_form.html while reviewing the code for my
   reflection. Restore only templates/products/manage_product_form.html from
   the current HEAD commit. Verify that the restored file matches the
   committed version and that PROMPTS.md is the only modified file in the
   repository. Do not modify any other files, commit, push, run seed, or
   change the database or media files."
9. "I am working on Question 3 of my Homework 5 reflection. Follow the actual
   uploaded image for my invented product, EchoPaw, through the application.
   Provide the following: 1. The exact file path where the EchoPaw image is
   stored on disk. Confirm that the file exists. 2. The exact value stored in
   the database for EchoPaw's image. 3. The exact URL the browser requests to
   display the image. For each of these, identify the Django field or setting
   that determines it, including the filename, line number, and relevant code.
   Also locate the code that allows Django to serve uploaded media files while
   running the development server. Provide the exact code, filename, line
   numbers, and a beginner-friendly explanation of how it works. Use the
   actual EchoPaw database record and image file, not hypothetical examples.
   Do not write my reflection for me, modify any files, commit, push, or run
   seed."
10. "Add a new section titled "Product Images" at the top of REFLECTION.md for
    Homework 5. Use my reflection answers provided below. Preserve my wording
    exactly, including the code snippets, file paths, and line numbers. Format
    the answers appropriately using Markdown. Preserve all previous homework
    reflection sections. Do not modify any other files, commit, push, or run
    seed. Here are my reflection answers:"
11. "Question 1: During the /grill-me session, Claude asked how I wanted
    product images to be resized and displayed. I agreed with Claude's
    recommendation to preserve the original aspect ratio and only shrink
    images rather than enlarge them. However, I disagreed with its
    recommendation to crop images in the catalog and display the full image on
    the product detail page. While I understood that cropping would create a
    more uniform appearance, I felt that customers being able to see the
    entire product was more important than filling the entire image frame.
    Instead, I chose to use consistent 4:5 frames with object-contain and a
    neutral background that matched the existing website design. This allowed
    the catalog to maintain a consistent appearance without cutting off or
    distorting product images. During my manual browser verification, I was
    able to confirm that both portrait and landscape images were fully visible
    while maintaining consistent catalog layouts. Question 2: image =
    models.ImageField( upload_to=IMAGE_UPLOAD_DIR, max_length=255, blank=True,
    validators=[validate_product_image], help_text=IMAGE_HELP_TEXT, ) It
    upload_to value tells Django where to store product images within the
    media folder. In the code, IMAGE_UPLOAD_DIR is defined as “products” in
    line 21. Meaning, the uploaded images are stored in the media/products
    folder. `<form method="post" enctype="multipart/form-data" class="mt-2
    space-y-4">` The enctype=”multipart/form-data” line is needed because we
    are submitting an image file with other product information. Without this
    part of the code, the form will not send the actual image contents to the
    server, and Django wouldn’t be able to save the image. Question 3: 1. The
    path where the image file is stored on disk is:
    C:\Users\Randa.2\CIDM3312\thoughttronix-store\media\products\echopaw-a494d9b2.webp
    The MEDIA_ROOT setting, located in config/settings.py, determines where
    uploaded files are stored. In the application, this defaults to the media
    folder in the project. Django combines the location with the relative file
    path stored in the database. 2. The value stored in the database for the
    image is: products\echopaw-a494d9b2.webp The ImageField, located in
    products/models.py, stores the relative path to the image rather than the
    image itself. The IMAGE_UPLOAD_DIR constant determines the subfolder, the
    code name = f"{IMAGE_UPLOAD_DIR}/{self.slug}-{digest}.webp" generates the
    filename using the slug and the WebP file extension. 3. The URL the
    browser requests to display the image is:
    /media/products/exhopaw-a494d9b2.webp The MEDIA_URL setting, located in
    config/settings.py determines the URL prefix for uploaded media files.
    Django combines this with the image path stored in the database to create
    the  URL the browser uses to access the image. In config/urls.py, the code
    urlpatterns += static(settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT) allows Django to serve uploaded media
    files. Connecting the media URL to the folder where the image files are
    stored. The browser requests an image, Django uses this route to locate
    the file and serve it to the browser. This only works when DEBUG is
    enabled and is intended for development."
12. "For Question 2: Question 2: Products/models.py, Lines 91-97 image =
    models.ImageField( upload_to=IMAGE_UPLOAD_DIR, max_length=255, blank=True,
    validators=[validate_product_image], help_text=IMAGE_HELP_TEXT, ) The
    upload_to value tells Django where to store product images within the
    media folder. In the code, IMAGE_UPLOAD_DIR is defined as “products” in
    line 21. Meaning, the uploaded images are stored in the media/products
    folder. Templates/products/manage_product_form.html, Line 13 `<form
    method="post" enctype="multipart/form-data" class="mt-2 space-y-4">` The
    enctype=”multipart/form-data” portion is needed because we are submitting
    an image file with other product information. Without this part of the
    code, the form will not send the actual image contents to the server, and
    Django wouldn’t be able to save the image. For Question 3: • Correct the
    database value to products/echopaw-a494d9b2.webp. • Correct the URL to
    /media/products/echopaw-a494d9b2.webp. • Leave the Windows file path
    unchanged. Preserve all other wording and previous reflection sections. Do
    not rewrite my answers. Confirm that only REFLECTION.md and PROMPTS.md are
    modified. Do not commit, push, or run seed."
13. "Read the standard session logging prompt in the header of PROMPTS.md and
    follow it to finalize the Homework 5 implementation session log. Update
    the existing session entry to include the remaining prompts, reflection
    research, verification, accidental file edits and restorations, and
    reflection updates. Preserve the completed design session log and the
    documented AI image generation tool and prompts for EchoPaw. Ensure the
    log accurately reflects my actual prompts, decisions, outcomes,
    deviations, and any issues encountered. Do not create duplicate session
    entries or modify REFLECTION.md or application files. Do not commit, push,
    or run seed."

### Summary
- **Outcome:**
  - Implementation (prompt 1), following the 18 handoff decisions:
    `uv add pillow` (Pillow 13.0.0); a new helper module `products/images.py`
    (named constants, the verbatim three-line help text,
    `validate_product_image`, `optimize_product_image`, and a form field that
    gives the back office and the admin the same messages and an `accept`
    list of JPEG/PNG/WebP); an optional `Product.image` with the validator
    attached; `Product.save()` validating and optimizing new uploads into
    `products/<slug>-<8-char hash>.webp`, never reprocessing stored images,
    and deleting replaced or cleared files only via `transaction.on_commit`
    and only when no other product references them; a `post_delete` hook for
    product deletes; `display_image_url` / `has_display_image` sharing one
    cached storage check; a shared 4:5 `object-contain` frame partial used by
    the catalog (lazy, async), detail page (eager) and back-office preview;
    `ProductForm` with the image field, multipart form, "Remove image", and a
    "choose it again" notice on any failed submission; the
    `import_product_images <folder>` command with the 12-file mapping;
    `MEDIA_ROOT`/`MEDIA_URL` settings, DEBUG-only media serving, `.gitignore`
    entries, `.env.example`, README and CLAUDE.md updates; an autouse
    temporary-`MEDIA_ROOT` fixture in `conftest.py`; and migration
    `0004_product_image`. `seed` is unchanged.
  - Tests: 55 new tests in `products/test_images.py` (validation, optimization,
    lifecycle, fallback and alt text, back office, admin, import command, all
    with generated images). Full suite **404 passed** (349 before). `ruff
    check` and `ruff format --check` clean. Before importing, the agent also
    ran the 12 real source files through validation and optimization in
    memory: all passed, shrinking 1.7–2.5 MB PNGs to 43–159 KB WebP.
  - Migration and import (prompt 2): `migrate` applied
    `products.0004_product_image` to the existing database without seeding.
    The import reported "12 imported, 0 unchanged, 0 failed"; an independent
    check confirmed 12 products with an existing image file and 12 `.webp`
    files in `media/products/`. The other 22 products keep their
    placeholders. `HANDOFF.md` was deleted, and the agent gave a ten-step
    manual browser verification plan starting with
    `uv run python manage.py tailwind runserver`.
  - Manual verification (user, reported in prompt 3): catalog, product detail
    pages, portrait and landscape images, category placeholders, and the
    back-office upload form all checked out. A 300 × 300 pixel upload was
    rejected with a clear message, and the original product image was kept.
  - Commit and push (prompt 3): only the 23 feature files were staged; commit
    `3f7505b` "Add product image feature" was pushed to `origin/main`
    (`e3e20a9..3f7505b`). `PROMPTS.md` stayed uncommitted; `db.sqlite3`,
    `media/` and `product-images/` are gitignored; `REFLECTION.md` was
    unchanged.
  - Afterwards (user, reported in prompt 4): the user created a new product,
    EchoPaw, through the back office, uploaded an AI-generated image, and
    verified it displays correctly in both the catalog and its detail page.
    The agent did not observe this step itself.
  - Log updates (prompts 4–6): this entry was written (prompt 4); the EchoPaw
    image generation tool and prompts were added as their own section
    (prompt 5), checked by script to match the user's wording exactly; then
    prompt 5 was added to the prompt list and a duplicated heading removed
    (prompt 6).
  - Reflection research, Question 2 (prompt 6): the agent located the
    `ImageField` (`products/models.py:91–97`), the `IMAGE_UPLOAD_DIR =
    "products"` constant (line 21) and its second use in the filename (line
    154), and the multipart `<form>` tag
    (`templates/products/manage_product_form.html:13`), and explained
    `upload_to` and `enctype="multipart/form-data"` for a beginner. It did
    not write the reflection.
  - Accidental edit 1 (prompt 7): the user had changed and then restored the
    `ImageField` indentation. The agent verified `products/models.py` matched
    HEAD (no `git diff`, identical blob hash) and that `PROMPTS.md` was the
    only modified file. Nothing was changed.
  - Accidental edit 2 (prompt 8): `templates/products/manage_product_form.html`
    had been emptied (0 bytes). The agent restored only that file with
    `git restore --source=HEAD`, then verified it matched HEAD (no diff,
    identical blob hash, form tag back on line 13) and that `PROMPTS.md` was
    again the only modified file.
  - Reflection research, Question 3 (prompt 9), using EchoPaw's real record
    (id 35, slug `echopaw`): file on disk
    `media\products\echopaw-a494d9b2.webp` (105,034 bytes, WebP 800×1000);
    database value `products/echopaw-a494d9b2.webp` (read directly from
    SQLite); browser URL `/media/products/echopaw-a494d9b2.webp` (confirmed in
    the rendered detail page). Each was tied to its source: `MEDIA_ROOT`
    (`config/settings.py:142`), the field and filename code
    (`products/models.py`), `MEDIA_URL` (`config/settings.py:144`), and
    `display_image_url`. The dev-server media route
    (`config/urls.py:20–22`, `static(settings.MEDIA_URL, ...)`) was explained
    and tested read-only: the URL returned 200 `image/webp` with the file's
    exact byte count, served by `django.views.static.serve`.
  - Reflection (prompts 10–12): a "Product Images" section was added at the
    top of `REFLECTION.md` with the user's own answers, formatted in
    Markdown (bold question labels, code blocks, a numbered list for
    Question 3) without changing the wording. Prompt 12 replaced Question 2
    with the user's revised text (file and line labels added, "It" changed
    to "The", "line" changed to "portion") and corrected Question 3's
    database value and URL. Earlier reflection sections were untouched (git
    showed additions only).
  - End state: `PROMPTS.md` and `REFLECTION.md` modified and uncommitted;
    no application files changed since commit `3f7505b`; seed never run.
- **Deviations:**
  - No recommendation was overridden; the implementation followed the
    handoff's decisions as written.
  - Choices the agent made where the design was silent, all reported to the
    user: EXIF orientation is applied so phone photos display upright; images
    large enough to trip Pillow's bomb check (over about 89 million pixels)
    get a "far too many pixels" message without exact dimensions, because
    Pillow checks before the 8,000 px check can run; SVG and HEIC get the
    generic "couldn't be read as an image" message; a failed database save
    removes the newly written file; the file-size message rounds up so a
    file just over 5 MB never reads "5.0 MB".
  - The agent offered to save the design as `plans/product-images.md` and
    to start the dev server; the user did neither and ran the browser check
    personally instead.
  - The user's exclusion list for the commit didn't mention `README.md` or
    `CLAUDE.md`, so they went into the feature commit. The agent flagged this
    after the push in case they were meant for the separate documentation
    commit; the user didn't follow up.
  - Prompt 5 wasn't originally added to the prompt list because the request
    was only for the generation details; the agent pointed out the log's
    "record every prompt" rule, and the user asked for it to be added
    (prompt 6).
  - The reflection answers are the user's own. The agent only researched the
    code (prompts 6 and 9) and formatted the answers (prompts 11–12).
  - After prompt 11 the agent kept the answers exactly as written and listed
    four differences from the project instead of fixing them: the database
    value written with a backslash (`products\echopaw-...`), the URL typo
    "exhopaw", "It upload_to value", and a mismatched curly quote in
    `enctype=”multipart/form-data”`. The user fixed the first three in
    prompt 12 (the backslash and typo by instruction, "It" in the revised
    text) and kept the Windows file path and the curly quotes.
- **Sideways:**
  - The first run of the new tests had 22 failures and 17 errors ("I/O
    operation on closed file"): Pillow closed the uploaded file it was
    handed. Fixed by giving Pillow an in-memory copy (safe because the 5 MB
    size check runs first); all 55 then passed.
  - The full suite takes about 2–6 minutes, longer than the shell's
    2-minute limit, so the first run moved to the background. A later
    attempt to wait with `sleep` was blocked by the harness and replaced
    with a proper wait loop.
  - A throwaway script for checking the real images had a syntax error on
    its first run; it was fixed and re-run. It lived in the scratchpad, not
    the repo.
  - While drafting the EchoPaw section (prompt 5) the agent mistyped
    "futuristic" as "futriform" in the revision prompt. It caught this before
    inserting, fixed it, and checked both prompts against the user's text by
    script.
  - Two accidental edits by the user while reviewing for the reflection
    (prompts 7–8): an indentation change to `products/models.py`, already
    reverted by the user, and an emptied
    `templates/products/manage_product_form.html`, restored from HEAD. In
    prompt 7 a raw byte comparison differed from HEAD; the agent traced it to
    line endings (CRLF on disk, LF in the commit, normalized by
    `core.autocrlf`), not a content change.
  - In prompt 9 the first test-client request failed: the default host
    `testserver` isn't in `ALLOWED_HOSTS`, and the script also misread the
    response type. It was re-run as host `127.0.0.1` without changing any
    settings.
  - Prompt 10 arrived without the reflection answers it referred to. The
    agent made no changes and asked for them; they came in prompt 11.
  - When the reflection section was added, the script's own check that the
    old sections were intact came back False. `git diff` (46 lines added,
    none removed) confirmed nothing had been lost; the check itself was
    faulty.

### AI Image Generation — EchoPaw

Tool used: ChatGPT Image Generation

Purpose: Generate a product image for EchoPaw, my newly invented ThoughtTronix product.

**Image generation prompt:**

Create a photorealistic futuristic product advertisement for EchoPaw, an advanced smart dog collar that translates canine vocalizations and emotional signals into human language. Feature a dog wearing a sleek black technological collar with subtle glowing sensors. The dog should look happy, alert, expressive, and looking at its human owner who is using a cellular futuristic device to retrieve the message the dog is relaying to them. Set the dog and its human in a futuristic home with cinematic lighting and a softly blurred background. Keep the entire collar clearly visible. Use premium commercial photography, realistic details, and a dark science-fiction aesthetic. Portrait 4:5 composition. No text, lettering, logos, or watermarks.

**Image revision prompts (if applicable):**

Create a photorealistic futuristic product advertisement for EchoPaw, an advanced smart dog collar that translates canine vocalizations and emotional signals into human language. Feature a dog wearing a sleek black technological collar with subtle glowing sensors. The dog should look happy, alert, expressive, and looking at its human owner who is using a  device to receive the message the dog is relaying to them. Include the message the human is receiving from the dog. Set the dog and its human in a futuristic home with cinematic lighting and a softly blurred background. Keep the entire collar clearly visible. Use premium commercial photography, realistic details, and a dark science-fiction aesthetic. Portrait 4:5 composition. No text, lettering, logos, or watermarks.

## 2026-12-08 — Product images: `/grill-me` design interview and handoff

One Claude Code session, Dec 7–8, 2026 (transcript
`1fd5a0cf-260b-4764-b99e-aa393069ce91`). Prompts are quoted word for word,
with paragraph breaks and list items joined. Prompts 2–19 answer the
`/grill-me` interview; the question each one answered is noted in brackets.
No code was written and nothing was committed.

### Prompts
1. "/grill-me I want to add product images to the ThoughtTronix store so
   customers can see what they are purchasing instead of only seeing
   category placeholders. The provided product images are located in the
   product-images/ directory at the repository root. This is a temporary
   folder, not the Django media directory, and must not be committed. I want
   the images to look consistent across the catalog and product detail pages
   without slowing down the website. Every product must display its uploaded
   image when available or the existing category placeholder if the image is
   missing or unavailable. Employees must be able to upload product images
   through the back office. If an employee uploads a file that the website
   cannot use, the file must be rejected with a clear, understandable error
   message rather than being accepted and lost. Interview me about the design
   decisions needed to implement this feature. Ask one question at a time,
   explain the options and your recommendation, and wait for my decision
   before continuing. Do not implement anything yet."
2. [Q1, how many images per product] "Option A. I want one image per product
   using an ImageField on the existing Product model. The image should be
   optional so products without an uploaded image can continue displaying
   their existing category placeholder. I don't think we need the additional
   complexity of an image gallery for this feature."
3. [Follow-up question on Q2, what happens to the file on upload] "I'm
   leaning toward Option B, but I want to understand how resizing affects
   image quality. If someone uploads a smaller image or an image with
   different dimensions, will the resizing process stretch it, distort it, or
   make it blurry? How would we prevent that while keeping the images
   consistent across the catalog?"
4. [Q2 and Q3, crop or fit in the frame] "For Question 2, I choose Option B.
   I want to preserve the aspect ratio and only shrink images, never enlarge
   them. For Question 3, I prefer Option B for both the catalog and the
   product detail page. While I understand your recommendation to crop images
   on the catalog, I don't want to risk cutting off parts of the product. I
   think being able to see the entire product is more important than filling
   the entire frame. Let's use consistent 4:5 image frames with
   object-contain and a neutral background that matches the existing website
   design. The category placeholders should also use the same frames to
   maintain consistency."
5. [Q4, output format] "Option B, WebP at approximately 85% quality. I want
   to prioritize website performance while maintaining good image quality. I
   also like that WebP supports transparency, so employees can upload
   transparent product images without adding an unwanted background. All
   accepted image formats should be converted to WebP during optimization."
6. [Q5, accepted upload formats] "Option A. Employees should only be able to
   upload JPEG, PNG, and WebP images. These are common image formats and
   should be sufficient for our product catalog. I want the system to
   validate the actual file contents, not just the file extension. Corrupted
   files, unsupported formats, and animated images should be rejected with
   clear, plain-language error messages. I also agree that the accepted
   formats should be listed in the upload field's help text and used to
   filter the file picker so employees know what they can upload before
   submitting."
7. [Q6, maximum file size] "Option A, 5 MB. This accommodates all of the
   provided product images while keeping the upload limit reasonable for
   server performance. Please define the limit as a single named constant so
   it can easily be adjusted in the future. Include the maximum file size in
   the upload field's help text and provide a clear error message when an
   employee exceeds the limit. I also want excessively large pixel
   dimensions and decompression bomb images to be safely rejected with a
   plain-language error message."
8. [Q7, minimum dimensions] "Option A, a minimum of 600 pixels in both width
   and height. I want the product images to look professional without
   unnecessarily restricting what employees can upload. Define the minimum
   dimensions as a named constant alongside the maximum file size. Include
   the minimum dimensions in the upload field's help text and provide a clear
   error message that tells employees the dimensions of their uploaded image
   and the minimum required dimensions. This minimum should apply to the
   original uploaded image before optimization."
9. [Q8, maximum dimensions] "Option A, a maximum of 8,000 pixels in both
   width and height. Define this as a named constant alongside the other
   validation limits and check the dimensions before decoding the image
   pixels. Keep Pillow's decompression bomb protection as an additional
   safeguard. I would prefer to include the maximum dimensions in the help
   text. I want employees to know all upload requirements before submitting
   a file rather than discovering restrictions through error messages. The
   help text could be formatted as: Accepted formats: JPEG, PNG, or WebP
   (still images only). Maximum file size: 5 MB. Dimensions: 600–8,000
   pixels per side. Provide a clear error message that includes the uploaded
   image's actual dimensions and the maximum allowed dimensions."
10. [Q9, how the provided images get in] "Option B, a separate
    import_product_images management command. I want to keep the existing
    seed command unchanged and avoid making it dependent on a temporary
    folder. The import command should use an explicit file-to-product
    mapping and share the same validation and optimization logic as the
    back-office upload form. It should be safe to rerun without creating
    duplicate files or leaving unnecessary old images in media storage.
    Missing or invalid images should be reported clearly without preventing
    other valid images from being imported. The product-images folder must
    remain temporary and must not be committed to GitHub. The command should
    also have automated tests that do not depend on the provided image
    files. I will still manually upload my newly invented product through the
    back office as required by the assignment."
11. [Q10, file naming and cleanup] "Option B, a product slug plus a short
    content hash. I want customers to see updated product images without
    having to wait for their browser cache to expire. I also want to avoid
    accumulating duplicate or unused image files. Old images should be
    removed when an image is successfully replaced, cleared, or when the
    product is deleted. Cleanup should only occur after the database change
    successfully commits, and files still referenced by another product
    should never be deleted. If an upload or save fails, the existing product
    image should remain intact. Re-importing an identical image should not
    create another file. Please include automated tests for image
    replacement, removal, product deletion, failed saves, and repeated
    imports."
12. [Q11, which SyncRest image] "Option A, SyncRest GPT No Text.png. I prefer
    the cleaner product image without the additional marketing text. The
    product description and tagline are already displayed on the website, so
    including them within the image would be redundant and could make the
    catalog look cluttered. Where multiple image options exist, I prefer the
    version without text. However, products that only have images containing
    text, such as Seraphine and Veil, should still use their provided
    images."
13. [Q12, which product gets the SoulSear image] "Option A, SoulSear Mark II.
    Since Mark II is the current flagship and is available for purchase, I
    would rather prioritize displaying an image for that product. I don't
    want to use the same image for two different products because that could
    misrepresent what customers are purchasing. SoulSear Mark I and the other
    SoulSear products without dedicated images should continue using their
    existing category placeholders."
14. [Q13, back-office upload and failed submissions] "Option A. I want the
    image upload to be part of the existing product form so employees can
    create or edit a product and its image in one step. When editing a
    product, display a preview of the current image using the same 4:5 frame
    and include an option to remove the image. If the form fails validation
    for any reason after an employee selects a file, clearly notify them that
    the new image was not saved and must be selected again. The existing
    image should remain unchanged until the form is successfully submitted.
    Removing an image should return the product to its existing category
    placeholder. Please include automated tests for creating a product with
    an image, replacing an image, removing an image, and submitting a form
    with validation errors after selecting an image."
15. [Q14, detecting missing or unavailable images] "Option B, a single
    display_image_url model property. I want the fallback logic centralized
    so the catalog and product detail pages behave consistently without
    duplicating code. If a product has no assigned image or the assigned
    image file no longer exists in storage, display the existing category
    placeholder instead. Both should use the same 4:5 image frame we
    previously agreed on. Please apply this fallback to the back-office image
    preview as well. Include automated tests for: A product with a valid
    uploaded image. A product without an assigned image. A product with an
    assigned image that no longer exists in storage. Keep the existing
    no-JavaScript convention and use Django's storage API for the existence
    check."
16. [Q15, alt text] "Option A. Use the product name as the alt text for
    actual product images and empty alt text for category placeholders. I
    want the website to be accessible without adding another field for
    employees to maintain. Since the placeholders are generic illustrations
    and the product name is already displayed nearby, they do not need to be
    announced separately. I agree with adding a has_display_image property,
    but please reuse the existing availability check so we aren't checking
    storage multiple times unnecessarily. Include tests to verify the correct
    alt text for actual images, products without images, and products with
    missing image files."
17. [Q16, media storage and serving] "Option A. Store uploaded images in a
    media folder at the repository root and use Django's standard
    development media-serving configuration. I want to follow the standard
    Django practices covered in Lesson 8 without introducing unnecessary
    production infrastructure or cloud storage. Use the following
    configuration: MEDIA_ROOT defaults to BASE_DIR / "media" with an
    optional environment override. MEDIA_URL is "media/". Media files are
    served through config/urls.py when DEBUG=True. Both media/ and
    product-images/ are excluded from normal Git tracking. Document the
    MEDIA_ROOT override in .env.example. Document the production
    media-serving requirements in the README. Automated tests use temporary
    media storage and never modify actual product images. For the final
    homework grading snapshot, I will intentionally force-add the media
    folder and database together as instructed by my professor. The
    temporary product-images folder must never be committed. Please do not
    implement or commit anything yet."
18. [Q17, where the validation and optimization code lives] "Option A.
    Create a products/images.py helper module that contains the shared image
    validation and optimization logic. I want the same image requirements
    enforced consistently across the back-office product form, the import
    command, and the Django admin without duplicating code. Keep the
    validation constants, validation function, and optimization function
    together in this module. Follow the existing project architecture and
    preserve the two-deep-module convention in CLAUDE.md. Make sure newly
    uploaded images are validated before optimization and storage, including
    when saving directly through the model. Existing images should not be
    unnecessarily reprocessed when other product information is edited.
    Include automated tests to verify consistent behavior across all upload
    methods. Please keep the implementation within the scope of the homework
    and avoid unrelated architectural changes."
19. [Q18, image loading] "Option A. Lazy-load catalog images, load detail
    images eagerly, and use explicit dimensions to prevent layout shifts.
    This concludes the design interview. We have established all necessary
    design decisions and addressed both of the assignment's fixed
    requirements. Use existing project conventions for any remaining minor
    implementation details. Do not introduce additional features or expand
    the scope. Do not implement anything yet. Confirm that the design
    interview is complete."
20. "/handoff the next session implements the design we just agreed"
21. "Read the standard session logging prompt in the header of PROMPTS.md and
    follow it to record our completed product images design interview. Do
    not implement anything, create a separate plan, or commit any files.
    Confirm when the session log is complete."

### Summary
- **Outcome:**
  - Design (`/grill-me`, prompts 1–19): 18 one-at-a-time questions, each
    with options and a recommendation. Before asking, the agent checked the
    code and the provided files: 13 RGB PNGs (1.7–2.5 MB, mostly
    1122×1402), no media settings, Pillow not installed, placeholders on
    `Category.placeholder_image`, and file names that don't match product
    slugs. It also viewed the SyncRest and SoulSear images and read their
    seed descriptions before recommending a mapping.
  - The design: one optional `ImageField` on `Product`; shrink-only resize
    to fit 800×1000, converted to WebP at about 85%; a 4:5 `object-contain`
    frame everywhere, placeholders included; JPEG/PNG/WebP still images
    only, checked by content; 5 MB, 600–8,000 px per side, bomb protection,
    all named constants and listed in the help text; `<slug>-<hash>.webp`
    names with old files deleted on commit; an `import_product_images`
    command with an explicit 12-file mapping (SyncRest uses the No Text
    image, SoulSear goes to Mark II only); the image field in the existing
    `ProductForm` with a preview, remove option and "choose it again"
    notice; `display_image_url` / `has_display_image` fallback with one
    cached storage check; product-name alt text, empty for placeholders;
    `media/` served only when `DEBUG`, with `media/` and `product-images/`
    gitignored; a `products/images.py` helper with the validator on the
    model field and `save()` validating new files; lazy loading in the
    catalog and explicit image sizes.
  - Handoff (prompt 20): every decision, the mapping table and the requested
    tests were written to `HANDOFF.md` (untracked) for the implementing
    session. No plan file, no code, no commits.
- **Deviations:**
  - Q3: the agent recommended cropping on catalog cards (`object-cover`) and
    fitting on the detail page. The user chose fit (`object-contain`) on
    both so no part of a product is ever cut off.
  - Q8: the agent suggested leaving the maximum dimensions out of the help
    text. The user put them in and supplied the three-line wording.
  - Follow-up question (prompt 3): before choosing Q2, the user asked whether
    resizing stretches, distorts or blurs images. The agent explained
    aspect-ratio-preserving, shrink-only resizing and that the frame, not
    the file, provides consistency.
  - Every other recommendation was accepted. The user added requirements
    beyond the options throughout: never delete a file another product
    references (Q10), a general "prefer the text-free image" rule (Q11),
    the fallback on the back-office preview too (Q14), one shared storage
    check for both properties (Q15), validation on direct model saves and
    no reprocessing of unchanged images (Q17), and a test list at nearly
    every step.
- **Sideways:**
  - An early check for Pillow ended in an error (`ModuleNotFoundError`),
    which was the finding itself: Pillow isn't installed yet.
  - Q16's explanation of Option A contained a garbled sentence about the
    Q14 fallback when `DEBUG=False` (it trailed off and contradicted itself:
    the fallback would *not* help, because the files exist on disk). The
    user wasn't misled about the decision, but the explanation was
    inaccurate as written.
  - Q17 surfaced a point not raised earlier: Django doesn't run field
    validators on a plain `save()`. The user's answer made `save()` validate
    newly assigned files explicitly.
  - The session spanned two days and the context was reloaded once (Dec 8);
    the interview continued without loss.

## 2026-11-08 — Homework 4: discount coupons (design, build, review, crash fix)

One Claude Code session, Nov 7, 2026 at 10:46 PM to Nov 8 at 8:55 PM
(Central time; transcript `aa1f21c1-851c-4977-a436-098f0da54c36`). Prompts
are quoted word for word, with paragraph breaks joined. Prompts 2–10 answer
the `/grill-me` interview; the question each one answered is noted in
brackets. The complete conversation follows the Summary.

### Prompts
1. "/grill-me I want to add discount coupons to the ThoughtTronix Store
   checkout. Customers should be able to enter a coupon code to receive a
   discount. Expired coupons must be rejected with a clear error message.
   Retiring a coupon must not change the totals of orders already placed.
   The system must support both order-wide discounts and product-specific
   discounts, such as 50% off Seraphine. Help me design this feature before
   implementing it. Ask me one question at a time and explain the options
   because I am a beginner."
2. [Q1, shape of a coupon] "A" (one `Coupon` model with an optional product
   link)
3. [Q2, how the discount is expressed] "A" (percentage only)
4. [Q3, expired vs. retired] "B. An optional expires_at is fine."
   (`is_active` + optional `expires_at`)
5. [Q4, what an order remembers] "B" (snapshot fields on the order plus a
   `SET_NULL` link)
6. [Q5, product coupon whose product isn't in the cart] "A" (reject, naming
   the product)
7. [Q6, where the code is entered] "B" (checkout field plus an HTMX "Apply"
   preview)
8. [Q7, usage limits] "A" (none)
9. [Q8, how staff manage coupons] "C" (back-office Coupons tab plus the
   Django admin)
10. [Q9, demo data] "A, without seeded past orders. Please write the design
    to plans/coupons.md before implementing anything."
11. "Start Phase 1 of plans/coupons.md. Follow the plan and CLAUDE.md
    instructions. Run the required tests and report the results before
    proceeding to Phase 2."
12. "Start Phase 2 of plans/coupons.md. Follow CLAUDE.md, run the required
    tests, and report the results before proceeding to Phase 3. Do not
    commit anything yet."
13. "Start Phase 3 of plans/coupons.md. Follow CLAUDE.md, run the required
    tests, and report the results before proceeding to Phase 4. Do not
    commit anything yet. Leave unrelated files unchanged."
14. [Answer to the agent's mid-phase question: CheckoutForm must have no
    `clean_*` methods (PRD rule) but the plan put `clean_coupon_code` on it,
    so how should Phase 3 resolve this?] Chose "Separate CouponForm
    (Recommended)".
15. "Start Phase 4 of plans/coupons.md. Follow CLAUDE.md, run all required
    tests, and report the results before proceeding to Phase 5. Do not
    commit anything yet. Leave unrelated files unchanged."
16. [The user rejected the agent's test-run tool call, which interrupted the
    request: "[Request interrupted by user for tool use]"]
17. "Resume Phase 4 of plans/coupons.md. The previous session was
    interrupted while writing orders/test_receipts.py. First inspect the
    existing changes so you don't duplicate work. Complete Phase 4, follow
    CLAUDE.md, and run the required tests. Report the results before
    proceeding to Phase 5. Do not commit anything yet, and leave unrelated
    files unchanged."
18. "Start Phase 5 of plans/coupons.md. Follow CLAUDE.md and implement the
    back-office Coupons tab and four sample coupons. Run all required tests
    and report the results. Do not commit anything yet. Do not reset
    existing database data or run the seed command without asking me
    first. Leave unrelated files unchanged."
19. "Yes. Test the seed command against a temporary copy of my database
    only. Verify that all four coupons are created correctly and that
    running the seed twice doesn't cause problems. Do not modify or reset
    my real database. Report the results and stop. Do not commit anything
    yet."
20. "Review the completed discount coupon implementation against
    plans/coupons.md and the Homework 4 requirements. Identify 2-3
    meaningful improvements we could make after the initial feature commit.
    Explain each in beginner-friendly language. Do not modify any files,
    run the seed command, or commit anything yet. Report your findings and
    stop."
21. "Before the first Homework 4 commit, review git status and git diff.
    Confirm which files belong to the completed coupon feature, identify
    any unrelated changes, and run the full test suite. Do not fix the
    improvements yet. Do not run the seed command. Do not modify files or
    commit anything. Report the results and stop."
22. "Stage only the 26 files identified in your review as belonging to the
    completed Homework 4 coupon feature. Do not stage accounts/views.py or
    any unrelated changes. Create the first commit with the message "Add
    discount coupon feature". After committing, show me the commit hash and
    git status. Do not push yet, do not implement any improvements, and do
    not modify any other files."
23. "Implement Improvement 1 from your Homework 4 coupon code review: the
    confirmed crash you identified. First explain the cause of the crash.
    Then make the smallest appropriate fix and add an automated regression
    test that would have caught the problem. Run the relevant tests and
    full test suite. Report the results and explain the fix in
    beginner-friendly language. Do not commit or push anything yet. Leave
    accounts/views.py and all unrelated files unchanged."
24. "Stage only the files changed for Improvement 1 (the duplicate coupon
    code admin crash fix and its regression tests). Create the second
    commit with the message "Fix duplicate coupon code admin crash". Do not
    include accounts/views.py or unrelated changes. After committing,
    report the commit hash and git status. Do not push yet or make any
    additional changes."
25. "Review PROMPTS.md and the available Claude Code session history for
    Homework 4. Append the Homework 4 interaction transcript to PROMPTS.md,
    preserving the existing entries from previous assignments. Include the
    /grill-me design interview, implementation phases, testing, code
    review, and duplicate coupon code crash fix. Do not invent or
    reconstruct missing conversation messages. Tell me if any session
    history is unavailable. Do not commit or push anything yet. Do not
    modify any files other than PROMPTS.md."

### Summary
- **Outcome:**
  - Design (`/grill-me`, prompts 1–10): nine one-at-a-time questions,
    each with options and a recommendation, written to `plans/coupons.md`.
    The design: a `Coupon` model with a percentage (1–100) and an optional
    product (blank = whole order); `is_active` (retire) plus an optional
    `expires_at`; orders snapshot `subtotal`, `discount_amount`,
    `coupon_code`, `coupon_percent_off` and `coupon_product_name`; one
    coupon per order; no usage limits.
  - Phase 1: `Coupon` model, `get_by_code` (ignores case and spaces),
    `discount_for(cart)` with four customer-facing errors (unknown,
    retired, expired, product not in cart), round-half-up to the cent,
    `CouponAdmin`, migration `0003`, fixtures in `conftest.py`. Tests 225 →
    254.
  - Phase 2: snapshot fields on `Order` (hand-written migration `0004`
    backfills `subtotal = total`); `place_order` applies the coupon and
    rejects a bad one with no order created and the cart intact. Tests
    prove retiring, editing or deleting a coupon (or renaming its product)
    leaves placed orders unchanged. The migration was checked on a scratch
    copy of the database (54 orders backfilled). Tests → 270.
  - Phase 3: separate `CouponForm`; `Cart.checkout_summary`; HTMX
    `ApplyCouponView` previews the discount and updates the "Place order"
    total; checkout validates both forms; `place_order` is the backstop.
    Tests → 304.
  - Phase 4: `_receipt_summary.html` shows the subtotal and coupon line
    (from the snapshot only) on the confirmation page, the customer's order
    detail and the back-office order detail; `OrderAdmin` lists
    `coupon_code`. Tests → 322.
  - Phase 5: back-office Coupons tab (list with Active/Expired/Retired
    badges and an empty state, create and edit, retire via toggle, no
    delete) with `ManageCouponForm`; seed creates THOUGHTS10, SERAPHINE50,
    SUMMER25 (expired) and LEAKED20 (retired); `CLAUDE.md` updated. Tests →
    345.
  - Seed testing (prompt 19): run twice against a scratch copy of the
    database; all checks passed both times. The real database's checksum
    was unchanged and the copy was deleted.
  - Review (prompt 20): all four requirements met. Three improvements
    proposed: (1) the Django admin crashes (500) on a duplicate code typed
    in lowercase, confirmed with a throwaway test, plus admin delete and
    editable order totals; (2) Enter in the coupon box submits the whole
    checkout; (3) expiry dates are in UTC for a Texas store. Also
    mentioned: a usage count.
  - Commits: `63ea2e8` "Add discount coupon feature" (26 files) and
    `244c92e` "Fix duplicate coupon code admin crash". The fix is
    `Coupon.clean()`, which uppercases the code before Django's uniqueness
    check, with 4 regression tests that failed before the fix. Tests →
    349. Nothing pushed.
- **Deviations:**
  - Every `/grill-me` recommendation was accepted. Q9's optional seeded
    discounted orders were declined, matching the recommendation.
  - The plan changed once, at the user's choice (prompt 14): the coupon
    field moved from `CheckoutForm` to a separate `CouponForm` to keep the
    PRD's "no `clean_*`" rule. `plans/coupons.md` was updated to match.
  - Agent choices not spelled out in the plan, all reported at the time:
    `CouponError` subclasses `ValueError`; `Order.save()` fills in a
    missing `subtotal`; receipts reuse the checkout wording "(50% off
    Seraphine Home Hub)"; the `PROMPTS.md` entry the plan listed for Phase 5
    was skipped because this file allows entries only on request.
  - Follow-ups the user added: testing the seed on a database copy (19), a
    review (20), a pre-commit audit (21), and fixing only the crash from
    Improvement 1 (23). Still not done: Improvement 1's admin-delete and
    editable-order-field issues, and Improvements 2 and 3.
- **Sideways:**
  - Phase 1: `ruff format .` also reformatted unrelated
    `accounts/views.py` (one missing blank line). The agent reported it,
    formatted only touched files from Phase 3 on, and left it out of both
    commits; it is still uncommitted.
  - Phase 3: an existing test caught that the plan broke the PRD's
    declarative-validation rule for `CheckoutForm`. The agent asked how to
    resolve it (prompt 14). A new test also used the wrong login URL name
    (`login` instead of `accounts:login`); fixed.
  - Phase 4: the user interrupted the test run (prompt 16). On resume the
    agent found all the files complete on disk and only re-ran the tests.
  - Phase 5: the new "Coupons" tab broke a too-broad Phase 4 test that
    checked the word "Coupon" was absent; the test was tightened. The
    agent also found, before running anything, that the seed would crash
    on a second run (a product coupon protects its product from deletion)
    and moved the coupon wipe ahead of products.
  - Review: the first throwaway probe failed to start (pytest-django
    picked the wrong project folder); rerun with an explicit Python path.
  - Pre-commit audit: the real database's checksum had changed. A
    read-only check traced it to the user's own manual testing outside
    this chat: migration `0004` applied, coupons created by hand, two
    discounted orders placed, THOUGHTS10 retired. The agent did not cause
    the change.
  - Crash fix: ruff's DJ012 rule required `save()` before `clean()`; the
    methods were reordered.

### Complete conversation

Exported from the saved session file, not retyped, in chronological order.
Included: every user message, every visible Claude reply, and the one
question dialog with its answer. Omitted: tool-call details (each spot is
marked *[Tools used: …]* with the tool's short description), tool output,
and Claude's internal reasoning, which was never shown in the conversation.
Times are Central. A new heading starts when the speaker changes or after a
pause of more than two minutes. It ends with the prompt that requested this
export; the reply to that prompt is this section.

**User** · Nov 7, 2026, 10:46 PM

> /grill-me I want to add discount coupons to the ThoughtTronix Store checkout. Customers should be able to enter a coupon code to receive a discount. Expired coupons must be rejected with a clear error message. Retiring a coupon must not change the totals of orders already placed. The system must support both order-wide discounts and product-specific discounts, such as 50% off Seraphine. Help me design this feature before implementing it. Ask me one question at a time and explain the options because I am a beginner.

**Claude** · Nov 7, 2026, 10:46 PM

> I'll start by reading the checkout code, since the project already has a "coupon seam" in `place_order`.
>
> *[Tools used: Bash — Read order services, models, and search for coupon references]*
>
> I read the checkout code. A few things already help us:
>
> - **`place_order` already has a `coupon_code` parameter.** It accepts it and ignores it for now (`orders/services.py:39`). The original plan left this as the place to plug coupons in, so we won't need to change the function's signature.
> - **Orders are already snapshots.** `Order.total` and each `OrderItem.unit_price` are saved as plain numbers when the order is placed. That's a good start on your rule that retiring a coupon must not change old orders. We still need to decide how the discount itself gets recorded on the order.
> - **Nothing coupon-related exists yet.** There's no model, no form field and no back-office screen.
>
> Let's start with the decision everything else builds on.
>
> ---
>
> ### Question 1: What *is* a coupon? (the shape of the `Coupon` model)
>
> **What this settles:** how one database table can hold both "10% off your whole order" and "50% off Seraphine." Your answer decides which fields the model has, and those fields shape the math, the validation and the admin screen.
>
> There are two things a coupon could vary on:
> - **Scope:** does it apply to the whole order or to one product?
> - **Kind:** is it a percentage (50% off) or a fixed amount ($10 off)?
>
> **Option A: one `Coupon` model with an optional product link**
> Fields would be roughly `code`, `percent_off`, `product` (blank means the whole order) and the expiry fields. If `product` is empty, the discount applies to the whole order. If it's set, the discount applies only to that product's lines.
> *Gives you:* one table, one admin screen and a simple rule for "which kind is it?"
> *Gives up:* each coupon can target only one product. "20% off all smart speakers" would need a different design later.
>
> **Option B: one `Coupon` model with a many-to-many link to products (or categories)**
> This is the same as A, except a coupon can target a *set* of products, or even a category.
> *Gives you:* flexibility, such as "25% off Seraphine and Aurelius."
> *Gives up:* more complexity. The form needs a multi-select, the math has to loop over several targets, and there are more edge cases to test.
>
> **Option C: two separate models, `OrderCoupon` and `ProductCoupon`**
> *Gives you:* each model only has the fields it needs.
> *Gives up:* checkout has to search two tables for one code, two codes could collide across the tables, and you end up with two admin screens. It's more code for no real gain.
>
> There's also a smaller question inside this one: **percentage only, or percentage *and* fixed-dollar amounts?** Fixed amounts bring in awkward cases, such as a $20-off coupon on a $15 order. I'll ask about that separately.
>
> **My recommendation: Option A.** It meets your stated requirement ("50% off Seraphine" or order-wide) with the fewest moving parts. For a beginner it's one model you can fully understand and test. If you later need multi-product coupons, changing the single product link into a many-to-many link is a manageable migration.
>
> **Which do you choose: A, B, or C?**

**User** · Nov 7, 2026, 10:50 PM

> A

**Claude** · Nov 7, 2026, 10:50 PM

> Locked in: **one `Coupon` model with an optional `product` link.** If the link is blank, the coupon applies to the whole order. If it's set, it applies only to that product.
>
> ---
>
> ### Question 2: How is the discount amount expressed?
>
> **What this settles:** the field (or fields) that store "how much off," and the math `place_order` does. Every later question about rounding and edge cases depends on this one.
>
> **Option A: percentage only (`percent_off`, a whole number from 1 to 100)**
> Every coupon reads as "X% off." Product-scoped coupons take X% off that product's lines, and order-wide coupons take X% off the subtotal.
> *Gives you:* the discount can never exceed what it applies to, so a total can never go negative. You need one field and one formula, and the model can enforce a 1–100 range.
> *Gives up:* no "$10 off" coupons.
>
> **Option B: percentage *or* fixed amount (a `kind` choice plus an `amount` field)**
> A coupon is either "X% off" or "$X off."
> *Gives you:* both kinds of promotion marketing usually wants.
> *Gives up:* you need extra rules. For example, a $20-off coupon on a $15 order has to be capped so the total doesn't go below $0. For product coupons you also have to decide whether "$10 off Seraphine" means $10 per unit or $10 once. That means more validation and more tests.
>
> **Option C: both fields on every coupon (`percent_off` *and* `amount_off`, either may be blank)**
> *Gives up:* a coupon could end up with both fields filled in or neither. You'd need an extra check to prevent that. B is the cleaner way to support both kinds.
>
> **My recommendation: Option A, percentage only.** Your requirements only mention percentages ("50% off Seraphine"). Percentages also remove the negative-total problem entirely. If you add fixed-dollar coupons later, the change is contained: add a `kind` field that defaults to "percent," so existing coupons keep working unchanged.
>
> **Do you choose A, B, or C?**

**User** · Nov 7, 2026, 10:55 PM

> A

**Claude** · Nov 7, 2026, 10:55 PM

> Locked in: **percentage only**, stored as `percent_off` (a whole number from 1 to 100).
>
> ---
>
> ### Question 3: What makes a coupon usable or unusable? ("expired" vs. "retired")
>
> **What this settles:** the fields that control *when* a coupon works, and the error messages customers see. Your requirements use two different words, **expired** and **retired**, so we need to decide whether they mean the same thing.
>
> - **Expired** suggests a date has passed. That happens automatically, with nobody clicking anything.
> - **Retired** suggests a staff member deliberately switched the coupon off, for example because a code leaked online, even if its date hasn't passed yet.
>
> **Option A: an expiry date only (`expires_at`)**
> The coupon works until `expires_at`, then it's rejected. To retire one early, staff set `expires_at` to now.
> *Gives you:* one field and one check.
> *Gives up:* "retiring" is really just editing a date, and the original expiry date gets overwritten, so you lose the record of what it was. The only error message available is "expired," even when staff pulled the coupon on purpose.
>
> **Option B: an expiry date plus an on/off switch (`expires_at` + `is_active`)**
> A coupon works only if `is_active` is on *and* `now < expires_at`. Retiring means unchecking `is_active`, and the dates stay untouched.
> *Gives you:* two clear, separate concepts. That leads to two clear error messages: "This coupon expired on Oct 31, 2026" and "This coupon is no longer available." A retired coupon can also be switched back on.
> *Gives up:* one extra field, and staff need to understand the difference between the two.
>
> **Option C: a full validity window (`starts_at` + `expires_at` + `is_active`)**
> This is the same as B, plus a start date, so marketing can create a Black Friday code in advance that only starts working on Friday.
> *Gives you:* scheduled promotions.
> *Gives up:* a third check and a third error message ("not valid yet"), plus more tests. Your requirements don't ask for it.
>
> A small sub-point I'll decide unless you object: **should `expires_at` be required?** I'd make it *optional*, so a blank value means the coupon never expires. Then a permanent code like a "welcome" coupon is possible.
>
> **My recommendation: Option B.** Your requirements name both ideas, and B keeps them as separate fields with separate, clear messages. The real need behind "retiring" is turning off a leaked or mistaken code right away without rewriting its history, and a switch handles that cleanly. C is easy to add later if marketing asks for scheduled launches.
>
> **Do you choose A, B, or C? And is an optional `expires_at` okay?**

**User** · Nov 7, 2026, 10:57 PM

> B. An optional expires_at is fine.

**Claude** · Nov 7, 2026, 10:57 PM

> Locked in: **`is_active` + optional `expires_at`.** A blank `expires_at` means the coupon never expires. Unchecking `is_active` retires the coupon without touching its dates.
>
> ---
>
> ### Question 4: What does an order remember about its coupon?
>
> **What this settles:** your "retiring must not change old orders" requirement, and what the order history and back-office order screens can show.
>
> Here's the risk. `Order.total` is already saved as a number, so *retiring* a coupon can't change it. But staff could also **edit** a coupon (change 20% to 30%) or **delete** it. If an order only *points to* the coupon and works out its discount by looking the coupon up again, then editing that coupon would quietly rewrite the receipt for every past order that used it. Even when the total is safe, the receipt could show "20% off" next to a discount that was actually calculated at 30%.
>
> The fix is the same approach the codebase already uses for prices: **snapshot** the facts onto the order at the moment of purchase.
>
> **Option A: only a foreign key (`Order.coupon → Coupon`)**
> *Gives you:* the least work.
> *Gives up:* the receipt reads live coupon data, so edits rewrite history. Deleting the coupon either blocks the delete or wipes the link. This breaks your requirement in spirit.
>
> **Option B: snapshot on the `Order` (`subtotal`, `discount_amount`, `coupon_code`, `coupon_percent_off`), plus an optional link to the coupon**
> The order stores the numbers and the code as plain values. A `coupon` foreign key with `on_delete=SET_NULL` can stay alongside them, so staff can still answer "how many orders used THOUGHTS10?" while the coupon exists. Receipts read only the snapshot fields.
> *Gives you:* old orders are frozen no matter what happens to the coupon, and receipts can show "Subtotal $200, THOUGHTS10 (20%) −$40, Total $160." The pattern matches how `OrderItem` already stores `product_name` and `unit_price`.
> *Gives up:* four or five new columns, and the snapshot copies some data that also lives on the coupon. Copying it is intentional here.
>
> **Option C: B, plus a per-line `discount_amount` on each `OrderItem`**
> With a product coupon, the receipt could show the discount *on the Seraphine line itself* instead of only in the order summary.
> *Gives you:* the most detailed receipts, and line-level numbers for later work like refunding one item.
> *Gives up:* more columns, and the line discounts have to add up exactly to the order discount, which is a rounding headache (that's the next question).
>
> **My recommendation: Option B.** It fully meets your requirement, and it follows the snapshot pattern already in `Order` and `OrderItem`. A product coupon's receipt can still name the product ("50% off Seraphine −$75") in the summary. Line-level discounts (C) matter mostly for partial refunds, which this store doesn't have.
>
> **Do you choose A, B, or C?**

**User** · Nov 7, 2026, 11:02 PM

> B

**Claude** · Nov 7, 2026, 11:02 PM

> Locked in: **snapshot on the Order** (`subtotal`, `discount_amount`, `coupon_code`, `coupon_percent_off`), plus a `coupon` foreign key with `SET_NULL`.
>
> I'll add one field so the receipt can name the product: **`coupon_product_name`**, blank for order-wide coupons. It copies the product's name the same way `OrderItem.product_name` does, so the receipt still reads correctly if the product is later renamed or deleted.
>
> I'll also decide the math myself unless you object. Use `Decimal` throughout. A product coupon's discount is `percent_off × (Seraphine price × quantity)`, so it covers every Seraphine unit in the cart. Round to the cent with round-half-up, which is how people round money by hand. Then `total = subtotal − discount_amount`.
>
> ---
>
> ### Question 5: What happens when a product coupon's product isn't in the cart?
>
> **What this settles:** one of the validation rules, and a customer-facing message. Say a customer types `SERAPHINE50`, but their cart only holds an Aurelius speaker. The code exists, it's active and it isn't expired. It just applies to nothing.
>
> **Option A: reject it with a clear error**
> "SERAPHINE50 applies only to Seraphine Home Hub, which isn't in your cart."
> *Gives you:* the customer understands immediately and isn't misled. It's consistent with your "clear error message" requirement for expired coupons.
> *Gives up:* one more rule and one more test.
>
> **Option B: accept it silently with a $0 discount**
> *Gives you:* no extra rule.
> *Gives up:* the customer sees "Coupon applied ✓" and saves nothing. That feels broken, and the order records a coupon that did nothing. This is the option that generates support emails.
>
> **Option C: accept it with a warning ("applied, but nothing in your cart qualifies")**
> *Gives up:* it's more confusing than A for no benefit, because an order can't use a coupon that does nothing anyway.
>
> **My recommendation: Option A.** A coupon that can't reduce the total should be treated like any other invalid coupon. Saying exactly why helps the customer, perhaps by prompting them to add Seraphine to the cart. It also gives a simple rule for later: **if an order records a coupon, that coupon actually discounted something.**
>
> **Do you choose A, B, or C?**

**User** · Nov 7, 2026, 11:03 PM

> A

**Claude** · Nov 7, 2026, 11:03 PM

> Locked in: **a product coupon is rejected if its product isn't in the cart**, and the error names the product.
>
> ---
>
> ### Question 6: Where does the customer enter the code, and when do they see the discount?
>
> **What this settles:** which page, form and view change, and whether the customer sees the new total *before* they click "Place order." Let me check the cart and checkout pages first.
>
> *[Tools used: Bash — Read order views, urls, partials and form outline]*
>
> Here's what I found. Checkout is **one page** with one `CheckoutForm` (addresses and card), and it already uses one small HTMX interaction to refill address fields. The cart page uses HTMX for quantity changes. So the project already has two patterns we can follow.
>
> **Option A: a plain `coupon_code` field on `CheckoutForm`, checked when the customer clicks "Place order"**
> The form's `clean_coupon_code` method looks up the code and raises the "expired," "retired" or "not in your cart" error under the field, like any other form error. If the code is valid, the order is placed with the discount.
> *Gives you:* the smallest change. One field, and form validation does all the work, which is the project's "forms own their validation" rule.
> *Gives up:* the customer **never sees the discounted total before paying.** The first time they see $160 instead of $200 is on the confirmation page. That's poor shopping experience, and it's risky: they commit without knowing the final price.
>
> **Option B: A, plus an HTMX "Apply" button on the checkout page that previews the discount**
> The checkout page gets a coupon box with an "Apply" button. The button hits a small HTMX endpoint, which renders a partial (`_order_summary.html`) showing the subtotal, the discount line and the new total, or the error message. The code stays in the form field, so "Place order" submits it and the server **checks it again** before placing the order.
> *Gives you:* the customer sees exactly what they'll pay before committing, and errors appear immediately. It follows the existing `AddressFieldsView` pattern. Nothing is stored between requests, so there's no stale state.
> *Gives up:* one extra view, URL, partial and set of tests.
>
> **Option C: apply the coupon on the cart page and remember it in the session (or on the `Cart`)**
> This is the Amazon-style flow: apply on the cart, and the discount follows you to checkout.
> *Gives you:* the most familiar shopping experience.
> *Gives up:* the coupon now has to be **remembered**, and remembered things go stale. The customer removes Seraphine, or the coupon expires while they browse, and every cart change must re-check it. It's the most code and the most edge cases.
>
> **Whichever you pick, `place_order` checks the coupon again inside its transaction.** The form check is for friendly messages. The service is the final safeguard, the same "backstop" approach the code already uses for unavailable products. `place_order` will raise a `ValueError` for a bad code, and the view will show it as a form error.
>
> **My recommendation: Option B.** Showing the price before payment matters, B gets there with one small HTMX endpoint that copies a pattern you already have, and it avoids C's stale-state problems completely.
>
> **Do you choose A, B, or C?**

**User** · Nov 7, 2026, 11:04 PM

> B

**Claude** · Nov 7, 2026, 11:05 PM

> Locked in: **a coupon field on `CheckoutForm` plus an HTMX "Apply" preview**, with the code checked again in `place_order`.
>
> Here are some decisions I'll make myself, following your project's conventions, unless you object:
> - **Where validation lives:** a `Coupon` model method, roughly `coupon.discount_for(cart)`, which returns the discount amount or raises a `CouponError` with the customer-facing message. The form, the HTMX preview and `place_order` all call that same method, so the rules exist in exactly one place.
> - **Codes are case-insensitive.** They're saved in uppercase, so `thoughts10` works.
> - **One coupon per order, no stacking.** This already follows from the single `coupon_code` field.
>
> ---
>
> ### Question 7: Is there a limit on how many times a coupon can be used?
>
> **What this settles:** whether the model needs usage-limit fields, and whether `place_order` has to count past orders. Your requirements don't mention this, but it's the first thing anyone abuses ("I used SERAPHINE50 forty times").
>
> **Option A: no limits (unlimited use until it expires or is retired)**
> *Gives you:* nothing extra to build. This is fine for public promo codes like a newsletter discount.
> *Gives up:* there's no protection against one customer reusing a code on every order. The only control is retiring the code.
>
> **Option B: one use per customer**
> Before applying a code, check whether this user already has an order with this coupon. If they do: "You've already used THOUGHTS10."
> *Gives you:* the most common real-world rule, at low cost. It reuses the `Order.coupon` link from Question 4, so it needs no new model fields.
> *Gives up:* one query and one more error message. One catch: if the coupon is deleted, `SET_NULL` erases the link. Comparing the snapshot `coupon_code` instead avoids that.
>
> **Option C: a configurable total cap (`max_uses`, e.g. "first 100 customers")**
> *Gives you:* limited-quantity promotions.
> *Gives up:* it's the hardest to get right. Two customers checking out at the same moment can both claim use #100, so you'd need database row locking (`select_for_update`). That's an advanced topic. It also needs another field and more tests.
>
> **Option D: B and C together, both configurable per coupon**
> *Gives up:* all of C's complexity, plus more settings for staff.
>
> **My recommendation: Option A for now**, unless your instructor or your own goals call for limits. It meets every requirement you stated and keeps the first version focused. Because the order snapshot (Question 4) records which code each order used, adding B later is a single extra check with no migration. If you'd like some protection from day one, **B is the cheap one**. I'd avoid C until you're comfortable with database locking.
>
> **Do you choose A, B, C, or D?**

**User** · Nov 7, 2026, 11:08 PM

> A

**Claude** · Nov 7, 2026, 11:08 PM

> Locked in: **no usage limits.** Coupons can be used without limit until they expire or are retired.
>
> ---
>
> ### Question 8: How do staff create and retire coupons?
>
> **What this settles:** whether we build new back-office screens or reuse something that already exists. Let me check what your back office has today.
>
> *[Tools used: Bash — Check back-office tabs, admin registrations, and product views]*
>
> Your project has **two** management surfaces. One is Django's built-in `/admin/`, where every model is registered. The other is your own **back office**: a staff shell with tabs (Products, Categories & tags, Orders, Dashboard) and full create/edit/delete views for products. Employees (`is_staff`) work in the back office.
>
> **Option A: Django admin only (`CouponAdmin` in `orders/admin.py`)**
> *Gives you:* about ten lines of code. Listing, searching, filtering by `is_active` and editing come free.
> *Gives up:* it doesn't match the rest of the store. Staff would leave your designed back office for Django's generic admin, which normally only the superuser uses. It's also inconsistent with how products and orders are managed.
>
> **Option B: a new "Coupons" tab in the back office (list, create and edit views; retire with an `is_active` toggle; no delete)**
> It follows the product CRUD pattern exactly: `StaffRequiredMixin`, `section = "coupons"`, a designed empty state ("No coupons yet"), and a ModelForm that validates `percent_off` is between 1 and 100. **No delete button on purpose.** Retiring is how a coupon ends, which keeps the link from past orders intact for reporting. Your Question 4 snapshot protects old orders even if one were deleted, so this is extra safety, not a requirement.
> *Gives you:* consistency with your app's conventions, and a natural place to show "times used" later.
> *Gives up:* the most code of the three. Three views, two templates, URLs and tests, though all of it copies patterns you already have.
>
> **Option C: both**
> Register it in admin (ten lines, useful to the superuser) *and* build the back-office tab.
> *Gives up:* almost nothing beyond B, since admin registration is nearly free. Every other model in your project is registered in both places.
>
> **My recommendation: Option C.** In practice that means building B, which is the real staff tool and matches your conventions, plus the tiny admin registration your project already does for every model. If you want to keep the first version small, **A alone is an acceptable starting point**: staff could manage coupons today, and the tab could come in a later phase.
>
> **Do you choose A, B, or C?**

**User** · Nov 7, 2026, 11:09 PM

> C

**Claude** · Nov 7, 2026, 11:09 PM

> Locked in: **a back-office "Coupons" tab** (list, create and edit; retire through `is_active`; no delete), **plus a `CouponAdmin` registration.**
>
> Here are a few more details I'll decide myself unless you object:
> - **Where the discount shows:** the checkout summary (HTMX partial), the confirmation page, the customer's order detail and the back-office order detail. Each shows a "Subtotal / Coupon THOUGHTS10 (20%) / Total" breakdown read from the snapshot fields. The cart page stays as it is, since coupons are applied at checkout.
> - **Existing orders:** the migration fills in `subtotal = total` and `discount_amount = 0` for every order already in the database, so old receipts still add up.
> - **The dashboard:** revenue keeps summing `Order.total`, which is now the amount after the discount, meaning money actually charged. Nothing in `dashboard/queries.py` changes.
> - **Editing a coupon after it's been used is allowed.** The snapshot keeps old orders correct.
>
> ---
>
> ### Question 9 (the last one): Should the demo world include sample coupons?
>
> **What this settles:** whether `uv run python manage.py seed` creates coupons, which decides how quickly you, a grader or a teammate can try the feature by hand.
>
> **Option A: seed a coupon for each case**
> For example:
> - `THOUGHTS10`: 10% off the whole order, never expires
> - `SERAPHINE50`: 50% off Seraphine Home Hub
> - `SUMMER25`: expired (`expires_at` in the past)
> - `LEAKED20`: retired (`is_active` off)
>
> Optionally, a couple of seeded past orders could use `THOUGHTS10`, so the order screens and the dashboard show discounts right away.
> *Gives you:* every rule can be demonstrated within a minute of seeding. You type each code and see the matching message.
> *Gives up:* a little more seed code. The seed is already destructive and idempotent, so the coupons fit that pattern. Tests still never call the seed (your CLAUDE.md rule) and use their own fixtures.
>
> **Option B: no seed coupons, so staff create them in the back office**
> *Gives you:* the seed stays unchanged.
> *Gives up:* every demo starts with "first, go create four coupons." The empty state shows up, but nobody sees the feature working.
>
> **My recommendation: Option A, without the seeded past orders.** Four coupons cover every rule we designed (order-wide, product-specific, expired, retired). Backdating discounted orders into the demo history adds complexity for little benefit, though it's easy to add if you want the dashboard to show discounts.
>
> **Do you choose A or B?** Once you answer, I'll summarize the whole design in one place. If you'd like, I can also write it up as `plans/coupons.md`, matching your existing `plans/core-platform.md`, before we implement anything.

**User** · Nov 7, 2026, 11:22 PM

> A, without seeded past orders. Please write the design to plans/coupons.md before implementing anything.

**Claude** · Nov 7, 2026, 11:22 PM

> Let me check the format of the existing plan so the new one matches.
>
> *[Tools used: Bash — Read existing plan format and confirm Seraphine product name; Write — `plans/coupons.md`]*
>
> I wrote the design to `plans/coupons.md`. Nothing is implemented and nothing is committed yet.
>
> The file has the 9 decisions in a table with the reason for each, the smaller defaults, the exact error messages, the data model, five build phases (each with tests and a manual check), and a list of what's deferred. It follows the same format as `plans/core-platform.md`.
>
> Three things in the plan you didn't explicitly pick:
>
> 1. **The product name in the seed is "Seraphine", not "Seraphine Home Hub".** That's what `products/management/commands/seed.py` uses, so the plan says "Seraphine". There are also "Seraphine Mini" and "Seraphine Doorbell" products. The plan says `SERAPHINE50` applies **only** to the exact product it's linked to, not to those two.
> 2. **`Coupon.product` uses `on_delete=PROTECT`.** You can't delete a product while a coupon still points at it; staff have to retire or edit the coupon first. Products in this store are normally marked unavailable rather than deleted, so this should rarely come up. The alternative is `SET_NULL`, but then a "50% off Seraphine" coupon would quietly become "50% off your whole order", which is much worse.
> 3. **A code that's exactly at its expiry time counts as expired.** If `expires_at` is 5:00:00 and someone applies the code at 5:00:00, it's rejected.
>
> Read through the file. When you're happy with it, tell me to start Phase 1 (the model and its rules). I'll keep the test suite passing at the end of each phase, as your CLAUDE.md requires.

**User** · Nov 7, 2026, 11:24 PM

> Start Phase 1 of plans/coupons.md. Follow the plan and CLAUDE.md instructions. Run the required tests and report the results before proceeding to Phase 2.

**Claude** · Nov 7, 2026, 11:24 PM

> *[Tools used: Bash — Read conftest, product model, and test conventions]*
>
> Before changing anything, I'll confirm the test suite passes on the current code and check the timezone settings, since the expiry message prints a date.
>
> *[Tools used: Bash — Check timezone settings and run baseline tests]*
>
> The suite passes on the current code: **225 tests**. The site uses UTC with timezone support on, so expiry dates will be displayed in UTC. Now I'll add the model.
>
> *[Tools used: Edit — `orders/models.py`; Edit — `orders/models.py`; Edit — `orders/admin.py`]*
>
> Next, the shared fixtures in `conftest.py`, the migration, and the tests.
>
> *[Tools used: Bash — Add coupon fixtures and generate the Coupon migration]*
>
> Now the tests. They cover every Phase 1 check listed in the plan.
>
> *[Tools used: Write — `orders/test_coupons.py`; Bash — Format, lint, check migrations, and run the full test suite]*
>
> Phase 1 is done and the full test suite passes: **254 tests** (the 225 that already passed, plus 29 new coupon tests). Ruff format and lint are clean, and Django confirms the models and migration match. Nothing is committed, and Phase 2 hasn't started.
>
> **What I built:**
> - **`orders/models.py`:** a new `Coupon` model with the fields from the plan. It has three main methods:
>   - `Coupon.objects.get_by_code(code)` finds a coupon, ignoring capital letters and extra spaces.
>   - `is_expired(now=None)` checks the date.
>   - `discount_for(cart)` either returns the discount, rounded to the cent, or rejects the coupon with a customer-facing message.
> - **Error messages:** the checks run in a fixed order and the first failure wins:
>   1. Unknown code: "We don't recognize the coupon code “NOPE”."
>   2. Retired: "The coupon LEAKED20 is no longer available."
>   3. Expired: "The coupon SUMMER25 expired on Oct 31, 2025."
>   4. Product not in cart: "SERAPHINE50 applies only to Seraphine Home Hub, which isn't in your cart."
> - **`orders/admin.py`:** `CouponAdmin`, so coupons can be listed, searched, filtered by active/retired and edited in `/admin/`.
> - **`orders/migrations/0003_coupon.py`:** creates the coupon table. It only adds a table, so existing data is untouched.
> - **`conftest.py`:** four shared sample coupons for tests: `coupon`, `product_coupon`, `expired_coupon`, `retired_coupon`.
>
> **What the 29 new tests in `orders/test_coupons.py` check:**
> - **Math:** the order-wide percentage, a product coupon discounting only its own line, every unit of that product getting the discount, and 100% off.
> - **Rounding:** 15% of $19.99 comes to $3.00. 10% of $0.05 rounds *up* to $0.01, which proves we round half-up the way people do by hand.
> - **Rules:** every rejection message, the order they're checked in, an expiry at exactly the current moment counting as expired, a blank expiry never expiring, and "Seraphine Mini" not counting as Seraphine.
> - **Data safety:** percentages outside 1–100 are rejected, `thoughts10` and `THOUGHTS10` can't both exist, and a product with a coupon pointing at it can't be deleted.
>
> **One thing to know:** the site's timezone is UTC, so expiry dates in messages are shown in UTC. A coupon set to expire late in the evening US time would show the next day's date. If that matters, change `TIME_ZONE` in the settings.
>
> **Your manual check from the plan:** I didn't apply the migration to your local database. To try it yourself, run `uv run python manage.py migrate`, start the server, sign in as `admin` and add a coupon at `/admin/orders/coupon/`. Try typing a lowercase code: it should save in uppercase.
>
> Phase 2 next adds the discount fields to `Order` and makes `place_order` apply the coupon.

**User** · Nov 7, 2026, 11:48 PM

> Start Phase 2 of plans/coupons.md. Follow CLAUDE.md, run the required tests, and report the results before proceeding to Phase 3. Do not commit anything yet.

**Claude** · Nov 7, 2026, 11:48 PM

> I'll start by finding everywhere an `Order` gets created. The new `subtotal` field will be required, so every one of those places needs to supply it.
>
> *[Tools used: Bash — Find all Order creation sites and the seam test; Bash — Check database settings and seed order creation; Read — `orders/models.py`; Edit — `orders/models.py`; Edit — `orders/models.py`; Edit — `orders/models.py`; Edit — `orders/models.py`]*
>
> Now the migration. I'm writing it by hand in three steps so existing orders get the right `subtotal`, rather than a placeholder default:
>
> *[Tools used: Write — `orders/migrations/0004_order_coupon_snapshot.py`]*
>
> Now `place_order`, replacing the dormant seam:
>
> *[Tools used: Edit — `orders/services.py`; Edit — `orders/services.py`; Edit — `orders/services.py`; Bash — Add Decimal import to services module]*
>
> Now I'll replace the old "seam is ignored" test with the real Phase 2 tests.
>
> *[Tools used: Bash — Show the end of the services test file; Bash — Replace seam test with Phase 2 coupon tests; Bash — Fix docstring wrap, then format, lint, check migrations, run tests; Bash — Apply migrations to a copy of the dev database and verify the backfill; Bash — Run seed on the database copy, verify, clean up, show git status]*
>
> The seed works too. But `git status` lists **`accounts/views.py` as modified, and I haven't touched that file.** Let me see what changed.
>
> *[Tools used: Bash — Show the unexpected change to accounts views]*
>
> Phase 2 is done and the full test suite passes: **270 tests** (254 before, minus the old "coupon is ignored" test, plus 17 new ones). Ruff format and lint are clean, and the migration matches the models. Nothing is committed.
>
> **What changed:**
> - **`orders/models.py`:**
>   - `Order` has six new fields. `subtotal` and `discount_amount` hold the numbers. `coupon_code`, `coupon_percent_off` and `coupon_product_name` are the frozen copy of the coupon, and `coupon` is the link to the coupon itself, which becomes empty if the coupon is deleted.
>   - `Order.save()` fills in a missing `subtotal` as `total + discount_amount`. That's why the seed and the existing test fixtures didn't need changes.
> - **`orders/migrations/0004_order_coupon_snapshot.py`:** I wrote this by hand so existing orders get their real `subtotal` instead of a placeholder.
> - **`orders/services.py`:** `place_order` now uses `coupon_code`. It looks the code up (ignoring capitals), applies the discount, saves the frozen copy, and sets `total = subtotal − discount`. A blank code means full price. A bad code places no order and leaves the cart as it was.
>
> **Two choices I made that weren't spelled out in the plan:**
> 1. **`CouponError` is now a kind of `ValueError`.** The plan said to convert one into the other. This gets the same result with less code: anything that catches `place_order`'s existing errors catches coupon errors too.
> 2. **The automatic `subtotal` in `Order.save()`.** The alternative was editing four test files and the seed command to supply it.
>
> **What the new tests check:** full price with no coupon or a blank one, order-wide and product discounts, the frozen copy on the order, each of the four rejection messages leaving no order and the cart intact, and the automatic `subtotal`. The most important group covers your third requirement. Retiring, editing or deleting the coupon after an order is placed, or renaming the discounted product, leaves that order's numbers and receipt details unchanged.
>
> **Checks outside the test suite:** I ran the migration on a *copy* of your local database. All 54 existing orders got `subtotal = total`, and none were given a discount. Re-seeding the copy also worked, producing 52 orders, all with correct subtotals. I deleted the copy afterwards, so your real database hasn't been migrated yet. Run `uv run python manage.py migrate` when you're ready.
>
> **One unexpected change in your working tree:** `git status` shows `accounts/views.py` as modified. In Phase 1, `ruff format .` added one missing blank line between two classes in that file. It was already in your last commit unformatted, and has nothing to do with coupons. You can keep it as a separate small commit, or undo it with `git checkout accounts/views.py`.
>
> Phase 3 adds the coupon box and the "Apply" preview to the checkout page.

**User** · Nov 8, 2026, 12:06 AM

> Start Phase 3 of plans/coupons.md. Follow CLAUDE.md, run the required tests, and report the results before proceeding to Phase 4. Do not commit anything yet. Leave unrelated files unchanged.

**Claude** · Nov 8, 2026, 12:06 AM

> I'll read the checkout form, the checkout template, the existing HTMX partial pattern and the checkout tests before changing anything.
>
> *[Tools used: Bash — Read checkout form, template, and partials; Bash — Survey existing checkout form and view tests]*
>
> Let me check how the site's existing HTMX POST requests send the CSRF token, and whether the cart page already has an `oob_badge`-style pattern I can reuse.
>
> *[Tools used: Bash — Check HTMX CSRF setup, OOB pattern, and checkout tests; Edit — `orders/models.py`; Edit — `orders/models.py`; Bash — Add dataclass import to orders models]*
>
> Now the form. Its docstring promises "no `clean_*` methods", so I'll update that to explain the one exception.
>
> *[Tools used: Edit — `orders/forms.py`; Edit — `orders/forms.py`; Edit — `orders/forms.py`; Edit — `orders/views.py`; Edit — `orders/views.py`; Edit — `orders/views.py`; Edit — `orders/views.py`; Edit — `orders/urls.py`; Write — `templates/orders/partials/_order_summary.html`]*
>
> Now the checkout page template:
>
> *[Tools used: Edit — `templates/orders/checkout.html`; Edit — `templates/orders/checkout.html`; Edit — `templates/orders/checkout.html`; Edit — `templates/orders/checkout.html`; Write — `orders/test_checkout_coupons.py`]*
>
> Now I'll format **only the files I touched** this phase, so unrelated files stay as they are, and then run the full suite.
>
> *[Tools used: Bash — Format touched files, lint, check migrations, run full test suite]*

**Claude** · Nov 8, 2026, 12:14 AM

> *[Tools used: Bash — Read the declarative-form test, PRD rule, and login URL name]*
>
> *[Question dialog]* **Your PRD says CheckoutForm must have no clean_* methods (an existing test enforces this), but the coupon plan put clean_coupon_code on CheckoutForm. Checking a coupon needs the database and the customer's cart, so a simple field rule can't do it. How should Phase 3 resolve this?**
>
> - **Separate CouponForm (Recommended)** — A small CouponForm with its own clean_coupon_code checks the coupon. CheckoutForm stays exactly as the PRD describes and its test passes unchanged. The checkout view checks both forms. Both PRD promises still hold: a valid CheckoutForm plus a valid CouponForm always places an order. Costs a little more view code.
> - **Let place_order check it** — Keep a plain coupon_code field on CheckoutForm with no clean method. place_order rejects a bad coupon, and the view shows that error under the coupon box. Smallest change, but it breaks the PRD's other promise ('a valid form always results in a successful order'), because a form with a bad coupon would still count as valid.
> - **Change the PRD rule** — Keep clean_coupon_code on CheckoutForm as the plan says. Edit the PRD and the test so the one exception is allowed and documented. The plan stays as written, but the form is no longer a pure example of declarative validation.

**User** · Nov 8, 2026, 12:19 AM

> *[Answer chosen in the question dialog:]* **Separate CouponForm (Recommended)**

**Claude** · Nov 8, 2026, 12:19 AM

> *[Tools used: Bash — Restore CheckoutForm file to its committed state; Bash — Add CouponForm below the untouched CheckoutForm]*
>
> Now the checkout view validates both forms:
>
> *[Tools used: Read — `orders/views.py`; Read — `orders/views.py`; Edit — `orders/views.py`; Edit — `orders/views.py`; Edit — `orders/views.py`; Bash — Point checkout template at the coupon form]*
>
> One quick fix in the view: `kwargs.get("coupon_form") or ...` depends on a form object always counting as "truthy". An explicit `None` check is clearer.
>
> *[Tools used: Edit — `orders/views.py`; Read — `orders/test_checkout_coupons.py`; Bash — Rewrite form tests for CouponForm and fix the login URL name; Bash — Format touched files, lint, and rerun the full suite]*
>
> All **304 tests** pass. Let me confirm that only files belonging to this phase were touched.
>
> *[Tools used: Bash — Show working tree changes; Edit — `plans/coupons.md`; Edit — `plans/coupons.md`; Edit — `plans/coupons.md`]*
>
> Phase 3 is done and the full test suite passes: **304 tests** (270 before, plus 34 new). Ruff lint is clean, I formatted only the files I touched, and there are no new migrations. Nothing is committed, and I haven't started Phase 4.
>
> **Partway through, two tests failed:**
> 1. One of my new tests used the wrong login URL name. The site calls it `accounts:login`, and I've fixed the test.
> 2. An existing test enforces your PRD rule that `CheckoutForm` has no `clean_*` methods. My plan had broken it. You chose a separate `CouponForm`, so I restored `CheckoutForm` exactly as committed and built the coupon check as its own form. That existing test now passes unchanged. I also updated decision 6 and the Phase 3 tasks in `plans/coupons.md` so the plan matches the code.
>
> **What the customer gets:**
> - The checkout sidebar has a **Coupon code** box with an **Apply** button, just above the totals.
> - **Apply** previews the result without placing an order. The sidebar shows the subtotal, then either a discount line ("Coupon THOUGHTS10 (10% off) −$70.00") or the error message, then the new total. The amount on the **"Place order"** button updates to match.
> - **Place order** always sends whatever code is typed, even if the customer never clicked Apply, and the server checks it again. If the code is bad, no order is placed, everything they typed stays filled in, and the error is shown once. If the card is also wrong, both errors appear together.
> - If a coupon is retired between Apply and Place order, `place_order` catches it and the page explains why.
>
> **What changed:**
> - **`orders/forms.py`:** a new `CouponForm`. `CheckoutForm` is unchanged.
> - **`orders/models.py`:** `Cart.checkout_summary(code)` works out the subtotal, discount, total and any error message, for the page and the preview to display.
> - **`orders/views.py`:** `CheckoutView` checks both forms on every submit. The new `ApplyCouponView` handles the HTMX preview, accepts only POST and requires login.
> - **`orders/urls.py`:** a new URL, `orders:apply_coupon`.
> - **Templates:** `templates/orders/checkout.html` has the coupon box, and the new `templates/orders/partials/_order_summary.html` holds the summary.
>
> **What the 34 new tests in `orders/test_checkout_coupons.py` check:**
> - **`CouponForm`:** a blank code is allowed, codes ignore capitals, each of the four error messages appears, and `CheckoutForm` stays free of coupons.
> - **The summary:** totals with no code, a valid code and a bad code.
> - **The Apply preview:** login required, POST only, it returns the summary snippet rather than a whole page, it updates the button total, and it never places an order.
> - **Checkout:** a valid code places a discounted order, a blank code places a full-price order, and each bad code places none and keeps what was typed. Card and coupon errors appear together, and both backstop paths show their error.
>
> **Not checked yet:** the tests confirm the server returns the right HTML, but I haven't clicked through the page in a real browser. In particular, I haven't watched the Apply button pick up the typed code. The plan's manual check uses the seeded coupons, which arrive in Phase 5. To try it sooner:
> 1. Run `uv run python manage.py migrate`.
> 2. Create `THOUGHTS10` in `/admin/`.
> 3. As `customer`, apply it at checkout.
>
> I can also drive the browser and check it myself if you'd like.
>
> Phase 4 shows the discount on the confirmation page, the order history pages and the back-office order screens.

**User** · Nov 8, 2026, 12:23 AM

> Start Phase 4 of plans/coupons.md. Follow CLAUDE.md, run all required tests, and report the results before proceeding to Phase 5. Do not commit anything yet. Leave unrelated files unchanged.

**Claude** · Nov 8, 2026, 12:23 AM

> I'll read the three order pages that need the receipt summary.
>
> *[Tools used: Bash — Read order display templates; Bash — Locate the Order.number property; Bash — Add has_discount property and the receipt summary partial]*
>
> Now I'll add the partial to the three pages, just above each page's total:
>
> *[Tools used: Edit — `templates/orders/confirmation.html`; Edit — `templates/orders/order_detail.html`; Edit — `templates/orders/manage_order_detail.html`; Edit — `orders/admin.py`]*
>
> Now the tests:
>
> *[Tools used: Write — `orders/test_receipts.py`; Bash — Format touched files, lint, check migrations, run full suite]*

**User** · Nov 8, 2026, 12:24 AM

> *[Rejected the tool call above; it did not run.]*
>
> [Request interrupted by user for tool use]

**User** · Nov 8, 2026, 7:47 PM

> Resume Phase 4 of plans/coupons.md. The previous session was interrupted while writing orders/test_receipts.py. First inspect the existing changes so you don't duplicate work. Complete Phase 4, follow CLAUDE.md, and run the required tests. Report the results before proceeding to Phase 5. Do not commit anything yet, and leave unrelated files unchanged.

**Claude** · Nov 8, 2026, 7:47 PM

> I'll check what's already on disk before doing anything else.
>
> *[Tools used: Bash — Inspect Phase 4 changes already on disk; Bash — Show the end of the receipts test file]*
>
> The file is complete, so nothing needs rewriting. Now the step that was interrupted: format only this phase's Python files, lint, check migrations, and run the full suite.
>
> *[Tools used: Bash — Format Phase 4 files, lint, check migrations, run full suite]*

**Claude** · Nov 8, 2026, 7:52 PM

> Phase 4 is done and the full test suite passes: **322 tests** (304 before, plus 18 new). Ruff lint is clean, formatting changed nothing, and there are no new migrations. Nothing is committed, and Phase 5 hasn't started.
>
> **Resuming:** all of the interrupted session's code and its test file were already complete on disk. The only thing cut off was the test run, so I ran it without rewriting anything.
>
> **What changed:**
> - **The order model:** `Order.has_discount` is a new property that's true when a coupon took money off.
> - **A new receipt partial**, `templates/orders/partials/_receipt_summary.html`, shows "Subtotal" and a coupon line such as "Coupon THOUGHTS10 (10% off) −$70.00" or "Coupon SERAPHINE50 (50% off Seraphine Home Hub) −$349.99". It reads only the copy saved on the order, never the live coupon.
> - **Three pages show it** just above the total: the **confirmation** page, the **customer's order detail**, and the **back-office order detail**.
> - **Orders without a coupon look exactly as before.** The breakdown only appears when there's a discount.
> - **`OrderAdmin`** now lists each order's `coupon_code`.
> - **The order list pages are unchanged.** Their "Total" column already shows the amount actually charged.
>
> **What the 18 new tests in `orders/test_receipts.py` check**, mostly run against all three order pages:
> - order-wide and product discounts are shown
> - orders with no discount show no breakdown
> - a receipt still shows correctly after its coupon is deleted, which backs your rule that retiring a coupon never changes past orders
> - a receipt ignores later edits to the coupon (changing it to 50% and retiring it still shows "10% off −$70.00")
> - the order history shows the charged total
> - the admin list shows the code
>
> **One small difference from the plan's wording:** the plan described the product coupon line as "Coupon SERAPHINE50 — 50% off Seraphine". The receipts use the same format as the checkout summary from Phase 3, "Coupon SERAPHINE50 (50% off Seraphine Home Hub)", so customers see identical wording before and after paying.
>
> **Unrelated files:** none were touched this phase. `accounts/views.py` still has only the one-line formatting change from Phase 1.
>
> **Not checked yet:** as with Phase 3, the tests check the HTML the server returns, but I haven't looked at the pages in a browser.
>
> Phase 5 is next: the back-office Coupons tab, the four seed coupons, and the `CLAUDE.md` and `PROMPTS.md` updates.

**User** · Nov 8, 2026, 7:54 PM

> Start Phase 5 of plans/coupons.md. Follow CLAUDE.md and implement the back-office Coupons tab and four sample coupons. Run all required tests and report the results. Do not commit anything yet. Do not reset existing database data or run the seed command without asking me first. Leave unrelated files unchanged.

**Claude** · Nov 8, 2026, 7:55 PM

> I'll start by reading the existing product back-office code, since the Coupons tab should copy its patterns.
>
> *[Tools used: Bash — Read product back-office views, forms, URLs, and staff mixin; Bash — Read back-office shell and product management templates; Bash — Survey seed command structure, PROMPTS.md tail, and back-office tests]*
>
> Let me look at the seed command's main flow and the start of `PROMPTS.md`, which records entries newest-first.
>
> *[Tools used: Bash — Read seed flow, PROMPTS.md format, and back-office test setup; Bash — Check product URL patterns, field partial, and available manager; Edit — `orders/models.py`; Bash — Add the ManageCouponForm back-office form; Edit — `orders/models.py`; Edit — `orders/views.py`; Bash — Check view imports and file tail; Bash — Add coupon management views and URLs]*
>
> Now the templates and the new tab:
>
> *[Tools used: Write — `templates/orders/manage_coupons.html`; Write — `templates/orders/manage_coupon_form.html`; Edit — `templates/backoffice/base.html`; Bash — Add coupons to the seed command code without running it; Bash — Find the stale lines in CLAUDE.md; Bash — Show the deep-modules paragraph in CLAUDE.md; Bash — Update the two stale CLAUDE.md lines about coupons]*
>
> Line 40 runs past the file's wrapping width, so I'll rewrap that paragraph:
>
> *[Tools used: Edit — `CLAUDE.md`; Write — `orders/test_backoffice_coupons.py`]*
>
> Now I'll format only this phase's Python files, lint, check migrations, and run the full suite:
>
> *[Tools used: Bash — Format Phase 5 files, lint, check migrations, run full suite; Read — `orders/test_receipts.py`; Edit — `orders/test_receipts.py`; Bash — Rerun lint and the full suite after the test fix]*

**Claude** · Nov 8, 2026, 8:01 PM

> All **345 tests** pass. One final check of the working tree:
>
> *[Tools used: Bash — Show working tree and Phase 5 non-orders changes]*
>
> Phase 5 is implemented and the full test suite passes: **345 tests** (322 before, plus 23 new). Ruff lint is clean and there are no new migrations. Nothing is committed. **I haven't run the seed command or touched your database**, so the four sample coupons exist only in the seed code so far.
>
> **The Coupons tab** sits between Orders and Dashboard in the back office:
> - **List:** each coupon shows its code, discount, "Applies to" (a product or "Whole order"), its expiry (or "Never"), and an **Active / Expired / Retired** badge. An empty store shows a "No coupons yet" screen.
> - **Add and Edit:** the code is saved in uppercase. A duplicate in any capitalization ("thoughts10") shows a form error. The percentage must be 1–100. The product menu lists available products plus "Whole order".
> - **Retiring:** edit the coupon and switch off "Active". There's deliberately no delete.
> - **What changed:** the form is `ManageCouponForm` in `orders/forms.py`, the screens are three views in `orders/views.py` with matching URLs, and there are two new templates plus the tab in `templates/backoffice/base.html`. The model also has a new `Coupon.status` property for the badges.
>
> **Sample coupons in the seed:** `THOUGHTS10` (10% off the whole order), `SERAPHINE50` (50% off Seraphine), `SUMMER25` (expired 60 days before the seed runs) and `LEAKED20` (retired). No seeded orders use them. I also fixed a crash the seed would otherwise have hit: it now deletes coupons *before* products. Without that, `SERAPHINE50` would block Seraphine from being deleted on the second seed run.
>
> **One test failure along the way:** my Phase 4 receipt test checked that the word "Coupon" never appears on a page for an order without a discount. The new "Coupons" tab broke that assumption. I changed the test to look for the actual breakdown text ("Coupon ", "% off", "−$"). The app itself was fine.
>
> **What the 23 new tests in `orders/test_backoffice_coupons.py` check:**
> - **Access:** anonymous visitors are sent to login, customers get 403, and staff get the page. There's no delete URL.
> - **The tab and list:** the tab appears and highlights correctly, the empty state shows, and each status badge is right.
> - **Create and edit:** creating, editing and retiring all work. Retiring a coupon from the staff screen leaves an already-placed order's $629.98 total unchanged.
> - **The form's rules:** the percentage bounds, duplicate codes, the required code, and the product menu all behave as described.
>
> **Other files:**
> - **`CLAUDE.md`:** I updated the two lines that still called the coupon seam "dormant", since that would mislead future sessions.
> - **`PROMPTS.md`:** not touched. It says entries are added only when you ask with the logging prompt, even though the plan listed it.
> - **Unrelated files:** none changed. `accounts/views.py` still has only the Phase 1 formatting change.
>
> **Still to do:**
> 1. **Try the seed safely:** I can run it against a throwaway copy of your database in the scratchpad and confirm the four coupons are created and that seeding twice works. That's the one seed path no test covers, since tests never run the seed. Your real database wouldn't be touched. Should I go ahead?
> 2. **The plan's manual check:** this needs the coupons in your real database, which means either running the seed yourself or creating them in the Coupons tab. Then sign in as `employee`, retire `THOUGHTS10`, check that checkout rejects it, and check that a past order that used it is unchanged.

**User** · Nov 8, 2026, 8:05 PM

> Yes. Test the seed command against a temporary copy of my database only. Verify that all four coupons are created correctly and that running the seed twice doesn't cause problems. Do not modify or reset my real database. Report the results and stop. Do not commit anything yet.

**Claude** · Nov 8, 2026, 8:05 PM

> I'll use the same approach as in Phase 2: copy the database into the scratchpad and point Django at the copy through a temporary settings file. First I'll record a checksum of your real database, so I can prove afterwards that it wasn't touched.
>
> *[Tools used: Bash — Checksum the real database, make a scratch copy, confirm the copy is in use; Bash — Write verification script and migrate the scratch copy; Bash — Run the seed twice on the copy and verify after each run]*
>
> Both runs passed every check. Last step: confirm your real database is byte-for-byte unchanged, then delete the scratch copy.
>
> *[Tools used: Bash — Verify real database checksum is unchanged and delete the scratch copy]*
>
> The seed works on a copy of your database: all four coupons are created correctly, and running it twice causes no problems. Your real database is untouched and nothing is committed.
>
> **Your real database:**
> - Its SHA-256 checksum is the same before and after (`37918a1c…c562`), and its size and timestamp haven't changed.
> - It still has migration `0004` unapplied, exactly as before.
> - All the work happened on a copy in the scratchpad, which I've deleted.
>
> **Seed runs on the copy:** first I applied migration `0004` to the copy, since it was missing there too. Both seed runs then completed and printed the same summary: "Seeded 6 categories, 12 tags, 34 products, 12 users, 52 orders, **4 coupons**, and a live cart for 'customer'."
>
> **Coupon checks**, all passing after both runs:
>
> | Code | Discount | Applies to | Expiry | Status |
> |---|---|---|---|---|
> | `THOUGHTS10` | 10% | Whole order | Never | Active |
> | `SERAPHINE50` | 50% | Seraphine | Never | Active |
> | `SUMMER25` | 25% | Whole order | Sep 10, 2026 (60 days before the seed ran) | Expired |
> | `LEAKED20` | 20% | Whole order | Never | Retired |
>
> None of the 52 seeded orders uses a coupon, as the plan intended.
>
> **Checkout behavior:** I used a temporary cart that was rolled back afterwards, so nothing was saved even in the copy.
> - `THOUGHTS10` on a $99.00 Calm Collar takes off **$9.90**.
> - `SERAPHINE50` without Seraphine in the cart says "SERAPHINE50 applies only to Seraphine, which isn't in your cart."
> - `SERAPHINE50` with Seraphine ($249.00) in the cart takes off **$124.50**.
> - `SUMMER25` says "The coupon SUMMER25 expired on Sep 10, 2026."
> - `LEAKED20` says "The coupon LEAKED20 is no longer available."
>
> **Running it twice:** the second run is the one that would have crashed before I fixed the wipe order, because `SERAPHINE50` already existed and protects Seraphine from deletion. It finished normally and produced the same four coupons with new IDs (5–8 instead of 1–4), so the old rows were replaced rather than duplicated.
>
> **Things to know before using it on your real database:**
> - You'll need to run `uv run python manage.py migrate` first, then `uv run python manage.py seed`.
> - The seed is destructive: it wipes the demo data, and now that includes any coupons you've created yourself.
> - The `SUMMER25` expiry date depends on when the seed runs, so its message will show a different date each time.
>
> I've stopped here.

**User** · Nov 8, 2026, 8:37 PM

> Review the completed discount coupon implementation against plans/coupons.md and the Homework 4 requirements. Identify 2-3 meaningful improvements we could make after the initial feature commit. Explain each in beginner-friendly language.
>
> Do not modify any files, run the seed command, or commit anything yet. Report your findings and stop.

**Claude** · Nov 8, 2026, 8:37 PM

> I'll start by looking for a written Homework 4 spec in the repo, and re-read the plan's requirements section.
>
> *[Tools used: Bash — Search for a Homework 4 spec and show the plan's requirements; Bash — Probe admin duplicate-code handling in a throwaway test, then clean up]*
>
> The probe didn't run: pytest-django looked for the project in the wrong folder. Your database is still unchanged (checksum OK). I'll retry with the Python path set explicitly.
>
> *[Tools used: Bash — Rerun the admin probe with explicit Python path, then clean up]*
>
> I reviewed the code against the plan and your four requirements. **All four requirements are met and tested.** Below are three improvements worth making after the first commit. The first is a real bug I confirmed with a throwaway test. Nothing in your project or database changed: the test ran in pytest's temporary database, your real database's checksum is unchanged, and the probe file is deleted.
>
> ## Requirements check
>
> | Requirement | Met? | Proven by |
> |---|---|---|
> | 1. Customers enter a code at checkout and get a discount | Yes | `orders/test_checkout_coupons.py` (preview, discounted checkout) |
> | 2. Expired coupons are rejected with a clear message | Yes | "The coupon SUMMER25 expired on Oct 31, 2025." is tested in the model, the form, the preview and the checkout page |
> | 3. Retiring a coupon never changes past orders | Yes | Tests cover retiring, editing and deleting the coupon, and retiring it from the staff screen; the order's numbers and receipt stay the same |
> | 4. Order-wide and product-specific discounts | Yes | THOUGHTS10 and SERAPHINE50 are tested through the math, checkout, receipts and seed |
>
> ## Improvement 1: The Django admin crashes on a duplicate code typed in lowercase (confirmed bug)
>
> **What happens:** if `THOUGHTS10` exists and someone adds `thoughts10` in Django's built-in `/admin/`, the page crashes with a **500 Server Error** instead of saying "this code already exists." My probe test confirmed the 500, and no duplicate was saved.
>
> **Why:** the duplicate check runs *before* the code is uppercased. It looks for "thoughts10", finds nothing, and passes. Then `Coupon.save()` uppercases it to "THOUGHTS10", and the database rejects the duplicate with an error the form isn't set up to catch. The back-office Coupons tab doesn't have this bug, because `ManageCouponForm.clean_code` uppercases first. The admin uses Django's default form, which skips that step.
>
> **There are two related gaps in the admin**, which skips the rules the back office enforces:
> - The admin lets someone **delete** a coupon, even though the design says coupons are retired, never deleted.
> - `OrderAdmin` has no read-only fields, so an admin could hand-edit an order's `total` or `discount_amount` and break the rule `total = subtotal − discount`. That works against requirement 3: a placed order is supposed to be frozen.
>
> **The fix (small):**
> - Have `CouponAdmin` use `ManageCouponForm`.
> - Turn off deleting in the admin.
> - Make the order's money and coupon fields read-only in `OrderAdmin`.
> - Add a test for each.
>
> ## Improvement 2: Pressing Enter in the coupon box places the order
>
> **What happens:** a customer types `THOUGHTS10` and presses **Enter**, expecting it to work like "Apply". The coupon box belongs to the checkout form (through `form="checkout-form"`), and in a browser, Enter in a form's text box submits that form. If the address and card are already filled in, **the order is placed immediately**.
>
> **Why it matters:** the whole point of decision 6 was that customers see the final price before paying. They'd never pay *more* than the button showed, because a bad code blocks the order. But a customer who just wanted to check a code would be surprised to find they'd placed an order.
>
> **Caveat:** this comes from how browsers handle forms, not from a test. Server-side tests can't press keys, and I haven't tried it in a real browser.
>
> **The fix (medium):**
> - Give the coupon box its own small HTMX form, so Enter means "Apply".
> - When a code applies, the summary snippet includes a hidden copy of it that belongs to the checkout form, so "Place order" still sends it.
>
> The trade-off is that a code typed but never applied wouldn't be sent. The summary would need a hint like "Press Apply to use this code."
>
> ## Improvement 3: Expiry dates are in UTC, but the store is in Texas
>
> **What happens:** `TIME_ZONE = "UTC"` in `config/settings.py`. Say staff want a coupon to end at 11:59 PM on Oct 31, Texas time. That moment is **5:59 AM on Nov 1 in UTC**. So staff have to convert times themselves (the form says "Expires at (UTC)"), and the expired message tells customers "expired on **Nov 1**" when the store means Oct 31.
>
> **Why it matters:** requirement 2 asks for a *clear* error message, and a date that's off by one day isn't clear.
>
> **The fix (small change, but worth testing):** set `TIME_ZONE = "America/Chicago"`. Django still *stores* every time in UTC; the setting only changes how times are shown and how typed-in times are read.
>
> The catch is that it applies to the whole site, so order dates and the dashboard's grouping by day would also move to Texas time. That's probably what you want, but tests that use fixed dates would need checking.
>
> ## Also worth mentioning
>
> The Coupons tab doesn't show **how many orders used each coupon**. That's a useful number for staff, and an easy addition later: count orders by their saved `coupon_code`.
>
> ## My recommendation
>
> Do **Improvement 1** first, right after the feature commit. It's a confirmed crash with a small, well-understood fix. Improvement 2 is the biggest experience issue for customers, and Improvement 3 is a one-line setting that needs a careful test run. I haven't changed anything; tell me which ones to do.

**User** · Nov 8, 2026, 8:39 PM

> Before the first Homework 4 commit, review git status and git diff. Confirm which files belong to the completed coupon feature, identify any unrelated changes, and run the full test suite.
>
> Do not fix the improvements yet. Do not run the seed command. Do not modify files or commit anything. Report the results and stop.

**Claude** · Nov 8, 2026, 8:39 PM

> *[Tools used: Bash — Show git status, diff summary, untracked files, and suspect diffs; Bash — Scan the full diff for unrelated hunks, debug code, and removed lines; Bash — Run lint, format check, migration check, system check, and full test suite; Bash — Confirm the real database checksum and that git status is unchanged; Bash — Inspect the real database read-only to explain the checksum change]*
>
> I've found the cause, and it's nothing to worry about. **The database changed because you used the app, not because of anything I ran.** The evidence, read in read-only mode:
> - Migration `0004` is now applied. I only ever applied it to scratch copies.
> - There are 4 coupons, but they aren't the seed's set: `SPRING20` exists, `LEAKED20` doesn't, and all 56 orders are still there. So the seed wasn't run; these were created by hand.
> - `employee` signed in at 8:14 PM your time. Two new orders were placed at 8:24 PM and 8:30 PM: **$89.10** (a $99.00 item with THOUGHTS10's 10% off) and **$124.50** (Seraphine at $249.00 with SERAPHINE50's 50% off). `THOUGHTS10` is now **retired**. The file was last modified at 8:37 PM.
>
> That's the plan's manual check: create coupons, place discounted orders, retire `THOUGHTS10`. All my commands in this review only read the database (`check`, `makemigrations --check`, `showmigrations`), and pytest uses its own separate test database.
>
> ## Results
>
> All checks pass, and no files were modified or committed:
>
> | Check | Result |
> |---|---|
> | `uv run pytest` | **345 passed** |
> | `ruff check .` | All checks passed |
> | `ruff format --check .` | 58 files already formatted |
> | `makemigrations --check` | No changes detected (models and migrations match) |
> | `manage.py check` | No issues |
> | `git diff --check` | No whitespace errors or conflict markers |
> | Diff scan | No debug prints, TODOs or secrets; every removed line is a coupon-related replacement |
>
> ## Files in the coupon feature (26)
>
> **Changed (15):**
> - `orders/`: `models.py`, `services.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `test_services.py`
> - `conftest.py` (the coupon fixtures)
> - `products/management/commands/seed.py` (the sample coupons and the wipe-order fix)
> - Templates: `templates/backoffice/base.html` (Coupons tab), `templates/orders/checkout.html`, `confirmation.html`, `order_detail.html`, `manage_order_detail.html`
> - `CLAUDE.md` (the two stale "dormant seam" lines)
>
> **New (11):**
> - Migrations: `orders/migrations/0003_coupon.py`, `0004_order_coupon_snapshot.py`
> - Tests: `orders/test_coupons.py`, `test_checkout_coupons.py`, `test_receipts.py`, `test_backoffice_coupons.py`
> - Templates: `templates/orders/manage_coupons.html`, `manage_coupon_form.html`, `partials/_order_summary.html`, `partials/_receipt_summary.html`
> - `plans/coupons.md`
>
> ## Unrelated changes (1)
>
> - **`accounts/views.py`:** one added blank line between two classes. `ruff format .` added it back in Phase 1. It's a valid formatting fix (your committed file was missing it), but it has nothing to do with coupons. You can leave it out of the coupon commit and commit it separately as something like "Format accounts views", or undo it with `git checkout accounts/views.py`.
>
> ## Two minor notes
>
> - **Line-ending warnings** ("LF will be replaced by CRLF") on three files are Git on Windows converting line endings. They're harmless and don't affect the diff.
> - **Nothing is staged yet.** For the coupon commit, stage the 26 files above by name rather than using `git add .`, so `accounts/views.py` stays out.
>
> I've stopped here.

**User** · Nov 8, 2026, 8:43 PM

> Stage only the 26 files identified in your review as belonging to the completed Homework 4 coupon feature. Do not stage accounts/views.py or any unrelated changes.
>
> Create the first commit with the message "Add discount coupon feature".
>
> After committing, show me the commit hash and git status. Do not push yet, do not implement any improvements, and do not modify any other files.

**Claude** · Nov 8, 2026, 8:43 PM

> I'll stage exactly the 26 files by name, then check what's staged before committing.
>
> *[Tools used: Bash — Stage the 26 coupon feature files and verify the staged set]*
>
> Exactly 26 files are staged, and `accounts/views.py` is the only file left unstaged. Committing now:
>
> *[Tools used: Bash — Create the coupon commit and show its hash and git status]*
>
> The coupon feature is committed locally and hasn't been pushed.
>
> **Commit:** `63ea2e85d158d2fa700c9d2ba53b85c658283bc1` (short form `63ea2e8`)
> - **Message:** "Add discount coupon feature". I added a `Co-Authored-By: Claude` line below it, which is the standard attribution for commits I create.
> - **Contents:** exactly the 26 coupon files: 26 files changed, 2,151 insertions, 35 deletions.
>
> **`git status`:**
> ```
> On branch main
> Your branch is ahead of 'origin/main' by 1 commit.
>   (use "git push" to publish your local commits)
>
> Changes not staged for commit:
> 	modified:   accounts/views.py
> ```
>
> `accounts/views.py` was left out as you asked, and it still has its one-line formatting change, uncommitted. No other files were changed and none of the improvements were started.

**User** · Nov 8, 2026, 8:44 PM

> Implement Improvement 1 from your Homework 4 coupon code review: the confirmed crash you identified.
>
> First explain the cause of the crash. Then make the smallest appropriate fix and add an automated regression test that would have caught the problem.
>
> Run the relevant tests and full test suite. Report the results and explain the fix in beginner-friendly language.
>
> Do not commit or push anything yet. Leave accounts/views.py and all unrelated files unchanged.

**Claude** · Nov 8, 2026, 8:44 PM

> ## What causes the crash
>
> Coupon codes are case-insensitive. The app enforces that by uppercasing every code inside `Coupon.save()` (`orders/models.py`). The problem is **when** that happens. When someone submits a form in Django's admin, these steps run in order:
>
> 1. **Validate the form**, including the uniqueness check: "Is there already a coupon with this code?"
> 2. **Save** the coupon, which is where `save()` uppercases the code.
>
> Typing `thoughts10` while `THOUGHTS10` exists goes like this:
> - **Step 1** searches for `thoughts10`. SQLite compares text with case sensitivity, so it finds nothing, and validation passes.
> - **Step 2** uppercases the code to `THOUGHTS10`, and the database's `unique` rule rejects the insert. That raises an `IntegrityError`, which the form isn't designed to handle, so the page crashes with a **500 error**.
>
> The back-office Coupons tab doesn't crash, because `ManageCouponForm.clean_code` uppercases the code during step 1. The admin uses Django's default form, which doesn't have that method.
>
> **The smallest correct fix** is to move the uppercasing *into validation* at the model level. Django calls a model's `clean()` method during step 1, right before the uniqueness check. Adding the uppercasing there fixes the admin, and any other form built on the `Coupon` model gets the fix automatically.
>
> First I'll write the regression tests and **watch them fail** against the current code, which shows they really catch this bug. Then I'll apply the fix.
>
> *[Tools used: Bash — Check test imports and Coupon.save location; Bash — Add regression tests and run them against the unfixed code; Edit — `orders/models.py`; Bash — Run the regression tests and all coupon-related tests]*
>
> All four regression tests pass now, along with all 133 coupon-related tests. Next, lint, a format check on the two touched files, the migration check, and the full suite:
>
> *[Tools used: Bash — Format check, lint, migration check, full suite, and git status; Edit — `orders/models.py`; Bash — Recheck lint, rerun regression tests and full suite, show git status]*

**Claude** · Nov 8, 2026, 8:48 PM

> I fixed the admin crash: typing a lowercase version of an existing coupon code now shows an error message on the form instead of crashing the page. The full test suite passes (**349 tests**: the 345 from before plus 4 new ones). Nothing is committed or pushed.
>
> ## Why it crashed
>
> Coupon codes ignore capital letters, so the app stores them all in uppercase. That uppercasing only happened at the moment of **saving**. Django's admin works in two steps:
>
> 1. **Check the form.** One check is "does a coupon with this code already exist?"
> 2. **Save it.**
>
> If `THOUGHTS10` already exists and you type `thoughts10`, step 1 looks for `thoughts10`, finds nothing, and lets it through. Step 2 then uppercases it to `THOUGHTS10`, and the database refuses to store a second coupon with that code. The form had no way to handle that refusal, so the page crashed with a "500 Server Error."
>
> ## The fix
>
> I added a `clean()` method to the `Coupon` model in `orders/models.py`, which uppercases the code. Django runs `clean()` during step 1, right before the duplicate check. Now the check compares `THOUGHTS10` to `THOUGHTS10`, catches the duplicate, and shows Django's normal message: **"Coupon with this Code already exists."**
>
> Because the fix is in the model rather than in one form, every form built on `Coupon` gets it, including the Django admin. `save()` still uppercases too, as a safety net for code that creates coupons directly, such as the seed and tests.
>
> The fix is 11 lines in `orders/models.py`, and only one line inside `clean()` does the work. I also moved `clean()` below `save()` because ruff requires Django's standard method order.
>
> ## The regression tests
>
> I added four tests to `orders/test_coupons.py`. I ran them **before** fixing anything, and the admin test hit the same crash I had found in my review. That shows the tests really catch this bug.
>
> | Test | Before the fix | After |
> |---|---|---|
> | Admin rejects `thoughts10` when `THOUGHTS10` exists, with no crash | Crashed (500) | Passes |
> | The model's validation uppercases the code | Failed | Passes |
> | The model's validation rejects a duplicate typed in another case | Failed | Passes |
> | Admin still adds a new code (`spring20` is saved as `SPRING20`) | Passed | Passes |
>
> The last row was already passing; it's there to make sure the fix doesn't break normal adding.
>
> ## Checks
>
> | Check | Result |
> |---|---|
> | The 4 new tests | 4 passed |
> | All coupon-related test files | 133 passed |
> | Full suite | **349 passed** |
> | `ruff check .` | All checks passed |
> | `ruff format --check` on both changed files | Already formatted |
> | Migrations | No changes needed (a `clean()` method doesn't change the database) |
>
> ## Files
>
> `git status` shows two changed files from this fix, `orders/models.py` and `orders/test_coupons.py`. `accounts/views.py` still has its old formatting change; I didn't touch it.
>
> ## Not fixed yet
>
> Two smaller admin issues from the same part of the review are still open: the admin can delete coupons, and admins can edit an order's money fields. You asked only for the crash, so I left both alone.

**User** · Nov 8, 2026, 8:52 PM

> Stage only the files changed for Improvement 1 (the duplicate coupon code admin crash fix and its regression tests).
>
> Create the second commit with the message "Fix duplicate coupon code admin crash".
>
> Do not include accounts/views.py or unrelated changes.
>
> After committing, report the commit hash and git status. Do not push yet or make any additional changes.

**Claude** · Nov 8, 2026, 8:52 PM

> *[Tools used: Bash — Stage the two Improvement 1 files and verify the staged set]*
>
> Only the two fix files are staged, and `accounts/views.py` stays unstaged. Committing:
>
> *[Tools used: Bash — Create the fix commit and show hash, history, and git status]*
>
> The crash fix is committed as the second commit, and nothing has been pushed.
>
> **Commit:** `244c92e1afb74f0e282ce2386a598a482dd6aa20` (short form `244c92e`)
> - **Message:** "Fix duplicate coupon code admin crash", with the same `Co-Authored-By: Claude` line as the first commit.
> - **Contents:** only the two files from the fix: `orders/models.py` (+11 lines) and `orders/test_coupons.py` (+54 lines).
>
> **Recent history:**
> ```
> 244c92e Fix duplicate coupon code admin crash
> 63ea2e8 Add discount coupon feature
> cc887d9 Improve saved addresses page heading
> ```
>
> **`git status`:**
> ```
> On branch main
> Your branch is ahead of 'origin/main' by 2 commits.
>   (use "git push" to publish your local commits)
>
> Changes not staged for commit:
> 	modified:   accounts/views.py
> ```
>
> `accounts/views.py` was left out and still has its one-line formatting change, uncommitted.

**User** · Nov 8, 2026, 8:55 PM

> Review PROMPTS.md and the available Claude Code session history for Homework 4.
>
> Append the Homework 4 interaction transcript to PROMPTS.md, preserving the existing entries from previous assignments.
>
> Include the /grill-me design interview, implementation phases, testing, code review, and duplicate coupon code crash fix.
>
> Do not invent or reconstruct missing conversation messages. Tell me if any session history is unavailable.
>
> Do not commit or push anything yet. Do not modify any files other than PROMPTS.md.

**Claude** · Nov 8, 2026, 8:55 PM

> I'll start by re-reading `PROMPTS.md` in full to see its format rules and existing entries, and by checking what Claude Code session files exist on disk for this project.
>
> *[Tools used: Bash — Outline PROMPTS.md and list Claude Code session files for this project; Bash — Check whether the other recent session contains coupon work; Bash — Extract this session's user prompts and check for compaction; Read — `PROMPTS.md`; Edit — `PROMPTS.md`]*
>
> One sentence came out garbled ("Improvements 1's…"). I'll fix it, then confirm the old entry is byte-for-byte unchanged and that `PROMPTS.md` is the only file touched.
>
> *[Tools used: Edit — `PROMPTS.md`; Bash — Verify the old PROMPTS.md content is untouched and only PROMPTS.md changed]*
>
> I added the Homework 4 log to `PROMPTS.md`, and nothing else changed. Nothing is committed or pushed.
>
> **Where it went:** at the **top** of the log, above the Featured Products entry, because the file's rules say "New entries go at the top." The existing header and the Featured Products entry are byte-for-byte unchanged (I compared them against the committed version), and the diff is 193 lines added, 0 removed.
>
> **What the entry contains:** it follows the file's required shape (date heading, then Prompts, then Summary) and covers everything you listed:
> - **All 25 prompts, quoted exactly:**
>   - the `/grill-me` request and your 9 interview answers, each labeled with the question it answered so "A" or "B" makes sense on its own
>   - the five phase prompts, plus the Phase 4 resume
>   - your answer to my Phase 3 `CouponForm` question
>   - the Phase 4 interruption
>   - the seed test, the review, the pre-commit audit, both commit requests, the crash fix, and this request
> - **Outcome:** each phase's work with the test count after it (225 → 254 → 270 → 304 → 322 → 345 → 349), the seed test on a database copy, the review's findings, and both commits (`63ea2e8` and `244c92e`).
> - **Deviations:** you accepted every design recommendation and made one plan change (`CouponForm`). It also lists the choices I made on my own, and the improvements still open.
> - **Sideways:** the stray formatting change to `accounts/views.py`, the conflict with the PRD rule, the wrong login URL in a test, the interruption, the test that broke when the Coupons tab was added, the seed crash I caught before running it, the probe that failed to start, the database checksum change, and the method-order lint fix.
>
> **Session history:** **nothing for Homework 4 is missing.** All of it happened in this one Claude Code session, and its saved transcript on disk is complete: no parts were summarized away, and all 24 of your typed messages are there. The other two session files for this project cover earlier work (the address book and Featured Products), not coupons. Two limits:
> - **My replies aren't copied word for word.** The file's format records your prompts exactly and summarizes what I did. A full copy of my replies would be thousands of lines. If your assignment needs the complete back-and-forth, tell me and I'll think about how to include it.
> - **Your own testing outside this chat isn't in any session history.** You applied the migration, created coupons, placed two orders and retired THOUGHTS10. The entry mentions that only because I found it in the database during the pre-commit audit, and it says so; I didn't reconstruct any conversation for it.
>
> **Files:** `git status` shows `PROMPTS.md` (this entry) and `accounts/views.py` (its old one-line formatting change, untouched).

**User** · Nov 8, 2026, 8:57 PM

> Review the Homework 4 instructions and compare the PROMPTS.md entry you just added against the exact transcript requirement.
>
> Does the current entry fully satisfy the assignment, or does it require the complete back-and-forth conversation?
>
> Do not modify any files yet. Explain your findings and stop.

**Claude** · Nov 8, 2026, 8:57 PM

> I need the actual Homework 4 instructions to answer this, and my earlier search found no instruction file inside the project. I'll search the project's text files again for anything about transcripts, and look one level up in your course folder.
>
> *[Tools used: Bash — Search the repo and course folder for homework instructions; Bash — Measure the size of the full conversation text in this session]*
>
> I can't confirm the entry satisfies Homework 4, because I can't read the Homework 4 instructions: they aren't in the project or in your course folder. So the comparison has to go against the wording in your own prompts and in `PROMPTS.md`. On that evidence, **the entry probably falls short if the assignment asks for a transcript.**
>
> ## What the entry satisfies
>
> It follows the format `PROMPTS.md` itself defines: every prompt you gave, in order (including the interruption and your answer to my Phase 3 question), followed by a summary of the outcome, the deviations, and what went wrong.
>
> ## Why it probably isn't a "transcript"
>
> Your request asked me to "append the Homework 4 interaction transcript" and to include "the /grill-me design interview." A transcript normally means **both sides** of the conversation, and the entry only has your side.
>
> The `/grill-me` interview is where this matters most. The entry records your answers ("A", "B", "C") with a short bracketed label, but leaves out what an interview transcript would show:
> - my nine questions
> - the options for each and what each one gives up
> - my recommendation and the reason for it
>
> That's where the design reasoning lives, and it's probably what an instructor wants to see.
>
> It also leaves out every reply I gave during the phases, the review and the fix: what I found, what I asked, and what I reported.
>
> One smaller accuracy point: the entry says prompts are "quoted exactly." The words are exact, but I joined some multi-paragraph prompts into single paragraphs. A strict transcript would keep the original line breaks.
>
> ## Size of a complete transcript
>
> - **Your messages:** 25, about 800 words.
> - **My replies:** 66, about 10,400 words.
> - **Tool calls:** 138 (commands, file edits and test runs). Copying all of those, with their output, would add thousands of lines that are mostly noise.
>
> All of it is saved on disk, so **nothing would need to be reconstructed**. Your messages and my replies, about 11,000 words, can be exported directly.
>
> ## Options
>
> 1. **Keep the current entry.** This is enough if the assignment only asks for the prompts you gave, which is what the `PROMPTS.md` header describes.
> 2. **Add the full `/grill-me` exchange.** Each of my questions, its options and recommendation, and your answer. This fixes the biggest gap, at roughly 2,500 more words.
> 3. **Add the complete conversation:** every message from you and every reply from me, in order, exported from the saved session. Tool calls would be left out, but noted wherever they happened.
>
> **My recommendation:** check the exact wording in the Homework 4 instructions. If they say "transcript" or "complete conversation," choose **option 3**. If they only ask for "prompts," the current entry is fine, though **option 2** is still worth adding because the interview is the core of this assignment.
>
> I haven't changed anything. If you paste the assignment's transcript requirement here, I can tell you which option it calls for.

**User** · Nov 8, 2026, 8:59 PM

> Choose Option 3. Append the complete Homework 4 Claude Code conversation to PROMPTS.md, including my messages and your responses in chronological order.
>
> Use the actual saved session history. Do not invent missing messages. You may omit tool-call details, but indicate where tools were used.
>
> Preserve all previous assignment entries in PROMPTS.md.
>
> Do not modify any other files, commit, or push. Report what was added and whether any conversation history was unavailable.

## 2026-10-31 — Featured products: `is_featured` field and "Featured" badges

### Prompts
1. "Add an is_featured BooleanField to the Product model in products/models.py,
   with default=False. Do not add any badges or modify the templates yet. Only
   make the model change."
2. "Add a "Featured" badge to both the product catalog listing and the
   individual product detail page. The badge should only appear when a
   product's is_featured field is True. Use the existing Tailwind/DaisyUI
   styling and keep the changes limited to the necessary templates. Do not
   change the Product model or create any migrations."
3. "Create or update PROMPTS.md in the project root. Under today's date,
   document the prompts I gave you during this Featured Products homework
   session, including any corrections, what you changed, and the results.
   Include the model change, migration, Featured badges, and successful
   tests. Keep the newest session first if the file already exists. Do not
   modify any other files."
4. "Update only the Featured Products session entry in PROMPTS.md. Correct
   the summary to reflect that I marked Seraphine, SoulSear Mark II, and
   SoulSear Mark I as featured through Django Admin. I also discovered that
   Seraphine Doorbell was accidentally featured, unchecked it, and verified
   the correction. I confirmed the badges appeared in the catalog and on
   Seraphine's individual product page. Keep the original prompts and
   existing log entries intact. Do not modify any other files."

### Summary
- **Outcome:**
  - Model: added `is_featured = models.BooleanField(default=False)` to
    `Product` in `products/models.py`, directly after `is_available`.
  - Migration: the agent did not create one, as instructed. It suggested
    `makemigrations products` and `migrate`. Before the badge work, the
    agent confirmed that `products/migrations/0003_product_is_featured.py`
    already existed, created outside the agent's edits.
  - Badges: added `<span class="badge badge-secondary">Featured</span>`,
    shown only when `product.is_featured` is True, to
    `templates/products/catalog.html` (first in each card's badge row) and
    `templates/products/detail.html` (next to the stock badge, with
    `flex flex-wrap gap-2` added to the wrapper `div` for spacing).
  - Tests: `uv run pytest` passed, 164 tests.
  - Featured data (user, through Django Admin): marked Seraphine,
    SoulSear Mark II, and SoulSear Mark I as featured.
  - Manual verification (user): confirmed the "Featured" badge appears in
    the catalog and on Seraphine's product detail page.
  - Log: this entry added to `PROMPTS.md`.
- **Deviations:** none. No recommendations were overridden. The agent's
  offer to generate the migration in turn 1 was not taken up through the
  agent.
- **Sideways:** no agent-side failures. While setting featured products
  in Django Admin, the user found that Seraphine Doorbell had been featured
  by mistake, unchecked it, and verified the correction. The seed data
  doesn't set `is_featured`, so re-running `seed` will clear these choices.
  The first version of this summary said no products were featured. It was
  corrected in prompt 4.
