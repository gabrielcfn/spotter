#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
docker compose --project-directory "$ROOT" -f "$ROOT/compose.yaml" down
printf '%s\n' 'Spotter parado. Volume de dados preservado.'
