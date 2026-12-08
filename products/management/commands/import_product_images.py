"""Attach the catalog's product images from a folder of source artwork.

    uv run python manage.py import_product_images <folder>

Each file in ``IMAGE_FILES`` goes to one product, found by slug
(``slugify(name)``, as the seed command builds it). Every file runs
through the same validation and optimization as a back-office upload.
Missing files, missing products, and invalid images are reported per
product and the rest still import. Re-running is safe: an identical
image keeps its existing file and URL.
"""

from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from products.models import Product

# Source file -> product name. Text-free artwork is preferred where there
# was a choice; products not listed keep their category placeholder.
IMAGE_FILES = {
    "Seraphine GPT Text.png": "Seraphine",
    "Hush GPT No Text.png": "Hush",
    "MindSync GPT 2.png": "MindSync",
    "MindSync Duo.png": "MindSync Duo",
    "RecallPro.png": "RecallPro",
    "MoodSet GPT No Text.png": "MoodSet",
    "DreamWeaver Matrix GPT 3.png": "DreamWeaver",
    "Veil GPT Text.png": "Veil",
    "Calm Collar GPT Man.png": "Calm Collar",
    "CrowdCalm Array No Text.png": "CrowdCalm Array",
    "SyncRest GPT No Text.png": "SyncRest",
    "SoulSear No Text.png": "SoulSear Mark II",
}


class Command(BaseCommand):
    help = "Attach product images from a folder of source artwork."

    def add_arguments(self, parser):
        parser.add_argument("folder", type=Path, help="Folder of source images.")

    def handle(self, *args, folder: Path, **options):
        if not folder.is_dir():
            raise CommandError(f"Folder not found: {folder}")

        imported = unchanged = failed = 0
        for filename, product_name in IMAGE_FILES.items():
            slug = slugify(product_name)
            label = f"{product_name}: "
            product = Product.objects.filter(slug=slug).first()
            if product is None:
                self.stderr.write(f"{label}no product with slug “{slug}”.")
                failed += 1
                continue

            path = folder / filename
            if not path.is_file():
                self.stderr.write(f"{label}file missing — {filename}")
                failed += 1
                continue

            previous = product.image.name
            try:
                with path.open("rb") as source:
                    product.image = File(source, name=path.name)
                    product.save()
            except ValidationError as error:
                self.stderr.write(f"{label}{filename} rejected — {error.messages[0]}")
                failed += 1
                continue

            if product.image.name == previous:
                self.stdout.write(f"{label}unchanged.")
                unchanged += 1
            else:
                self.stdout.write(f"{label}imported {product.image.name}")
                imported += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"{imported} imported, {unchanged} unchanged, {failed} failed."
            )
        )
