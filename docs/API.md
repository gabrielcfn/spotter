# API de treinos — etapa 6

Interface interativa em `http://127.0.0.1:8000/api/docs`. Faça login na página inicial ou execute `POST /api/login` nessa documentação com `{"username":"user","password":"password"}`; o navegador envia o cookie automaticamente.

Todos os endpoints de domínio exigem sessão e o header **`X-Timezone`**, por exemplo `America/Sao_Paulo` ou `UTC`. Na integração, obter o fuso com `Intl.DateTimeFormat().resolvedOptions().timeZone`. O servidor calcula hoje com seu próprio relógio; datas são `YYYY-MM-DD`.

## Programa e sugestões

| Método e caminho (após `/api`) | Corpo / função |
|---|---|
| `GET /program` | Programa ativo com treinos, exercícios, séries e `next_workout_name`. |
| `PATCH /program` | `{"name":"Meu programa"}`. |
| `POST /workouts` | `{}` sugere a primeira letra livre; ou `{"name":"Peito"}`. Máximo 26 não excluídos. |
| `GET /workouts/{id}` | Treino completo do programa ativo. |
| `PATCH /workouts/{id}` | `{"name":"Peito"}`. |
| `DELETE /workouts/{id}?confirm=true` | Exclui logicamente o modelo e remove agendamentos a partir de amanhã. Sem confirmação, 409; hoje/histórico permanecem. |
| `POST /workouts/{id}/exercises` | `{"name":"Supino","sets":[{"reps":10,"weight_kg":20}]}`; `sets` pode ser omitido. |
| `PATCH /exercises/{id}` | `{"name":"Supino reto"}`. |
| `DELETE /exercises/{id}` | Remove exercício sugerido e cópias futuras; preserva valores de hoje/passado. |
| `POST /exercises/{id}/sets` | `{"reps":10,"weight_kg":20}`. |
| `PATCH /sets/{id}` | Repetições e/ou kg de uma série sugerida. |
| `DELETE /sets/{id}` | Remove série sugerida e cópias futuras, preservando hoje/passado. |

Não há criação, listagem gerencial ou ativação de programas nesta etapa; ficam para a etapa 9.

## Calendário e valores realizados

| Método e caminho (após `/api`) | Corpo / função |
|---|---|
| `GET /week?date=2026-12-10` | Semana que contém a data, de segunda a domingo; sem parâmetro, usa hoje no fuso informado. |
| `POST /scheduled-workouts` | `{"workout_id":1,"date":"2026-12-10"}`; usar ID real e data de hoje/futuro. Copia o treino do programa ativo. |
| `GET /scheduled-workouts/{id}` | Ocorrência com seus exercícios e séries próprios. |
| `PATCH /scheduled-workouts/{id}` | Nome, data e/ou `position` (inteiro a partir de zero). Mover preserva ID e valores, sem copiar. |
| `DELETE /scheduled-workouts/{id}` | Remove somente aquela ocorrência de hoje/futuro. |
| `POST /scheduled-workouts/{id}/exercises` | Exercício exclusivo do dia, mesmo corpo da criação de exercício sugerido. |
| `PATCH /scheduled-exercises/{id}` | `{"name":"Exercício realizado"}`. |
| `DELETE /scheduled-exercises/{id}` | Remove exercício somente daquela ocorrência. |
| `POST /scheduled-exercises/{id}/sets` | `{"reps":8,"weight_kg":25}`; série exclusiva do dia. |
| `PATCH /scheduled-sets/{id}` | Repetições e/ou kg realizados naquela série. |
| `DELETE /scheduled-sets/{id}` | Remove uma série daquela ocorrência. |
| `GET /notes/{date}` | `date`, `original_text` e `later_text`; textos vazios se não houver registro. |
| `PATCH /notes/{date}` | Até hoje, `{"original_text":"Anotação"}`; passado, `{"later_text":"Observação posterior"}`. |

