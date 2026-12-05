# Carreira B-001 — levantamento preliminar do universo 2026

Data de consulta: 2026-12-04. Escopo autorizado: eventos competitivos rastreáveis de Dota 2 em 2026, inclusive tiers 1–4 e qualificatórias abertas/fechadas. Showmatches ficam fora. **Este levantamento é parcial; B-001 não está concluído.** Não foram alterados seeds nem cartas e não houve calibração.

## Fontes e método

- [Tier 1 Tournaments](https://liquipedia.net/dota2/Tier_1_Tournaments) e [Statistics 2026](https://liquipedia.net/dota2/Portal:Statistics/2026): índice de eventos globais e resultados.
- [Tier 2 Tournaments](https://liquipedia.net/dota2/Tier_2_Tournaments), [Tier 3 Tournaments 2026](https://liquipedia.net/dota2/Tier_3_Tournaments/2026) e [Tier 4 Tournaments](https://liquipedia.net/dota2/Tier_4_Tournaments): eventos por faixa.
- [Qualifier Tournaments 2026](https://liquipedia.net/dota2/Qualifier_Tournaments/2026): torneios e qualifiers de eventos; contém open, closed e play-ins.
- [Portal de torneios](https://liquipedia.net/dota2/Portal:Tournaments): índice geral para deduplicar páginas e localizar eventos.
- [Participantes oficiais do TI 2026](https://www.youtube.com/watch?v=GMbjTK8UVks): conferência cruzada dos 16 times do main event, não uma fonte suficiente para os elencos de cada qualifier.

Liquipedia classifica tiers e consolida resultados, mas as páginas de eventos/organizadores devem ser usadas como fonte primária quando disponíveis. A página geral não foi aberta diretamente pelo navegador de pesquisa nesta consulta; a leitura foi feita pelos índices e trechos indexados. Portanto, contagens completas por tier ainda não estão verificadas.

## Inventário inicial verificado

- **Tier 1:** 15 eventos na página anual: DreamLeague 28, 29 e 30; BLAST SLAM VI, VII, VIII e IX; 1win Essence II e III; PARI Universe; The International; Esports World Cup; PGL Wallachia 7 e 8; ESL One Birmingham.
- **Tier 2:** 8 eventos: PGL Wallachia 9; Games of the Future; 1win Essence I; ESL Challenger China S2 e S3; PREMIER SERIES; DreamLeague Division 2 S3; FISSURE Universe Episode 8.
- **Tier 3:** 46 linhas de evento na página anual indexada. Incluem European Pro League S34–41, EPL World Series SEA S12–20, EPL Masters I–III, DreamLeague Division 2 S4–5, CCT e Nexus Series da SA, Esports Pro Circuit, Asgard e outros torneios regionais.
- **Tier 4:** 22 linhas visíveis na página indexada. Incluem etapas UESF ucranianas, eventos estudantis/universitários, ligas comunitárias, eventos CIS, sauditas e locais da Europa/China/SA.
- **Subtotal de torneios tierados capturado:** 91 eventos (15 + 8 + 46 + 22). Esse total é preliminar e não inclui qualificatórias, mensal/weekly/nacionais nem eventos que recebam nova listagem até o fim de dezembro.
- **Qualificatórias:** o índice anual mistura rodadas abertas, fechadas, play-ins e qualifiers nacionais, por evento e região. Cada uma precisa ser associada ao torneio principal e à trilha regional correspondente. O total anual não foi contado ainda.

### Indicador de escala — apenas qualificatórias do TI

Trechos indexados da página anual de qualifiers indicam estes números de participantes em open qualifiers do TI 2026:

| Região da qualifier | OQ 1 | OQ 2 | Entradas em qualifiers |
|---|---:|---:|---:|
| Europa | 371 | 286 | 657 |
| China | 65 | 63 | 128 |
| América do Sul | 45 | 55 | 100 |
| América do Norte | 24 | 28 | 52 |
| Sudeste Asiático | 24 | 24 | 48 |
| **Total dessas dez OQs** |  |  | **985** |

O TI também teve uma qualifier regional chinesa com 8 participantes no mesmo índice; considerando-a, são **993 entradas de equipe em qualifiers do TI**, antes de contar as qualificatórias fechadas, eventos principais, tiers 1–4 ou outros campeonatos. Esse total é de participações por evento, não equipes únicas. A título de escala, corresponde a até 4.965 vagas de roster de cinco jogadores, antes de deduplicar jogadores que retornam em outras equipes/eventos. Não afirma que todos os 993 times tenham roster completo ou histórico recuperável.

## Riscos e lacunas ainda abertas em B-001

1. O escopo integral é muito maior que a base atual de 35 times: só as OQs do TI representam 993 participações de equipe. O número de cartas únicas não pode ser estimado sem deduplicar nomes e snapshots.
2. Open qualifiers registram centenas de stacks; nem todos têm roster persistente e verificável. Nenhuma identidade, posição ou roster será inferido por apelido ou por participante que avançou.
3. Eventos de dezembro que ainda não terminaram em 2026 precisam ficar marcados como `scheduled/in_progress`; seus rosters só podem ser congelados após confirmação do evento. A lista anual ainda pode mudar até 31/12/2026.
4. Eventos regionais transfronteiriços (ex.: Europe/CIS) não mapeiam sempre de forma inequívoca para WEU ou EEU. A regra de atribuição precisa ser definida no manifesto, sem reescrever o `Team.region` atual.
5. A busca web conseguiu ler snippets e tabelas parciais, não extrair todas as linhas e brackets. Para completar B-001 ainda é necessário abrir/exportar cada índice anual e seguir as páginas dos eventos/brackets, registrar os participantes e as fontes dos rosters.

## Próximo resultado necessário para fechar B-001

Criar um manifesto tabular com `event_id`, nome, tier, organizador, datas/estado, região/trilha, formato, URL do evento, URL do bracket/roster, times participantes, status de verificação e regra de snapshot. Deduplicar o mesmo evento listado em mais de uma categoria sem perder sua classificação. Reportar as linhas com roster incompleto como lacuna, não como conteúdo povoado. Submeter o volume real e a lista de itens não verificáveis ao dono antes de abrir B-002.

## Tabela-base do catálogo atual (`data/seed/teams.json`)

Esta é somente a divisão que o seed já registra, não a lista completa dos times que competiram em 2026. O seed possui 35 cartas de time; `WORLD` e `EU` não podem ser convertidos automaticamente nas seis trilhas.

| Região registrada | Times atuais no catálogo | Leitura para as trilhas |
|---|---|---|
| `EU` (sem divisão) | 1win; BetBoom Team; GamerLegion; L1.; Nigma Galaxy; OG; PARIVISION; Team Falcons; Team Liquid | Requer fonte/snapshot para separar WEU de EEU por evento. |
| `CN` | Team Resilience; Vici Gaming; Xtreme Gaming | Pode alimentar CN, após conferir os snapshots dos eventos. |
| `SA` | Amaru Gaming; Estar Backs; Hokori; Lindorfitos; LGD Gaming*; PlayTime; Red Hot Chilli Pibble; Rebeldes; Rising Rage; Team DK; x5Gaming | `LGD Gaming*` está marcada SA no seed atual; manter como divergência a conferir, sem correção silenciosa. |
| `WORLD` | Alliance; Evil Geniuses; Invictus Gaming; Natus Vincere; OG (TI8); Team Liquid (TI7); Team Liquid (TI13); Team Spirit (TI10); Team Spirit (Atual 2026); Team Yandex; Tundra Esports; Aurora Gaming | Sem atribuição de trilha no seed; várias são edições de campeões TI, não classificação regional. |
| `SEA` | — | Nenhum time está etiquetado assim no seed atual. |
| `NA` | — | Nenhum time está etiquetado assim no seed atual. |
| `WEU` / `EEU` | — | O enum atual usa `EU`; não distingue as duas trilhas. |

Este quadro agrupa pelo campo `region` sem reinterpretar dados. A linha da SA e os registros `WORLD`/`EU` são pendências de curadoria dentro do manifesto B-001.
