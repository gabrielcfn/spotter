$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
docker compose --project-directory "$Root" -f "$Root/compose.yaml" up --build --detach --wait
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Spotter pronto em http://127.0.0.1:8000"
