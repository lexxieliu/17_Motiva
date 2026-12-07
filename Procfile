web: python manage.py migrate --noinput && python manage.py bootstrap_demo_accounts && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 2 --timeout 90
