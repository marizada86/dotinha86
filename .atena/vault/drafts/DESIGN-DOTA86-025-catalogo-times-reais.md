# DESIGN-DOTA86-025 · Catálogo de times e pro-players reais (DRAFT r1)

Status: **aprovado pelo dono em 2026-12-02**, com um ajuste: as Lendas **continuam nos drops e nos pedidos** (o marcador `lenda` só as separa em telas e contagens que usarem `visible_*`). R3a implementada (sem mudança visível ao jogador); próximas fases pedem aprovação própria.
(Texto original: rascunho para aprovação do dono. Parte do PLAN-DOTA86-025 (§R3a/R3b). Nada aqui altera o jogo até ser aprovado.
Base: `data/seed/teams.json` (12 times), `data/seed/pros.json` (60 pros), carregador em `engine/dota86/catalog.py`, pesquisa em `vault/drafts/research/circuitos/` (R0b a R0e).

## 1. Decisões que o desenho propõe
| # | Decisão | Escolha proposta | Por quê |
|---|---|---|---|
| D1 | Quem é "Lenda" | Os 9 times históricos (TI1–TI13) e 45 pros recebem `circulation: "lenda"`; os de 2026 recebem `"beta"` | Esconde sem apagar; contas com carta Lenda mantêm |
| D2 | Jogador em vários times | **Uma carta por jogador por time** (id `nick_time`), como já é hoje | Zero mudança de schema; Ribau/Sadk1D/Fer (x5 e Selva) viram 2 cartas |
| D3 | Id e nome | `id` = slug ASCII do nick (`y`→`y_`, `Cr1t-`→`cr1t`, `Innocent´`→`innocent`); `name` = nick exato | Nicks com símbolos não quebram ids |
| D4 | Posição | A mais jogada na competição; se o time repete posição, o curador resolve e marca `position_source: "curado"` | O motor exige 1–5 por time (Yandex e Nigma não têm Safe) |
| D5 | Time incompleto | Menos de 5 jogadores: entra no catálogo só os conhecidos; no baralho do bot, vagas viram "Reserva" anônima | Regra §12 do PLAN-025 |
| D6 | Foto | Opcional; sem foto, monograma (inicial + cor do time) | Regra §12 |
| D7 | Heróis assinatura | 3 mais jogados do jogador nas partidas lidas (rdy.gg); sem dado, padrão da posição | Preserva `signature_pool` obrigatório |
| D8 | Raridade | Por nível do time (tabela §3), ajustada na ECON-r14 | Mantém a economia calibrável |

## 2. Mudanças de schema (pequenas)
**teams.json** — novos campos opcionais:
- `circulation`: `"beta"` (padrão) ou `"lenda"`.
- `level`: `"amador" | "aberta" | "regional" | "tier1" | "ti"`, define etapas do PvE e raridade.
- `region`: `"SA" | "EU" | "CN" | "SEA" | "NA" | "WORLD"` (informativo; filtro futuro).
- `edition` continua texto livre: `"TI 2026"`, `"Qualificatória Regional 2026"`.
**pros.json** — novos campos opcionais:
- `circulation` (herda do time se ausente), `position_source` (`"jogada"` | `"curado"`), `photo` ausente = monograma, `nick_slug` não é necessário (é o id).
**catalog.py** — três mudanças:
1. Validar `circulation` e `level` (erro de catálogo se inválido).
2. `Catalog.visible_pros()/visible_teams()` = só `beta`; `Catalog.all_*` continua com tudo (contas antigas, replays, testes).
3. Aceitar edição de pro `"current"` para todos os 2026 (já existe); `historic` fica só para as Lendas.
Compatibilidade: sem os campos novos tudo funciona como hoje; a impressão digital do catálogo muda (nota de patch obrigatória).

## 3. Raridade e nível (proposta inicial, a calibrar)
| Nível | Times | Raridade do time / dos pros |
|---|---|---|
| ti (top 4 do TI) | Spirit, PARIVISION, Yandex, BetBoom | épica / rara–épica |
| ti (5º–16º) | Liquid, Falcons, L1., OG, Xtreme, Vici, Aurora, 1win, LGD, GamerLegion, Resilience, Nigma | rara |
| regional | Fechada SA que não foi ao TI: Hokori, Nemesis(SEA), x5Gaming, Estar Backs, Rising Rage, Amaru, PlayTime, RHCP, Lindorfitos | incomum |
| aberta | Zetta, Gior, Team DK, Rebeldes, focus team, Selva, Evil gaminggg, Modo Serio | comum |
Sem time de nível "amador" real: as etapas 1–5 seguem anônimas (tutorial).

## 4. Tamanho do catálogo
- Times novos: 13 do TI (3 já existem) + 9 regionais + 8 abertos = **cerca de 30**, mais Lendas ocultas (9).
- Pros novos: aproximadamente **150–170** (65 do TI, 45 regionais, 40–45 abertos).
- O catálogo visível passa de 15 pros para ~170. Impacto: Álbum, loja temática, pedidos, drops e ECON precisam ser relidos (daí a ECON-r14 obrigatória).

## 5. Pipeline de dados (sem editar JSON na mão)
1. `data/research/circuitos/times_2026.json` (versionado): `team`, `level`, `players[{nick, position, heroes[], photo?, source}]`, derivado das notas R0c–R0e.
2. `tools/build_catalog_real.py`: lê o JSON de pesquisa e **acrescenta** em `teams.json`/`pros.json` de forma idempotente (não regenera o que o dono editou; avisa em conflito).
3. Testes: ids únicos e ASCII, 1 pro por posição por time visível, `signature_pool` válido, nenhum herói inexistente, fingerprint registrado.
4. Nota de patch em `data/patch_notes.json`.

## 6. Contas e conteúdo existente
- Cartas Lenda já possuídas: continuam no Álbum, em decks e partidas; novos drops, loja e pedidos só sorteiam `beta`.
- `pve_bots.json`: bots atuais (históricos) trocam para os times reais na F1b-2; migração de `Player.pve_cleared` já prevista no PLAN-025.
- Conquistas/coleção que contam "todos os pros": passam a contar só os `beta` (texto e número do Manual regenerados).

## 7. Fases (cada uma pede aprovação própria)
- **R3a** marcador `circulation`/`level` + filtros no motor, API, Álbum, Loja, drops e pedidos + testes (sem dados novos).
- **R3b** `times_2026.json` + `build_catalog_real.py` + dados do TI 2026 (16 times) primeiro.
- **R3c** dados da Fechada e da Aberta; monograma de fallback na UI.
- **R4** ECON-r14 (recalibragem), depois F1b-2 (escada de 25 etapas).

## 8. Pendências abertas
- Foto: 40 baixadas em `research/circuitos/fotos/` (não versionadas); decidir se entram no repositório e licença de uso.
- 15 times da Aberta sem elenco (R0e); ficam fora até haver fonte.
- Nome exato de "Pro-player" para jogador que é reserva anônima.
