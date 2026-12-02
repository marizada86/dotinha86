# R5a · Regras do matchmaking e do MMR do Dota 2 (Odin) · DRAFT r1

- **Data da consulta:** 2026-12-02.
- **Papel e modo:** Odin (`agents/odin.md`, 0.6.0), curadoria delimitada a este arquivo. Nenhum original foi arquivado e nada foi alterado em código, canon ou dados.
- **Para que serve:** insumo da SPEC do M5 (PLAN-DOTA86-025 §13.3). Odin não decide o jogo; as decisões estão no §7.
- **Marcas:**
  - **C** = confirmado em fonte: li o texto numa página ou comunicado da própria Valve.
  - **NC** = não confirmado: estimativa da comunidade, site de terceiros, dado histórico sem confirmação de que ainda vale, inferência ou proposta nossa.
- **Limites da pesquisa:** a wiki do Fandom respondeu 402 e a Liquipedia 403; não insisti nem contornei. A Valve **não publica** fórmula, faixas de medalha nem faixa de pareamento. Os textos antigos descrevem a regra da data deles e podem ter mudado sem aviso.

## 0. Correções ao PLAN-DOTA86-025 §13.3

| O que o plano supôs | O que a pesquisa mostra |
|---|---|
| 10 partidas de calibração | Valeu na temporada de 2018 (F2). **Desde abril de 2023 não há número fixo**: a calibração termina quando a confiança passa de um limite (F3). Manter 10 no Dota86 é escolha nossa de simplicidade |
| Algoritmo "Elo" | A Valve trocou o Elo modificado pelo **Glicko** em 2023 (F3) |
| Cerca de ±25 por partida | A Valve só cita "closer to +/-25 MMR" para jogadores de alta confiança em jogos desiguais (F5). A variação não é fixa (F3) |
| ~770 por medalha, 154 por estrela | Bate com as tabelas da comunidade, mas **não é oficial** (F13 a F16) |

## 1. Calibração

| Regra ou número | Marca | Fonte |
|---|---|---|
| Temporada de 2018: calibração de **10 partidas**, partindo da medalha anterior, com variação "substantial" | C (regra antiga) | F2 |
| Desde 7.33 (abril/2023): **sem número fixo de partidas**; calibrado quando o nível de confiança passa de um valor | C | F3 |
| O valor desse limite de confiança não é publicado | C (a página não informa) | F3 |
| O limite seria de cerca de 30% de confiança | NC | F13 |
| O MMR virou dois números: classificação (habilidade estimada) e confiança | C | F3 |
| Na troca de 2023, todos passaram por calibração curta partindo da classificação anterior | C | F3 |
| A confiança cai com o tempo sem jogar | C | F3 |
| Quem volta de uma pausa entra num modo de calibração que considera o tempo fora | C (2021) | F7 |
| Recalibração opcional pelo jogador (Configurações > Conta), aberta em outubro de 2020 | C | F8; o botão ainda existia em 2025 (F9) |
| **MMR inicial de conta nova** | NC: nenhuma fonte oficial encontrada | |
| **Variação por partida durante a calibração** | NC: não publicada. Um site fala em "10 partidas de recalibração" com variação diferente de 30, o que contradiz F3 | F13 |

## 2. Ganho e perda depois de calibrado

| Regra ou número | Marca | Fonte |
|---|---|---|
| Sem variação fixa: depende, entre outros fatores, da classificação e da confiança dos participantes | C | F3 |
| Existe um teto de variação por partida (o valor não é publicado) | C | F3 |
| Times desiguais: o time de MMR menor recebe chance de vitória maior no cálculo, e quem tem alta confiança fica "closer to +/-25 MMR" | C (2023) | F5 |
| Faixa típica de 20 a 30 com confiança estável | NC | F16 |
| Desde cerca de julho/2026, vitórias de +30 a +40 e derrotas de 20 a 25 nas medalhas baixas | NC (observação de rastreadores) | F14, F16 |
| Valor antigo de 30 em fila solo e 20 em party | NC e provavelmente superado desde 2023 | F13, F16 |
| **Party:** se o MMR solo era maior que o de party, o pareamento usava o meio termo | C (2017, regra antiga) | F1 |
| **Party Immortal:** todos contam com a classificação do mais alto da party | C (2019) | F4 |
| Party de 5 só enfrenta party de 5; jogador solo enfrenta no máximo uma dupla | C (2019) | F4 |
| Acima de 8.500 MMR não se pode entrar em ranqueada em party | C (2025) | F10 |
| Limite geral de diferença de MMR dentro de uma party | NC: fontes de terceiros divergem | |
| Abandono, baixa prioridade e ficha de "dobrar ou perder" alterando o ganho | NC: as fichas existiram em eventos (F6), a regra atual não foi confirmada | F6 |
| **Tamanho do passo** (o fator K ou equivalente) | NC: não publicado | |

