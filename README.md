# Spotter

Aplicação local de treinos, em desenvolvimento. Nesta etapa: FastAPI e página temporária que consulta `/api/health`; sem banco, login ou quadro de treinos.

## Executar

Requer Docker com Compose v2 ou superior e daemon ativo. No WSL, habilite a integração da distribuição no Docker Desktop.

Linux/macOS:

```sh
./scripts/start.sh
./scripts/stop.sh
```

Windows, no PowerShell:

```powershell
.\scripts\start.ps1
.\scripts\stop.ps1
```

Acesse http://127.0.0.1:8000. A porta 8000 deve estar livre. A parada preserva o volume `spotter_spotter-data`, montado em `/data` para o futuro SQLite; ainda não há gravação de dados. Não use `docker compose down --volumes` se quiser preservar esse volume.

## Desenvolvimento

Com Python 3.14 e [uv](https://docs.astral.sh/uv/getting-started/installation/), em `backend/`:

```sh
uv sync --locked
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Verificações, também em `backend/`:

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Plano, validações e próximos passos em `docs/PLAN.md`.
