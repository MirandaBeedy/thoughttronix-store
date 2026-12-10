"""Wishlist views — thin per the architecture convention.

Every view requires sign-in and works only on ``request.user``'s own
wishlist; nothing is ever fetched by a bare wishlist pk, so staff and
superusers get no special access. Product lookups use all products, not
just available ones: a wishlist may hold things that aren't for sale.

Add and remove are two separate, repeat-safe endpoints (no toggle), so the
server always does what the button the customer clicked said.
"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, render
from django.views import View

from products.models import Product

from .models import Wishlist


class WishlistButtonView(LoginRequiredMixin, View):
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
