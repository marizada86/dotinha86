# PLAN-DOTA86-075 · Lote E2-a (ancient e multitrilha) · evidência (2026-12-08)

Spec: `.atena/specs/SPEC-DOTA86-075/spec-lote-e2a.md`. Liberação: "Libera o lote E2-a". Sem commit, push ou publicação.
Playtest do dono: pendente.

## O que mudou (só com `COMBAT_V2` ligada)

- Duas torres do ancient por lado (6 de vida cada, `A1` e `A2`). O trono só cai depois das duas.
- O dano que o push faz no ancient (torres e trono) vale n/3, com n = barracas inimigas caídas (1 → 0,33; 2 → 0,67; 3 → 1,0).
- O push grande com barraca caída vai sempre a uma trilha com barraca de pé; o sorteio de 50% (`NEXT_BARRACKS_CHANCE`) foi removido.
- Super creeps e mega creeps batem nas torres do ancient (e no trono só depois das duas caídas), com as mesmas condições de antes.
- Cada torre do ancient derrubada por heróis paga como a barraca (225 por herói e mais 100 a quem bate). Queda por onda de creeps não paga.
- Replay: `structures.ancient`, `hp[lado].ancient`, quedas `A1`/`A2` com `lane: null`; `bar` inclui o ancient.

## Verificação

| Item | Resultado |
|---|---|
| Motor (`pytest tests`) | 358 passaram (testes novos do ancient; os do alvo e da onda foram reescritos) |
| Front `test:battle`, `trace`, `report`, `manual`, `guide` | passaram, com o fixture `battle_sample_v2.json` regenerado |
| API (`manage.py test game`) e demais testes do front | **não rodados** |
| Toda partida termina com trono e as duas torres caídas | sim, 1.500 de 1.500 |

## Medição (1.500 partidas, sem calibrar), com o high-ground da barraca do lote E

| Medida | Lote E | Com ancient |
|---|---|---|
| Mediana (min) | 45,4 | 54,2 |
| p95 (min) | 54,2 | 63,0 |
| Máximo (min) | 71,8 | 71,8 |
| Termina no super-late | 87% | 100% |
| Perdedor com as 3 barracas caídas | ~0% | 95% (2 caídas: 5%) |

Os mega creeps agora aparecem em quase toda partida: o objetivo do pedido foi atingido. As partidas ficaram uns 9 minutos
mais longas e todas passam do super-late; calibração fica para o lote J.

## Fora deste lote

High-ground do ancient e tiro das torres (E2-b). Telas: o minimapa, a frase do confronto e o resumo ainda não mostram as
torres do ancient nem o high-ground (E2-c); no minimapa o golpe no ancient hoje aparece como golpe no trono.

## Roteiro do seu playtest (uns 10 minutos)

Ambiente: **http://localhost:5195**, usuário `pt075` (reinicie a API local para ela pegar o motor novo).
1. **Modo playtester → Partida de teste → Jogar partida de teste**.
2. Conferir no log (console da partida) as linhas "perde torre N do ancient" e as ondas "tira X do ancient".
3. Ver se o ataque passa pelas três trilhas antes de o trono cair.
4. Conferir a duração (a mediana subiu para ~54 min em 1×) e se o ritmo agrada.
