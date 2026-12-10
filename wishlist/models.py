"""The customer wishlist — one private list of saved products per user.

Follows the ``Cart`` / ``CartItem`` pattern: the wishlist is created lazily
on first use, and its items are unique per product. Unlike the cart, a
wishlist accepts products that aren't currently for sale.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone

from products.models import Product


class Wishlist(models.Model):
    """A user's wishlist — one per user, created lazily on first use."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wishlist",
    )

    def __str__(self):
        return f"Wishlist for {self.user.username}"

    @classmethod
    def for_user(cls, user):
        """Return the user's wishlist, creating it on first use."""
        wishlist, _ = cls.objects.get_or_create(user=user)
        return wishlist

    @classmethod
    def user_has_saved(cls, user, product):
        """Whether ``user`` has saved ``product`` — one query, creates nothing.

        Signed-out visitors have saved nothing.
        """
        if not user.is_authenticated:
            return False
        return WishlistItem.objects.filter(
            wishlist__user=user, product=product
        ).exists()

    def add(self, product):
        """Save a product; repeating it keeps (and returns) the existing item."""
        item, _ = self.items.get_or_create(product=product)
        return item

    def remove(self, product):
        """Unsave a product; does nothing if it isn't saved."""
        self.items.filter(product=product).delete()

    def contains(self, product):
        return self.items.filter(product=product).exists()

    def items_newest_first(self):
        """Saved items, most recently saved first, with their products loaded."""
        return self.items.select_related("product__category").order_by(
            "-added_at", "-pk"
        )


class WishlistItem(models.Model):
    """One saved product; the wishlist–product pair is unique.

    ``added_at`` defaults to now rather than using ``auto_now_add``, so the
    seed can spread demo items out over time.
    """

    wishlist = models.ForeignKey(
        Wishlist, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="wishlist_items"
    )
    added_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-added_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["wishlist", "product"], name="unique_wishlist_product"
            )
        ]

    def __str__(self):
        return f"{self.product.name} on {self.wishlist}"
