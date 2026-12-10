from django.urls import path

from . import views

app_name = "wishlist"

urlpatterns = [
    path("wishlist/", views.WishlistView.as_view(), name="list"),
    # Product-page actions — keyed by product pk, return the button partial.
    path("wishlist/add/<int:pk>/", views.AddToWishlistView.as_view(), name="add"),
    path(
        "wishlist/remove/<int:pk>/",
        views.RemoveFromWishlistView.as_view(),
        name="remove",
    ),
    # List-page action — keyed by wishlist item pk, returns the contents.
    path(
        "wishlist/items/<int:pk>/remove/",
        views.RemoveWishlistItemView.as_view(),
        name="remove_item",
    ),
]