## 3. Medalhas

Nomes e estrelas:

- Nomes: Herald, Guardian, Crusader, Archon, Legend, Ancient, Divine e Immortal. **NC** quanto à lista completa em fonte oficial (só vi "Immortal" nos textos da Valve); os quatro sites consultados concordam (F13 a F16). No código do Dota86 já existem: Arauto, Guardião, Cruzado, Arconte, Lenda, Ancestral, Divino e Imortal.
- **5 estrelas** por medalha (voltaram em 2019, depois de uma fase com 7): **C** (F4).
- Immortal não tem estrelas, mostra a posição no leaderboard: **C** (F2).
- A medalha deixou de ser a "melhor marca" da temporada: se o jogador ficar mais de uma estrela longe da sua classificação real, a medalha é ajustada: **C** (2019, F4). O pareamento usa sempre o MMR, nunca a medalha: **C** (F4).

Faixas por estrela (**todas NC**: estimativa da comunidade, com dados por volta de 2019; MMR mínimo de cada estrela):

| Medalha | ★1 | ★2 | ★3 | ★4 | ★5 | Até | Passo |
|---|---|---|---|---|---|---|---|
| Herald (Arauto) | 0 | 154 | 308 | 462 | 616 | 769 | 154 |
| Guardian (Guardião) | 770 | 924 | 1078 | 1232 | 1386 | 1539 | 154 |
| Crusader (Cruzado) | 1540 | 1694 | 1848 | 2002 | 2156 | 2309 | 154 |
| Archon (Arconte) | 2310 | 2464 | 2618 | 2772 | 2926 | 3079 | 154 |
| Legend (Lenda) | 3080 | 3234 | 3388 | 3542 | 3696 | 3849 | 154 |
| Ancient (Ancestral) | 3850 | 4004 | 4158 | 4312 | 4466 | 4619 | 154 |
| Divine (Divino) | 4620 | 4820 | 5020 | 5220 | 5420 | 5619 | 200 |
| Immortal (Imortal) | 5620 ou mais, sem estrelas | | | | | | |

Divergências entre os sites (NC): piso de Herald 0 ou 1; topo de Divine em torno de 5.420 ou 5.620; o piso de Immortal em 5.620 é **inferido** (F15). Fontes: F13 a F16.

**Immortal e leaderboard**

| Regra ou número | Marca | Fonte |
|---|---|---|
| Quatro divisões: Américas, Europa, Sudeste Asiático e China | C | F12 |
| Para aparecer: **300** partidas via criação de partidas, **100** ranqueadas e **14** ranqueadas calibradas nos últimos **21 dias** na mesma divisão | C | F12 |
| A divisão é aquela em que o jogador mais jogou ranqueada nos últimos 21 dias (empate: a da partida mais recente) | C | F12 |
| Atualização a cada hora; as escalas de cada divisão não são comparáveis | C | F12 |
| A lista das Américas mostrava posições além de 5.000 em 2026-12-02 | C (observação do dia, não é regra) | F12 |
| Patch 7.41e (julho/2026): MMR Immortal comprimido para **1 a 9.500**, sem mudar as posições | C | F11 |
| Immortal Draft (dois capitães escolhem entre os outros oito) quando há alguém acima de **8.500** | C | F3, F10, F11 |
| Histórico do limiar do Immortal Draft: 5.620 até 2023, 6.500 em 2023, 8.500 em 2025 | C | F5, F10 |
| Acima de 8.500 exige nome oficial registrado; essas partidas não aparecem no histórico público | C (2025) | F10 |

Atenção: **8.500 é o limiar do Immortal Draft, não o piso da medalha Immortal.**

## 4. Pareamento, fila, reset e decaimento

