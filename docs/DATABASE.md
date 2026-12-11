# Proposta de banco

Estado: **modelagem conceitual aprovada pelo usuário**. A aprovação autoriza usar a proposta nas próximas etapas; não representa validação de um banco implementado. A etapa 3 não criou tabelas, migrações, dependências ou endpoints.

`schema.json` descreve tabelas, colunas, chaves e restrições propostas. É um documento relacional legível, não um JSON Schema para validar payloads nem SQL executável. As regras abaixo também fazem parte da proposta.

## Estrutura

SQLite em `/data/spotter.sqlite3`, no volume já configurado no Compose. Tabelas `STRICT`, chaves estrangeiras habilitadas em cada conexão e IDs inteiros não reutilizados. Datas são `YYYY-MM-DD`; instantes técnicos são UTC em ISO 8601.

| Tabela | Finalidade e vínculos |
|---|---|
| `users` | Identidade; `username` único. Sem senha persistida no MVP. |
| `programs` | Vários programas por usuário; nome, indicador de ativo e marcador opcional de inicialização mockada. |
| `workouts` | Treinos do programa, com nome, ordem e exclusão lógica. |
| `exercises` | Exercícios sugeridos de cada treino, com nome e ordem. |
| `exercise_sets` | Séries sugeridas, cada uma com repetições, kg e ordem. |
| `scheduled_workouts` | Treino de uma data do usuário, com nome copiado, ordem diária e origem estável. |
| `scheduled_exercises` | Exercícios daquela ocorrência, com nome copiado e origem opcional. |
| `scheduled_sets` | Séries daquela ocorrência, com repetições/kg próprios e origem opcional. |
| `daily_notes` | Um registro por usuário/data: anotação original e “Anotações posteriores”. |
| `sessions` | Sessão persistente revogável, com hash do token e expiração. |

Relacionamentos: usuário → programas → treinos → exercícios → séries; usuário → agendamentos → exercícios agendados → séries agendadas. Anotações pertencem ao usuário/data, não a um agendamento. As referências de origem ligam as cópias ao modelo sem obrigar a consultar seus valores atuais.

Não há tabela `boards`: o quadro é a visualização semanal dos agendamentos e anotações do usuário. Não possui identidade, configurações ou permissões próprias no escopo atual.

## Programas e escopo de entrega

- O banco permite vários programas por usuário. `is_active` aceita 0/1; um índice único parcial em `user_id WHERE is_active = 1` garante **no máximo um ativo**, sem limitar a quantidade de programas inativos.
- O primeiro programa mockado A–D começa ativo. Nas etapas 4–7, oferecer somente esse programa e a edição de seus treinos; não oferecer criação, listagem gerencial ou ativação de outros programas.
- A etapa 9 acrescentará criação, edição e controles de programas. Cada programa continua limitado a 26 treinos não excluídos, independentemente dos demais.
- Novos agendamentos são de **treinos completos**, nunca exercícios avulsos, e exigem modelo não excluído pertencente ao programa ativo do próprio usuário. Sem programa ativo, não permitir agendar.
- O quadro consulta todos os registros do usuário na semana, sem filtrar pelo programa atualmente ativo, para não ocultar hoje e o histórico dos anteriores.
- Na troca de programa ativo, pedir confirmação para remover os agendamentos do programa anterior a partir de amanhã. Confirmar realiza desativação, ativação e remoção em uma transação; cancelar não altera nada. Hoje e passado permanecem, e hoje continua editável.
- Não criar agendamentos automaticamente ao ativar, nem alterar anotações diárias durante a troca. Histórico permanece ligado à identidade do treino e, por ela, ao programa de origem.
- A troca não libera o agendamento de um treino inativo: inclusive mover um registro preservado de hoje para outra data deve exigir que seu programa de origem esteja ativo. Editar os dados do registro de hoje permanece permitido.
- Exclusão de programas não faz parte desta melhoria; não confundir desativação com exclusão de treino.

## Sugestões e valores do dia

- Agendar copia o nome, os exercícios e todas as séries atuais do modelo para a ocorrência. Não agenda automaticamente outras datas nem preenche o calendário na inicialização.
- As cópias são os valores iniciais sugeridos e passam a guardar os valores do dia conforme editadas. Não duplicar colunas “sugerido” e “realizado”, nem criar histórico de cada edição ou status de conclusão não solicitado.
- Exercícios/séries adicionados apenas no calendário têm origem nula e não alteram o programa.
- A quantidade de séries é a quantidade de linhas; não existe contador redundante.
- IDs de exercícios/séries são estáveis. Renomear e reordenar não cria novas identidades.
- Uma exclusão individual no calendário remove a cópia, não o modelo; atualizações posteriores dos campos do modelo não recriam essa cópia.

