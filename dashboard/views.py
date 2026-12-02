# import json
# import secrets

# from django.conf import settings
# from django.contrib.admin.views.decorators import staff_member_required
# from django.http import JsonResponse
# from django.shortcuts import render
# from django.views.decorators.csrf import csrf_exempt
# from django.views.decorators.http import require_POST
# from django.db import transaction
# from django.utils import timezone

# from .models import StatistiquesGenerales, StatistiqueEmploye


# @staff_member_required(login_url="connexion")
# def tableau_de_bord(request):
#     stats = StatistiquesGenerales.objects.first()
#     employes = StatistiqueEmploye.objects.all()

#     context = {
#         "stats": stats,
#         "employes": employes,
#         "derniere_mise_a_jour": stats.mis_a_jour_le if stats else None,
#     }
#     return render(request, "dashboard/tableau_de_bord.html", context)


# @csrf_exempt
# @require_POST
# def api_synchroniser(request):
#     token_recu = request.headers.get("Authorization", "")
#     if not settings.SYNC_TOKEN:
#         return JsonResponse({"erreur": "SYNC_TOKEN non configuré sur Render."}, status=503)

#     attendu = f"Bearer {settings.SYNC_TOKEN}"
#     if not secrets.compare_digest(token_recu, attendu):
#         return JsonResponse({"erreur": "Accès refusé."}, status=403)

#     try:
#         data = json.loads(request.body.decode("utf-8"))
#         total = int(data["total_documents"])
#         valides = int(data["documents_valides"])
#         attente = int(data["documents_en_attente"])
#         employes = data.get("employes", [])

#         if min(total, valides, attente) < 0 or valides + attente != total:
#             raise ValueError("Les totaux transmis sont incohérents.")
#         if not isinstance(employes, list):
#             raise ValueError("La liste des employés est invalide.")

#         lignes = []
#         for item in employes:
#             username = str(item["username"]).strip()[:150]
#             importes = int(item["documents_importes"])
#             valides_employe = int(item["documents_valides"])
#             if not username or min(importes, valides_employe) < 0:
#                 raise ValueError("Une statistique employé est invalide.")
#             lignes.append(StatistiqueEmploye(
#                 username=username,
#                 documents_importes=importes,
#                 documents_valides=valides_employe,
#             ))

#     except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError):
#         return JsonResponse({"erreur": "Données statistiques invalides."}, status=400)

#     with transaction.atomic():
#         StatistiquesGenerales.objects.update_or_create(
#             pk=1,
#             defaults={
#                 "total_documents": total,
#                 "documents_valides": valides,
#                 "documents_en_attente": attente,
#                 "mis_a_jour_le": timezone.now(),
#             },
#         )
#         StatistiqueEmploye.objects.all().delete()
#         StatistiqueEmploye.objects.bulk_create(lignes)

#     return JsonResponse({"ok": True, "message": "Statistiques synchronisées."})


import json
import secrets
from datetime import date, timedelta

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import (
    StatistiquesGenerales,
    StatistiqueEmploye,
    StatistiqueJournaliere,
    StatistiqueEmployeJournaliere,
    SessionEmploye,
)


