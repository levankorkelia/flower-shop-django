"""
Fills the database with demo categories and bouquets and attaches photos.
Run:  python manage.py seed_demo
Running it again does not create duplicates (get_or_create).
Photos come from shop/demo_photos/ (free Unsplash photos, see CREDITS.txt).
A photo is attached only to a bouquet that has no photo yet.
"""

from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils.text import slugify

PHOTOS_DIR = Path(__file__).resolve().parents[2] / "demo_photos"

from shop.models import Bouquet, Category

DATA = {
    "Roses": ("Classic and modern rose bouquets.", [
        ("Red Romance", "25 red roses with eucalyptus.", "120.00", 10),
        ("Pink Cloud", "Soft pink roses and white gypsophila.", "95.00", 8),
        ("White Elegance", "White roses in kraft paper.", "110.00", 6),
        ("Rose Box", "Roses in a round hat box.", "150.00", 4),
        ("Garden Roses", "Peony-like garden roses, mixed colours.", "135.00", 5),
    ]),
    "Tulips": ("Spring bouquets with tulips.", [
        ("Spring Morning", "15 yellow tulips.", "55.00", 15),
        ("Tulip Mix", "Tulips of 5 colours.", "65.00", 12),
        ("Purple Dream", "Purple and white tulips.", "70.00", 9),
        ("Tulips & Mimosa", "Tulips with mimosa branches.", "60.00", 0),
    ]),
    "Wedding": ("Bridal bouquets and table flowers.", [
        ("Bride Classic", "White roses, peonies and ribbon.", "220.00", 3),
        ("Boho Bride", "Dried flowers and pampas grass.", "190.00", 2),
        ("Bridesmaid Posy", "Small bouquet for bridesmaids.", "80.00", 10),
        ("Table Arrangement", "Low arrangement for a wedding table.", "140.00", 5),
    ]),
    "Seasonal": ("What is fresh this season.", [
        ("Autumn Mood", "Chrysanthemums, berries and leaves.", "75.00", 7),
        ("Sunflowers", "7 sunflowers with greenery.", "58.00", 11),
        ("Winter Pine", "Pine branches, cotton and white roses.", "98.00", 6),
        ("Peony Season", "Fresh pink peonies.", "160.00", 4),
    ]),
    "Gifts": ("Flowers with something extra.", [
        ("Flowers & Sweets", "Mini bouquet with a box of chocolates.", "85.00", 9),
        ("Birthday Basket", "Basket with seasonal flowers and a card.", "125.00", 5),
        ("Mini Bouquet", "Small bouquet for any occasion.", "35.00", 20),
        ("Orchid in Pot", "White phalaenopsis orchid.", "90.00", 6),
    ]),
}


class Command(BaseCommand):
    help = "Creates demo categories and bouquets."

    def handle(self, *args, **options):
        created = 0
        photos = 0
        for category_name, (category_description, bouquets) in DATA.items():
            category, _ = Category.objects.get_or_create(
                name=category_name, defaults={"description": category_description}
            )
            for name, description, price, stock in bouquets:
                bouquet, is_new = Bouquet.objects.get_or_create(
                    name=name,
                    category=category,
                    defaults={
                        "description": description,
                        "price": Decimal(price),
                        "stock": stock,
                        "is_available": stock > 0,
                    },
                )
                created += is_new
                photos += self.attach_photo(bouquet)
        self.stdout.write(self.style.SUCCESS(f"Done. New bouquets: {created}. Photos added: {photos}."))

    def attach_photo(self, bouquet):
        """Copies shop/demo_photos/<bouquet-name>.jpg into media/ and links it."""
        if bouquet.image:
            return 0
        photo = PHOTOS_DIR / f"{slugify(bouquet.name)}.jpg"
        if not photo.exists():
            return 0
        with photo.open("rb") as f:
            bouquet.image.save(photo.name, File(f), save=True)
        return 1
