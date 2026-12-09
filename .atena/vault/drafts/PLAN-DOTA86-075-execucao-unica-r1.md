# PLAN-DOTA86-075 · Execução única do que falta · r1 (RASCUNHO, pede uma só aprovação)

Pedido do dono (2026-12-08, antes de dormir): fazer o resto do PLAN-075 com **uma só aprovação**, deixando as pendências para o fim.
Vale o PLAN-075 r4 e os adendos E2 e E3 (decisões D1 a D26 e D1 a D8/D1 a D7 já aprovadas). Tudo atrás de `COMBAT_V2`,
números provisórios, sem calibrar.

## 1. O que falta

| Lote | Estado | Observação |
|---|---|---|
| E2-b high-ground e tiro das torres | motor feito e medido; falta commit | liberado |
| E2-c telas do ancient | liberado | em andamento |
| E3-a/b/c farm na tela e creeps | liberado | em andamento |
| **F** Counters | não feito | a lista curada é sua (§5.3 do r4). Ver D-U2 |
| **G** Itens na luta (INI, TRAVA, LETAL, TANQUE, SALVA, FUGA, FURA, IMUNE, EXPLODE, ÁREA, REFLETE, RECARGA) | não feito | a tabela item → mecânica já está no r4 §8.3 e §8.4 |
| **H** Itens de time e mapa (AURA, CURA, CERCO, TROPA, SPLIT, FARM, VOLTA) | não feito | idem |
| **I** Telas e textos (placar por fase, Manual, Guia, nota de patch) | não feito | |
| **J** Derivados (chance de vitória, índice de força, defesas, tempo de cálculo) | não feito | sem calibrar bots |

## 2. Como executo com uma só aprovação

1. **Ordem:** E2-b, E2-c, E3-a, E3-b, E3-c, F, G, H, I, J. Cada lote só começa com o anterior com testes verdes.
2. **Prova por lote** (a do r4 §9): testes novos, motor, front e chave desligada com o mesmo hash. Só sigo se tudo passar.
3. **Um commit só**, no fim, quando tudo estiver verde. Se algo ficar quebrado, **não commito**: deixo a árvore local e listo o motivo.
4. **Sem push, publicação, dependência nova ou mudança fora do Dotinha86** (continuam exigindo a sua autorização).
5. **Sem tocar** nos arquivos alheios modificados (PLAN-072/073/074, arte, `package-lock.json`).
6. **Decisão que não está no plano:** escolho a opção ★ do mesmo estilo (a mais simples, atrás da chave, sem calibrar) e **registro como pendência** para você revisar ao acordar. Não paro por isso.
7. **Parada obrigatória** (aí eu paro e listo): um teste do motor que não consigo consertar sem mudar uma decisão aprovada; partida que não termina (E9); mudança que quebraria replay antigo; qualquer coisa fora do escopo acima.
8. **Playtest:** um só, no fim, com um roteiro único (decisão sua de hoje).

## 3. Decisões de execução (★ = recomendada)

| # | Decisão | Opções | Recomendação |
|---|---|---|---|
| D-U1 | Aprovação | ★ uma só para E2-b a J, com um commit | ★ como você pediu |
| D-U2 | Counters (F) sem a sua lista | ★ implementar o mecanismo com as relações do meu rascunho (§5.3) marcadas "provisórias" e deixar a sua correção como pendência · parar no F até a lista | ★ não bloqueia: troca de dados depois, sem mexer no motor |
| D-U3 | Itens com mecânica ambígua no G e H | ★ começar pela tabela do r4 e, onde o texto não fixa número, usar o chute mais simples e listar na pendência · perguntar | ★ chute simples e pendência |
| D-U4 | Partidas longas | ★ não calibrar, só medir e listar: mediana ~58,6 min e máximo ~83 min com o tiro das torres (era 45 min) · reduzir já o tiro e o high-ground | ★ medir e listar; você decide ao acordar |
| D-U5 | Se algum lote falhar | ★ parar naquele lote, não commitar nada e listar · commitar só o que passou | ★ não commitar nada quebrado |
| D-U6 | Item quebrado (PLAN-074) e itens do G e H | ★ 20% da chance normal, como a D26 · outro valor | ★ D26 |

## 4. O que fica para o fim (pendências esperadas)

- Sua correção da lista de counters (§5.3) e a revisão das relações provisórias.
- Duração das partidas (E2-b): decidir se reduz tiro, high-ground ou o dano ×0,5 nas torres.
- Itens com chute de número (lista gerada durante o G e H).
- Playtest único e o roteiro de aceite; API (`manage.py test game`) e testes do front que dependem de docker, se não rodarem.
- Calibração de bots, Carreira e Ranked (fora do escopo): relatório do lote J.
- Aviso de high-ground e farm nas telas: conferir no playtest.
- Push, pacote e publicação, só com a sua autorização.

## 5. Riscos

- **Tamanho:** G e H são quase um motor novo (22 mecânicas). Cada uma ganha teste próprio e fica atrás da chave.
- **Partidas muito longas:** se a mediana passar de uns 65 min, aviso e não commito sem você ver.
- **Replay:** novos campos (`farm`, `shots`, `high`, `ancient`) são opcionais, e o replay antigo abre.
- **Tempo:** tudo roda sem você; por isso as paradas e as pendências acima.

## 6. Próximo passo

Você responde "aprovado" (ou ajusta D-U1 a D-U6). Eu sigo a ordem acima sem pedir mais nada e entrego, ao fim, um relatório
com o que passou, o que ficou pendente e o roteiro do playtest.