| Regra ou número | Marca | Fonte |
|---|---|---|
| O pareamento usa o MMR; a Valve afirma que MMR preciso é só um de vários fatores de qualidade | C | F3, F4 |
| **Largura da faixa de pareamento e como ela abre com a espera** | NC: não publicado | |
| **Tempo de fila** | NC: a Valve não publica número. Em 2019 disse que a exigência de funções aumentou as filas | F17 |
| Ranked Roles: fichas de fila rápida ao jogar com todas as funções (2019: 4 por partida solo, até 60) | C (2019, valores podem ter mudado) | F17 |
| Julho/2026: jogador solo precisa marcar ao menos uma função de alta demanda para não gastar uma partida de fila por função (Role Queue Game) | C | F18 |
| Jogadores novos são pareados com quem tem bom comportamento | C (2017) | F19 |
| Ranqueada exige telefone vinculado (contra contas múltiplas) | C (2017) | F1 |
| Baixa prioridade gera suspensão da ranqueada, de horas até quatro dias | C (2017) | F1 |
| Sistema contra smurf, com banimentos em massa | C (2023) | F20 |
| Reset obrigatório a cada 6 meses deixou de ser feito; virou recalibração opcional | C (2020/2021) | F8 |
| **Decaimento do MMR por inatividade** | A **confiança** cai (C, F3). Que o **número** do MMR não cai é NC (terceiros) | F3, F16 |
| Sair do leaderboard por inatividade | C como consequência da regra das 14 partidas em 21 dias | F12 |

## 5. O que não dá para reproduzir num jogo assíncrono, e a adaptação

| No Dota 2 | Por que não cabe | Adaptação proposta |
|---|---|---|
| Fila ao vivo, tempo de espera, faixa que abre com o relógio | O desafio é contra uma defesa gravada | Manter a lista por índice de força (±1,5, abrindo até ±3), já implementada |
| Party, funções, fichas de fila, Immortal Draft, capitães | Um jogador monta os 5 | Não reproduzir |
| Abandono, baixa prioridade, comportamento | A partida resolve sozinha no servidor | Não reproduzir |
| Os dois lados jogam e os dois ganham ou perdem MMR | O defensor não escolheu jogar | Ver decisão R5-D1 |
| Confiança (Glicko) | Exige mais estado e é difícil de explicar na tela, com poucos jogadores | Elo simples com K dobrado na calibração; Glicko fica para depois se o simulador pedir |
| Divisões regionais | Um servidor, poucos jogadores | Um ranking só |
| Anti-smurf por telefone | Não coletamos telefone | Manter conta Marizverso e o limite `PVP_RANKED_PER_DEFENDER` = 3 por dia |

## 6. Proposta curta para o Dota86 (tudo aqui é **NC**: proposta, a calibrar no simulador)

- **MMR inicial:** 2.000 (Cruzado), inteiro, piso 0. Não existe número oficial.
- **Ganho base:** ±25 entre MMR iguais.
  - `esperado = 1 / (1 + 10^((mmr_oponente - meu_mmr) / 1000))`
  - `variação = 50 × (resultado - esperado)`, com resultado 1 (vitória) ou 0 (derrota), arredondada, com módulo entre 10 e 40 (o teto de ±40 já está no plano; o piso 10 e o divisor 1000 são sugestão).
  - Exemplo: oponente 500 acima rende +38 na vitória e custa 12 na derrota.
- **Calibração:** 10 partidas ranqueadas com variação dobrada (±50 entre iguais, módulo entre 20 e 80). Tela mostra `Calibrando 4/10`, sem medalha. Quem já jogava calibra de novo e mantém V/D (Q10, aprovada).
- **Medalhas:** a tabela do §3 (154 por estrela até Ancestral, 200 no Divino, Imortal em 5.620). A medalha segue o MMR atual, sem a folga de uma estrela (menos estado).
- **Imortal:** sem estrelas, com a posição entre os Imortais num ranking único. Sem região, sem compressão em 9.500, sem requisito de 300/100 partidas. Sai da lista (sem perder MMR) após 14 dias sem ranqueada, o mesmo prazo de `PVP_IDLE_DAYS`.
- **Reset e decaimento:** nenhum agora; temporadas ficam para o M4.
- **O que conta:** só desafio ranqueado a jogador humano, como já é hoje. Carreira, bots, casual e playtest não mexem no MMR.

**Alcance:** partindo de 2.000 e enfrentando iguais, chegar a 5.620 pede um saldo de cerca de 145 vitórias depois da calibração. No beta, é provável que não exista Imortal.

