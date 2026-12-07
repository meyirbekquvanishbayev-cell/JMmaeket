from django.db import migrations


def add_initial_branches(apps, schema_editor):
    Branch = apps.get_model("root", "Branch")
    Branch.objects.all().delete()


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