`/week` retorna `start`, `end`, `today` e sete itens em `days`, cada um com `date`, `workouts` e `note`. A consulta é por usuário, não filtrada pelo programa ativo, preservando hoje e histórico de programas anteriores.

IDs de modelo e de ocorrência são identidades em tabelas diferentes: ao registrar kg reais, usar o ID de `scheduled_sets` retornado pelo calendário, não o ID da série do programa.

## Ordenação

Todos recebem `{"ids":[3,1,2]}` com **a lista completa de IDs atuais**, sem duplicatas:

- `PUT /program/workout-order`
- `PUT /workouts/{id}/exercise-order`
- `PUT /exercises/{id}/set-order`
- `PUT /days/{date}/workout-order`
- `PUT /scheduled-workouts/{id}/exercise-order`
- `PUT /scheduled-exercises/{id}/set-order`

Listas vazias são permitidas apenas quando a lista atual está vazia. Posições são normalizadas na transação. Reordenar sugestões propaga somente para amanhã em diante; itens exclusivamente locais preservam sua ordem relativa e ficam ao final quando o modelo é reordenado.

## Regras e respostas

- `PATCH` altera somente campos informados; campos omitidos não são zerados. Campos nulos, desconhecidos e patches vazios são recusados.
- No programa, somente valores efetivamente diferentes são propagados, por campo. Alterar repetições não apaga kg personalizados; alterar depois esses kg no modelo prevalece nos futuros.
- Treinos passados não podem ser alterados, removidos ou movidos, inclusive exercícios, séries e ordenação. Proibido criar retroativamente ou mover para o passado.
- Hoje não recebe alterações do programa, mas permite registrar seus valores, mesmo após exclusão do modelo. Mover para outra data exige treino não excluído no programa ativo.
- Não permitir o mesmo treino de origem duas vezes na mesma data, inclusive ao mover. Outros treinos podem coexistir, ordenados e sem horário/período.
- Repetições inteiras ≥ 1; kg inteiros ≥ 0, incluindo zero. Decimais, booleanos e strings numéricas são recusados.
- IDs, repetições, kg e posições precisam caber em `INTEGER` do SQLite (até 2⁶³−1); valores fora dessa capacidade retornam 422, não erro interno.
- Nomes livres não vazios; treinos sem exercícios e exercícios sem séries são estados válidos de edição.
- Anotação original bloqueada depois da data; “Anotações posteriores” é um campo separado editável somente para datas passadas. Salvar vazio limpa apenas o campo autorizado.
- Transações confirmadas antes da resposta; erros desfazem a operação inteira. IDs de outro usuário retornam 404, sem expor seus dados. Mutações recusam origens externas.
- Respostas usuais: 200 leitura/edição/ordem; 201 criação; 204 exclusão; 401 sem sessão; 403 origem; 404 recurso indisponível; 409 regra/conflito; 422 entrada inválida.

## Roteiro manual

1. Entrar com `user` / `password`; abrir `/api/docs`.
2. Executar `GET /program` com `X-Timezone: America/Sao_Paulo`; conferir A–D e séries.
3. Executar `GET /week` sem `date` e copiar `today`. Inicialmente não há agendamentos gravados.
4. Criar uma ocorrência com `POST /scheduled-workouts`, usando um ID de treino retornado e essa data. Repetir deve retornar 409.
5. No retorno, copiar o ID de uma série agendada e editar com `PATCH /scheduled-sets/{id}`, por exemplo `{"reps":8,"weight_kg":0}`.
6. Salvar `original_text` para hoje, consultar a semana novamente e conferir os dados. Parar/iniciar pelos scripts e confirmar persistência.
7. Opcionalmente remover **somente a ocorrência de teste** pelo seu ID; não excluir o modelo A–D para limpar um agendamento.

**A interface ainda é demonstrativa nesta etapa.** Os quatro cards estáticos não são os registros retornados por `/api/week`; alterações via API só aparecerão na interface depois da integração da etapa 7. Arrastar, adicionar e editar pela tela ainda não foram implementados.
