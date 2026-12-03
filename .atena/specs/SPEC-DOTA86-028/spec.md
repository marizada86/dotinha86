# SPEC-DOTA86-028 · Melhorias Quick e "Sim, tenho certeza" (PLAN-DOTA86-032 B-005; PLAN-DOTA86-024 §1.11)

Status: APROVADA pelo lote ("Seguir para o lote 5", 2026-12-02). Commit local autorizado depois ("Sim, commite"); sem merge ou publicação.

## Entrega
| Id | Pede | Custo | O que libera |
|---|---|---|---|
| `quick_repair` | ter a Bancada de reparo | 300 | Reparar em 1 clique no detalhe da carta, em Decks e no Início (`combat/quick-repair`) |
| `quick_fuse` | 5 pares fundidos um a um | 250 | Fundir 1 par no detalhe da carta (`combat/quick-fuse`) |
| `quick_sell` | 15 cartas desmontadas | 250 | Vender (desmontar) uma repetida no detalhe; Rara+ pede segurar (`combat/quick-sell`) |
| `quick_open` | 10 baús abertos | 150 | O contador "Baú grátis" do topo abre o baú de qualquer tela |
| `sure` | 50 compras, lotes e desmontes | 150 | Grupos sem confirmação, desligados até o jogador ligar na Bancada |

## Regras
- Quick sell: só repetida (sobra outra cópia que não é da Forja), fora de deck, sem trava, que não é da Forja. Guardas no servidor.
- `sure`: compras com Pontos, reparos, fusões, queimas sugeridas, desmontar só Comuns repetidas. Nunca: excluir deck, nick,
  defesa, Rara+, última cópia, queimar carta que não é da Forja, Marizetes. A escolha fica no aparelho (localStorage).
- Botões quick só aparecem para quem tem a Melhoria.

## Fora
`quick_auction` (M3; nem como "em breve"), página de interruptores por Melhoria no Perfil (o Perfil não existe),
botão quick na grade da Coleção (só no detalhe), simulação de custos, Marizetes.

## Aceite
Cada endpoint recusa sem a Melhoria; guardas do quick sell testadas; telas em 1440 e 375 px; testes passam.
