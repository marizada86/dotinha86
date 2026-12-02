# Economia: r11 · E0 (desgaste e reparo reais) e E1 (Forja acumulativa, 2 por dia, preço do reparo)

PLAN-DOTA86-022 (E0 e E1), 2026-12-02. **Só medição e simulação: nenhuma regra do jogo mudou** (`engine/dota86/economy.py` e as
`DAILY_LIMITS` ficam como estão; a decisão é do dono). Mesma seed (86), 100 jogadores por perfil, 180 dias, base de comparação =
regras de hoje (sorte acumulada 40/150, prêmios de coleção ligados, kit inicial, desgaste sorteado). Dados em
[ECON-r11.json](ECON-r11.json) e [ECON-r11-wear.json](ECON-r11-wear.json). Ferramentas: `tools/wear_probe.py` (nova) e novas
opções em `tools/economy_sim.py` (`--forge-repair`, `--forge-bank`, `--forge-limits`, `--skip-days`, `--repair-price`; a opção
`--forge-daily` não tinha efeito e passou a mudar o limite de verdade). A base reproduz o ECON-r9/r10 (E2 49,0; E3 1,531).

## E0 · O desgaste que o simulador supõe é o do motor? E quanto pesa o reparo?

**Sonda do motor** (`wear_probe.py`, 300 partidas entre decks cheios de 50 itens): uma partida **real** compra, em média,
17,0 itens iniciais e 9,4 completos do lado A, ou seja **26,5 pontos de durabilidade por partida**. O simulador supõe **25,2**
para o mesmo deck (chance de uso 0,75 e 0,34). A razão é **0,95**: o simulador **subestima o desgaste real em ~5%**, mas o
modelo está calibrado. (As quatro linhas de raridade da sonda dão o mesmo número porque a compra depende de ouro e ordem de build, não da raridade.)

**O que o simulador mostra do reparo** (regras de hoje, 180 dias):

| Perfil | Fragmentos que entram por dia | Vêm de vitórias / desmontar / coleções | Reparo por partida | Reparo = % do que sai | Itens quebrados por partida |
|---|---|---|---|---|---|
| gratuito ativo | 378 | 6% / **94%** / 0,2% | **34,8** | **93%** | 3,3 |
| VIP ativo | 643 | 5% / 95% / 0,1% | 22,1 | 87% | 3,9 |
| gratuito casual | 202 | 6% / 94% / 0,4% | 35,5 | 89% | 3,8 |

- **O reparo é a economia de Fragmentos**: 87% a 93% de tudo que se gasta (o resto é fusão). A renda vem quase toda de **desmontar**
  cartas repetidas; as vitórias dão ~6%.
- Para o gratuito ativo o reparo custa ~348 Fragmentos por dia contra uma renda de ~378: ele vive a 92% do que ganha.
- A **Forja grátis** repõe 3 pontos de durabilidade (meio da faixa Comum) por carga, uns 11% do desgaste de uma partida.

## E1 · A Forja acumulativa e o limite maior resolvem a recuperação?

Cenários (todos com a Forja de reparo da U3 ligada, que passa a ser usada todo dia: a carga que não completa o deck vira reparo):

| Cenário | E2 | E3 | E5 (3 seeds) | E5 (12 seeds) | E2–E6 | Usos de reparo gratuito / VIP em 180 dias | Pontos de durabilidade (gratuito / VIP) |
|---|---|---|---|---|---|---|---|
| Base (hoje) | 49,0 | 1,531 | +0,051 | **+0,048** | passa | 0 / 0 | 0 / 0 |
| **Forja de reparo (U3), limites 1/2** | 48,0 | 1,455 | +0,044 | +0,045 | E5 oscila (ver nota) | 117 / 355 | 349 / 1.063 |
| + limite 2 (gratuito) e 3 (VIP) | 50,0 | 1,515 | +0,052 | +0,051 | passa | 252 / 533 | 755 / 1.598 |
| + banco de 3 cargas | 48,0 | 1,455 | +0,046 | +0,046 | E5 oscila | 117 / 354 | 349 / 1.063 |
| Só banco de 3 (sem reparo) | 50,0 | 1,538 | +0,048 | n/d | E5 oscila | n/d | n/d |
| Só limite 2/3 (sem reparo) | 50,0 | 1,515 | +0,050 | n/d | E5 oscila | n/d | n/d |

**Jogador intermitente** (joga ~4 de 7 dias; o caso para o qual o banco existe; E2 do gratuito ativo vira ~88 dias porque ele joga menos, não é falha de regra):

| Cenário | Usos de reparo (gratuito ativo / casual) | Pontos de durabilidade (ativo / casual) | Reparo em Fragmentos (ativo) |
|---|---|---|---|
| Sem banco | 61 / 35 | 181 / 106 | 30.858 |
| **Banco de 3** | **101 / 62** | **300 / 185** | 30.657 |
| Limite 2/3 | 128 / 77 | 383 / 230 | 30.634 |

**Leitura**
1. **O banco só ajuda quem falta**: para o jogador intermitente dá ~66% mais usos (61 → 101), mas são **+119 pontos de durabilidade em seis meses**
   (~600 Fragmentos, ~2% do reparo dele). Para quem joga todo dia o banco não muda nada (jogador que usa a carga todo dia: linhas B e D idênticas).
