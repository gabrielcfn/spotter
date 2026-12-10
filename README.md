# Spotter

Aplicação local de treinos, em desenvolvimento. Next.js estático servido pelo FastAPI, com login e sessão persistente. Programa A–D, exercícios e sugestões por série ainda demonstrativos, sem edição.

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

Acesse http://127.0.0.1:8000 e entre com **`user` / `password`**. A porta 8000 deve estar livre. Use **Sair** para encerrar a sessão.

O SQLite é criado automaticamente em `/data/spotter.sqlite3`, com usuários e sessões. A sessão dura 24 horas e permanece após reiniciar; logout a revoga no servidor. A parada preserva o volume `spotter_spotter-data`. Não use `docker compose down --volumes` se quiser manter os dados. Credenciais fixas são apenas para demonstração local; não exponha o serviço à internet.

Navegue pelas semanas e abra “Ver exercícios” nos cards para consultar séries, repetições e kg. Em telas pequenas, deslize o quadro horizontalmente. Os quatro treinos de exemplo ficam de hoje em diante na semana atual; outras semanas estão vazias. Treinos ainda não são salvos. Node é usado apenas no build, não no container em execução.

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

Para testar o login integrado, use o build estático pelo FastAPI na porta 8000. `npm run dev` inicia somente o Next.js, sem encaminhar `/api`; não é o fluxo integrado nesta etapa. Reconstrua o frontend após alterá-lo.

Fora do container, o banco fica em `backend/data/spotter.sqlite3`; `SPOTTER_DATABASE_PATH` permite outro caminho. Não remova o banco para atualizar a aplicação: versões incompatíveis exigem migração, sem recriação silenciosa.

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
