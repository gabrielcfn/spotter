# Plano de desenvolvimento

## Escopo e decisões

- Aplicação local: Next.js com exportação estática, servida pelo FastAPI.
- Um container Docker, com build do frontend em estágio separado e Python gerenciado com `uv`.
- SQLite em volume persistente; sem serviços externos.
- Login de demonstração com `user` / `password`; modelo preparado para múltiplos usuários.
- Um quadro e um programa por usuário no MVP. Inicializar um programa mockado com quatro treinos: A, B, C e D. Quatro é a quantidade inicial; o limite é de 26 treinos por programa.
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

- Nenhuma definição funcional pendente identificada nesta revisão. Plano aprovado pelo usuário; a aprovação específica da modelagem continua necessária.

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
- [ ] Validar build e inicialização com Docker, quando disponível.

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

- Etapa 2 implementada, com validação parcial por limitações do ambiente; não declarar o aceite integral antes de validar o container e a página no navegador.
- Para retomar: habilitar a integração da distribuição no Docker Desktop, confirmar `docker info` e executar `./scripts/start.sh`. Abrir `http://127.0.0.1:8000`, confirmar a resposta da API e testar “Consultar novamente”.
- Validar persistência sem antecipar o banco: criar um arquivo de teste em `/data` pelo container, parar e iniciar pelos scripts e confirmar que o arquivo permanece; remover somente esse arquivo de teste depois.
- Registrar os resultados e marcar a validação Docker apenas após executá-la.
- Parar e aguardar confirmação do usuário antes da etapa 3. Próxima etapa: produzir apenas `docs/schema.json` e `docs/DATABASE.md` para aprovação, sem implementar o banco.

## 3. Modelagem do banco

- [ ] Propor esquema em `docs/schema.json`.
- [ ] Documentar em `docs/DATABASE.md` entidades, relacionamentos, restrições, inicialização e persistência.
- [ ] Separar sugestões do programa, agendamentos e dados realizados por exercício e por série.
- [ ] Modelar atualização apenas a partir de amanhã, preservação de hoje e do histórico e precedência por campo de exercício/série; remoção estrutural no programa prevalece nos agendamentos futuros, inclusive personalizados.
- [ ] Cobrir usuários, quadro, programa, treinos, exercícios, séries, agendamentos, anotação diária e anotações retrospectivas separadas.
- [ ] Definir inicialização idempotente do programa mockado com A, B, C e D, sem sobrescrever edições do usuário nem recriar treinos excluídos.
- [ ] Definir validações de datas locais, ordenação diária sem horário, séries, repetições e cargas inteiras não negativas.
- [ ] Modelar unicidade de treino do programa por data e quadro, incluindo movimentações, e limite de 26 treinos por programa.
- [ ] Definir sugestão da primeira letra disponível de A a Z, liberação por renomeação e remoção com confirmação, preservando histórico e agendamento de hoje sem depender da existência do modelo excluído.
- [ ] Obter aprovação do usuário antes de implementar o esquema.

Aceite: esquema JSON válido, relacionamentos e regras documentados e aprovados antes da implementação do banco e das sessões que dependam dele.

## 4. Frontend demonstrativo

- [ ] Criar `frontend/` com Next.js, TypeScript e exportação estática, sem recursos que exijam servidor Node em produção.
- [ ] Montar quadro semanal com sete colunas, de segunda-feira a domingo, datas locais e treinos demonstrativos A, B, C e D.
- [ ] Exibir exercícios e sugestões por série, com repetições e cargas inteiras em kg, em layout adaptado a telas pequenas.
- [ ] Integrar o build estático ao container e ao FastAPI, substituindo o HTML temporário.
- [ ] Adicionar testes de componentes e integração da página com dados demonstrativos.
- [ ] Validar build, verificação de tipos e entrega dos assets pelo FastAPI.

Aceite: `/` apresenta o quadro de demonstração; assets carregam corretamente e o container não precisa de Node em execução.

## 5. Login de demonstração

- [ ] Criar endpoints de login, consulta da sessão e logout.
- [ ] Usar cookie de sessão HTTP-only e validar as credenciais no backend.
- [ ] Exibir login antes do quadro e oferecer saída.
- [ ] Proteger os endpoints privados no servidor, sem depender apenas da interface.
- [ ] Testar credenciais válidas e inválidas, acesso sem sessão, sessão após recarregar e logout.

Aceite: apenas `user` / `password` permite entrar; logout invalida a sessão e bloqueia novos acessos privados.

## 6. Persistência e API

- [ ] Criar automaticamente o banco e suas tabelas quando não existirem.
- [ ] Inicializar o usuário de demonstração, seu quadro e programa com A, B, C e D sem duplicar registros ou sobrescrever dados editados.
- [ ] Implementar leitura e edição do programa e criação, edição e remoção de treinos e exercícios conforme as regras aprovadas.
- [ ] Implementar consulta da semana e inclusão, edição, movimentação, ordenação e remoção de treinos agendados, permitindo vários distintos no mesmo dia, sem horários.
- [ ] Validar no backend o limite de 26 treinos, a ausência de duplicatas por data e o bloqueio de edição, exclusão e movimentação de registros passados, criação retroativa e movimentação para o passado.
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

Aceite: operações persistem no SQLite, histórico é preservado conforme as regras aprovadas, erros retornam respostas apropriadas e dados de outro usuário não ficam acessíveis.

## 7. Integração completa

- [ ] Substituir os dados demonstrativos por chamadas à API.
- [ ] Permitir adicionar vários treinos distintos a um dia, ordená-los sem horário e registrar exercícios, séries, repetições e cargas enquanto a data não passou.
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

Executar apenas após concluir as etapas anteriores.

- [ ] Definir a configuração de acesso na rede local e revisar os riscos do login fixo antes de habilitá-la.
- [ ] Disponibilizar configuração explícita para publicar a porta na interface de rede do host, preservando a opção restrita ao próprio computador.
- [ ] Revisar cookies de sessão, proteção contra requisições indevidas e funcionamento no mesmo endereço de origem, sem abrir acesso irrestrito entre origens.
- [ ] Documentar endereço de acesso, configuração necessária de firewall e restrição a uma rede confiável, sem encaminhamento de portas para a internet.
- [ ] Validar acesso por outro dispositivo na rede, login, agendamento, edição e persistência.
- [ ] Confirmar que a configuração restrita ao próprio computador continua funcionando.

Aceite: acesso funciona em outro dispositivo da rede local, os endpoints privados seguem protegidos e as limitações de segurança do login fixo estão documentadas.
