#!/bin/sh
set -e

mkdir -p /app/data /app/data/contact-logs /app/data/mail-logs

for file in db.json blog-posts.json turkiye-il-ilce.json; do
  if [ -f "/app/data-seed/$file" ] && [ ! -f "/app/data/$file" ]; then
    cp "/app/data-seed/$file" "/app/data/$file"
    echo "[entrypoint] Seeded /app/data/$file from /app/data-seed/$file"
  fi
done

exec "$@"
