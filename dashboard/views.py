import json
import secrets

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone

from .models import StatistiquesGenerales, StatistiqueEmploye


@staff_member_required(login_url="connexion")
def tableau_de_bord(request):
    stats = StatistiquesGenerales.objects.first()
    employes = StatistiqueEmploye.objects.all()

    context = {
        "stats": stats,
        "employes": employes,
        "derniere_mise_a_jour": stats.mis_a_jour_le if stats else None,
    }
    return render(request, "dashboard/tableau_de_bord.html", context)


@csrf_exempt
@require_POST
def api_synchroniser(request):
    token_recu = request.headers.get("Authorization", "")
    if not settings.SYNC_TOKEN:
        return JsonResponse({"erreur": "SYNC_TOKEN non configuré sur Render."}, status=503)

    attendu = f"Bearer {settings.SYNC_TOKEN}"
    if not secrets.compare_digest(token_recu, attendu):
        return JsonResponse({"erreur": "Accès refusé."}, status=403)

    try:
        data = json.loads(request.body.decode("utf-8"))
        total = int(data["total_documents"])
        valides = int(data["documents_valides"])
        attente = int(data["documents_en_attente"])
        employes = data.get("employes", [])

        if min(total, valides, attente) < 0 or valides + attente != total:
            raise ValueError("Les totaux transmis sont incohérents.")
        if not isinstance(employes, list):
            raise ValueError("La liste des employés est invalide.")

        lignes = []
        for item in employes:
            username = str(item["username"]).strip()[:150]
            importes = int(item["documents_importes"])
            valides_employe = int(item["documents_valides"])
            if not username or min(importes, valides_employe) < 0:
                raise ValueError("Une statistique employé est invalide.")
            lignes.append(StatistiqueEmploye(
                username=username,
                documents_importes=importes,
                documents_valides=valides_employe,
            ))

    except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"erreur": "Données statistiques invalides."}, status=400)

    with transaction.atomic():
        StatistiquesGenerales.objects.update_or_create(
            pk=1,
            defaults={
                "total_documents": total,
                "documents_valides": valides,
                "documents_en_attente": attente,
                "mis_a_jour_le": timezone.now(),
            },
        )
        StatistiqueEmploye.objects.all().delete()
        StatistiqueEmploye.objects.bulk_create(lignes)

    return JsonResponse({"ok": True, "message": "Statistiques synchronisées."})