## Datas, histórico e movimentação

- O navegador informa seu fuso IANA, obtido por `Intl.DateTimeFormat().resolvedOptions().timeZone`. O backend valida esse fuso e calcula a data local usando seu relógio; não aceita um “hoje” arbitrário enviado pelo cliente.
- Cada operação calcula hoje uma vez. Datas do calendário não têm horário; consultas semanais abrangem segunda a domingo, inclusive.
- Passado (`date < hoje`): treinos não podem ser criados, alterados, excluídos, reordenados ou movidos.
- Hoje: dados e séries podem ser editados normalmente; mudanças do programa não são propagadas para hoje.
- Futuro (`date > hoje`): permite edição individual e propagação do programa.
- Mover exige origem e destino não passados e treino de origem elegível no programa ativo; mantém o ID e os valores da ocorrência e só muda data/ordem. Não recopia o modelo ao mover de hoje para o futuro; alterações posteriores do programa seguem a regra normal.
- Vários treinos distintos por dia, sem horário/período. Unicidade no banco por `(user_id, date, source_workout_id)` impede duplicação, inclusive ao mover. Letras iguais em programas diferentes não tornam os treinos a mesma identidade.
- A ordem é normalizada de zero em diante em cada lista afetada, na mesma transação. Ler por `(position, id)` para desempate estável.

## Propagação e precedência

Atualizações do programa e propagação são uma única transação:

1. Receber somente os campos editados (`PATCH`) e comparar com o modelo persistido; campos enviados sem mudança de valor não contam como alteração.
2. Alterar o modelo.
3. Aplicar os mesmos campos apenas às cópias vinculadas com data a partir de amanhã.
4. Não tocar nos demais campos nem nos exercícios/séries exclusivamente locais.

Exemplo: uma série futura tem carga personalizada de 35 kg. Mudar no programa apenas repetições de 10 para 12 preserva os 35 kg. Mudar depois a carga do programa para 40 kg substitui os 35 kg. Uma nova edição individual para 45 kg prevalece até outra alteração posterior desse campo.

“Mais recente” significa a última alteração efetivamente confirmada no banco, não o horário do dispositivo. Não são necessários timestamps por campo nem log de eventos: transações de escrita serializadas e alterações parciais fornecem a precedência. Usar transação de escrita antes da leitura que decide a alteração, evitando leituras concorrentes desatualizadas.

### Alterações estruturais

- Novo exercício no programa: copiar com suas séries para as ocorrências futuras.
- Nova série: copiar para os exercícios futuros ainda vinculados; não recriar um exercício removido individualmente.
- Reordenação: atualizar a ordem dos itens vinculados afetados, preservar a ordem relativa dos itens exclusivamente locais e normalizar posições. Como regra de composição, itens locais permanecem após os itens vinculados quando houver reordenação do modelo.
- Remover exercício/série do programa: primeiro excluir suas cópias futuras vinculadas, mesmo personalizadas; depois remover o item do modelo.
- Hoje e passado conservam seus valores copiados. `ON DELETE SET NULL` remove apenas o vínculo técnico com exercício/série excluído; não altera seus dados registrados.
- Se uma cópia removida no calendário não existe mais, alterar o item do programa não a recria. Um novo item de programa recebe novo ID, mesmo que reutilize o nome.

## Exclusão de treino

Confirmar antes de executar qualquer alteração. Cancelar não envia a operação de exclusão.

Na confirmação, excluir os agendamentos a partir de amanhã e marcar `workouts.deleted_at`, na mesma transação. As séries/exercícios das ocorrências excluídas são removidos por cascata. O modelo excluído e seus itens deixam de ser apresentados no programa e não podem ser editados ou agendados.

O registro técnico do modelo fica no banco para manter a identidade de origem e a unicidade dos agendamentos de hoje/passado. Isso é exclusão lógica, não uma funcionalidade de lixeira/restauração. Hoje continua editável usando suas cópias, sem depender dos valores do modelo. Não criar rotina de limpeza física nesta etapa.

## Limites, nomes e validações

