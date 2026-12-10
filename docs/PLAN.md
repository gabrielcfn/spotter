# Plano de desenvolvimento

## Escopo e decisões

- Aplicação local: Next.js com exportação estática, servida pelo FastAPI.
- Um container Docker, com build do frontend em estágio separado e Python gerenciado com `uv`.
- SQLite em volume persistente; sem serviços externos.
- Login de demonstração com `user` / `password`; modelo preparado para múltiplos usuários.
- O quadro é apenas a visualização semanal dos agendamentos e anotações do usuário; não há entidade `boards`.
- Banco preparado para vários programas por usuário, com no máximo um ativo. No MVP inicial, fornecer um programa mockado inicialmente ativo com quatro treinos: A, B, C e D; limite de 26 treinos não excluídos por programa.
- Agendar treinos completos, não exercícios avulsos, somente do programa ativo e para hoje/futuro. O quadro mantém visíveis hoje e o histórico de programas anteriores.
- Trocar o programa ativo exige confirmação para remover agendamentos do programa anterior a partir de amanhã, preservando hoje, histórico e anotações. Cancelar não altera nada.
- Criação e controles de outros programas ficam preparados no banco, mas sua API/interface serão entregues somente na nova etapa 9, após a etapa de rede local.
- Um programa contém diversos treinos; cada treino contém diversos exercícios. Nomes e exercícios são livremente editáveis.
- Ao criar um treino, sugerir a primeira letra disponível de A a Z, preenchendo lacunas: A, B e D sugerem C. Renomear A para “Peito” libera A novamente. Ao atingir 26 treinos, bloquear o botão de criação e novas inclusões no backend.
- O treino do programa fornece sugestões. No calendário, permitir registrar exercícios, repetições e cargas efetivamente realizados naquele dia.
- Carga por série, em kg inteiros, permitindo zero; repetições em número inteiro fixo, sem intervalos.
- Alterar um treino do programa atualiza apenas agendamentos a partir de amanhã; não altera hoje nem o passado. Aplicar por campo de cada exercício/série: preservar personalizações nos campos não tocados; nos campos em conflito, prevalece a alteração mais recente. Remover exercício/série no programa também o remove dos agendamentos futuros, mesmo se personalizado.
- Registros de treinos passados não podem ser editados, excluídos nem movidos. Proibir criação retroativa de agendamentos e movimentação de hoje/futuro para datas passadas. Enquanto a data do treino não passou, permitir adicionar/remover séries e registrar repetições e cargas diferentes por série.
- Um dia pode conter diversos treinos distintos, ordenados sem campo de horário/período. Proibir o mesmo treino do programa duas vezes na mesma data, inclusive ao mover.
- Arrastar move o agendamento, sem copiá-lo.
- Excluir um treino do programa exige confirmação para remover o modelo e seus agendamentos a partir de amanhã, sem afetar outros treinos. Preservar o histórico e o agendamento de hoje, cujos dados continuam editáveis normalmente. Cancelar a confirmação não altera nada.
- Uma anotação diária por data, mesmo sem treino naquele dia. Quando a data passar, bloquear a anotação original e disponibilizar um único campo separado e editável, “Anotações posteriores”, para aquela data; não usar lista de adendos.
- Semana de segunda-feira a domingo, com a data local do navegador como referência e navegação entre semanas.
- Interface em português, seguindo a paleta do `AGENTS.md` principal.
- Dependências estáveis atuais, versões registradas nos arquivos de lock.
- Manter a implementação simples, sem funcionalidades fora do MVP.
- Acesso inicialmente restrito ao próprio computador. Disponibilização na rede local em etapa dedicada, após as demais; sem exposição à internet.

## Definições pendentes

- Regras funcionais consolidadas. Plano e modelagem revisada em `docs/schema.json` e `docs/DATABASE.md` aprovados pelo usuário. A aprovação da modelagem é conceitual/documental; implementação e testes do banco permanecem nas etapas posteriores.

## Regra de execução

- Executar uma etapa por vez.
- Registrar neste arquivo alterações realizadas, verificações, limitações e ponto de partida para a próxima etapa.
- Ao concluir cada etapa, parar e aguardar confirmação do usuário antes de iniciar a seguinte.
- A autorização para trabalhar aprova o plano, mas não elimina as confirmações entre etapas nem a aprovação específica da modelagem.

## 1. Planejamento

- [x] Inspecionar o projeto e suas instruções.
- [x] Detalhar etapas, testes e critérios de aceite neste documento.
- [x] Registrar as respostas do usuário e revisar a sequência das etapas.
- [x] Resolver as definições pendentes.
- [x] Obter aprovação do usuário antes de implementar.
- [x] Criar ou atualizar `AGENTS.md` nos diretórios trabalhados, descrevendo o código existente e os comandos relevantes.

Aceite: regras pendentes resolvidas e plano aprovado pelo usuário. A modelagem de dados terá aprovação específica na etapa 3.