@staff_member_required(login_url="connexion")
def tableau_de_bord(request):

    stats = StatistiquesGenerales.objects.first()
    employes = StatistiqueEmploye.objects.all()
    sessions = SessionEmploye.objects.all()[:100]

    aujourd_hui = timezone.localdate()
    debut_semaine = aujourd_hui - timedelta(days=aujourd_hui.weekday())

    # Historique des 12 derniers mois
    debut_mois = (
        aujourd_hui.replace(day=1) - timedelta(days=1)
    ).replace(day=1)

    for _ in range(10):
        debut_mois = (
            debut_mois - timedelta(days=1)
        ).replace(day=1)

    historique = StatistiqueJournaliere.objects.filter(
        date__gte=debut_mois,
        date__lte=aujourd_hui
    )

    donnees = {
        ligne.date: ligne
        for ligne in historique
    }

    # 7 derniers jours
    jours = []

    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        ligne = donnees.get(jour)

        jours.append({
            "label": jour.strftime("%d/%m"),
            "imports": ligne.documents_importes if ligne else 0,
            "valides": ligne.documents_valides if ligne else 0,
        })

    # 8 dernières semaines
    semaines = []

    for i in range(7, -1, -1):
        debut = debut_semaine - timedelta(weeks=i)
        fin = debut + timedelta(days=6)

        lignes = [
            ligne for jour, ligne in donnees.items()
            if debut <= jour <= fin
        ]

        semaines.append({
            "label": debut.strftime("%d/%m"),
            "imports": sum(x.documents_importes for x in lignes),
            "valides": sum(x.documents_valides for x in lignes),
        })

    # 12 derniers mois
    mois = []
    premier_mois = aujourd_hui.replace(day=1)

    for i in range(11, -1, -1):
        annee = premier_mois.year
        numero_mois = premier_mois.month - i

        while numero_mois <= 0:
            numero_mois += 12
            annee -= 1

        debut = date(annee, numero_mois, 1)

        if numero_mois == 12:
            fin = date(annee + 1, 1, 1) - timedelta(days=1)
        else:
            fin = date(annee, numero_mois + 1, 1) - timedelta(days=1)

        lignes = [
            ligne for jour, ligne in donnees.items()
            if debut <= jour <= fin
        ]

        mois.append({
            "label": debut.strftime("%m/%Y"),
            "imports": sum(x.documents_importes for x in lignes),
            "valides": sum(x.documents_valides for x in lignes),
        })

    # Largeur des graphiques
    for groupe in [jours, semaines, mois]:
        maximum = max(
            [x["imports"] for x in groupe] or [0]
        )

        for ligne in groupe:
            ligne["largeur"] = (
                max(2, int(ligne["imports"] / maximum * 100))
                if maximum else 0
            )

    # Activité des employés aujourd'hui
    employes_jour = StatistiqueEmployeJournaliere.objects.filter(
        date=aujourd_hui
    ).order_by("username")

    context = {
        "stats": stats,
        "employes": employes,
        "employes_jour": employes_jour,
        "jours": jours,
        "semaines": semaines,
        "mois": mois,
        "sessions": sessions,
        "derniere_mise_a_jour": (
            stats.mis_a_jour_le if stats else None
        ),
    }

    return render(
        request,
        "dashboard/tableau_de_bord.html",
        context
    )


