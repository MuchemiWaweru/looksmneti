from django.db import migrations


CATEGORY_NAMES = (
    "footwear",
    "topper",
    "matoja",
    "socks",
    "jale",
    "jots",
    "vests",
)


def create_categories(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    database = schema_editor.connection.alias
    for name in CATEGORY_NAMES:
        Category.objects.using(database).get_or_create(name=name)


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0005_default_item_quantity"),
    ]

    operations = [
        migrations.RunPython(create_categories, migrations.RunPython.noop),
    ]