### Registro de conclusão

- Plano aprovado pelo usuário na autorização para iniciar o trabalho.
- Requisitos e regras de negócio consolidados em `AGENTS.md` e neste plano, incluindo anotações posteriores.
- Instruções revisadas em `docs/AGENTS.md`; documentação ainda é o único conteúdo funcional do projeto e não há comandos de aplicação a registrar nesta etapa.
- Regra de execução com parada obrigatória entre etapas registrada no `AGENTS.md` principal e neste documento.
- Verificação: revisão documental de escopo, sequência e critérios de aceite; testes de aplicação não se aplicam, pois não houve implementação.
- Estado: etapa 1 concluída; início da etapa 2 posteriormente autorizado pelo usuário.
- Próximo ponto de partida: inspecionar ferramentas disponíveis (Python, `uv`, Docker e Compose), criar infraestrutura e backend inicial conforme a etapa 2. Não implementar banco, frontend ou login nessa etapa.

## 2. Infraestrutura e backend inicial

- [x] Criar `backend/` com FastAPI, configuração Python e lock do `uv`.
- [x] Disponibilizar `GET /api/health` e uma página HTML temporária em `/` que consulte essa API.
- [x] Criar Dockerfile, `.dockerignore` e Compose com porta publicada apenas no loopback do host e volume de dados.
- [x] Criar scripts de início e parada para Linux/macOS e Windows em `scripts/`.
- [x] Documentar execução e testes em um README mínimo.
- [x] Testar resposta da API, página inicial e separação entre rotas de API e arquivos estáticos.
- [x] Validar build e inicialização com Docker, quando disponível (funcionamento manual geral informado pelo usuário; ver registro abaixo).

Aceite: os scripts iniciam o serviço no próprio computador; `/` mostra o exemplo e o resultado da chamada à API; parar o serviço não apaga dados.

### Registro de execução

- Início da etapa 2 autorizado pelo usuário.
- Criados `backend/pyproject.toml`, `.python-version` e `uv.lock`: Python 3.14, FastAPI 0.167.0 e Uvicorn 0.56.0; dependências de teste e estilo no grupo `dev`.
- `backend/app/main.py` oferece `/api/health` com `{"status":"ok"}`, página temporária em `/`, arquivos estáticos em `/assets` e documentação em `/api/docs`. Rotas inexistentes retornam 404, sem fallback HTML para a API.
- Página em português, com a paleta definida, consulta à API via JavaScript, resultado, estado de falha e botão para repetir a consulta.
- Dockerfile usa Python 3.14 slim, `uv` 0.13.14, instalação pelo lock sem dependências de desenvolvimento e usuário sem privilégios. Não há Node em execução.
- `compose.yaml` publica somente `127.0.0.1:8000`, configura healthcheck e reserva `/data` no volume nomeado `spotter_spotter-data`; nenhum esquema ou banco foi criado.
- Scripts POSIX e PowerShell resolvem o diretório do projeto independentemente do diretório de chamada. Início faz build e aguarda saúde; parada usa `down`, sem remover volumes; erros são propagados.
- Criados README mínimo, instruções em `backend/AGENTS.md` e atualização das instruções da raiz e de `scripts/`.

### Verificações e limitações

- `uv lock --check` e `uv sync --locked`: aprovados. Testes repetidos após sincronização, sem dependências residuais.
- `uv run pytest`: **18 testes aprovados**, cobrindo API, página, assets, 404, método inválido, OpenAPI e scripts POSIX/PowerShell com Docker simulado, incluindo falhas e caminhos com espaços.
- `uv run ruff check .` e `uv run ruff format --check .`: aprovados.
- Smoke HTTP real com Uvicorn em porta local temporária: página, `/api/health`, JavaScript, CSS e 404 JSON aprovados; servidor encerrado ao terminar.
- `sh -n scripts/start.sh scripts/stop.sh`: aprovado.
- `docker compose config --quiet`: aprovado; configuração expandida confirma bind em loopback e volume persistente.
- `git diff --check`: aprovado.
- Ajustes baseados em evidência: Starlette emitiu depreciação de `httpx` no TestClient; adotado `httpx2`, recomendado pela versão instalada, sem avisos no teste final. PowerShell 5.1 apresentou incompatibilidade de codificação no texto de sucesso com acento; mensagem do script Windows passou a usar texto ASCII.
- Docker: `docker info` e `./scripts/start.sh` falharam porque o Docker Desktop não disponibiliza o daemon nesta distribuição WSL. Não foi possível executar build, healthcheck no container, parada real ou teste de persistência do volume.
- Navegador: tentativa de usar Playwright temporariamente bloqueada por ausência de `libatomic.so.1` no ambiente. O JavaScript da página não foi executado em navegador; assets e integração HTTP foram verificados, mas confirmação visual e fluxo de erro/repetição no navegador permanecem pendentes.
- `uv` foi instalado em `/tmp/opencode/spotter-tools` para esta execução, sem alterar o PATH do shell. Python 3.14 foi obtido pelo `uv`; esses executáveis não são arquivos do projeto.
- macOS não foi testado diretamente; os scripts POSIX foram executados no Linux com Docker simulado. PowerShell 5.1 foi executado via integração Windows, também com Docker simulado.

