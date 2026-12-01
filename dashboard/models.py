from django.db import models


class StatistiquesGenerales(models.Model):
    total_documents = models.PositiveIntegerField(default=0)
    documents_valides = models.PositiveIntegerField(default=0)
    documents_en_attente = models.PositiveIntegerField(default=0)
    mis_a_jour_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Statistiques générales"
        verbose_name_plural = "Statistiques générales"

    def __str__(self):
        return "Statistiques DITSAR"


class StatistiqueEmploye(models.Model):
    username = models.CharField(max_length=150, unique=True)
    documents_importes = models.PositiveIntegerField(default=0)
    documents_valides = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["username"]
        verbose_name = "Statistique employé"
        verbose_name_plural = "Statistiques employés"

    def __str__(self):
        return self.username
