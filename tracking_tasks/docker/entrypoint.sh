#!/bin/sh
set -e
if [ -f /app/db.sqlite3 ]; then
  echo "Found prebuilt db.sqlite3 → skip migrations"
else
  echo "No db.sqlite3 → applying migrations (and seed via signals)"
  python manage.py migrate --noinput
fi
echo "Starting server on 0.0.0.0:8000 ..."
exec python manage.py runserver 0.0.0.0:8000