### Estado e ponto de retomada

- Após o registro inicial, o usuário habilitou o acesso ao Docker e forneceu `docker info` com servidor acessível, sem erros. Em seguida, informou “tudo parece ok por enquanto” após o roteiro manual e autorizou prosseguir.
- Etapa 2 aceita pelo usuário para continuidade. A marcação de build/inicialização representa seu relato manual de funcionamento, não uma nova execução automatizada pelo agente.
- Não foram fornecidos resultados individuais de todos os passos do roteiro, especialmente do arquivo de teste no volume e do fluxo de falha/recuperação no navegador; não tratar esses casos como comprovados individualmente. As limitações anteriores permanecem como histórico das verificações do agente.
- A persistência deverá ser comprovada novamente com o banco real nas etapas 6 e 7.
- Etapa 3 autorizada pelo usuário; documentação da proposta produzida abaixo, sem implementação do banco.
- Complemento posterior: na etapa 4, o agente validou build/inicialização Docker, parada real, recriação do serviço e preservação de arquivo temporário no volume; a pendência de infraestrutura foi encerrada sem implementar banco. Ver registro da etapa 4.

## 3. Modelagem do banco

- [x] Propor esquema em `docs/schema.json`.
- [x] Documentar em `docs/DATABASE.md` entidades, relacionamentos, restrições, inicialização e persistência.
- [x] Separar sugestões do programa, agendamentos e dados realizados por exercício e por série.
- [x] Modelar atualização apenas a partir de amanhã, preservação de hoje e do histórico e precedência por campo de exercício/série; remoção estrutural no programa prevalece nos agendamentos futuros, inclusive personalizados.
- [x] Cobrir usuários, programas com no máximo um ativo, treinos, exercícios, séries, agendamentos por usuário, anotação diária e anotações retrospectivas separadas, sem entidade de quadro.
- [x] Definir inicialização idempotente do programa mockado com A, B, C e D, sem sobrescrever edições do usuário nem recriar treinos excluídos.
- [x] Definir validações de datas locais, ordenação diária sem horário, séries, repetições e cargas inteiras não negativas.
- [x] Modelar unicidade de treino do programa por data e usuário, incluindo movimentações, e limite de 26 treinos por programa.
- [x] Definir sugestão da primeira letra disponível de A a Z, liberação por renomeação e remoção com confirmação, preservando histórico e agendamento de hoje sem depender da existência do modelo excluído.
- [x] Obter aprovação do usuário antes de implementar o esquema.

Aceite: esquema JSON válido, relacionamentos e regras documentados e aprovados antes da implementação do banco e das sessões que dependam dele.

### Registro de execução

- Criados `docs/schema.json` e `docs/DATABASE.md`; instruções da raiz e de `docs/` atualizadas para refletir o estado da proposta.
- Proposta revisada para 10 tabelas: usuários, programas, treinos, exercícios, séries sugeridas, agendamentos, exercícios agendados, séries agendadas, anotações diárias e sessões. A versão inicial com `boards` foi substituída após esclarecimento do usuário.
- Cópias por ocorrência guardam valores próprios; vínculos de origem permitem propagar somente campos alterados nos agendamentos a partir de amanhã. Transações serializadas definem a precedência, sem log de eventos ou timestamps por campo.
- Exclusão lógica de treinos preserva sua identidade e os registros de hoje/passado; exercícios/séries removidos desvinculam cópias históricas sem apagar seus valores.
- Agendamentos e anotações passam a referenciar diretamente o usuário. Unicidades cobrem treino por usuário/data e anotação por usuário/data; índice único parcial garante no máximo um programa ativo por usuário, permitindo vários inativos. Limite de 26 treinos não excluídos por programa, bloqueios temporais e isolamento por ancestralidade são regras transacionais da aplicação.
- Documentadas inicialização única A–D sem repopular programa existente, datas locais com fuso do navegador, ordenação, anotações posteriores e proposta de sessões persistentes revogáveis.
- Detalhes técnicos submetidos à aprovação: nomes repetidos permitidos e letras comparadas sem diferenciar caixa/espaços externos; listas vazias durante edição; itens locais após itens vinculados ao reordenar pelo modelo; sessões de 24 horas; demais escolhas explicadas em `DATABASE.md`.
- Revisão solicitada pelo usuário: primeiro programa A–D inicialmente ativo, agendamento de treinos completos apenas do programa ativo e preparação da troca com confirmação para remover futuros do anterior, preservando hoje/histórico.
- Acrescentada etapa 9 para criação, edição e ativação de outros programas; essa gestão não é antecipada nas etapas 4–7.

