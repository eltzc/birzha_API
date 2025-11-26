#!/bin/sh
set -e

# Ожидаем доступности БД (простой цикл)
if [ -n "$POSTGRES_HOST" ]; then
  echo "Ожидание БД $POSTGRES_HOST:$POSTGRES_PORT..."
  for i in $(seq 1 30); do
    nc -z "$POSTGRES_HOST" "$POSTGRES_PORT" && break
    echo "."; sleep 1
  done
fi

python manage.py migrate --noinput
python manage.py collectstatic --noinput

# Запуск через gunicorn в продакшн-стиле
exec gunicorn birzha.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 3 \
  --access-logfile - \
  --error-logfile -
