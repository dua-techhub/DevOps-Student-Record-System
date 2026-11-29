#!/usr/bin/env bash
set -eu
image="$1"
previous=$(docker compose images web -q | head -n 1)
docker pull "$image"
if [ -n "$previous" ]; then docker tag "$previous" student-record:rollback; fi
export APP_IMAGE="$image"
docker compose up -d --no-build web
for i in $(seq 1 20); do
  if curl -fsS http://localhost:8000/health; then exit 0; fi
  sleep 3
done
if [ -n "$previous" ]; then
  APP_IMAGE=student-record:rollback docker compose up -d --no-build web
fi
exit 1
