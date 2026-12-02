# B002-019 — B-002 do PLAN-DOTA86-019: Sorte acumulada (2026-12-01)

Execução do lote **B-002** (S-005 a S-007) da SPEC-DOTA86-016. Estado: **feito, sem commit** (aguarda autorização).
Números da economia: [ECON-r8](ECON-r8.md).

## O que mudou

| Etapa | Entrega | Arquivos |
|---|---|---|
| S-005 | Motor: `economy.PITY` (40 e 150), `PITY_ENABLED`, `pity_apply` (puro, só a 1ª carta, nunca rebaixa; Lendária devida tem prioridade e zera os dois contadores). API: `Player.pity_epic`/`pity_legendary` (migração **0017**, só aditiva), `services._pity` aplicado em `_draw_chest` (baú comum e grátis, e o baú de recompensa do circuito) e no baú temático; o lançamento do baú ganha `pity` quando a garantia entra; `GET /api/me` traz `pity` | `engine/dota86/economy.py`, `api/game/models.py`, `migrations/0017_player_pity.py`, `services.py`, `views.py` |
| S-006 | Simulador: sorte acumulada em `economy_sim.py` (baús comum e temático; pacote inicial fora), `--pity 40,150` ou `--pity off`, maior sequência sem Épica+/Lendária, E8a e E8c e uma medição por Monte Carlo das cartas por Épica+/Lendária; evidência **ECON-r8** | `tools/economy_sim.py`, `.atena/evidence/ECON-r8.{md,json}` |
| S-007 | Loja: linha "Sorte acumulada" com as cartas que faltam; Manual: seção "Sorte acumulada" em Moedas e lojas e termo no glossário; número novo `pity.epic`/`pity.legendary` no motor e no fixture | `web/src/pages/Shop.jsx`, `web/src/guide/manual.js`, `engine/dota86/manual.py`, `tests/fixtures/manual_numbers.json` |

## Decisões de implementação (dentro da D2 aprovada)

- A garantia **não rebaixa**: se a 1ª carta do baú já saiu Épica (ou melhor) no sorteio normal, ela cumpre a garantia.
- Lendária devida vale também como Épica (zera os dois contadores); Épica devida não zera o da Lendária.
- O **pacote inicial** não conta e não recebe garantia (é o tutorial, com piso próprio); **carta avulsa** e **Forja** também não.
- Os baús de recompensa do circuito PvE usam o mesmo sorteio e contam; o lançamento desses baús não recebe a anotação `pity`
  (o pagamento é lançado depois do sorteio).
- A garantia vale em qualquer tipo de baú, inclusive o temático (G4).

## Critérios

| ID | Resultado |
|---|---|
| E8a (teto) | **PASS**: maior sequência de cartas de baú sem Épica+ **46** e sem Lendária **156** (teto = limite + 6); sem a garantia eram 136 e 914 |
| E8b (só na 1ª carta) | **PASS** nos testes: `tests/test_pity.py` (8, inclui 60 000 baús de 7 e de 5 cartas) e `PityTests` (7) |
| E8c (E2–E6) | **PASS**: E2 51,0 · E3 1,545 · E4 16,4/22/20 · E5 0,664 → 0,718 (+0,054) · E6 −13,7% e +3,0% |
| T1 (testes) | Motor **144 OK** (era 136); API **166 OK** (era 159); `makemigrations --check` sem mudanças; `npm run test:manual` e `test:guide` OK; `vite build` OK (77 módulos) |

Navegador (conta de teste, já apagada): com o contador da Épica no limite, a Loja mostrou "garantida na 1ª carta do próximo
baú" e "faltam 130 cartas" para a Lendária; ao comprar um baú, a 1ª carta saiu Épica e os contadores foram para 1 e 27.

## Pontos de atenção

- **E5 ficou perto do piso**: o ganho da Forja foi de +0,055 (ECON-r7) para **+0,054**; o piso é +0,05. A garantia desloca
  um pouco as raridades altas para antes e o E5 mede itens utilizáveis no dia 7. Se o B-003 ou o B-004 mexerem na economia,
  reconferir o E5.
- Um jogador gratuito ativo usa em média **22 garantias em 180 dias** (a maioria da Lendária). É a medida do quanto a garantia
  "trabalha"; o VIP usa 38 porque abre mais baús.
- **40/150 são valores iniciais**; a calibração fina depende do playtest M1.4.
- Visual: a linha da Loja foi conferida por leitura do DOM, **sem captura de tela**; falta o dono ver no desktop e no celular.
- O Guia (tarefas) não ganhou passo novo para a sorte acumulada; o Manual cobre.

## Para commit (quando autorizado)

`engine/dota86/{economy,manual}.py`, `tests/test_pity.py`, `tests/fixtures/manual_numbers.json`,
`api/game/{models,services,views,tests}.py`, `api/game/migrations/0017_player_pity.py`, `tools/economy_sim.py`,
`web/src/pages/Shop.jsx`, `web/src/guide/manual.js`, `.atena/evidence/{ECON-r8.md,ECON-r8.json,B002-019-sorte-acumulada.md}`,
`.atena/specs/SPEC-DOTA86-016/`, `.atena/HANDOFF.md`. O B-001 (evidência `B001-019-colecao`) ainda está sem commit e
mexe em `services.py`, `views.py`, `tests.py`, `models.py` e `manual.*`; como os dois lotes tocam os mesmos arquivos,
o mais simples é **um commit só** para B-001 e B-002 (ou separar por `git add -p`).