- No máximo um programa ativo por usuário: índice único parcial, sem `UNIQUE(user_id)` global em programas.
- Máximo de 26 treinos **não excluídos** por programa; excluir libera uma vaga. Verificar contagem e inserção na mesma transação de escrita. “Treino não excluído” não é o mesmo que “programa ativo”.
- Sugerir a primeira letra A–Z que não seja um nome ativo, preenchendo lacunas. Comparar letras após remover espaços externos e sem diferenciar maiúsculas/minúsculas. Nomes personalizados e repetidos são permitidos; IDs, não nomes, determinam identidade e duplicação diária.
- Renomear A para “Peito” libera A; A/B/D sugerem C. Com 26 treinos, bloquear criação na interface e no servidor, mesmo que existam letras livres.
- Nomes não vazios após `trim`; posições inteiras não negativas; repetições inteiras ≥ 1; kg inteiros ≥ 0. A API rejeita decimais e booleanos onde são exigidos inteiros, antes da conversão do SQLite.
- Proposta de simplicidade: permitir treino sem exercícios e exercício sem séries durante edição; exibir estado vazio. Não exigir exercícios pré-cadastrados em catálogo.
- Datas precisam existir no calendário, não apenas corresponder ao formato de uma string.
- Antes de aceitar IDs vinculados, validar toda a ancestralidade: agendamento e programa do usuário, exercício do treino e série do exercício; conferir o programa ativo ao agendar/mover. FKs simples garantem existência, mas não o isolamento entre usuários; a API deve garanti-lo explicitamente.
- Reordenações devem conter apenas IDs da lista correta e sem repetição. Todas as alterações devem ser atômicas.

## Anotações

`daily_notes` tem uma linha por usuário/data, criada ao salvar um dos textos, mesmo sem agendamento:

- Até hoje inclusive: `original_text` editável; `later_text` não é editável.
- Após a data passar: `original_text` bloqueado; `later_text` editável e exibido separadamente como “Anotações posteriores”.
- Criar uma anotação posterior para uma data sem anotação original é permitido; a original permanece vazia.
- Textos podem ficar vazios; salvar vazio limpa somente o campo autorizado. Não oferecer exclusão da linha que permita apagar uma original bloqueada.
- O bloqueio é calculado pela data, sem job de meia-noite nem coluna de estado redundante.

## Sessões e inicialização

Proposta para a etapa de login: cookie HTTP-only com token aleatório opaco de 32 bytes; persistir somente SHA-256 do token em `sessions`, com expiração de 24 horas, sem renovação automática. Logout exclui a sessão; tokens vencidos são recusados no servidor. `SameSite=Lax`, caminho `/`; `Secure` quando houver HTTPS. Não armazenar token em localStorage. Proteção de mutações pela validação de origem e revisão específica na etapa de rede local.

Essas decisões de sessão foram implementadas na etapa 5; o domínio foi acrescentado na etapa 6, descrita ao final deste documento.

O MVP compara `user` / `password` no backend, sem gravar senha em texto no banco. `users` permite múltiplas identidades para isolamento, sem implementar cadastro. Não é autenticação adequada para exposição pública.

Inicialização em transação:

1. Criar tabelas ausentes e habilitar FKs.
2. Garantir a identidade `user`.
3. Somente se não houver nenhum programa do usuário, criar o primeiro programa ativo e os treinos A, B, C e D com exercícios/séries demonstrativos determinísticos; gravar `seeded_at` na mesma transação.
4. Programas existentes, mesmo vazios ou inativos, nunca são repopulados nem reativados ao reiniciar. Não sobrescrever edições nem recriar treinos excluídos. `seeded_at` é nulo nos programas criados manualmente na etapa 9.

Os exercícios mockados serão dados demonstrativos na etapa de frontend/persistência, sem interpretação de prescrição profissional. Não preencher datas passadas para demonstrar histórico. Sessões e dados usam o mesmo SQLite persistente; reiniciar não exige encerrar sessões ainda válidas.

Criação automática inicial não implica migração automática de qualquer esquema futuro. Guardar a versão em `PRAGMA user_version`; banco com versão incompatível exige uma migração explícita e cópia de segurança, nunca exclusão/recriação silenciosa.

## Validação futura e aprovação

Na implementação, testar em SQLite temporário: FKs e restrições, isolamento de usuários, inicialização repetida e após exclusões, limite de 26, nomes sugeridos, duplicatas ao agendar/mover, ordem, campos personalizados, exclusões estruturais, hoje/passado preservados, bloqueios retroativos, anotações posteriores e sessões expiradas/revogadas. Validar persistência após reabrir o arquivo e reiniciar o container.

Nas etapas 6–7, validar desde já que o banco aceita vários programas e rejeita dois ativos do mesmo usuário, e que a API recusa agendar a partir de programa inativo, usando fixtures sem expor controles extras. Na etapa 9, testar também troca confirmada/cancelada, isolamento entre usuários, preservação de hoje/histórico/anotações, remoção dos futuros apenas do programa anterior e duas ativações concorrentes sem estado parcial.

Na etapa 3, a verificação foi somente documental. A implementação e os testes concretos de persistência foram realizados nas etapas 5–6 e registrados no plano.