**Risco a medir antes da SPEC (inferência):** a lista continua pelo índice de força (Q12), então cada um enfrenta decks parecidos com o seu e tende a ficar perto de 50% de vitórias. O MMR pode medir mais o volume e o acaso do que a qualidade do deck, e os jogadores podem demorar a se separar nas medalhas. O simulador do M5 precisa mostrar a distribuição com jogadores fortes e fracos antes de fixar os números. Hoje o código calcula o esperado pela diferença de **índice** (`strength.rating_update`); a proposta troca para a diferença de **MMR**, como o §13.3 aprovado pede.

## 7. Decisões para o dono

- **R5-D1** Defesa mexe no MMR? **Não, só o atacante (recomendado)**: o jogador só perde MMR por partida que escolheu jogar; a defesa continua pagando Pontos. Alternativas: metade da variação, ou como hoje (os dois lados). Observação: só o atacante deixa o sistema sem soma zero, o simulador precisa medir inflação.
- **R5-D2** MMR inicial: **2.000 (recomendado)** ou 1.000.
- **R5-D3** Faixas de medalha: **usar a tabela da comunidade (recomendado)**, dizendo no Manual que é inspirada no Dota; ou faixas mais curtas para o beta ter progressão visível.
- **R5-D4** Imortal: **piso de 5.620 (recomendado)** ou os N primeiros do ranking, que dá Imortal mesmo com poucos jogadores.

## 8. Fontes (consultadas em 2026-12-02)

Feed oficial de comunicados do Dota 2 (Steam), abreviado como "feed": <https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=570&count=1200&maxlength=0&feeds=steam_community_announcements>. Prefixo dos comunicados: `https://steamstore-a.akamaihd.net/news/externalpost/steam_community_announcements/`.

| Id | Tipo | Título e data | Localizador |
|---|---|---|---|
| F1 | Valve | Matchmaking Update, 2017-04-20 | feed |
| F2 | Valve | New Ranked Season, 2018-06-06 | prefixo + `2431262152929235956` |
| F3 | Valve | Atualização 7.33, Novas Fronteiras, abril/2023, seção de criação de partidas | <https://www.dota2.com/newfrontiers> |
| F4 | Valve | Continuing Matchmaking Updates, 2019-10-10 | feed |
| F5 | Valve | 7.33c Gameplay Patch, 2023-05-14 | feed |
| F6 | Valve | Diretide, 2020-10-29 (fichas de dobro como prêmio) | prefixo + `3884878205215396390` |
| F7 | Valve | A New Approach to Helping Players Learn Dota, 2021-03-25 | prefixo + `4026754911343076553` |
| F8 | Valve | Update to Dota Plus and Guilds, 2021-05-11 (data do feed; o texto cita a recalibração de out/nov de 2020) | prefixo + `4072920612520953376` |
| F9 | Valve | 7.39b Gameplay Patch, 2025-05-29 | prefixo + `1800991756325775` |
| F10 | Valve | Dota 2 Update, 2025-03-19 | prefixo + `1794102528280807` |
| F11 | Valve | Summer Scrub 2026 e patch 7.41e, 2026-07-30, seção "Criação de partidas" | <https://www.dota2.com/summerscrub2026> |
| F12 | Valve | Classificações (leaderboards), lido em 2026-12-02 | <https://www.dota2.com/leaderboards/> |
| F13 | Terceiros | Hawk Live, tabela de medalhas e artigo do 7.33 (não declara a base dos números) | <https://hawk.live/posts/dota-2-ranks-mmr-seasonal-medals-ranking> e <https://hawk.live/posts/dota-2-new-matchmaking> |
| F14 | Terceiros | Esports Tales, 2026-10-15 (declara que as faixas são estimativa) | <https://www.esportstales.com/dota-2/seasonal-rank-distribution-and-mmr-medals> |
| F15 | Terceiros | BoostRoyal (site de boosting; declara estimativa da comunidade) | <https://boostroyal.com/dota-2-ranks> |
| F16 | Terceiros | Juked (declara estimativa) | <https://juked.gg/dota-2/news/dota-2-rankings-explained-mmr-rank-structure-and-how-to-climb/> |
| F17 | Valve | Fast Queue, 2019-11-02 | prefixo + `2451574645864162208` |
| F18 | Valve | Dota 2 Update, 2026-07-01 | prefixo + `1836506165566626` |
| F19 | Valve | Welcoming New Players, 2017-07-29 | feed |
| F20 | Valve | Smurfing is Not Welcome in Dota, 2023-09-01 | prefixo + `5141476355661810956` |

Não abertas: Dota 2 Wiki (Fandom, HTTP 402) e Liquipedia (HTTP 403).
