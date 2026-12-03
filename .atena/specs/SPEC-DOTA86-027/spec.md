# SPEC-DOTA86-027 · Melhorias de Lote (PLAN-DOTA86-032 B-004; PLAN-DOTA86-024 §1.11)

Status: APROVADA pelo lote ("Libero o lote 4", 2026-12-02). Sem commit, merge ou publicação.

## Entrega
| Id | Nome | Pede (feito à mão) | Custo | O que tranca (servidor e botão) |
|---|---|---|---|---|
| `repair_all` | Bancada de reparo | 10 itens reparados | 150 | `combat/repair-batch` e `decks/<id>/auto-repair`: Reparar tudo, o que couber e o reparo do deck (Início e Decks) |
| `fuse_batch` | Prensa | 8 pares fundidos | 250 | `combat/fuse-batch` |
| `triage` | Triagem | 30 cartas desmontadas | 250 | `combat/burn-batch` e o botão "Selecionar as repetidas" |
| `forge_repair` | Fornalha | 5 forjas | 200 | `combat/forge-repair` |
| `train_all` | Treino em grupo | 10 treinos | 300 | `combat/train-batch` (novo): os pros de um deck |

Custos e pré-requisitos: ponto de partida do canon, sem simulação (D5).

## Regras
- Trava na API (`require_perk`), botão visível e desligado com o motivo e o caminho para a Bancada.
- Uma ação por vez (reparar, fundir, queimar, desmontar, forjar, treinar) continua livre.
- Usos antigos contam (lidos do Ledger). Playtester tem todas; contas de teste recebem por `grant_perk`.
- Treino em grupo: mesmo custo e limite do treino; pula quem passaria do limite do dia; confere o custo; um pedido só.

## Fora
- "Forjar vários" da Fornalha (não existe a ação em lote na Forja).
- (O reparo do deck entrou na trava por decisão do dono, 2026-12-02: "Sim, tranque e commite".)
- Marizetes, simulação, as demais Melhorias.

## Aceite
Cada endpoint recusa sem a Melhoria e funciona com ela (teste por endpoint); compra cobra uma vez; Oficina e Coleção em
1440 e 390 px sem transbordo; testes do motor, da API e da web passam.