2. **Dobrar o limite** dá +406 pontos ao gratuito ativo (755 contra 349), ainda ~**5% do reparo** dele (34,8 por partida); no VIP, +535.
3. **Nenhum desses cenários quebra E2 a E6**: E2 fica entre 48 e 50, E3 entre 1,455 e 1,538 (todos dentro de 1,4–1,6), E4 estável, E6 passa.
   O E3 da Forja de reparo (1,455) é o mais baixo: a Forja de reparo ajuda o VIP (2 cargas) mais que o gratuito (13% do reparo do VIP contra 2,8% do gratuito),
   mas a diferença é de 1 dia na mediana (48/33 contra 49/32), dentro da resolução do critério.
4. **Conclusão: a Forja não é a alavanca da recuperação.** Mesmo com 2 por dia ela cobre ~5% do reparo; o reparo custa ~348 Fragmentos por dia.

**Nota sobre o E5** (ganho da Forja no dia 7): com a regra atual (média de 3 seeds ≥ +0,05) **até a base** passa ou falha ao acaso. Em **12 seeds a base dá +0,048**
(mín. 0,040, máx. 0,058; 6 de 12 seeds ≥ 0,05). Todos os cenários acima ficam em +0,045 a +0,051. Com a regra **"média de 12 seeds, piso +0,04"** (recomendada no ECON-r10 e ainda pendente de decisão),
todos passam; com a regra de hoje, o resultado de qualquer cenário é um sorteio.

## E1b · O preço do reparo é a alavanca?

O preço do reparo (hoje **5 Fragmentos por ponto**) foi testado em 4 e 3 (só o reparo muda; Forja de reparo desligada, exceto na última linha):

| Reparo por ponto | E2 | E3 | E4 (Pontos) | E5 (3 seeds) | E6 | Reparo por partida (gratuito / VIP / casual) | Fragmentos parados no dia 90 (gratuito ativo) |
|---|---|---|---|---|---|---|---|
| **5 (hoje)** | 49,0 | 1,531 | estável | +0,051 | passa | 34,8 / 22,1 / 35,5 | 640 |
| **4** | 49,0 | 1,531 | estável | +0,051 | passa | **31,7 / 17,7 / 33,9** | 2.528 |
| **3** | 48,0 | 1,500 | estável | +0,051 | passa | **25,5 / 13,2 / 29,0** | 6.207 |
| 4 + Forja de reparo | 49,5 | 1,547 | estável | +0,044 (ruído) | passa | 31,5 / 16,3 / 33,2 | 2.781 |

- **E2 e E3 não se mexem**: o ritmo para fechar o deck depende dos **Pontos** (baús e avulsas), não dos Fragmentos. O preço do reparo pode cair sem encurtar a
  progressão que o jogo calibrou (a mesma conta explica por que a Forja, que só mexe em Fragmentos, também não mexe em E2).
- O efeito é **alívio direto**: a 4, o gratuito ativo gasta 9% menos por partida e o VIP 20% menos; a 3, 27% e 40%.
- **Efeito colateral**: o saldo de Fragmentos que sobra no dia 90 cresce (640 → 2,5 mil → 6,2 mil). O simulador **não gasta Fragmentos no Treino** (1 Fragmento = 5 XP; levar 5 pros
  ao nível 20 custa ~9,5 mil), que absorveria parte da sobra; sem isso, não dá para dizer se o excesso é um problema real.

## Recomendações (decisão do dono; economia é canon)

1. **Não mexer na Forja**: nem banco de cargas nem 2 por dia. Ganho ≤ 5% do reparo, nenhum critério melhora e o banco só serve o jogador que falta. A Forja grátis e a Forja de reparo da U3 ficam como estão (e já "pagam" o que valem).
2. **A alavanca é o preço do reparo: 5 → 4 Fragmentos por ponto** (**recomendado**). Passa E2–E6 sem mover E2 nem E3, alivia o reparo em 9% (gratuito) e 20% (VIP) e deixa uma sobra moderada de Fragmentos. **3** alivia mais (27% e 40%), mas acumula ~6 mil Fragmentos parados em 90 dias sem o Treino simulado; só vale depois de simular o Treino (E1c).
3. **Decidir a regra do E5**: média de 12 seeds, piso +0,04 (recomendado). Hoje a base falha em média; as rodadas de 3 seeds não são um sinal.
4. Antes de mudar o preço, **simular o Treino** (passo E1c) para ver se os Fragmentos que sobram são um problema ou o próprio objetivo.

## Limites desta medição
- O simulador repara **só o que quebra** (durabilidade zero); o jogador real, com "Reparar tudo" (U3), repara antes. Isso muda o ritmo do reparo, não o total.
- Não modela o **Treino** (um grande consumidor de Fragmentos) nem o uso de Fragmentos para outra coisa que reparo e fusão.
- A Forja de reparo supõe sempre um item forjável descoberto (verdade desde os primeiros baús) e 3 pontos por carga.
- O jogador "intermitente" (43% de dias sem jogar) é uma hipótese minha, não um dado de uso real.
- E2 e E3 usam a mediana em dias inteiros: 1 dia equivale a ~0,03–0,04 no E3. Todas as rodadas de critério usam uma seed (86); só o E5 foi medido em 12 seeds.
- A sonda do motor mede decks cheios (50 itens); um jogador com deck incompleto gasta menos.