### Verificações e limitações

- JSON lido com o parser padrão do Python: aprovado.
- Verificação estrutural da proposta revisada, sem banco: **10 tabelas e 12 FKs**; todas as colunas de índices, unicidades e referências existem; referências têm aridade compatível; `SET NULL` aponta para campos anuláveis.
- Conferidas unicidades de agendamento por usuário/data/origem e de anotações por usuário/data; ambos os textos de anotações estão presentes. Conferido índice único parcial de programa ativo, sem unicidade global que limite programas por usuário.
- Revisão documental cobre as regras aprovadas, preservação de hoje/histórico, remoções estruturais e retomada idempotente.
- Nenhuma tabela foi criada, nenhum SQL foi executado e nenhuma dependência de persistência foi adicionada. Testes de integridade real, concorrência e persistência continuam reservados à implementação.

### Estado e ponto de retomada

- Modelagem revisada aprovada pelo usuário após esclarecimento de que a avaliação é conceitual/documental. Etapa 3 concluída; etapa 4 autorizada na mesma confirmação.
- `docs/schema.json` marcado como aprovado, sem criar banco, migração ou endpoints de persistência.
- A aprovação não equivale a teste de integridade em SQLite; ajustes identificados na implementação devem ser registrados e mudanças de regra devem voltar à aprovação.
- Estrutura aprovada usada como referência para os dados demonstrativos do frontend, sem implementar a API de persistência antecipadamente.
- Na etapa 5, implementar somente a persistência mínima de usuários/sessões necessária ao login, conforme esquema aprovado. Na etapa 6, completar a inicialização e as operações do domínio.

## 4. Frontend demonstrativo

- [x] Criar `frontend/` com Next.js, TypeScript e exportação estática, sem recursos que exijam servidor Node em produção.
- [x] Montar quadro semanal com sete colunas, de segunda-feira a domingo, datas locais e treinos demonstrativos A, B, C e D.
- [x] Usar um programa mockado inicialmente ativo e agendamentos por usuário, sem controles de múltiplos programas nesta etapa.
- [x] Exibir exercícios e sugestões por série, com repetições e cargas inteiras em kg, em layout adaptado a telas pequenas.
- [x] Integrar o build estático ao container e ao FastAPI, substituindo o HTML temporário.
- [x] Adicionar testes de componentes e integração da página com dados demonstrativos.
- [x] Validar build, verificação de tipos e entrega dos assets pelo FastAPI.

Aceite: `/` apresenta o quadro de demonstração; assets carregam corretamente e o container não precisa de Node em execução.

### Registro de execução

- Criado `frontend/` com Next.js 16.5.1, React 19.3.1, TypeScript 6.0.3, Node 26.15.0 LTS e `package-lock.json`. Exportação estática em `frontend/out/`, sem fontes remotas ou serviços externos para a interface.
- Quadro de segunda a domingo, destaque de hoje, navegação demonstrativa entre semanas e retorno para hoje. Datas locais calculadas após hidratação, sem usar a data do build ou conversão UTC para as datas do calendário.
- Programa inicial ativo com treinos A–D, cada um com três exercícios e três séries sugeridas por exercício, incluindo exemplo de carga zero. Agendamentos mockados pertencem ao usuário e guardam cópias independentes dos valores do modelo.
- Demonstração distribui os quatro treinos de hoje em diante na semana atual, concentrando treinos distintos no mesmo dia quando necessário; outras semanas ficam vazias. Não há agendamento persistente, login, edição, drag and drop ou gestão de outros programas.
- Cards expansíveis com tabelas de séries/repetições/kg, estado vazio por dia, aviso explícito de demonstração sem prescrição e sem salvamento.
- Layout responsivo com rolagem horizontal limitada ao quadro. Em telas estreitas, a posição inicial destaca hoje horizontalmente sem deslocar a página verticalmente. Link de salto, labels, tabelas e controles por teclado.
- Dockerfile ganhou estágio separado de build Node. Apenas a exportação vai para o runtime Python, mantendo usuário sem privilégios, volume `/data`, healthcheck e publicação somente em `127.0.0.1`.
- FastAPI passou a servir a exportação estática; `/api` é subaplicação montada antes do frontend, com redirecionamento explícito de `/api` para `/api/`. API desconhecida continua retornando 404 JSON e não HTML.
- Removidos somente os arquivos da página temporária da etapa 2, agora substituídos pelo frontend.
- Atualizados README, `.gitignore`, `.dockerignore`, instruções de backend/raiz e criado `frontend/AGENTS.md` com comandos e limites desta etapa.
- Testes unitários/de componentes em `frontend/tests/`, navegador em `frontend/tests/browser/`; testes do backend adaptados para a nova entrega estática, incluindo exportação real.

