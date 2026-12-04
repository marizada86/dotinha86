---
id: PLAN-MZ-ADMIN-PAINEL-20261203
revision: r1
status: CONCLUÍDO (B-001 a B-003 publicados e conferidos pelo dono); D2 alterada pelo dono
date: 2026-12-03
approval: { mode: per-batch, approved: [B-001], by: usuário, at: 2026-12-03 }
base: Central release/rc6h (eee55b48, em produção) e Dotinha86 main (94b795c)
roles: Atena (coordenação) e Indiano (código e contratos), em sequência, mesmo assistente
---
# Plano: novos admins e dois números no painel

## 1. Entendimento

"Painel admin" = área da equipe da Central (`marizverso.com/conta`), onde ficam **Papéis da equipe** e
**Métricas dos jogos**. O admin do Django do jogo não muda.

## 2. Situação conferida (leitura de código; VPS não consultada)

| Item | Hoje |
|---|---|
| Admin | Só nasce na primeira configuração. A tela concede `staff`, `playtest_reviewer` e `ruth_moderator`; `admin` é recusado de propósito (`admin-lab.mjs`, `setTeamRole`; conferido em `verify-entrypoint`) |
| Banco | `site_role_grants` já aceita `admin`: **sem migração** |
| Discord | `discord_links` na Central; confirmado = `role_granted_at` preenchido. Publicado na `rc6f` com 0 vínculos; teste de ponta a ponta adiado (MZ-PENDENCIAS-B003) |
| Quem jogou | Só há `dau` por **dia civil** (Brasília), e conta qualquer ação, não só partida. Não há janela de 24 h |
| Atualização | A página de métricas só consulta o jogo no botão "Atualizar agora" |

**O que um admin pode fazer** (todos ganham tudo junto): creditar Marizetes, decidir playtest, dar papéis, ver
métricas e auditoria, carteira e identidade do Ruth.

## 3. Recomendação

### 3.1 Tornar usuários admin (Central)
Na página Papéis da equipe, uma seção separada "Administradores":

- só admin com verificação em duas etapas concede, e só a conta confirmada que também a tenha;
- exige **login recente** (até 10 minutos) e digitar de novo o e-mail da pessoa, com aviso do que ela passa a poder;
- admin pode remover outro admin; **nunca a si mesmo** (assim sempre sobra um);
- o **admin inicial** (o dono) não pode ser removido pela tela;
- auditoria (`role.grant.admin`, `role.revoke.admin`) e e-mail aos administradores a cada mudança;
- remover vale na requisição seguinte (o papel é conferido a cada acesso).

### 3.2 Contas vinculadas
Cartão "Discord vinculado: X de Y contas confirmadas", contado na própria Central na hora em que a página abre.
Só o número; nenhum nome ou ID. Sem mudança no jogo.

### 3.3 Jogaram nas últimas 24 horas (D2 decidida pelo dono)
Chave nova `players_24h` no `metrics/v1`: contas distintas com **qualquer ação dentro do jogo** (partida, fusão, baú
etc.) nas 24 h anteriores à consulta. "Ação" é a mesma do `dau` (`activity.is_action`: login, guia, nick e carteira não
contam). Fora: playtesters.

- precisa guardar a hora da última ação: campo novo `DailyActivity.last_action_at`, **com migração aditiva** (o
  `last_at` atual também conta leituras). Nas primeiras 24 h após publicar, o número sai incompleto;
- só vem no dia corrente; em dia fechado é `null`; entra no catálogo do contrato;
- o cartão lê o retrato mais recente e mostra o horário; com mais de 1 h, pede "Atualizar agora".

## 4. Lotes

| Lote | Entrega | Arquivos principais | Aceite |
|---|---|---|---|
| **B-001 Admins** | §3.1, local | `apps/central/domain/admin-lab.mjs`, `site.mjs`, verificadores | conceder e remover; recusas: sem 2 etapas, login antigo, e-mail diferente, a si mesmo, admin inicial, não admin; auditoria; os verificadores que hoje exigem a recusa são atualizados |
| **B-002 Números** | §3.2 e §3.3, local | jogo: `api/game/metrics.py` e testes; Central: `metrics-view.mjs`, `site.mjs`, `verify-metrics.mjs`; catálogo do contrato | limites das 24 h (23h59 entra, 24h01 não), exclusões, dia fechado `null`; cartões em PT e EN |
| **B-003 Publicação** | pacote do jogo, depois pacote `rc6i` da Central | roteiros de janela | o dono roda na VPS; confere cartões e concede um admin de teste, depois remove |

Ordem: B-001, B-002, B-003. Cada commit, push, pacote e janela tem o próprio sim.

## 5. Decisões do dono (2026-12-03: D2 alterada; D1 e D3-D6 como recomendado)

| ID | Decisão | Recomendo | Alternativa |
|---|---|---|---|
| D1 | "Contas vinculadas" é | Discord vinculado | contas Marizverso que já entraram no Dotinha86 (exige outra chave no jogo) |
| D2 | "Jogaram" é | **decidido: qualquer ação no jogo** | |
| D3 | Novo admin tem | tudo o que um admin tem hoje | papel só de leitura das métricas (mais trabalho; melhor se a pessoa só precisa ver números) |
| D4 | Remover admin pela tela | sim, com as travas do §3.1 | só conceder; remover pela VPS |
| D5 | Playtesters no número de 24 h | fora, como o resto | segundo número só deles (partidas de playtester são casuais) |
| D6 | Aprovação | por lote | por plano |

## 6. Riscos e cuidados

- **Admin a mais é acesso a crédito de Marizetes.** Uma conta admin tomada pode remover outros admins, menos o inicial.
- Com poucos testadores, os dois números podem ser 0 ou muito baixos. A maioria das contas de teste pode ser
  playtester, que fica fora do `players_24h`.
- Há trabalho sem commit de outra conversa no jogo (SPEC-DOTA86-051). Este plano não toca nesses arquivos; o commit e o
  pacote precisam separar o que é de cada um, e o pacote do jogo sai de uma worktree limpa.
- Código da Central em `apps/central`, a partir da `release/rc6h`; nunca na raiz do `marizverso.com`.

## 7. Fora deste plano

Atualização automática das métricas, histórico de vínculos do Discord, lista de quem jogou, mudanças no admin do Django.
