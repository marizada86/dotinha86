# PLAN-DOTA86-070 r4: a trajetória de um time até o TI

status: APROVADO r4 (2026-12-07, "Sim, as cinco"). Substitui a r3. Lotes 1 e 2 implementados (2026-12-07), commitados localmente; suíte completa da API OK (690, 1 pulado). Playtest do dono aprovado (2026-12-07). Lote 3 (calibração) adiado pelo dono (2026-12-07: "pode deixar difícil por enquanto"). Andamento no fim do documento.

Papéis: Atena (plano), Odin (pesquisa) e Miyazaki (design), em sequência pelo mesmo assistente.

## Pedido do dono

"O jogador joga o ProNet até completar a trilha da sua região. No final do ProNet, cada região tem o seu campeonato para classificar pro Open Qualifiers. Saindo da trilha começa o Open Qualifiers (Eliminatórias Abertas). Depois disso o Closed Qualifiers (Eliminatórias Fechadas) e depois o Road to TI. Os times de referência para as formações a partir do Open Qualifiers são os times que estavam lá em 2026. [...] O objetivo é simular a trajetória de um time até o TI"

## Caminho

1. **Pro Net** (40 desafios, times misturados da região).
2. **Campeonato Regional** (5, times inteiros da região): classifica para as abertas. Evento do jogo, sem equivalente real.
3. **Eliminatórias Abertas.**
4. **Eliminatórias Fechadas.**
5. **Road to TI** (8).
6. **The International** (8).

| Região | Abertas | Fechadas | Etapas no total |
|---|---|---|---|
| WEU e EEU (Europa única) | 8 | 16 | 85 |
| SA | 6 | 10 | 77 |
| SEA | 6 | 10 | 77 |
| CN | 4 | 8 | 73 |
| NA | 3 | 4 | 68 |

## Times

| Região | Abertas (jogaram as abertas de 2026) | Fechadas (campo completo) |
|---|---|---|
| Europa | L1GA (HULIGANI), Rune Eaters, Yellow Submarine, VP.Prodigy, Team Bald, IC x Insanity, MODUS, 4ikibamboni | as 8 das abertas + PARIVISION, Spirit, MOUZ, NAVI, Nigma, Virtus.pro, Enjoy, Power Rangers |
| SA | RisingRage, x5, Lindorfitos, Team Nemesis, Rebeldes, Team DK | LGD, PlayTime, Estar Backs, Red Hot Chili Pibble, Amaru, Hokori, RisingRage, x5, Lindorfitos, Nemesis |
| SEA | Mentality Monsters, Yangon Galacticos, InterActive, Direborn, Carstensz, Grind Back | os 6 + REKONIX, OG, Execration, GLYPH |
| CN | Team Refuser, Game Master, Cloud Rising, Grey Track | os 4 + Vici, Roar, Yakult Brothers, Resilience |
| NA | The Bug, GG Boom, 4 Anchors | os 3 + GamerLegion |

**Road to TI** (os do TI que ficaram fora do top 8): HULIGANI, OG, Xtreme, LGD, GamerLegion, Resilience, Aurora, Vici.

**The International** (top 8, do último ao campeão): 1w/Iron Wing e Falcons (7º-8º), Nigma e Liquid (5º-6º), BoomBoys (4º), Yandex (3º), PARIVISION (2º), **Spirit (campeão, última etapa)**.

**Campeonato Regional** (como ficou no manifesto):

| Região | Cinco times |
|---|---|
| WEU | Dawn Bulls, LEGION, PuckChamp, Team Lynx, Team Synapse |
| EEU | CyberHero, Kalmychata, Nemiga, Shadow Dance, The Warriors |
| CN | Cloud Rising, Game Master, Grey Track, Roar Gaming, Xtreme |
| SEA | Carstensz, Direborn, Execration, GLYPH, Grind Back |
| SA | Team Nemesis, Rebeldes, Lindorfitos, LGD, Rising Rage |
| NA | 4 Anchors, GG Boom, Ignite, Stormrage, Team Slayers |

Todos esses elencos já estão no catálogo.

## Nível e itens

| Trecho | Nível do pro | Itens completos no time |
|---|---|---|
| Pro Net 1 a 30 | 1 a 7 | 0 |
| Pro Net 31 a 40 | 8 a 12 | 1 a 10, um por etapa |
| Campeonato Regional | 13 a 17 | 10 a 14 |
| Abertas | 20 (tudo no máximo) | recomeça em 0, até 8 |
| Fechadas | 20 | 6 a 14 |
| Road to TI | 20 | 12 a 20 |
| The International | 20 | 20 a 30 |

