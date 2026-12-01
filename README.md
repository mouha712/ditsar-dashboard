# DITSAR Dashboard – Render

Ce projet est un deuxième site Django indépendant. Il reçoit uniquement des statistiques
depuis l'application DITSAR locale. Aucun PDF ni contenu OCR n'est envoyé.

## 1. Déploiement sur Render

1. Décompresser ce dossier et pousser son contenu dans un nouveau dépôt GitHub.
2. Sur Render, choisir **New > Blueprint** et connecter le dépôt.
3. Render lit `render.yaml`. Lorsqu'il demande `DATABASE_URL`, fournir l'URL interne
   d'une base PostgreSQL Render créée au préalable.
4. Déployer le service.
5. Dans Render > service `ditsar-dashboard` > Environment, copier la valeur de `SYNC_TOKEN`.
   Cette valeur est le secret partagé avec l'application locale.
6. Dans le Shell Render, exécuter :
   `python manage.py createsuperuser`
   Créer le compte du directeur. Ne pas lui donner de compte sur l'application locale.

## 2. Variables Render

- `SECRET_KEY`: générée par Render.
- `SYNC_TOKEN`: générée par Render. À garder secrète.
- `DATABASE_URL`: URL PostgreSQL Render.
- `ALLOWED_HOSTS`: `.onrender.com`
- `DEBUG`: `False`

## 3. Liaison avec le site local

Dans les variables d'environnement de l'application locale, définir :

- `DITSAR_DASHBOARD_URL=https://NOM-DU-SERVICE.onrender.com/api/synchroniser/`
- `DITSAR_DASHBOARD_TOKEN=COLLER_ICI_LA_VALEUR_SYNC_TOKEN_DE_RENDER`

Redémarrer le serveur Django local après avoir défini ces variables.

Ajouter ensuite le code indiqué dans le fichier `INTEGRATION_LOCALE.md` fourni avec ce projet.

## 4. Compteurs

- Total : tous les objets `Document`.
- Validés : `Document.valide=True`.
- En attente : `Document.valide=False`.
- Importés par employé : nombre de documents associés aux lots importés par cet employé.
- Validés par employé : nombre de documents dont `valide_par` est cet employé.

Le site distant ne reçoit que ces compteurs et les noms d'utilisateur.
