# Backend

- FastAPI em `app/main.py`; serve a exportação estática do Next.js em `frontend/out/` (ou `SPOTTER_FRONTEND_DIR`).
- API sob `/api`; rotas inexistentes não devem retornar a página inicial.
- API é uma subaplicação montada em `/api`, antes dos arquivos estáticos; `/api` redireciona para `/api/` sem cair no HTML do frontend.
- Frontend demonstrativo implementado. Ainda não há banco ou autenticação; não antecipar etapas.
- Python 3.14 e dependências gerenciadas por `uv`; versionar `uv.lock`.
- Comandos a partir de `backend/`:
  - Instalar: `uv sync --locked`
  - Executar localmente: `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000` (construir `frontend/out/` antes de abrir `/`)
  - Testar: `uv run pytest`
  - Verificar estilo: `uv run ruff check .` e `uv run ruff format --check .`
- Testes em `tests/`; dados de teste não devem depender de serviços externos.
- Testes unitários usam exportação fictícia em diretório temporário; o teste da exportação real roda quando `frontend/out/index.html` existe e é explicitamente pulado quando não existe.
