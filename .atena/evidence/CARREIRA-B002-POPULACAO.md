# Carreira — cartas e lineups por snapshot (B-002)

Data: 2026-12-04. Estado: **DRAFT de evidência operacional**. Escopo aprovado em B-002: usar os snapshots dos 35 times recomendados em [CARREIRA-B001-TIMES-TABELA.md](CARREIRA-B001-TIMES-TABELA.md), criar cartas por evento sem alterar os IDs antigos e ligar os bots atuais da carreira ao snapshot escolhido. Não representa cobertura anual completa e não inclui calibração.

## Resultado

- `data/seed/teams.json`: 35 cartas de time preservadas. Corrigidas somente regiões inequívocas: `spirit_2026` (EU), `og_2026` (SEA) e `gamerlegion_2026` (NA), coerentes com suas qualificatórias.
- `data/seed/pros.json`: 355 cartas no total. Os 175 registros/IDs anteriores foram comparados com `HEAD` e permanecem idênticos; foram adicionadas 180 cartas com IDs de snapshot.
- `data/seed/career_rosters.json`: 37 snapshots rastreáveis para os 35 times; LGD e L1 têm duas versões de roster. Rebeldes inclui apenas o snapshot OQ1; o roster tardio permanece sem associação a partidas específicas.
- 20 mapeamentos selecionam explicitamente o snapshot de cada time adversário já usado nas etapas atuais. `pve.py` monta os slots a partir dos IDs posicionais do snapshot, sem alterar `pve_bots.json` ou a chave de calibração.
- Corrigida na pesquisa a grafia `Whiteman` para `Whitemon`, confirmada no [histórico de 1w Team](https://liquipedia.net/dota2/1w).

## Verificações concluídas

Uma checagem estrutural carregou o catálogo e comparou os registros existentes com a versão-base. Resultado: 35 times; 355 jogadores; 37 snapshots; 20 mapeamentos de carreira; IDs antigos preservados; zero snapshots posicionais com posição ausente/repetida (Na’Vi TI1 está explicitamente sem posições); zero referências de jogador inválidas; zero divergências entre os lineups dos bots e os IDs declarados no snapshot; regiões EU/SEA/NA conferidas.

As páginas regionais sustentam os snapshots usados, por exemplo: [qualificatória europeia do TI 2026](https://liquipedia.net/dota2/The_International/2026/Europe), [qualificatória SEA](https://liquipedia.net/dota2/The_International/2026/Southeast_Asia), [convites da Valve](https://store.steampowered.com/news/posts/?appgroupname=Valve&appids=570&feed=steam_community_announcements), [qualificatória SA](https://dotesports.com/dota-2/news/ti-2026-south-america-qualifier-schedule-results) e [qualificatória NA](https://liquipedia.net/dota2/The_International/2026/North_America).

## Contagem regional para o próximo lote

Entre as 26 cartas `Atual 2026`, após corrigir as três regiões acima, a distribuição é: EU 8, SA 11, CN 3, SEA 1, NA 1 e WORLD 2. As duas convocações diretas mantidas em WORLD são Aurora e Yandex, cuja rota regional não foi determinada por esses eventos. Essa distribuição ainda não oferece variedade de equipes para escadas longas em SEA/NA.

## Limites e efeitos pendentes

- Cinco nomes do roster de Na’Vi TI1 estão no manifesto sem `position`/`pro_id` novo. A fonte não sustenta essas posições individuais; não foram copiados os papéis existentes sem verificação.
- 15 das 180 novas cartas têm `signature_pool` vazio e 58 não têm `art_key` novo confirmado. Pools/arte foram reaproveitados apenas quando houve correspondência de identidade na coleção atual; isso não substitui pesquisa específica de heróis-assinatura/imagens.
- As raridades requeridas das cartas novas seguem a raridade do time e não foram calibradas.
- Os bots atuais passaram a usar os rosters documentados. Como jogadores e pools mudam, Poder do Deck e taxas de vitória podem mudar; ficam explicitamente sem validação/calibração neste lote.
- A adição de cartas expande a coleção e o universo disponível para sorteios genéricos. Nenhuma taxa de drop/economia foi recalibrada.
- Convites diretos não são tratados como evidência de trilha regional. WEU/EEU continuam sem separação quando o evento registra apenas Europa.
- Não houve execução da suíte de testes; foram feitas as checagens estruturais acima. Nenhum seed de `pve_bots.json`, etapa, recompensa, raridade de time ou valor de poder foi recalibrado.

## Arquivos da entrega

- `data/seed/career_rosters.json`
- `data/seed/pros.json`
- `data/seed/teams.json`
- `engine/dota86/pve.py`
- `tools/generate_career_rosters.py`
