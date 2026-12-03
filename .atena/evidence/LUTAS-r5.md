---
id: LUTAS-r5
spec: SPEC-DOTA86-033 (B-008b, escada de 25 etapas, bots provisórios)
data: 2026-12-03
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# B-008b · escada de 25 etapas

## Entregue (sem commit)
- Amador, Qualificatória Aberta, Qualificatória Regional, Tier 1, The International; time fixo da 6ª à 25ª, sem Lendas.
- "Reserva" anônima (fora do catálogo de cartas) onde o time não tem a posição.
- Prêmios do 5º degrau e conquistas remapeadas (provisórios); migração `0029` (soma 5 a quem passou do Amador).
- Bots provisórios (`tools/pve_provisional.py`): poder crescente, **vitória não medida**. Duas etapas do Tier 1 (16 e 17)
  perderam itens completos para o poder poder crescer.

## Verificado
| Verificação | Resultado |
|---|---|
| 5 bots do Amador | mesmo hash antes e depois |
| Motor | 203 OK |
| API | 380, OK (1 pulado), com o pacote Fundador na árvore |
| `npm run test:*` (11) | OK |

## Não coberto
Telas não vistas no navegador; `0029` sem teste próprio e não aplicada no banco local; contrato de métricas do site
passa a receber 25 chaves por etapa (não conferido com o site); partidas antigas guardam o número de etapa antigo;
"Reserva" não aparece no export de cartas (a tela pode mostrar o id num replay).

## Fica para o B-008c
Tabela de alvos (E5) e calibração; índice agora vai de 0 a 25: escala do ranking, faixas (`MMR_INDEX_BAND`) e reindex
das defesas; economia (prêmios, P4, E9a); nota de patch. **Não publicar nem gerar pacote.**

## Commit
`0029` depende da `0028` do pacote Fundador: commitar **depois** dele.
