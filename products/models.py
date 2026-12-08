import hashlib
from functools import cached_property

from django.core.files.base import ContentFile
from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.templatetags.static import static
from django.urls import reverse

from .images import (
    IMAGE_HELP_TEXT,
    optimize_product_image,
    validate_product_image,
)

# Categories with a dedicated placeholder illustration; anything else
# falls back to default.svg. Products may carry an uploaded image
# (``Product.image``, see products/images.py); those without one — or
# whose file has gone missing — show their category's static placeholder.
IMAGE_UPLOAD_DIR = "products"

PLACEHOLDER_CATEGORIES = {
    "home-assistants",
    "neural-implants",
    "neural-wearables",
    "accessories",
    "defense",
    "legacy-products",
}


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("products:category", kwargs={"slug": self.slug})

    @property
    def placeholder_image(self):
        """Static path of the placeholder image shown for this category's products."""
        if self.slug in PLACEHOLDER_CATEGORIES:
            return f"images/placeholders/{self.slug}.svg"
        return "images/placeholders/default.svg"


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class ProductQuerySet(models.QuerySet):
    def available(self):
        return self.filter(is_available=True)

    def search(self, text):
        """Simple icontains search over name and description."""
        return self.filter(
            models.Q(name__icontains=text) | models.Q(description__icontains=text)
        )


class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    tagline = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name="products")
    image = models.ImageField(
        upload_to=IMAGE_UPLOAD_DIR,
        max_length=255,
        blank=True,
        validators=[validate_product_image],
        help_text=IMAGE_HELP_TEXT,
    )

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """Save, validating and optimizing a newly assigned image first.

        Field validators don't run on a plain ``save()``, so a new,
        uncommitted image is validated here too — every path gets the same
        rules. An image already in storage is never reprocessed. The
        previous file is deleted after the transaction commits, unless
        another product still uses it.
        """
        wrote_new_file = False
        if self.image and not self.image._committed:
            validate_product_image(self.image)
            wrote_new_file = self._store_optimized_image()

        previous = ""
        if self.pk:
            previous = (
                Product.objects.filter(pk=self.pk)
                .values_list("image", flat=True)
                .first()
                or ""
            )

        try:
            super().save(*args, **kwargs)
        except Exception:
            # The file was written for this save alone; don't leave it behind.
            if wrote_new_file:
                self.image.storage.delete(self.image.name)
            raise

        self.__dict__.pop("has_display_image", None)
        if previous and previous != self.image.name:
            transaction.on_commit(lambda: _delete_image_if_unused(previous))

    def get_absolute_url(self):
        return reverse("products:detail", kwargs={"slug": self.slug})

    def _store_optimized_image(self) -> bool:
        """Swap the uploaded file for its optimized WebP, stored by content hash.

        The name is ``products/<slug>-<hash>.webp``: a new image gets a new
        URL, and identical bytes reuse the existing file. Returns whether a
        new file was written.
        """
        data = optimize_product_image(self.image)
        digest = hashlib.sha256(data).hexdigest()[:8]
        name = f"{IMAGE_UPLOAD_DIR}/{self.slug}-{digest}.webp"
        storage = self.image.storage
        written = not storage.exists(name)
        if written:
            name = storage.save(name, ContentFile(data))
        self.image = name
        return written

    @cached_property
    def has_display_image(self) -> bool:
        """Whether the product has an image whose file actually exists."""
        return bool(self.image) and self.image.storage.exists(self.image.name)

    @property
    def display_image_url(self) -> str:
        """The image to show: the product's own, else its category placeholder."""
        if self.has_display_image:
            return self.image.url
        return static(self.category.placeholder_image)


def _delete_image_if_unused(name: str) -> None:
    """Delete an image file from storage unless a product still references it."""
    if not Product.objects.filter(image=name).exists():
        Product._meta.get_field("image").storage.delete(name)


@receiver(post_delete, sender=Product)
def _delete_image_with_product(sender, instance, **kwargs):
    """When a product is deleted (one or in bulk), clean up its image file."""
    name = instance.image.name
    if name:
        transaction.on_commit(lambda: _delete_image_if_unused(name))
