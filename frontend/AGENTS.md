# Frontend

- Next.js App Router, React e TypeScript. Exportação estática em `out/`; sem servidor Node em produção, fontes externas ou serviços remotos.
- `app/` contém layout/página e CSS; `components/` contém quadro e cards; `lib/` contém datas locais e dados demonstrativos; `tests/` usa Vitest/Testing Library e `tests/browser/` usa Playwright.
- Somente etapa 4: um programa ativo A–D, leitura de séries e navegação demonstrativa. Não implementar login, edição, agendamento real, drag and drop ou persistência antes das etapas correspondentes.
- Sem entidade de quadro no modelo de dados. Fixtures são por usuário, com cópias de exercícios/séries por ocorrência.
- Datas locais calculadas no navegador após hidratação; não usar `toISOString()` para datas do calendário.
- Com Node 26 LTS, a partir de `frontend/`: `npm ci`, `npm run dev`, `npm test`, `npm run lint`, `npm run typecheck`, `npm run build`.
- O FastAPI serve `out/`; reconstruir antes de testar alterações via backend. API sob `/api` nunca recebe fallback HTML.
- Com a aplicação reconstruída e iniciada na porta 8000: `npx playwright install chromium` e `npm run test:browser`. Pode usar `PLAYWRIGHT_BASE_URL` para outro endereço. Os testes não iniciam nem encerram o serviço.
