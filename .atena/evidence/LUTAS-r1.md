---
id: LUTAS-r1
spec: SPEC-DOTA86-022 (motor por lutas, desligado)
data: 2026-12-02
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# Motor da partida por lutas

## Entregue
- `engine/dota86/fights.py` (novo); constantes `FIGHT_*` e chave `MATCH_ENGINE = "duels"` em `rules.py`;
  desvio de 3 linhas em `match.play_match`.
- `tests/test_fights.py` (9 testes) e `tools/fight_match.py` (mostra uma partida: `python -B tools/fight_match.py 86`).
- Commit local autorizado pelo dono em 2026-12-02; não publicado.

## Aceite
| Critério | Como foi verificado | Resultado |
|---|---|---|
| F1 nada muda com a chave desligada | SHA-256 de 3.000 partidas (resultado, log, replay, compras, ouro, trace), antes e depois | igual: `fdd96f4e2d294702d76417ffe3bd20691dec5745586a5ef6209b46fc242373d5` |
| F2 sempre cai um trono | testes (inclui "sempre fugir" e mesmo deck dos dois lados) + 5.000 partidas | passou |
| F3 reproduzível, não altera decks | teste | passou |
| F4 estruturas | teste | passou |
| F5 vivos e push | teste que refaz as mortes a partir do replay | passou |
| F6 compras alimentam a durabilidade | teste | passou |
| Testes do motor | `pytest tests` | 192 passaram (183 antes) |
| Testes da API, chave desligada | `manage.py test game` | 352, OK (1 pulado); a árvore incluía o trabalho não commitado de outra conversa |
| Testes da API, chave ligada só no processo do teste | idem | 349 passaram, 3 falham por formato (abaixo) |

## Funcionamento em volume (5.000 partidas, times montados com critério; sem meta de equilíbrio)
- 6,6 ms por partida; trono cai no late em 4.963 e no mid em 37.
- Confrontos (10% · mediana · 90% · máximo): 22 · 27 · 30 · 40.
- Relógio da partida em minutos: 32 · 43 · 50 · 72.

## O que falta antes de ligar a chave
1. **Três testes da API esperam o formato antigo:** replay versão 1 (`test_replay`), tipo `duelo` no trace do
   playtester e a palavra "rolagem" no log. São as telas e o console que ainda não leem o formato novo.
2. **Índice de força:** 2,42 s por deck, contra 0,37 s hoje (6 decks, Python local). Falta medir no servidor.
3. **Os índices mudam de escala:** nos mesmos 6 decks, de 14,7–16,1 para 9,1–19,6. Matchmaking, MMR, índices de defesa
   gravados e dificuldade da Carreira se comportam de outro jeito. Não foi recalibrado (decisão do dono).
4. Trono antes do late quase nunca acontece (afeta os Fragmentos extras); conquista de virada, Manual, Guia, métricas e
   `tools/simulate.py` ainda pensam em duelos.
5. A tela atual mostra o replay 2 só como log em texto; não foi aberta no navegador com a chave ligada.

## Nota
- O hash do motor (`fingerprint`) muda por haver arquivo novo, mesmo desligado: o cache de índice dos bots é recalculado.
- Durante a verificação, o contêiner `api` foi recriado por fora desta conversa e interrompeu uma execução; ela foi
  repetida em contêiner separado, que também apagou o banco de teste que havia sobrado.