### Verificações e limitações

- `npm ci`: instalação reproduzível aprovada, inclusive no estágio Docker; auditoria de instalação informou zero vulnerabilidades.
- `npm test`: **17 testes aprovados**, incluindo limites de semana/mês/ano, mudança de horário de verão, cópias independentes, carga zero, ausência de duplicatas e dias passados nos mocks, múltiplos treinos por dia, navegação e tabelas por série. Executados também com `TZ=America/New_York`.
- `npm run lint`, `npm run typecheck` e `npm run build`: aprovados. O build confirmou página estática e gerou `out/`; typecheck gera os tipos de rotas antes de executar TypeScript.
- `uv run --locked pytest`: **21 testes aprovados**, incluindo API, estáticos fictícios, assets do export real, isolamento de `/api`, 404 e scripts POSIX/PowerShell.
- `uv run ruff check .` e `uv run ruff format --check .`: aprovados.
- `git diff --check`: aprovado. JSON da modelagem validado novamente, com 10 tabelas e estado de aprovação conceitual registrado.
- `npm run test:browser`: **9 testes aprovados** em Chromium contra o container real, em 1600×1000, 390×844 e 320×740. Cobrem hidratação, datas locais, expansão, navegação, ausência de transbordamento antes/depois de expandir, assets, API e salto por teclado.
- Datas locais verificadas também em `America/Los_Angeles` e `Pacific/Auckland` para o mesmo instante UTC, com dias locais diferentes. Sem exceções JavaScript nos fluxos testados.
- `./scripts/start.sh`: build Docker completo e healthcheck aprovados. Runtime verificado sem executável Node e com UID não root; `docker compose ps` confirmou `healthy` e bind somente em loopback.
- Parada real por `./scripts/stop.sh` tornou o serviço indisponível. Um arquivo de teste com nome único em `/data` persistiu após parar/recriar o container e foi removido ao finalizar; nenhum dado do usuário foi apagado e nenhum banco foi criado.
- Diagnósticos do ambiente: a sessão do agente ainda não possuía o grupo Docker na lista de grupos do processo, embora `id -nG gabrielcfn` e `getent group docker` confirmassem a associação já feita pelo usuário. Comandos Docker executados com `sg docker -c`, sem alterar permissões ou usar sudo.
- Node e bibliotecas de runtime do navegador ausentes foram obtidos em `/tmp/opencode`; `libatomic1`, `libnspr4`, `libnss3` e `libasound2t64` foram apenas extraídos nesse diretório e carregados por `LD_LIBRARY_PATH`, sem instalação no sistema. Chromium também ficou no diretório temporário.
- Compatibilidade comprovada: `eslint-config-next` rejeitou TypeScript 7 e seus plugins rejeitaram ESLint 10. Usadas as versões compatíveis TypeScript 6.0.3 e ESLint 9.39.5, sem `--force` ou `--legacy-peer-deps`. O npm avisa que ESLint 9 está fora de suporte; é dependência apenas de desenvolvimento/build e não vai para o runtime. Atualizar quando a cadeia oficial do Next aceitar ESLint 10.
- Regressões corrigidas com evidência: `/api` sem barra caía no 404 HTML do estático; passou a redirecionar para a subaplicação. Cabeçalho transbordava em 320 px; tamanhos móveis ajustados. Captions visualmente ocultos tinham o `BODY` como referência absoluta e causavam transbordamento ao expandir; ancorados no exercício, com teste de navegador de regressão.
- Verificação visual de capturas desktop/mobile feita durante a execução. Testes de navegador limitados ao Chromium; Safari/Firefox e execução nativa no macOS não foram validados.

### Estado e ponto de retomada

- Etapa 4 implementada, verificada e aprovada pelo usuário após esclarecimento de que edição e drag and drop pertencem às etapas posteriores. Etapa 5 autorizada nessa confirmação.
- Aplicação deixada em execução em `http://127.0.0.1:8000` para avaliação manual. Pode reconstruir/iniciar com `./scripts/start.sh` e parar com `./scripts/stop.sh`; nenhuma alteração de dados é salva pela demonstração.
- Roteiro manual: verificar sete colunas e destaque de hoje, abrir “Ver exercícios” nos quatro treinos, conferir séries/repetições/kg e carga zero no treino D; navegar para outra semana vazia e voltar com “Hoje”; em tela estreita, deslizar o quadro horizontalmente.
- Ponto de partida transmitido à etapa 5: login `user` / `password`, sessão persistente revogável e proteção dos endpoints privados, sem antecipar CRUD de treinos ou gestão de programas.

## 5. Login de demonstração

