# Frontend

- Next.js App Router, React e TypeScript. Exportação estática em `out/`; sem servidor Node em produção, fontes externas ou serviços remotos.
- `app/` contém layout/página e CSS; `components/` contém quadro e cards; `lib/` contém datas locais e dados demonstrativos; `tests/` usa Vitest/Testing Library e `tests/browser/` usa Playwright.
- Etapa 5: `AuthGate` consulta `/api/session` antes de mostrar o quadro; `LoginForm` envia credenciais ao backend; logout só anuncia sucesso após confirmação do servidor. `lib/auth.ts` concentra as chamadas.
- Sessão somente por cookie HTTP-only, com `credentials: "same-origin"`; nunca persistir tokens em localStorage.
- Treinos permanecem demonstrativos, sem edição, agendamento real, drag and drop ou persistência de domínio antes das etapas correspondentes.
- A API persistente de domínio já existe na etapa 6 (`docs/API.md`), mas a tela continua com os mocks até a etapa 7. Ao integrar, enviar `X-Timezone`, usar IDs das ocorrências para valores diários e tratar 401 sem expor dados privados.
- Sem entidade de quadro no modelo de dados. Fixtures são por usuário, com cópias de exercícios/séries por ocorrência.
- Datas locais calculadas no navegador após hidratação; não usar `toISOString()` para datas do calendário.
- Com Node 26 LTS, a partir de `frontend/`: `npm ci`, `npm run dev`, `npm test`, `npm run lint`, `npm run typecheck`, `npm run build`.
- O FastAPI serve `out/`; reconstruir antes de testar alterações via backend. API sob `/api` nunca recebe fallback HTML.
- Com a aplicação reconstruída e iniciada na porta 8000: `npx playwright install chromium` e `npm run test:browser`. Pode usar `PLAYWRIGHT_BASE_URL` para outro endereço. Os testes não iniciam nem encerram o serviço.
- Login integrado exige servir frontend e `/api` na mesma origem pelo FastAPI; `npm run dev` não configura proxy para a API. Testes de componentes simulam `fetch`; testes de navegador usam sessões reais e revogam suas próprias sessões ao terminar.
