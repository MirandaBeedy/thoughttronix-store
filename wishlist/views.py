"""Wishlist views — thin per the architecture convention.

Every view requires sign-in and works only on ``request.user``'s own
wishlist; nothing is ever fetched by a bare wishlist pk, so staff and
superusers get no special access. Product lookups use all products, not
just available ones: a wishlist may hold things that aren't for sale.

Add and remove are two separate, repeat-safe endpoints (no toggle), so the
server always does what the button the customer clicked said.

The mutating views use ``HtmxLoginRequiredMixin``: a signed-out HTMX click
(an expired session) navigates the whole page to sign-in via
``HX-Redirect`` instead of swapping the sign-in page into the button.
"""

from urllib.parse import urlsplit, urlunsplit

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import TemplateView

from products.models import Product

from .models import Wishlist, WishlistItem


class WishlistView(LoginRequiredMixin, TemplateView):
    """The My Wishlist page — the signed-in user's saved products."""

    template_name = "wishlist/wishlist.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["items"] = Wishlist.for_user(self.request.user).items_newest_first()
        return context


class HtmxLoginRequiredMixin(LoginRequiredMixin):
    """Send a signed-out HTMX request to sign-in as a full-page navigation.

    A plain redirect would be followed inside the XHR and swap the sign-in
    page into the button. Instead, HTMX requests get an ``HX-Redirect``
    whose ``next`` is the page the customer clicked from. Non-HTMX requests
    keep the standard sign-in redirect.
    """

    def handle_no_permission(self):
        if self.request.headers.get("HX-Request") != "true":
            return super().handle_no_permission()
        response = HttpResponse()
        response["HX-Redirect"] = redirect_to_login(self.get_htmx_next_url()).url
        return response

    def get_htmx_next_url(self):
        """The same-site page from ``HX-Current-URL``, else the My Wishlist page.

        HTMX sends an absolute URL; it is trusted only if Django's same-site
        check accepts it, and is cut down to a path that must pass the check
        too. Anything missing, off-site, or malformed falls back.
        """
        current = self.request.headers.get("HX-Current-URL", "")
        allowed = {self.request.get_host()}
        secure = self.request.is_secure()
        if url_has_allowed_host_and_scheme(current, allowed, secure):
            parts = urlsplit(current)
            next_url = urlunsplit(("", "", parts.path, parts.query, ""))
            if (
                parts.scheme
                and parts.netloc
                and next_url.startswith("/")
                and url_has_allowed_host_and_scheme(next_url, allowed, secure)
            ):
                return next_url
        return reverse("wishlist:list")


class WishlistButtonView(HtmxLoginRequiredMixin, View):
    """Base for the product-page HTMX actions: act, then re-render the button.

    POST only — ``View`` answers any other method with 405.
    """

    is_saved: bool

    def post(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        self.act(Wishlist.for_user(request.user), product)
        return render(
            request,
            "wishlist/partials/_wishlist_button.html",
            {"product": product, "is_saved": self.is_saved},
        )

    def act(self, wishlist, product):
        raise NotImplementedError


class AddToWishlistView(WishlistButtonView):
    is_saved = True

    def act(self, wishlist, product):
        wishlist.add(product)


class RemoveFromWishlistView(WishlistButtonView):
    is_saved = False

    def act(self, wishlist, product):
        wishlist.remove(product)


class RemoveWishlistItemView(HtmxLoginRequiredMixin, View):
    """The list-page Remove: delete one item, then re-render the contents."""

    def post(self, request, pk):
        item = get_object_or_404(WishlistItem, pk=pk, wishlist__user=request.user)
        item.delete()
        return render(
            request,
            "wishlist/partials/_wishlist_contents.html",
            {"items": item.wishlist.items_newest_first()},
        )
