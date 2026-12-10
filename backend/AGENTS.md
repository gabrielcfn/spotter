# Backend

- FastAPI em `app/main.py`; página HTML temporária em `app/static/`, com assets em `/assets`.
- API sob `/api`; rotas inexistentes não devem retornar a página inicial.
- Ainda não há banco, autenticação ou frontend Next.js. Não antecipar etapas.
- Python 3.14 e dependências gerenciadas por `uv`; versionar `uv.lock`.
- Comandos a partir de `backend/`:
  - Instalar: `uv sync --locked`
  - Executar localmente: `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`
  - Testar: `uv run pytest`
  - Verificar estilo: `uv run ruff check .` e `uv run ruff format --check .`
- Testes em `tests/`; dados de teste não devem depender de serviços externos.
