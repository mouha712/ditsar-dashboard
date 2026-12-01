# Intégration dans l'application DITSAR locale

## A. Créer `core/services/synchronisation_dashboard.py`

Copier le fichier `synchronisation_dashboard.py` fourni dans ce dossier dans
`core/services/synchronisation_dashboard.py` de l'application locale.

## B. Dans `core/views.py`, ajouter cet import

```python
from .services.synchronisation_dashboard import synchroniser_statistiques
```

## C. Après la transaction d'importation

Dans `executer_traitement()`, dans la fonction `importer_pdf`, repérer la fin du bloc :

```python
            with transaction.atomic():
                lot = LotPDF.objects.create(...)
                ...
```

Juste après la fin du `with transaction.atomic():` (et avant le commentaire
`# 3. Traitement et sauvegarde terminés`), ajouter :

```python
            synchroniser_statistiques()
```

Attention : cet appel doit être en dehors du bloc `transaction.atomic()`.

## D. Après la validation

Dans `valider_document()`, après le bloc qui enregistre l'historique de validation
et avant `return redirect(...)`, ajouter :

```python
            synchroniser_statistiques()
```

## E. Configurer les variables d'environnement locales

Dans PowerShell, avant de lancer le serveur, tu peux faire :

```powershell
$env:DITSAR_DASHBOARD_URL="https://NOM-DU-SERVICE.onrender.com/api/synchroniser/"
$env:DITSAR_DASHBOARD_TOKEN="COLLER_ICI_LE_SECRET_SYNC_TOKEN_DE_RENDER"
python manage.py runserver
```

Pour un lancement permanent, ces variables devront être configurées dans Windows ou
dans le fichier `.env` si ton projet utilise déjà `python-dotenv`/`django-environ`.
Ne mets jamais le token dans GitHub ni dans un fichier public.

## F. Test manuel de synchronisation

Depuis le dossier du projet local :

```powershell
python manage.py shell
```

Puis :

```python
from core.services.synchronisation_dashboard import synchroniser_statistiques
synchroniser_statistiques()
```

Si le site Render est joignable et les deux variables sont correctes, le tableau de bord
sera actualisé. En cas de problème réseau, le traitement local continue normalement.
