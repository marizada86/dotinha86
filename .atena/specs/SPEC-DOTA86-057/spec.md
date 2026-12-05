---
id: SPEC-DOTA86-057
title: Ferramentas de estado e economia de teste para Playtester
status: approved
origin: planned
implementation_preceded_spec: false
created: "2026-12-04"
canonical_refs: []
---

# Ferramentas de estado e economia de teste para Playtester

## Objective

Permitir que uma conta Playtester reinicie o próprio progresso de jogo para repetir o onboarding e ajuste Pontos e Fragmentos de teste para cobrir funcionalidades em diferentes condições de saldo.

## Context and evidence

- `SPEC-DOTA86-012` concluiu PT0–PT5. A permissão Playtester vem do claim central; contas locais de desenvolvimento dependem de DEBUG.
- `api/game/sandbox.py` já implementa `reset_day` e `set_stage`; `/api/playtest/tools` compartilha o gate Playtester e o Ledger registra eventos `playtest_*` sem movimento monetário.
- `Player` guarda saldos, progressão e flags de Playtester. Os modelos relacionados incluem coleção, decks, partidas, pedidos, amizades, mensagens e dados de mercado; portanto, “conta nova” precisa ser delimitado para não apagar dados compartilhados nem a identidade/permissão.
- A tela `web/src/pages/PlaytestTools.jsx` já é a entrada para ferramentas da conta.
- Evidências pertinentes: `.atena/evidence/PT4.md`, `.atena/evidence/PT5b.md` e `.atena/evidence/PLAYTEST-M14-2026-12-04.md`.

## Scope

- Adicionar uma ferramenta para reiniciar o estado de jogo da própria conta Playtester, retornando ao estado inicial do jogo (kit de 160 Pontos, 10 Fragmentos e 5 baús iniciais) e preservando login, identidade, permissão Playtester e registros de auditoria.
- Definir explicitamente quais dados individuais são apagados/recriados: coleção, decks reais e do sandbox, partidas/lotes de teste, progresso de PvE/guia/carreira, conquistas, melhorias, contadores e preferências estritamente de gameplay. Preservar o Ledger histórico com uma geração de progresso; excluir dados de outros jogadores e conteúdo compartilhado.
- Adicionar controles para conceder ou retirar Pontos e Fragmentos na própria conta Playtester, com botões rápidos separados por recurso (`+50`, `+100`, `+500`, `-50`, `-100`, `-500`), motivo obrigatório, limites validados no servidor e registro auditável do delta, ator, recurso e motivo. Clicar em um botão aplica imediatamente o ajuste válido.
- Manter partidas Playtester casuais, sem ranking/recompensas reais. Ferramentas não devem operar sobre Marizetes, compras centrais, assinatura, privilégios, nem contas de terceiros.
- Exigir confirmação explícita para o reset e mostrar o que será limpo. A operação deve ser atômica e impedir submissão duplicada ou parcial.

## Non-goals

- Alterar economia, recompensas ou saldo de contas comuns.
- Expor ferramentas de administração de outros usuários.
- Apagar identidade federada, conta de autenticação, claim/permissão Playtester ou trilha de auditoria.
- Reescrever o fluxo de compra central ou conceder Marizetes.
- Publicar/deployar mudanças.

## Decisions

| Decision | Choice | Evidence / rationale | Status |
| --- | --- | --- | --- |
| Alvo das ferramentas | Apenas a própria conta autenticada e autorizada como Playtester | Contrato atual falha fechado; evita elevar a ferramenta a painel administrativo | recommended |
| Significado de reset | Novo estado de jogo, com kit inicial do código atual; preservar identidade, entitlement Playtester e entitlements externos | `services.ensure_player` e `engine/dota86/economy.py`; não alterar autenticação/permissão | recommended |
| Ajuste de saldo | Delta positivo/negativo separado por recurso; saldo final de 0 a 2.147.483.647 (limite do campo); validar motivo e idempotência | `Player.points`/`fragments` são PositiveIntegerField; rejeitar overflow e saldo negativo | decided in S-001 |
| Atalhos de saldo | Grupos independentes de Pontos e Fragmentos; botões `+50`, `+100`, `+500`, `-50`, `-100`, `-500`; motivo antes de aplicar; clique aplica o ajuste e o saldo atualizado aparece no cabeçalho do grupo | Preferência explícita do usuário durante S-004; mantém os mesmos ajustes, validação, auditoria e escopo já aprovados; solução aprovada pelo usuário em 2026-12-04 | user-approved in S-004 |
| Ledger | Eventos dedicados `playtest_reset` e `playtest_balance_adjustment`, sem simular ganhos normais | Compatível com auditoria PT4 e métricas existentes | recommended |
| Rastro após reset | Apagar partidas/lotes próprios e manter Ledger integral; incrementar geração do jogador e marcar novas linhas de Ledger nela | Há funcionalidades que derivam progresso do Ledger; geração preserva auditoria e reinicia esses cálculos | decided in S-001 |