Dentro de cada trecho nada diminui; times do mais fraco ao mais forte (no TI, pela colocação real); aceite por simulação.

## O que muda no que já existe

- Saem as trilhas regionais, a Classificatória Europeia separada e o Circuito Amador.
- O que o Amador faz hoje passa para o Campeonato Regional: não gastar durabilidade, liberar a Ranked, cortesia do Dotinha+, prêmio da Roda.
- A pendência da 1win na trilha deixa de existir.
- Contas antigas (Pro Net dispensado) escolhem a região e começam no Campeonato Regional.
- Produção ainda não tem a Carreira nova: não há progresso de jogador a migrar além disso.

## Lotes

1. Estrutura no motor e na API (inclui corrigir o desgaste do trecho que substitui o Amador).
2. Telas: escolha da região com todos os times, o mapa das seis fases, Manual, Guia, Conquistas.
3. Nível e itens de todas as etapas e calibração por simulação.
4. Testes, nota de atualização nova e playtest do dono.
5. Publicação.

## Decisões do dono

| # | Decisão | Recomendação |
|---|---|---|
| D1 | EWC sai da Carreira (não está no caminho até o TI); dados guardados para um evento à parte | sim |
| D2 | O Campeonato Regional substitui o Circuito Amador | sim |
| D3 | WEU e EEU jogam as mesmas eliminatórias europeias, como em 2026 | sim |
| D4 | Depois do Road to TI vêm os 8 do TI, terminando na Spirit | sim |
| D5 | Perdeu, tenta de novo; sem eliminação nem tabela de grupos por enquanto | sim |

## Fontes e limites

- [GosuGamers: convites e vagas do TI 2026](https://www.gosugamers.net/dota2/news/78497-the-international-2026-direct-invites-regional-qualifier-slots-and-schedule-announced) (anterior ao evento).
- [GosuGamers: final do TI 2026](https://www.gosugamers.net/dota2/news/79030-team-spirit-defeat-team-vision-to-win-the-international-2026-claim-third-aegis-of-champions); [Esports Charts](https://escharts.com/tournaments/dota2/international-2026) para as colocações (trecho de busca; 5º a 8º sem segunda confirmação).
- [bo3.gg, abertas 1](https://bo3.gg/dota2/news/the-international-2026-open-qualifier-1-winners-by-region) e [2](https://bo3.gg/dota2/news/the-international-2026-open-qualifier-2-winners-by-region) (só trechos de busca; a página recusa leitura automática).
- Campos das fechadas: `data/research/circuitos/career_2026_phases.json`.
- As abertas reais tinham dezenas de times; aqui ficam os que avançaram (em SA, mais dois do catálogo que jogaram as abertas).
- Fontes divergem em quem era convidado direto de SA, SEA e CN; não muda o campo das fechadas. Qual time de SA veio de cada aberta não foi confirmado.
- Iron Wing = elenco da 1w no TI: inferido da vaga de convite da Tundra.

## Andamento (2026-12-07)

| Lote | Situação | Falta |
|---|---|---|
| 1. Estrutura | implementado; manifesto validado, motor 262 OK, API completa 690 OK | nada |
| 2. Telas | implementado; mapa e escolha de região conferidos no navegador (computador e celular) | ver no navegador as fases já liberadas, o prêmio do Regional, Manual, Guia e Conquistas |
| 3. Calibração | adiada pelo dono; nada mudou no jogo | ordem dos times por simulação e curva-alvo, quando o dono pedir |
| 4. Testes, nota e playtest | testes adaptados; nota 2026-12-07.5 reescrita | nada (playtest e nota aprovados em 2026-12-07) |
| 5. Publicação | publicado no dev (`3191fc42278c`, 2026-12-07) | nada (telas aceitas pelo dono) |

A ordem dos times em cada fase é provisória (poder sem itens; empates em ordem alfabética).

Medição antes da calibração (`.atena/evidence/CARREIRA-070-ESTRUTURA.md`): o jogador gratuito vence 88 a 97% contra a primeira das Abertas e 1 a 6% contra a última, com o deck do fim do Regional. Em SA, 14 de 40 não fecham o Regional em 200 partidas.

