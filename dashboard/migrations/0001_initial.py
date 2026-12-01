from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="StatistiquesGenerales",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("total_documents", models.PositiveIntegerField(default=0)),
                ("documents_valides", models.PositiveIntegerField(default=0)),
                ("documents_en_attente", models.PositiveIntegerField(default=0)),
                ("mis_a_jour_le", models.DateTimeField(auto_now=True)),
            ],
            options={"verbose_name": "Statistiques générales", "verbose_name_plural": "Statistiques générales"},
        ),
        migrations.CreateModel(
            name="StatistiqueEmploye",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("username", models.CharField(max_length=150, unique=True)),
                ("documents_importes", models.PositiveIntegerField(default=0)),
                ("documents_valides", models.PositiveIntegerField(default=0)),
            ],
            options={"ordering": ["username"], "verbose_name": "Statistique employé", "verbose_name_plural": "Statistiques employés"},
        ),
    ]
