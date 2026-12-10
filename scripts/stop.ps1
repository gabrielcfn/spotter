$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
docker compose --project-directory "$Root" -f "$Root/compose.yaml" down
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Spotter parado. Volume de dados preservado."
