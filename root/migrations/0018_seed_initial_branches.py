from django.db import migrations


def add_initial_branches(apps, schema_editor):
    Branch = apps.get_model("root", "Branch")
    Branch.objects.get_or_create(
        name="JMmarket Chilonzor",
        defaults={
            "address": "Toshkent, Chilonzor tumani",
            "phone": "+998 71 200 00 01",
            "latitude": "41.285000",
            "longitude": "69.203000",
            "working_hours": "Har kuni 09:00–21:00",
            "is_active": True,
        },
    )
    Branch.objects.get_or_create(
        name="JMmarket Yunusobod",
        defaults={
            "address": "Toshkent, Yunusobod tumani",
            "phone": "+998 71 200 00 02",
            "latitude": "41.365000",
            "longitude": "69.288000",
            "working_hours": "Har kuni 09:00–21:00",
            "is_active": True,
        },
    )


def remove_initial_branches(apps, schema_editor):
    Branch = apps.get_model("root", "Branch")
    Branch.objects.filter(
        name__in=["JMmarket Chilonzor", "JMmarket Yunusobod"]
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("root", "0017_branch_management"),
    ]

    operations = [
        migrations.RunPython(add_initial_branches, remove_initial_branches),
    ]