@csrf_exempt
@require_POST
def api_synchroniser(request):

    token_recu = request.headers.get("Authorization", "")

    if not settings.SYNC_TOKEN:
        return JsonResponse(
            {"erreur": "SYNC_TOKEN non configuré sur Render."},
            status=503
        )

    attendu = f"Bearer {settings.SYNC_TOKEN}"

    if not secrets.compare_digest(token_recu, attendu):
        return JsonResponse(
            {"erreur": "Accès refusé."},
            status=403
        )

    # Vérification des données reçues
    try:
        data = json.loads(request.body.decode("utf-8"))

        total = int(data["total_documents"])
        valides = int(data["documents_valides"])
        attente = int(data["documents_en_attente"])

        employes = data.get("employes", [])
        sessions = data.get("sessions", [])

        if min(total, valides, attente) < 0:
            raise ValueError("Totaux négatifs.")

        if valides + attente != total:
            raise ValueError("Totaux incohérents.")

        if not isinstance(employes, list):
            raise ValueError("Liste des employés invalide.")

        if not isinstance(sessions, list):
            raise ValueError("Liste des sessions invalide.")

        lignes = []

        for item in employes:
            username = str(item["username"]).strip()[:150]
            importes = int(item["documents_importes"])
            valides_employe = int(item["documents_valides"])

            if not username or min(importes, valides_employe) < 0:
                raise ValueError("Statistique employé invalide.")

            lignes.append({
                "username": username,
                "documents_importes": importes,
                "documents_valides": valides_employe,
            })

        # Vérification de l'historique des connexions
        sessions_a_synchroniser = []

        for item in sessions:
            identifiant = str(
                item["identifiant_source"]
            ).strip()

            username = str(
                item["username"]
            ).strip()[:150]

            connexion = parse_datetime(
                item["heure_connexion"]
            )

            deconnexion_brute = item.get("heure_deconnexion")

            deconnexion = (
                parse_datetime(deconnexion_brute)
                if deconnexion_brute
                else None
            )

            if (
                not identifiant
                or not username
                or not connexion
                or (
                    deconnexion_brute
                    and not deconnexion
                )
            ):
                raise ValueError("Session employé invalide.")

            sessions_a_synchroniser.append({
                "identifiant_source": identifiant,
                "username": username,
                "heure_connexion": connexion,
                "heure_deconnexion": deconnexion,
            })

    except (
        ValueError,
        TypeError,
        KeyError,
        UnicodeDecodeError,
        json.JSONDecodeError
    ):
        return JsonResponse(
            {"erreur": "Données statistiques invalides."},
            status=400
        )

    aujourd_hui = timezone.localdate()

    # Enregistrement des statistiques et des sessions
    with transaction.atomic():

        ancienne_stat = StatistiquesGenerales.objects.filter(
            pk=1
        ).first()

        ancien_total = (
            ancienne_stat.total_documents if ancienne_stat else total
        )

        anciennes_valides = (
            ancienne_stat.documents_valides if ancienne_stat else valides
        )

        nouveaux_importes = max(0, total - ancien_total)
        nouvelles_validations = max(0, valides - anciennes_valides)

        # Statistiques générales
        StatistiquesGenerales.objects.update_or_create(
            pk=1,
            defaults={
                "total_documents": total,
                "documents_valides": valides,
                "documents_en_attente": attente,
                "mis_a_jour_le": timezone.now(),
            },
        )

        # Activité journalière
        journee, _ = StatistiqueJournaliere.objects.get_or_create(
            date=aujourd_hui
        )

        journee.documents_importes += nouveaux_importes
        journee.documents_valides += nouvelles_validations
        journee.save()

        # Anciennes statistiques des employés
        anciens_employes = {
            e.username: e
            for e in StatistiqueEmploye.objects.all()
        }

        StatistiqueEmploye.objects.all().delete()

        nouvelles_lignes = []

        for item in lignes:

            username = item["username"]
            importes = item["documents_importes"]
            valides_employe = item["documents_valides"]

            ancien = anciens_employes.get(username)

            if ancien:
                delta_importes = max(
                    0, importes - ancien.documents_importes
                )
                delta_valides = max(
                    0, valides_employe - ancien.documents_valides
                )
            elif ancienne_stat:
                delta_importes = importes
                delta_valides = valides_employe
            else:
                delta_importes = 0
                delta_valides = 0

            nouvelles_lignes.append(
                StatistiqueEmploye(
                    username=username,
                    documents_importes=importes,
                    documents_valides=valides_employe,
                )
            )

            if delta_importes or delta_valides:

                ligne, _ = StatistiqueEmployeJournaliere.objects.get_or_create(
                    date=aujourd_hui,
                    username=username
                )

                ligne.documents_importes += delta_importes
                ligne.documents_valides += delta_valides
                ligne.save()

        StatistiqueEmploye.objects.bulk_create(nouvelles_lignes)

        # Synchronisation des sessions sans effacer l'historique
        for session in sessions_a_synchroniser:

            SessionEmploye.objects.update_or_create(
                identifiant_source=session["identifiant_source"],
                defaults={
                    "username": session["username"],
                    "heure_connexion": session["heure_connexion"],
                    "heure_deconnexion": session["heure_deconnexion"],
                }
            )

    return JsonResponse({
        "ok": True,
        "message": "Statistiques synchronisées."
    })