- [x] Criar endpoints de login, consulta da sessão e logout.
- [x] Implementar a persistência mínima de usuários/sessões conforme o esquema aprovado, reutilizável pela inicialização completa da etapa 6.
- [x] Usar cookie de sessão HTTP-only e validar as credenciais no backend.
- [x] Exibir login antes do quadro e oferecer saída.
- [x] Proteger os endpoints privados no servidor, sem depender apenas da interface.
- [x] Testar credenciais válidas e inválidas, acesso sem sessão, sessão após recarregar e logout.

Aceite: apenas `user` / `password` permite entrar; logout invalida a sessão e bloqueia novos acessos privados.

### Registro de execução

- `backend/app/database.py` usa `sqlite3` da biblioteca padrão, sem novas dependências Python. Inicialização no lifespan cria apenas `users` e `sessions`, com FKs, tabelas STRICT, índices de sessão e `PRAGMA user_version = 1`.
- Usuário de demonstração inicializado sem duplicação. Bancos existentes com versão desconhecida ou tabelas sem versão reconhecida são recusados sem apagar dados.
- Caminho configurável por `SPOTTER_DATABASE_PATH`: padrão local `backend/data/spotter.sqlite3`; Docker usa `/data/spotter.sqlite3` no volume existente.
- `backend/app/auth.py` implementa `POST /api/login`, `GET /api/session` e `POST /api/logout`. Credenciais fixas validadas somente no servidor; senha não é persistida.
- Cookie `spotter_session` HTTP-only, host-only, `SameSite=Lax`, caminho `/`, expiração de 24 horas e `Secure` sob HTTPS. Token opaco aleatório de 32 bytes; apenas SHA-256 é gravado no banco, nunca o token ou a senha em JSON.
- Consulta privada usa `Depends(current_user)` e recusa ausência, adulteração, revogação e expiração. Novo login revoga o token anterior enviado pelo cliente; logout remove a sessão no servidor e limpa o cookie, inclusive de forma idempotente.
- Login/logout validam `Origin` e `Sec-Fetch-Site` contra requisições de outra origem. Chamadas de ferramentas sem esses headers continuam permitidas; sem CORS irrestrito. API responde com `Cache-Control: no-store`.
- `AuthGate` verifica a sessão antes de renderizar o quadro; apresenta carregamento, login ou falha de consulta com nova tentativa. `LoginForm` tem campos acessíveis, indicação de credenciais de demonstração, envio bloqueado enquanto pendente e erros de acesso/rede.
- Quadro mostra usuário e botão Sair. A saída só é anunciada após confirmação do servidor; em falha, mantém o estado e permite tentar novamente. Nenhum token é lido em JavaScript nem gravado em localStorage.
- Ajustados os avisos da demonstração: sessão agora é persistente, mas treinos continuam sendo exemplos não salvos, sem edição, agendamento real ou drag and drop.
- Atualizados README, instruções da raiz/backend/frontend e `DATABASE.md`, distinguindo o esquema parcial implementado do modelo completo aprovado. O fluxo de desenvolvimento integrado continua sendo exportar e servir tudo pelo FastAPI; o Next dev isolado não encaminha a API.

### Verificações e limitações

- `uv run --locked pytest`: **43 testes aprovados**. Incluem os 22 novos casos de autenticação/banco: credenciais, cookie/hash, HTTPS, sessões entre instâncias, expiração, rotação, revogação/reutilização de token, origem, identidade por sessão, FKs e recusa de versões incompatíveis sem apagar dados.
- `npm test`: **25 testes aprovados**. Incluem oito novos casos de consulta inicial, login, erro de credenciais/rede, nova tentativa, sessão restaurada, saída confirmada/falha e bloqueio de envio pendente, além dos testes do quadro e datas.
- `npm run test:browser`: **15 testes aprovados** contra o container, em Chromium desktop, 390 px e 320 px. Login inválido/válido, cookie HTTP-only inacessível via `document.cookie`, ausência de token em localStorage, recarga, logout e tentativa de reutilizar token revogado, além das verificações do quadro.
- Testes de navegador usam sessões próprias e as revogam ao terminar; não removem usuários nem sessões de outras janelas do usuário.
- `npm run lint`, `npm run typecheck`, `npm run build`, `uv run ruff check .` e `uv run ruff format --check .`: aprovados.
- Build Docker e inicialização pelos scripts aprovados. Healthcheck continua público; runtime verificado sem Node, com usuário não root e apenas tabelas `users`/`sessions` na versão 1.
- Verificação de persistência real: login por HTTP, parada/recriação via scripts e nova consulta usando o mesmo cookie permaneceram autenticados. Sessão de teste revogada ao terminar; não foi apagado nenhum dado do usuário.
- Ajustes baseados nos erros observados: removida opção `exact` não suportada pelo tipo `ByRoleOptions` da Testing Library; no Playwright, o seletor do erro de login foi delimitado pelo texto porque o Next também cria um anúncio de rota com `role=alert`.
- Mesmas ferramentas e bibliotecas temporárias descritas na etapa 4; Docker acessado com `sg docker -c` devido aos grupos antigos da sessão do agente, sem alterar permissões do sistema.
- Autenticação fixa serve apenas à demonstração local, não à exposição pública. Ainda sem TLS, cadastro, recuperação de senha ou endurecimento para rede local; essa revisão permanece na etapa 8.
- Os bundles estáticos e mocks são públicos e não contêm dados reais de treino. A proteção de dados privados é feita na API; todos os futuros endpoints de domínio deverão usar a dependência de autenticação.
- Navegador validado somente em Chromium; Safari/Firefox e execução nativa no macOS não foram testados.

