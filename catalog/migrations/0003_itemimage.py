import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0002_registeredmember"),
    ]

    operations = [
        migrations.CreateModel(
            name="ItemImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="items/")),
                ("item", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="images", to="catalog.item")),
            ],
        ),
    ]
