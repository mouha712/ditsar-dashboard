import json
import logging
import os
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from django.contrib.auth import get_user_model
from django.db.models import Count, Q
from django.conf import settings

from core.models import Document, LotPDF

logger = logging.getLogger(__name__)


def synchroniser_statistiques():
    """
    Envoie uniquement des compteurs et les noms d'utilisateur à Render.
    N'envoie aucun PDF, contenu OCR, nom de document ou métadonnée.
    En cas de panne Internet, l'application locale continue de fonctionner.
    """
    url = os.environ.get("DITSAR_DASHBOARD_URL", "").strip()
    token = os.environ.get("DITSAR_DASHBOARD_TOKEN", "").strip()

    if not url or not token:
        logger.info("Synchronisation DITSAR désactivée : URL ou token absent.")
        return False

    total = Document.objects.count()
    valides = Document.objects.filter(valide=True).count()
    attente = total - valides

    User = get_user_model()
    utilisateurs = User.objects.filter(
        Q(lots_importes__isnull=False) | Q(documents_valides__isnull=False)
    ).distinct()

    employes = []
    for user in utilisateurs:
        importes = Document.objects.filter(lot__importe_par=user).count()
        valides_par_user = Document.objects.filter(valide=True, valide_par=user).count()
        employes.append({
            "username": user.get_username(),
            "documents_importes": importes,
            "documents_valides": valides_par_user,
        })

    payload = {
        "total_documents": total,
        "documents_valides": valides,
        "documents_en_attente": attente,
        "employes": employes,
    }

    request = Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=8) as response:
            return 200 <= response.status < 300
    except (HTTPError, URLError, TimeoutError, OSError) as erreur:
        logger.warning("Échec synchronisation DITSAR Dashboard : %s", erreur)
        return False