### Estado e ponto de retomada

- Etapa 5 implementada e verificada, aguardando confirmação do usuário antes da etapa 6.
- Serviço deixado em execução em `http://127.0.0.1:8000`. Para testar manualmente, abrir uma janela privada: confirmar tela de login; tentar senha incorreta; entrar com `user` / `password`; recarregar e confirmar sessão; clicar Sair e confirmar retorno ao login.
- Após sair, `/api/session` deve retornar 401 JSON. `/api/health` continua retornando `{"status":"ok"}` sem login.
- Opcionalmente, entrar, parar e iniciar pelos scripts e recarregar usando o mesmo endereço do navegador; a sessão não expirada deve permanecer. Sair deve continuar revogando o acesso mesmo após recarregar.
- Próxima etapa somente após confirmação: ampliar o banco por migração explícita da versão 1, preservando usuários/sessões, acrescentar tabelas do domínio, inicializar programa A–D e implementar a API conforme a modelagem aprovada. Não antecipar integração de edição/drag and drop (etapa 7) nem gestão de programas (etapa 9).

## 6. Persistência e API

- [ ] Criar automaticamente o banco e suas tabelas quando não existirem.
- [ ] Migrar explicitamente o esquema parcial da etapa 5 (`user_version=1`) para a versão de domínio, preservando usuários e sessões válidas; não apagar/recriar o banco ou o volume.
- [ ] Inicializar o usuário de demonstração e seu primeiro programa ativo com A, B, C e D sem duplicar registros, sobrescrever dados editados ou reativar programas existentes.
- [ ] Implementar leitura e edição do programa inicial e criação, edição e remoção de seus treinos e exercícios; reservar a gestão de outros programas para a etapa 9.
- [ ] Implementar consulta da semana e inclusão, edição, movimentação, ordenação e remoção de treinos agendados, permitindo vários distintos no mesmo dia, sem horários.
- [ ] Validar no backend o limite de 26 treinos, a ausência de duplicatas por data e o bloqueio de edição, exclusão e movimentação de registros passados, criação retroativa e movimentação para o passado.
- [ ] Restringir novos agendamentos de treinos completos ao programa ativo do usuário; consultar o calendário por usuário/data sem filtrar o histórico pelo programa ativo.
- [ ] Implementar registro de exercícios, inclusão/remoção de séries, repetições e cargas realizadas por série, separado das sugestões, enquanto a data do treino não passou.
- [ ] Aplicar edições do programa apenas aos agendamentos a partir de amanhã, preservando hoje, histórico e campos personalizados não tocados; em conflitos por campo, prevalece a alteração mais recente. Remover exercícios/séries excluídos no programa mesmo quando personalizados.
- [ ] Implementar exclusão confirmada do modelo e agendamentos a partir de amanhã, preservando histórico e registro editável de hoje; cancelar não altera nada.
- [ ] Implementar anotação diária, bloqueada após a data passar, e um campo separado e editável “Anotações posteriores” por data passada, inclusive sem agendamentos.
- [ ] Validar entradas e restringir consultas e alterações ao usuário autenticado.
- [ ] Testar com SQLite temporário: inicialização repetida, operações CRUD, nomes sugeridos, datas, limites semanais, múltiplos treinos diários, cargas, anotações, isolamento de usuários e persistência após reabrir o banco.
- [ ] Testar fronteira hoje/amanhã e virada do dia local, atualização por campo, precedência de alterações, preservação de campos personalizados não tocados e remoção de exercícios/séries personalizados excluídos no programa.
- [ ] Testar bloqueio de edição, exclusão e movimentação do passado, criação retroativa e movimentação para o passado.
- [ ] Testar exclusão confirmada e cancelada, preservação do histórico e do registro editável de hoje, remoção apenas dos futuros e isolamento dos demais treinos.
- [ ] Testar bloqueio da anotação original na virada do dia, edição e persistência do campo separado “Anotações posteriores” e preservação da anotação original, inclusive em dias sem treino.
- [ ] Testar séries com repetições/cargas distintas, carga zero, rejeição de decimais, duplicatas por dia inclusive ao mover, ordenação e limite de 26 treinos.
- [ ] Testar sugestão C para A/B/D, liberação de A após renomeação e manutenção de exclusões após reinicialização.
- [ ] Testar com fixtures vários programas por usuário, rejeição de dois ativos, isolamento de usuários e recusa de agendamentos a partir de programa inativo, sem implementar controles de gestão.

