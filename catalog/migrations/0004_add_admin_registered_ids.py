from django.db import migrations


ADMIN_IDS = ("LKSdesigner", "LKSales")


def add_admin_ids(apps, schema_editor):
    RegisteredMember = apps.get_model("catalog", "RegisteredMember")
    for registered_id in ADMIN_IDS:
        RegisteredMember.objects.update_or_create(
            registered_id=registered_id,
            defaults={"is_staff": True, "is_active": True},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0003_itemimage"),
    ]

    operations = [
        migrations.RunPython(add_admin_ids, migrations.RunPython.noop),
    ]
