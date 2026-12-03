---
id: LUTAS-r3
spec: SPEC-DOTA86-031 (B-007b, partida por lutas ligada)
data: 2026-12-02
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# B-007b · motor por lutas ligado

**Trava: não publicar nem gerar pacote da `main` antes do B-008.** O pacote `30cc81c6a6df` é anterior e segue com duelos.

## Entregue
- `MATCH_ENGINE = "fights"`; índice com 10 partidas por etapa; `pvp.reindex_defenses` e migração `0027` (só dados).
- Nota de patch `2026-12-02.4` (texto ainda sem aprovação do dono). Testes dos duelos agora fixam o motor antigo.

## Verificado
| Verificação | Resultado |
|---|---|
| Motor | 202 OK |
| API | 375 OK (1 pulado), com teste novo do recálculo |
| `npm run test:*` (11) | OK |
| Banco local | `0027` aplicada; 4 defesas: 4,45 / 5,05 / 4,8 / 3,45 → 4,4 / 2,9 / 3,0 / 3,5; API responde |

## Não coberto
Telas não repetidas depois de ligar (vistas no B-007a com o motor ligado, LUTAS-r2); o dono ainda não assistiu de novo;
tempo do índice e da migração na VPS; volta para imagem antiga (ficaria com índices na escala nova: recalcular).
Escala do ranking, faixas e bots não mudaram (B-008). Console do playtester não lê a partida nova.
