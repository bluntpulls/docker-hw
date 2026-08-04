#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
until python - <<'PY'
import os, sys
import psycopg2

try:
    psycopg2.connect(
        dbname=os.environ.get("POSTGRES_DB", "hwww"),
        user=os.environ.get("POSTGRES_USER", "hwww"),
        password=os.environ.get("POSTGRES_PASSWORD", "hwww"),
        host=os.environ.get("POSTGRES_HOST", "db"),
        port=os.environ.get("POSTGRES_PORT", "5432"),
    )
except psycopg2.OperationalError:
    sys.exit(1)
sys.exit(0)
PY
do
  echo "PostgreSQL is unavailable — sleeping"
  sleep 2
done
echo "PostgreSQL is up"

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

if [ "${LOAD_FIXTURE:-0}" = "1" ] && [ -f /app/data/sqlite_dump.json ]; then
  USER_COUNT=$(python manage.py shell -c "from django.contrib.auth import get_user_model; print(get_user_model().objects.count())")
  if [ "$USER_COUNT" = "0" ]; then
    echo "Loading data from sqlite_dump.json..."
    python manage.py loaddata /app/data/sqlite_dump.json
    echo "Fixture loaded."
  else
    echo "Database already has $USER_COUNT users — skipping fixture load."
  fi
fi

exec "$@"
