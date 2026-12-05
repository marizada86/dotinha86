---
id: PLAN-DOTA86-054
spec_id: SPEC-DOTA86-054
revision: 3
status: approved
approval:
  mode: per-plan
---

# Trocas, Leilão e Chat

Em 04/12/2026, o dono aprovou a [revisão 3](../../vault/drafts/PLAN-DOTA86-054-leilao-e-chat.md) com a mensagem «plano aprovado por lote». A revisão aprovada define a direção e a sequência das entregas. Os valores sugeridos são insumos do B-001. A autorização de cada lote segue seu checkpoint.

## Sequência

1. S-001 - B-001. Fechar as três especificações, as regras do Mercado, os fluxos de tela e o piloto de moderação.
2. S-002 - B-002. Entregar Perfil e Amigos conforme SPEC-043, após o playtest e a liberação do lote.
3. S-003 - B-003. Entregar o painel, o piloto Geral e a central de menções e respostas.
4. S-004 - B-004. Entregar a transferência auditada e a página de Trocas.
5. S-005 - B-005. Entregar Leilão em Pontos e a liquidação auditada.
6. S-006 - B-006. Ligar ao painel os canais Trocas e Leilões à medida que as operações estiverem disponíveis.

A ordem obrigatória do Mercado é B-004 antes de B-005. O Chat pode avançar em paralelo conforme as dependências e as aprovações descritas na revisão 3.

Os lotes B-001, B-002 e B-003 foram aprovados por lote e executados localmente. Em 04/12/2026, o dono pediu para avançar ao B-004 e aprovou o restante por plano. A aprovação única cobre S-004 a S-006.

## Approval record

```yaml
mode: per-plan
checkpoints:
  - id: PLAN
    status: approved
    scope_revision: 3
    approved_by: "usuário nesta conversa - aprovar o resto do plano por plano"
    approved_at: "2026-12-04T08:18:07-03:00"
    steps:
      - S-004
      - S-005
      - S-006
```

## Resultado do B-001

Concluído em 04/12/2026. A [spec](spec.md) reúne as regras de permuta, lances e moderação, os esboços por largura e os critérios de aceite. A [evidência](../../evidence/MERCADO-CHAT-B001.md) registra os cenários simulados e as pendências de validação. Próximo checkpoint sequencial: B-002, condicionado ao playtest M1.4 e à liberação do lote.

## Preparação do B-002

Lote autorizado. Na preparação, a construção aguardava o playtest M1.4, conforme decisão A5 da [SPEC-043](../SPEC-DOTA86-043/spec.md). A [rodada de 30/11](../../evidence/PLAYTEST-M14-2026-11-30.md) foi uma conferência local com o dono. A publicação [DEV-r19](../../evidence/DEV-r19.md) identifica `59c1405` no dev.

O dono confirmou em 04/12/2026, com «pode manter a ordem», que o playtest continua antes da implementação do B-002. A aprovação do lote já está registrada.

Ainda em 04/12, o dono relatou que o teste foi concluído e que tudo funcionou corretamente. [Registro do relato](../../evidence/PLAYTEST-M14-2026-12-04.md).

1. **Perfil público.** Preservar o endpoint próprio em `api/game/profile.py` e a página `web/src/pages/Profile.jsx`. Adicionar uma resposta pública que enumere os campos autorizados e aplique a regra de visibilidade antes de montar o conteúdo. O ranking em `api/game/pvp.py` deve aplicar a mesma regra à exposição do perfil. A vitrine e o deck favorito foram adiados pela decisão A3.
2. **Amigos.** Adicionar preferências, pedidos, amizades e bloqueios de forma compatível com contas atuais. Resolver o nick para a conta na entrada e persistir vínculos por ID. Validar ações concorrentes e verificar exclusão de contas nos dois caminhos atuais, exclusão e anonimização. O comando `delete_account` já existe e delega a operação a `api/game/account_delete.py`.
3. **Aceite.** Validar com contas de dono, amigo, terceiro e bloqueado. Cobrir privacidade por rota e ranking, campos permitidos, pedido duplicado, aceite e remoção. Conferir a página a 1440 e 390 px.

## Resultado do B-002

Implementado e validado localmente em 04/12/2026. [Evidência de Perfil e Amigos](../../evidence/PERFIL-AMIGOS-B002.md). A migração e a concorrência em PostgreSQL real ficaram fora da validação neste ambiente. B-003 aguarda aprovação.

## Resultado do B-003

Implementado e validado localmente em 04/12/2026. [Evidência do Chat Geral](../../evidence/CHAT-GERAL-B003.md). O piloto aguarda migração no PostgreSQL do dev, expurgo agendado e conferência de moderação pelo dono.

## Resultado local do B-004 ao B-006

Trocas, Leilão e os canais associados foram implementados localmente. O [registro de validação](../../evidence/MERCADO-CHAT-B004-B006.md) reúne testes e limites. A aceitação do piloto aguarda o ensaio de concorrência em PostgreSQL e a liberação do ambiente. A aprovação única da implementação está registrada nesta revisão.
