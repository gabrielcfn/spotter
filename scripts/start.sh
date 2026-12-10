#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
docker compose --project-directory "$ROOT" -f "$ROOT/compose.yaml" up --build --detach --wait
printf '%s\n' 'Spotter disponível em http://127.0.0.1:8000'
