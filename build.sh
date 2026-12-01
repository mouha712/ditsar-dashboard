
#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput

python manage.py migrate

python manage.py shell -c "
import os
from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get('DIRECTOR_USERNAME', 'directeur')
password = os.environ.get('DIRECTOR_PASSWORD')
email = os.environ.get('DIRECTOR_EMAIL', '')

if not password:
    raise Exception('DIRECTOR_PASSWORD non configuree')

user, created = User.objects.get_or_create(username=username)

user.email = email
user.is_staff = True
user.is_superuser = True
user.set_password(password)
user.save()

print('Compte directeur cree ou actualise avec succes')
"
