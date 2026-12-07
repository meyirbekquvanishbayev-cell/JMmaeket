import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from root.models import Category, Product


class Command(BaseCommand):
    help = "ZentoMarket dan olingan 56 ta mahsulot katalogini yuklaydi."

    @transaction.atomic
    def handle(self, *args, **options):
        fixture_path = Path(settings.BASE_DIR) / "root" / "fixtures" / "zento_products.json"
        rows = json.loads(fixture_path.read_text(encoding="utf-8"))
        category_cache = {}
        created_categories = 0
        created_products = 0

        for index, row in enumerate(rows, start=1):
            category = category_cache.get(row["category"])
            if category is None:
                category, category_created = Category.objects.get_or_create(
                    name=row["category"],
                    defaults={
                        "description": f"ZentoMarket katalogidan import qilingan: {row['category']}",
                    },
                )
                category_cache[row["category"]] = category
                created_categories += int(category_created)

            brand = row["brand"]
            premium_brands = {
                "Apple", "Samsung", "Sony", "Dyson", "Dior",
                "Trek", "Lenovo", "ASUS", "Huawei", "NVIDIA",
            }
            old_price = row["old_price"]
            product, product_created = Product.objects.update_or_create(
                name=row["name"],
                defaults={
                    "category": category,
                    "description": row["description"] or (
                        f"{brand} brendining original {row['category'].lower()} mahsuloti."
                    ),
                    "use_cases": f"{brand} {row['category'].lower()}",
                    "quality_tier": (
                        "premium" if brand in premium_brands else "balanced"
                    ),
                    "price": row["price"],
                    "discount_price": (
                        old_price if old_price and old_price != row["price"] else None
                    ),
                    "stock": row["stock"],
                    "is_active": row["is_active"],
                },
            )
            created_products += int(product_created)

            image_name = f"/static/root/products/zento/zento-{index:03d}.jpg"
            image_path = (
                Path(settings.BASE_DIR)
                / "root"
                / "static"
                / "root"
                / "products"
                / "zento"
                / f"zento-{index:03d}.jpg"
            )
            if image_path.is_file() and not product.uploaded_image:
                product.image_url = image_name
                product.save(update_fields=["image_url"])

        self.stdout.write(self.style.SUCCESS(
            f"Zento katalogi tayyor: {created_categories} yangi kategoriya, "
            f"{created_products} yangi mahsulot qo‘shildi."
        ))
