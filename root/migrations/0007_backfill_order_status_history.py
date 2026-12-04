from django.db import migrations


def backfill_order_status_history(apps, schema_editor):
    Order = apps.get_model("root", "Order")
    OrderStatusHistory = apps.get_model("root", "OrderStatusHistory")
    OrderStatusHistory.objects.bulk_create(
        [
            OrderStatusHistory(
                order_id=order.pk,
                status=order.status,
                changed_at=order.created_at,
                note="Tarix boshlanishi",
            )
            for order in Order.objects.all().iterator()
        ]
    )


class Migration(migrations.Migration):
    dependencies = [
        ("root", "0006_product_uploaded_image_orderstatushistory"),
    ]

    operations = [
        migrations.RunPython(backfill_order_status_history, migrations.RunPython.noop),
    ]
