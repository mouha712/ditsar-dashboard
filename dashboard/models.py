# from django.db import models


# class StatistiquesGenerales(models.Model):
#     total_documents = models.PositiveIntegerField(default=0)
#     documents_valides = models.PositiveIntegerField(default=0)
#     documents_en_attente = models.PositiveIntegerField(default=0)
#     mis_a_jour_le = models.DateTimeField(auto_now=True)

#     class Meta:
#         verbose_name = "Statistiques générales"
#         verbose_name_plural = "Statistiques générales"

#     def __str__(self):
#         return "Statistiques DITSAR"


# class StatistiqueEmploye(models.Model):
#     username = models.CharField(max_length=150, unique=True)
#     documents_importes = models.PositiveIntegerField(default=0)
#     documents_valides = models.PositiveIntegerField(default=0)

#     class Meta:
#         ordering = ["username"]
#         verbose_name = "Statistique employé"
#         verbose_name_plural = "Statistiques employés"

#     def __str__(self):
#         return self.username

from django.utils import timezone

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


class StatistiqueJournaliere(models.Model):
    date = models.DateField(unique=True)
    documents_importes = models.PositiveIntegerField(default=0)
    documents_valides = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["date"]
        verbose_name = "Statistique journalière"
        verbose_name_plural = "Statistiques journalières"

    def __str__(self):
        return f"Statistiques du {self.date}"


class StatistiqueEmployeJournaliere(models.Model):
    date = models.DateField()
    username = models.CharField(max_length=150)
    documents_importes = models.PositiveIntegerField(default=0)
    documents_valides = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["date", "username"]
        constraints = [
            models.UniqueConstraint(
                fields=["date", "username"],
                name="unique_employe_statistique_jour"
            )
        ]

    def __str__(self):
        return f"{self.username} - {self.date}"


class SessionEmploye(models.Model):

    identifiant_source = models.CharField(
        max_length=100,
        unique=True
    )

    username = models.CharField(max_length=150)

    heure_connexion = models.DateTimeField()

    heure_deconnexion = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-heure_connexion"]
        verbose_name = "Session employé"
        verbose_name_plural = "Sessions employés"

    def __str__(self):
        return f"{self.username} - {self.heure_connexion}"

    @property
    def est_connecte(self):
        return self.heure_deconnexion is None

    @property
    def duree(self):
        fin = self.heure_deconnexion or timezone.now()
        return fin - self.heure_connexion