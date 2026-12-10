# Spotter

Aplicação local de treinos, em desenvolvimento. Quadro semanal demonstrativo em Next.js, servido pelo FastAPI. Um programa A–D, exercícios e sugestões por série; ainda sem banco, login ou edição.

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

Navegue pelas semanas e abra “Ver exercícios” nos cards para consultar séries, repetições e kg. Em telas pequenas, deslize o quadro horizontalmente. Os quatro treinos de exemplo ficam de hoje em diante na semana atual; outras semanas estão vazias. Nada é salvo. Node é usado apenas no build, não no container em execução.

## Desenvolvimento

Com Node 26 LTS, em `frontend/`:

```sh
npm ci
npm run build
```

O build gera `frontend/out/`. Depois, com Python 3.14 e [uv](https://docs.astral.sh/uv/getting-started/installation/), em `backend/`:

```sh
uv sync --locked
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Para desenvolver a interface separadamente, use `npm run dev` em `frontend/` e abra http://127.0.0.1:3000. Reconstrua o frontend para ver mudanças pelo FastAPI na porta 8000.

Verificações em `frontend/`:

```sh
npm test
npm run lint
npm run typecheck
npm run build
```

Verificações em `backend/` (após o build, incluem a entrega dos assets reais):

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Testes de navegador, em `frontend/`, com a aplicação reconstruída e iniciada na porta 8000 (requer bibliotecas de sistema do Chromium):

```sh
npx playwright install chromium
npm run test:browser
```

Plano, validações e próximos passos em `docs/PLAN.md`.
