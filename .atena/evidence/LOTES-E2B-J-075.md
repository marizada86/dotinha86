# PLAN-DOTA86-075 · Lotes E2-b a J (execução única) · evidência (2026-12-08)

Spec: `.atena/specs/SPEC-DOTA86-075/spec-lotes-e2b-a-j.md`. Aprovação: "Aprovado" (execução única) e "1 commit".
Playtest do dono: **pendente, um só, no fim** (roteiro abaixo). Sem push, publicação ou dependência nova.

## Verificação

| Item | Resultado |
|---|---|
| Motor (`pytest tests`) | 373 passaram (testes novos: ancient, farm, counters, itens) |
| Front (`npm run test:*`, 23 suítes) e build | passaram |
| API (`manage.py test game`, chave desligada, padrão) | 742 testes, OK, 1 pulado. Com a chave ligada (ambiente do playtest) a suíte não vale: 127 erros e 1 falha de testes que esperam o padrão |
| Chave desligada | mesma impressão (hash) que antes: nenhuma mudança sem `COMBAT_V2` |
| Toda partida termina com trono e as duas torres do ancient caídas | 1.500 de 1.500 (medição final) |
| Telas conferidas por olho (minimapa, painel de farm, ondas) | **não**: só pelos testes e pelo build |

## Medição (1.500 partidas do montador, sem calibrar)

| Marco | Mediana | p95 | Máximo | Perdedor com 3 barracas caídas |
|---|---|---|---|---|
| Lote E (barracas) | 45,4 min | 54,2 | 71,8 | ~0% |
| E2-a (ancient, multitrilha) | 54,2 | 63,0 | 71,8 | 95% |
| E2-b (tiro das torres e high-ground) | 58,6 | 69,6 | 82,8 | 99% |
| Com itens na luta (F, G, H) | **52,0** | **58,6** | **65,2** | 99,9% |

Tempo de cálculo por partida: 14 ms com a chave desligada; 74 ms com o combate novo (era 35 ms no lote E). O índice de
força, que simula partidas, fica proporcionalmente mais lento com a chave ligada.

## Pendências para você (em ordem)

1. **Playtest único** (roteiro abaixo) e aceite.
2. **Sua lista de counters:** `data/seed/counters.json` tem só as 10 relações do meu rascunho (§5.3), marcadas provisórias.
   O Montador e a prévia do adversário ainda não mostram "Seu Anti-Mage tem vantagem" (só a batalha mostra).
3. **Duração:** mediana de 52 min (1×); decidir se reduz o tiro das torres, o high-ground ou o ×0,5 nas torres.
4. **Itens com chute de número** (todos em `data/seed/item_fx.json`): Satanic (SALVA 30% sem a condição "depois de matar"),
   Heaven's Halberd (TRAVA sem mirar o maior LETAL), Eye of Skadi e Spirit Vessel (FURA por lista de defesas), Guardian
   Greaves (sem dissipar TRAVA), Power Treads (+2 de atributo não feito), Tango e Healing Salve (CURA só no early não
   separado), Vanguard (sem reforço no early e mid), Pipe (IMUNE 50% vale também contra TRAVA), Linken (IMUNE também
   contra ÁREA), Kaya e Aether Lens (amplificam EXPLODE, ÁREA e TRAVA do portador).
5. **Item quebrado** (D26, 20% da chance normal): os itens das cartas quebradas já ficam fora; não existe "item quebrado
   no meio da partida" no motor, então a regra dos 20% não se aplica ainda.
6. **Chance de vitória** (`winchance`, lote J): não recalibrada; ela ignora barracas, ancient, farm e itens. Em partidas
   com a chave ligada a estimativa é só indicativa. Recalibrar: `python -B tools/win_chance_fit.py --write`.
7. **Defesas e índice de força** (lote J): sem migração nem recálculo; o índice com a chave ligada precisa de relatório.
8. **Manual, Guia e nota de patch:** só o rascunho da nota (`.atena/vault/drafts/NOTA-DOTA86-006-patch-combate-novo.md`);
   o Manual e o Guia não ganharam os termos novos (barraca, ancient, high-ground, farm), pois a chave está desligada.
9. **Aviso na tela do SPLIT, do high-ground e do farm em celular:** conferir no playtest.
10. Push, pacote e publicação, só com a sua autorização. Fora do commit: arquivos de outras conversas.

## Roteiro do playtest único (uns 15 minutos)

Ambiente: **http://localhost:5195**, usuário `pt075` (reinicie a API local para ela pegar o motor novo).
Modo playtester → Partida de teste → Jogar partida de teste (use um deck com itens de aura, controle e iniciação).
1. **Farm:** nas linhas dos times aparecem LH · ouro · nível subindo; confira o "+N" e se o herói morto apaga.
2. **Minimapa:** barracas, as duas torres ao lado do trono, o anel "HG" na luta e a linha pontilhada do tiro da torre.
3. **Creeps:** fileiras normais, "Super" e "Mega" nas trilhas; o aviso "Mega creeps do seu time!".
4. **Itens:** frases como "escapa da morte", "abate no começo", "leva mais um", "empurra enquanto a luta acontece".
5. **Fim:** "Placar por fase" e "torres do ancient" no resumo.
Responder: o farm é legível? O high-ground fica claro? O ritmo (~52 min em 1×) agrada? Algo parece forte demais?
