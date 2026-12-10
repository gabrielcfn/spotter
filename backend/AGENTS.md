# Backend

- FastAPI em `app/main.py`; serve a exportação estática do Next.js em `frontend/out/` (ou `SPOTTER_FRONTEND_DIR`).
- API sob `/api`; rotas inexistentes não devem retornar a página inicial.
- API é uma subaplicação montada em `/api`, antes dos arquivos estáticos; `/api` redireciona para `/api/` sem cair no HTML do frontend.
- Login implementado em `app/auth.py`: `/api/login`, `/api/session`, `/api/logout`. A consulta da sessão exige `Depends(current_user)`; usar a mesma dependência em futuros endpoints privados.
- `app/database.py` usa `sqlite3` padrão, FKs e tabelas STRICT. Inicialização no lifespan cria somente usuários/sessões, `user_version=1`; etapa 6 deve migrar preservando esses dados.
- Banco em `SPOTTER_DATABASE_PATH`; padrão local `backend/data/spotter.sqlite3`, container `/data/spotter.sqlite3`. Nunca apagar/recriar bancos existentes para contornar incompatibilidade.
- Credenciais fixas somente no backend, cookie HTTP-only com token opaco, hash SHA-256 no SQLite, expiração de 24 horas e revogação no logout. Mutação de sessão valida Origin/Sec-Fetch-Site; não habilitar CORS irrestrito.
- Treinos continuam demonstrativos; não implementar persistência do domínio ou controles de programas antes das etapas correspondentes.
- Python 3.14 e dependências gerenciadas por `uv`; versionar `uv.lock`.
- Comandos a partir de `backend/`:
  - Instalar: `uv sync --locked`
  - Executar localmente: `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000` (construir `frontend/out/` antes de abrir `/`)
  - Testar: `uv run pytest`
  - Verificar estilo: `uv run ruff check .` e `uv run ruff format --check .`
- Testes em `tests/`; dados de teste não devem depender de serviços externos.
- Testes unitários usam exportação fictícia em diretório temporário; o teste da exportação real roda quando `frontend/out/index.html` existe e é explicitamente pulado quando não existe.
- Todos os testes de banco usam SQLite temporário e caminho explícito na fábrica `create_app`, sem tocar no banco local ou no volume do usuário.
