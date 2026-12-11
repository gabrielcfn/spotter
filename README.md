# Spotter

Aplicação local de treinos. Next.js estático servido pelo FastAPI, com login, calendário, edição e registros persistentes em SQLite.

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

O SQLite é criado automaticamente em `/data/spotter.sqlite3`, com programa inicial A–D. A migração da versão anterior preserva usuários/sessões e cria backup no volume. A sessão dura 24 horas; logout a revoga no servidor. A parada preserva `spotter_spotter-data`; não use `docker compose down --volumes` se quiser manter os dados. Credenciais fixas são apenas para demonstração local; não exponha à internet.

Agende treinos pelo seletor de cada dia; abra “Editar registro do dia” para registrar séries, repetições e kg. Arraste para outro dia ou use “Mover para outra data”, inclusive entre semanas. Em “Editar programa e sugestões”, altere os modelos: mudanças afetam apenas amanhã em diante. Dias passados são somente leitura, com campo separado “Anotações posteriores”. Os formulários exigem salvar; rascunhos não são persistidos.

A tela envia o fuso do navegador automaticamente. Contrato da API em [docs/API.md](docs/API.md). Node é usado apenas no build. Acesso pela rede local e gestão de outros programas ficam para etapas posteriores.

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

Os testes que alteram treinos/notas são pulados por padrão. Para executá-los, inicie o FastAPI com `SPOTTER_DATABASE_PATH` apontando para uma **base exclusiva de testes**, nunca a base/volume do usuário; então execute `SPOTTER_TEST_ISOLATED=1 PLAYWRIGHT_BASE_URL=http://127.0.0.1:8000 npm run test:browser` (sintaxe POSIX). Essa variável declara o isolamento, não o cria. Os testes deixam notas e modelos excluídos nessa base e usam um worker para não disputar os mesmos dados.

Plano, validações e próximos passos em `docs/PLAN.md`.