Decisões técnicas incluídas na aprovação conceitual: exclusão lógica de treinos, cópias por ocorrência, composição da ordem com itens locais, nomes repetidos/normalização de letras, listas vazias durante edição, fuso do navegador e sessões de 24 horas. A implementação e os testes poderão identificar necessidade de ajustes; mudanças de regra devem voltar à aprovação do usuário.

## Implementação parcial — etapa 5

Registro histórico do esquema inicial; a versão atual é a 2, descrita na próxima seção.

- `backend/app/database.py` cria apenas `users` e `sessions` em tabelas STRICT com FKs habilitadas, usando `sqlite3` da biblioteca padrão. As dez tabelas de `schema.json` continuam sendo o modelo completo de referência.
- `PRAGMA user_version = 1` identifica este esquema parcial. Banco novo é inicializado atomicamente; banco sem versão contendo tabelas ou versão desconhecida é recusado sem apagar dados.
- Usuário `user` é inicializado sem duplicação; programas, treinos e agendamentos ainda não são gravados. A etapa 6 deve acrescentar as tabelas por migração explícita, preservando usuários e sessões válidas.
- Caminho configurável por `SPOTTER_DATABASE_PATH`: padrão local `backend/data/spotter.sqlite3`, container `/data/spotter.sqlite3` no volume persistente.
- `/api/login` valida as credenciais fixas e retorna apenas identidade, nunca token no JSON. Token aleatório de 32 bytes codificado em URL fica no cookie `spotter_session`; somente seu hash é persistido.
- `/api/session` exige sessão válida e retorna somente seu usuário. `/api/logout` remove a sessão no servidor e limpa o cookie; repetir logout sem sessão é permitido.
- Novo login com cookie anterior revoga aquela sessão e emite novo token. Sessões expiradas são recusadas e removidas ao ocorrer um novo login; não há job ou renovação automática.
- Login/logout recusam `Origin` diferente da origem da requisição ou `Sec-Fetch-Site: cross-site`. Requisições de ferramentas sem esses headers são permitidas; o serviço continua restrito ao loopback. A API usa `Cache-Control: no-store`.
- A exportação estática é pública e não contém dados privados do usuário nem importa os mocks de teste. A proteção de dados reais é feita no servidor via dependência `current_user`, aplicada também nos endpoints de domínio.
- Verificações realizadas e roteiro manual estão no registro da etapa 5 em `PLAN.md`. Não interpretar testes de sessão como validação das regras de treinos ainda não implementadas.

## Implementação do domínio — etapa 6

- `backend/app/migrations.py` acrescenta as oito tabelas de domínio ao esquema de usuários/sessões; banco atual com dez tabelas STRICT, 12 FKs e `user_version=2`, de acordo com `schema.json`.
- Migração explícita 1→2 em transação, sem recriar usuários ou sessões. Antes de migrar um banco v1, a API de backup do SQLite cria uma cópia consistente no mesmo diretório, como `spotter.v1-<uuid>.sqlite3`; nenhum backup existente é sobrescrito ou apagado automaticamente.
- Banco novo inicializa diretamente até a versão 2. Versões desconhecidas e bancos sem versão contendo tabelas continuam recusados, sem exclusão de dados.
- `seed.py` inicializa somente o primeiro programa do usuário de demonstração, ativo com A–D e exercícios/séries determinísticos. Não cria agendamentos; programa existente, vazio ou inativo, não é repopulado nem reativado.
- `training_models.py` valida payloads, datas, nomes e inteiros estritos. `training_store.py` concentra operações SQL, cópias, preservação do histórico e propagação. `training_api.py` expõe rotas autenticadas e valida origem/fuso; contrato e roteiro manual em `API.md`.
- Uma conexão por requisição, com `check_same_thread=False` para permitir passagens sequenciais entre workers do FastAPI. Leituras usam snapshot transacional; escritas obtêm `BEGIN IMMEDIATE` antes das leituras decisórias, sem compartilhar conexão entre requisições.
- A dependência tem escopo de função: commit/rollback e fechamento ocorrem antes de enviar a resposta. O teste de concorrência prova que, com 25 treinos, duas criações concorrentes produzem apenas uma criação e um conflito.
- Fuso IANA em `X-Timezone` obrigatório no domínio; hoje calculado uma vez por requisição com relógio UTC do servidor. `tzdata` no lock garante disponibilidade dos fusos no container slim.
- Programa único ativo é garantido por índice único parcial. Calendário/anotações consultados por usuário/data; identificação de programas inativos não oculta hoje/histórico.
- Valores de ocorrências, notas e alterações do programa persistem entre conexões e reinicializações. Testes verificam inclusive rollback de DDL e dados após falhas simuladas, sem perda da base anterior.
- Interface integrada à API na etapa 7, sem mudança do esquema v2. Controles de múltiplos programas continuam reservados à etapa 9.
