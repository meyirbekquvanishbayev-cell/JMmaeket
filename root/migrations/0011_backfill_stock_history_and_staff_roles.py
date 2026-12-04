from django.db import migrations


STAFF_ROLES = {
    "Buyurtmalar menejeri": {
        "order": (
            "view_order",
            "change_order",
            "view_orderitem",
            "view_orderstatushistory",
        ),
    },
    "Katalog menejeri": {
        "product": ("view_product", "add_product", "change_product"),
        "category": ("view_category", "add_category", "change_category"),
        "productreview": ("view_productreview",),
    },
    "Ombor xodimi": {
        "product": ("view_product", "change_product_stock"),
        "stockhistory": ("view_stockhistory",),
    },
}


def create_roles_and_stock_baseline(apps, schema_editor):
    ContentType = apps.get_model("contenttypes", "ContentType")
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    Product = apps.get_model("root", "Product")
    StockHistory = apps.get_model("root", "StockHistory")

    content_types = {}
    for model_name in {
        model_name
        for role in STAFF_ROLES.values()
        for model_name in role
    }:
        content_types[model_name], _ = ContentType.objects.get_or_create(
            app_label="root",
            model=model_name,
        )

    for role_name, model_permissions in STAFF_ROLES.items():
        group, _ = Group.objects.get_or_create(name=role_name)
        permissions = []
        for model_name, codenames in model_permissions.items():
            content_type = content_types[model_name]
            for codename in codenames:
                permission, _ = Permission.objects.get_or_create(
                    content_type=content_type,
                    codename=codename,
                    defaults={"name": codename.replace("_", " ").capitalize()},
                )
                permissions.append(permission)
        group.permissions.set(permissions)

    StockHistory.objects.bulk_create(
        [
            StockHistory(
                product_id=product.pk,
                product_name=product.name,
                previous_stock=None,
                new_stock=product.stock,
                changed_at=product.created_at,
                note="Boshlang‘ich ombor qoldig‘i",
            )
            for product in Product.objects.all().iterator()
        ]
    )


class Migration(migrations.Migration):
    dependencies = [
        ("root", "0010_alter_product_options_product_discount_price_and_more"),
    ]

    operations = [
        migrations.RunPython(create_roles_and_stock_baseline, migrations.RunPython.noop),
    ]
