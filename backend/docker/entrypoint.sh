#!/bin/sh
# Container entrypoint: apply migrations and sync game content, then start the server.
set -e

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  python manage.py migrate --noinput
fi

if [ "${SEED_CONTENT:-true}" = "true" ]; then
  # Idempotent: achievements, curriculum scenarios, current season boss
  # (+ superuser from DJANGO_SUPERUSER_* if set). Never loads demo data.
  python manage.py seed_cactus
fi

exec "$@"
