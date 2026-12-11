# Frontend

- Next.js App Router, React e TypeScript. Exportação estática em `out/`; sem servidor Node em produção, fontes externas ou serviços remotos.
- `app/` contém layout/página e CSS; `components/` contém quadro, cards e editores; `lib/training.ts` contém contrato/chamadas de domínio e `lib/dates.ts` datas locais. `lib/demo.ts` permanece apenas para testes legados, fora do caminho de produção. `tests/` usa Vitest/Testing Library e `tests/browser/` usa Playwright.
- Etapa 5: `AuthGate` consulta `/api/session` antes de mostrar o quadro; `LoginForm` envia credenciais ao backend; logout só anuncia sucesso após confirmação do servidor. `lib/auth.ts` concentra as chamadas.
- Sessão somente por cookie HTTP-only, com `credentials: "same-origin"`; nunca persistir tokens em localStorage.
- Etapa 7: quadro lê `/program` e `/week`; agendamento, edição, exclusão confirmada do modelo, notas e movimentação integrados. `training` envia `X-Timezone`; 401 retorna ao login, removendo o quadro privado.
- Usar IDs das ocorrências para valores diários. PATCH envia somente campos alterados, preservando personalizações; mutações são serializadas, sem atualização otimista, seguidas de releitura do servidor. Histórico bloqueado na tela e no backend. Não antecipar gestão de outros programas.
- Sem entidade de quadro no modelo de dados. Fixtures são por usuário, com cópias de exercícios/séries por ocorrência.
- Datas locais calculadas no navegador após hidratação; não usar `toISOString()` para datas do calendário.
- Com Node 26 LTS, a partir de `frontend/`: `npm ci`, `npm run dev`, `npm test`, `npm run lint`, `npm run typecheck`, `npm run build`.
- O FastAPI serve `out/`; reconstruir antes de testar alterações via backend. API sob `/api` nunca recebe fallback HTML.
- Com a aplicação reconstruída e iniciada na porta 8000: `npx playwright install chromium` e `npm run test:browser`. Pode usar `PLAYWRIGHT_BASE_URL` para outro endereço. Os testes não iniciam nem encerram o serviço.
- Login integrado exige servir frontend e `/api` na mesma origem pelo FastAPI; `npm run dev` não configura proxy para a API. Testes de componentes simulam `fetch`; testes de navegador usam sessões reais e revogam suas próprias sessões ao terminar.
- Testes de domínio do navegador requerem `SPOTTER_TEST_ISOLATED=1` e servidor com base exclusiva configurada por `SPOTTER_DATABASE_PATH`; a variável não cria isolamento. Nunca rodá-los na base/volume do usuário. Nesse modo, Playwright usa um worker; notas/modelos excluídos permanecem na base de teste.
