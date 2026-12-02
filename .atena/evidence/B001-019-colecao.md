# B001-019 — B-001 do PLAN-DOTA86-019: Coleção mais fácil (2026-12-01)

Execução do lote **B-001** (S-001 a S-004) da SPEC-DOTA86-016. Estado: **feito, sem commit** (aguarda autorização).

## O que mudou

| Etapa | Entrega | Arquivos |
|---|---|---|
| S-001 | Filtros **Dá para fundir**, **Repetidos** e **Travadas** (chips de Estado) e ordem **Dá para fundir primeiro** na Coleção; `fusionGroups`/`fusible` compartilhados com a Oficina | `web/src/album.js`, `web/src/pages/Collection.jsx` |
| S-002 | **Fundir em lote**: `services.fuse_batch` (valida tudo antes de cobrar, um só lançamento `fuse_batch` no Ledger, teto `economy.FUSE_BATCH_MAX = 20`), `POST /api/combat/fuse-batch`, botão "Fundir em lote" com confirmação na Oficina | `engine/dota86/economy.py`, `api/game/services.py`, `views.py`, `urls.py`, `web/src/pages/CombatShop.jsx` |
| S-003 | **Trava de segurança**: `Card.locked` (migração **0016**, só aditiva), `services.set_lock`, `POST /api/cards/lock`; `_owned(free=True)` recusa carta travada (vale para desmontar, fundir, lote e queimar); selo "travada" na carta e botões Travar/Destravar no detalhe | `api/game/models.py`, `migrations/0016_card_locked.py`, `services.py`, `views.py`, `web/src/Card.jsx`, `Collection.jsx`, `album.js` |
| S-004 | Manual: "O jogo em quatro passos", "Filtros da Coleção", "Fundir em lote" e "Travar" (Oficina) e dois termos no glossário; número novo `fuse_batch_max` no motor e no fixture | `engine/dota86/manual.py`, `web/src/guide/manual.js`, `tests/fixtures/manual_numbers.json` |

Conferência do G5: o **baú grátis** conta no `chests_bought`? Não: `source == "free"` só incrementa `free_chests_claimed`, então já fica fora do limite diário de compra (igual ao cartinha). O **desmontar** não tem teto por vez (a seleção é livre); fica como está, por decisão de manter a regra do Dota86.

## Critérios

| ID | Resultado |
|---|---|
| C1 (filtros e lote) | OK. Na conta de teste, "Dá para fundir" listou as 4 pilhas com par e deixou de fora a carta única e a travada; "Repetidos" listou as mesmas 4; o lote fundiu 5 pares (Axe ×4 = 2 pares) numa só chamada: Fragmentos 300 → 230 (= 4 × 10 + 30), um só lançamento `fuse_batch`. Testes: `test_fuse_batch_*` (4) |
| C2 (trava) | OK. Carta travada recusada em desmontar, fundir, lote e queimar (como carta queimada); o alvo de uma queima pode estar travado; trava de carta alheia recusada; destravar libera. Na tela a Yasha travada ficou fora da fusão e no filtro "Travadas". Testes: `test_locked_*`, `test_unlock_*`, `test_lock_*` (4) |
| T1 (testes) | Motor **136 OK**; API **159 OK** (`docker compose run --rm api python manage.py test game`); `makemigrations --check`: sem mudanças; `npm run test:manual`, `test:guide`, `test:cards`, `test:sandbox`, `test:trace` e `test:report` OK; build do front (`vite build`) OK com 77 módulos |

## O que não foi verificado

- Visual: a checagem no navegador foi por leitura do DOM (o painel estava oculto), **sem captura de tela**. Falta o dono ver os chips, os selos e o botão de lote, no desktop e no celular (360 px).
- Não há **ícone próprio de cadeado** (o sprite é da bíblia visual); a trava usa o ícone de escudo existente (`shield-ok`) com o texto "travada". Um cadeado dedicado pede revisão da bíblia visual.
- O Guia (G*) não ganhou tarefa nova para a trava nem para o lote; o manual cobre as duas.
- "Privacidade" (aba do cartinha) **não** entrou no Manual: o Dota86 ainda não tem perfil público (vem no B-005).

## Para commit (quando autorizado)

`engine/dota86/economy.py`, `engine/dota86/manual.py`, `tests/fixtures/manual_numbers.json`, `api/game/{models,services,views,urls,tests}.py`,
`api/game/migrations/0016_card_locked.py`, `web/src/{Card.jsx,album.js}`, `web/src/pages/{Collection,CombatShop}.jsx`,
`web/src/guide/manual.js`, `.atena/vault/canon/PLAN-DOTA86-019-adaptar-regras-cartinha.md`, `.atena/specs/SPEC-DOTA86-016/`,
`.atena/evidence/B001-019-colecao.md`. Os arquivos da instalação da Atena 0.5.0 (`AGENTS.md`, `CLAUDE.md`, `.atena/methodology/`,
`.atena/installation.json`, `.atena/state/`, `.atena/install-backups/`) são outra mudança e ficam de fora deste commit.
