# Documentação

- `PLAN.md` contém o escopo, as etapas, os testes e os critérios de aceite.
- Marque tarefas como concluídas apenas após implementação e verificação.
- A implementação depende da aprovação do plano pelo usuário.
- A etapa de modelagem deve produzir `schema.json` e `DATABASE.md`, com aprovação antes da implementação do banco.
- Registre limitações de validação quando ferramentas necessárias não estiverem disponíveis.
- Mantenha documentação de planejamento e execução neste diretório.
- `schema.json` é uma modelagem relacional aprovada conceitualmente, não JSON Schema nem migração executável; regras complementares em `DATABASE.md`. Mudanças de regra precisam de aprovação.
- Validar sintaxe com `python3 -m json.tool docs/schema.json` a partir da raiz; conferir também referências, índices, unicidades e nulabilidade das FKs antes de alterar a proposta.
