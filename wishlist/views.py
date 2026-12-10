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


class RemoveWishlistItemView(LoginRequiredMixin, View):
    """The list-page Remove: delete one item, then re-render the contents."""

    def post(self, request, pk):
        item = get_object_or_404(WishlistItem, pk=pk, wishlist__user=request.user)
        item.delete()
        return render(
            request,
            "wishlist/partials/_wishlist_contents.html",
            {"items": item.wishlist.items_newest_first()},
        )
