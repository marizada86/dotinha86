# Forja exige a posse da carta (pedido do dono, 2026-12-02)

Pedido: "uma vez que você tem uma carta, mesmo se vendê-la, pode forjá-la. Quero que seja necessário ter a posse da carta para forjá-la."
**Nada commitado.** Mexe em regra do jogo (PLAN-DOTA86-005): `PLAN-005` e o comentário de `economy.py` têm a nota da revisão.

## Regra nova
- Para forjar (e para a "Forja grátis" do reparo), o jogador precisa ter **agora, na coleção, uma cópia do item que não seja da Forja**
  (baú, carta avulsa, fusão ou recompensa). Ter descoberto o item (registro do álbum) **não basta mais**.
- **Cópia da Forja não conta como posse.** Decisão minha, sem a qual a regra não vale: com a cópia forjada contando, quem vendesse a carta
  real ficaria com a forjada (que não se desmonta) e poderia forjar para sempre. Se preferir que ela conte, é uma linha em `real_item_ids`.
- Vender (desmontar) ou queimar a última cópia real tira o direito; ganhar ou comprar a carta de novo devolve. O álbum e as coleções
  continuam contando a descoberta (permanente).

## O que mudou
| Parte | Mudança |
|---|---|
| `api/game/services.py` | `real_item_ids(p)`; `forge` e `forge_repair` exigem a posse; `forge_state` traz `owned` além de `discovered`; mensagens novas |
| `api/game/guide.py` | as dicas do colecionador (Forja como solução de buraco) só oferecem item que o jogador possui |
| Oficina > Forja | o item descoberto sem a carta aparece ao fim, travado ("Sem a carta"); texto "você tem 1 (+ N forjadas)"; introdução explica a regra; o atalho "Forja grátis" do reparo só aparece se há item forjável possuído |
| Loja | o resumo "+N itens forjáveis" usa a posse |
| Manual e Guia | texto da Forja atualizado |
| `tools/economy_sim.py` | o simulador aplica a regra (`--forge-discovery` volta à antiga) |

## Conferências
- `game.test_forge_possession`: 9 testes (posse permite; vender a carta bloqueia sem gastar a Forja e a descoberta fica; cópia forjada não conta; queimar a última cópia bloqueia e outro item segue valendo; ganhar de novo devolve; `owned` na API; forja-reparo usa um item possuído para alvo não forjável; recusa sem item possuído e não mexe no alvo).
- Suíte completa da API **270 OK**; motor 159 OK; `test:manual`, `test:guide` e build OK.
- Navegador (conta local): item vendido continua descoberto mas aparece "Sem a carta" e desabilitado; itens possuídos seguem "Forjar · Grátis".
- **Simulador**: E2–E6 **idênticos** com a regra nova e com a antiga (E2 49,0; E3 1,531; E5 +0,051), porque o jogador simulado nunca vende os itens do deck que precisa. A regra fecha uma brecha de **jogo real** (vender a carta e forjar a reposição, que rende Fragmentos grátis); o simulador não a exercita e, por isso, não mede quanto ela custava.

## Pendências
- Quem já vendeu cartas antes da regra perde o direito de forjar aqueles itens até ganhá-los de novo (sem migração; a descoberta fica).
- A conta de teste `atena_u3` ficou sem o item Aeon Disk (só no banco local).