## Gaps

### BLOCKING

- Nenhum. S-001 resolveu defaults, limites e estratégia de histórico sem apagar auditoria ou tocar estado compartilhado.

### RESOLVABLE

- Lista exata dos campos e relações a redefinir: inventariar no início da implementação e comparar com o fluxo real de criação de conta; incluir apenas estado próprio e gameplay.
- Limites máximos e de delta para Pontos/Fragmentos: definir usando os tipos/capacidade dos campos e cenários da suíte de testes, sem permitir overflow ou saldo negativo.
- Estado compartilhado (pedidos/votos, relações sociais e mercado): manter intacto; reset será bloqueado enquanto houver transações/listagens/pedidos de compra pendentes que dependam dos ativos da conta.

### DEFERRED

- Rotina equivalente para usuário comum/admin: fora do escopo.
- Ferramentas para fabricar outros dados de teste (assinatura, compras, mercado ou permissões): não incluir sem pedido e gate próprios.

## Acceptance criteria

- [ ] Usuário sem autorização Playtester recebe 403; usuário autorizado só afeta seu próprio Player.
- [ ] Reset retorna ao kit inicial vigente (160 Pontos, 10 Fragmentos e 5 baús no momento da spec), remove coleção, decks, partidas e lotes próprios e reinicia progresso derivado por geração, preservando identidade, entitlements e histórico de auditoria; operação é atômica, confirmada, repetível com segurança e auditada.
- [ ] Reset não altera estado de outros jogadores, saldos/compra central, privilégios, mensagens/mercado compartilhados ou Ledger de auditoria.
- [ ] Ajustes positivos e negativos de Pontos e Fragmentos funcionam pelos botões rápidos específicos por recurso; motivo é obrigatório; botões que gerariam saldo negativo ou overflow ficam indisponíveis, e chamadas não autorizadas são rejeitadas sem mudanças parciais.
- [ ] Ledger registra cada ajuste com delta, saldo antes/depois, recurso, motivo e referência de operação; os eventos não são contabilizados como recompensa normal.
- [ ] Interface descreve o impacto do reset, solicita confirmação e mostra os saldos resultantes; controles funcionam em telas estreitas e largas.
- [ ] Regressão confirma que contas comuns e rotas Playtester existentes mantêm comportamento atual.

## Impact

### Expected files/systems

- `api/game/sandbox.py`, `api/game/playtest_views.py`, possivelmente `api/game/models.py` se o Ledger atual não representar todos os campos de auditoria necessários.
- `api/game/test_playtest_tools.py` ou testes próximos de `api/game/test_playtest_batch.py`.
- `web/src/pages/PlaytestTools.jsx` e verificações web/UI do modo Playtester.
- Evidência nova em `.atena/evidence/` e reconciliação ADD.

### Canonical impact

None expected. Este escopo não muda intenção canônica do jogo.

## Risks

- Reset incompleto deixa progresso residual, inclusive cálculos baseados no Ledger; mitigar com geração de progresso e inventário de todos os consumidores.
- Reset amplo apaga evidência ou dados compartilhados; mitigar com transação, escopo de propriedade e exclusões explícitas.
- Saldos ajustáveis confundem métricas/economia; mitigar com ações Ledger `playtest_*`, segregação de métricas e revisão dos consumidores do Ledger.
- Repetição da chamada pode aplicar delta duas vezes; incluir chave de operação/idempotência ou confirmação com estado atualizado.

## Post-hoc disclosure

Not applicable.
