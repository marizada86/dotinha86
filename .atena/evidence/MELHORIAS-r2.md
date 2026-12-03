# MELHORIAS-r2 · PLAN-DOTA86-032 B-005, Quick e "Sim, tenho certeza" (2026-12-02)

Spec: SPEC-DOTA86-028. Commit local autorizado ("Sim, commite"). Sem migração nem dependência. Com os lotes anteriores, 11 de 21 Melhorias.

## Verificado
| Verificação | Resultado |
|---|---|
| API | 371 OK (1 pulado): trava de cada endpoint quick e guardas do quick sell |
| Motor | 199 OK |
| `npm run test:*` (11) e `vite build` | OK |
| Detalhe da carta (conta `atena_b4`, apagável) | toque curto em Rara não vende; segurar vende (+30); Fundir 1 par |
| Decks | reparo item a item (17 → 16); lista recolhida; 375 px sem transbordo |
| "Sim, tenho certeza" | cinco opções na Bancada; com "Reparos" marcado, o reparo do deck sai sem janela |
| Quick abrir | o contador do topo leva à Loja e abre o baú grátis |

Console: houve um `removeChild` do React em um carregamento anterior da aba, durante as edições com recarga automática; não
se repetiu ao abrir o baú pelo contador. Causa não confirmada.

## Não coberto
Os outros quatro grupos sem confirmação na tela; segurar pelo teclado e em toque real; Quick abrir abaixo de 400 px (o
contador sai do topo, então não há atalho no celular); `ui_checks`, `guide_shots`, simulação de custos, revisão do dono.

## Diferente do canon
Botões quick só no detalhe da carta, em Decks e no Início (não na grade); `quick_auction` nem como "em breve"; sem página de
interruptores no Perfil; a escolha do "Sim, tenho certeza" fica no aparelho, não na conta; o "usar 50 confirmações" é
contado por compras, lotes e desmontes do Ledger.

## Antes de publicar
`grant_perk` nas contas de teste; nota de patch (rascunho): "Novas Melhorias na Bancada: Quick reparar, Quick fundir, Quick
sell, Quick abrir e Sim, tenho certeza."