Aceite: operações persistem no SQLite, histórico é preservado conforme as regras aprovadas, erros retornam respostas apropriadas e dados de outro usuário não ficam acessíveis.

## 7. Integração completa

- [ ] Substituir os dados demonstrativos por chamadas à API.
- [ ] Permitir adicionar vários treinos distintos a um dia, ordená-los sem horário e registrar exercícios, séries, repetições e cargas enquanto a data não passou.
- [ ] Oferecer somente treinos do programa ativo ao agendar, mantendo visíveis registros preservados de outros programas; não oferecer gestão de múltiplos programas antes da etapa 9.
- [ ] Implementar drag and drop para mover, sem copiar, e alternativa acessível por controles, incluindo movimentação entre semanas.
- [ ] Permitir editar o programa, criar treinos com a primeira letra disponível e editar livremente nomes e exercícios; bloquear criação ao atingir 26 treinos.
- [ ] Bloquear edição, exclusão e movimentação de treinos passados, criação retroativa e movimentação para o passado na interface; apresentar confirmação ao excluir um treino do programa.
- [ ] Integrar anotações diárias e retrospectivas em áreas separadas, inclusive em dias vazios, e navegação semanal.
- [ ] Exibir estados de carregamento, vazio e erro; refletir alterações confirmadas pelo servidor.
- [ ] Testar ponta a ponta: login, agendamento, múltiplos treinos diários, movimentação, edição de dados realizados, edição do programa, preservação do histórico, anotação, navegação semanal, recarga e logout.
- [ ] Validar persistência após reiniciar o container e comportamento em telas pequenas.
- [ ] Executar testes backend/frontend, verificação de tipos e build de produção.
- [ ] Atualizar documentação com os comandos finais e limitações do MVP.

Aceite: fluxo completo funciona no container e mantém os dados após recarga e reinício. Verificações não executadas por limitações do ambiente devem ser explicitamente registradas.

## 8. Acesso pela rede local

Executar apenas após concluir as etapas anteriores. A melhoria de gestão de programas permanece reservada à etapa 9, posterior a esta.

- [ ] Definir a configuração de acesso na rede local e revisar os riscos do login fixo antes de habilitá-la.
- [ ] Disponibilizar configuração explícita para publicar a porta na interface de rede do host, preservando a opção restrita ao próprio computador.
- [ ] Revisar cookies de sessão, proteção contra requisições indevidas e funcionamento no mesmo endereço de origem, sem abrir acesso irrestrito entre origens.
- [ ] Documentar endereço de acesso, configuração necessária de firewall e restrição a uma rede confiável, sem encaminhamento de portas para a internet.
- [ ] Validar acesso por outro dispositivo na rede, login, agendamento, edição e persistência.
- [ ] Confirmar que a configuração restrita ao próprio computador continua funcionando.

Aceite: acesso funciona em outro dispositivo da rede local, os endpoints privados seguem protegidos e as limitações de segurança do login fixo estão documentadas.

## 9. Gestão de múltiplos programas

Melhoria posterior ao MVP inicial e à etapa de rede local. A estrutura de dados já deve estar preparada nas etapas anteriores; os controles abaixo não são implementados antecipadamente.

- [ ] Implementar listagem, criação e edição de programas do usuário, com identificação do ativo e acesso aos treinos de cada programa.
- [ ] Permitir criar/editar treinos e exercícios nos programas, mantendo limite de 26 treinos não excluídos e sugestão de letras independente por programa.
- [ ] Implementar ativação de um programa por vez com transação atômica e respeito ao índice único parcial.
- [ ] Ao trocar o ativo, apresentar confirmação para remover os agendamentos do programa anterior a partir de amanhã; cancelar não altera nada.
- [ ] Na confirmação, desativar o anterior, ativar o escolhido e remover somente os futuros do anterior, preservando hoje, histórico, dados de outros programas e anotações.
- [ ] Continuar permitindo o registro dos valores de hoje após desativar seu programa, sem permitir novos agendamentos a partir dele.
- [ ] Atualizar interface e API para agendar treinos completos somente do programa ativo, sem criar agendamentos automaticamente ao ativar.
- [ ] Testar criação/edição, limite por programa, cancelamento/confirmação da troca, ativações concorrentes, isolamento de usuários, bloqueio de treino inativo e preservação de hoje/histórico/anotações.
- [ ] Testar persistência do programa ativo após reiniciar, sem reativar nem recriar o programa mockado.
- [ ] Atualizar documentação e registrar verificações e limitações. Exclusão de programas não faz parte desta etapa.

Aceite: o usuário gerencia vários programas, mantém no máximo um ativo e agenda apenas seus treinos, com troca confirmada preservando hoje e o histórico e removendo somente os futuros do programa anterior.
