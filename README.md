# Dota86

Jogo colecionável de combate do Marizverso, irmão do CS86: o CS86 simula, o Dota86 compara ("super trunfo" em 3 fases).

**Estado (2026-12-02):** jogo web jogável: coleção, baús e loja, Forja, Oficina, decks, Modo Carreira (PvE), Ranked (PvP assíncrono), conquistas, pedidos, Guia e conta Marizverso; catálogo com 25 times e 125 pro-players. No ar em dota86-dev.marizverso.com está o pacote `bce42e6b7dc0` ([DEV-r5](.atena/evidence/DEV-r5.md)); o que veio depois (patch 2026-12-02.3: menu, Oficina, Loja, Conquistas e Melhorias; pacote `30cc81c6a6df`, [DEV-r7](.atena/evidence/DEV-r7.md)) espera a publicação junto do plano do site. A partida por lutas está ligada na `main` e não vai ao ar antes do B-008 (recalibração). Roteiro: [PLAN-DOTA86-032](.atena/vault/canon/PLAN-DOTA86-032-menu-pendencias-e-roteiro.md). Estado detalhado e pendências: [.atena/HANDOFF.md](.atena/HANDOFF.md). Há um `origin` privado no GitHub; push só com autorização.

- [Plano aprovado](.atena/vault/canon/PLAN-DOTA86-001.md)
- [Spec M0](.atena/specs/SPEC-DOTA86-001/spec.md) · [plano de execução](.atena/specs/SPEC-DOTA86-001/plan.md)
- [Plano do farm](.atena/vault/canon/PLAN-DOTA86-002-farm.md) · [spec do farm](.atena/specs/SPEC-DOTA86-002/spec.md)
- [Plano de moedas e raridade](.atena/vault/canon/PLAN-DOTA86-003-economia-raridade.md) · [spec](.atena/specs/SPEC-DOTA86-003/spec.md)
- [Relatório do motor r5](.atena/evidence/M0-balance-r5.md) (r1–r4 mantidos) · [Relatório de economia r1](.atena/evidence/ECON-r1.md)
- [Plano de conta e Marizetes](.atena/vault/canon/PLAN-DOTA86-004-conta-marizetes.md) · [spec M1.5](.atena/specs/SPEC-DOTA86-006/spec.md) · [Plano da Forja](.atena/vault/canon/PLAN-DOTA86-005-forja.md) · [Economia r2](.atena/evidence/ECON-r2.md)
- [Spec do M1](.atena/specs/SPEC-DOTA86-004/spec.md) · [spec do circuito PvE (M1.3)](.atena/specs/SPEC-DOTA86-005/spec.md) · [Relatório do circuito r1](.atena/evidence/PVE-r1.md)

## Rodar o site local (M1, em construção)

Requer Docker Desktop.

    docker compose up -d                                   # db + api + web
    # front: http://127.0.0.1:5173  ·  admin: http://127.0.0.1:8000/admin
    docker compose run --rm api python manage.py test game  # testes da API
    docker compose down                                    # parar (os dados ficam no volume dbdata)

Login de desenvolvimento só funciona com DEBUG. Conta Marizverso e Marizetes (OIDC + carteira, padrão da Ruth) ficam
desligadas até o central entregar o cliente e a carteira do Dota86: copie `.env.central.example` para `.env.central`,
preencha e suba com `docker compose --profile central up -d` (inclui o `worker` de entrega). Spec: SPEC-DOTA86-006.

Se `docker compose build` falhar com "failed to execute bake", gere a imagem com `docker build -t dota86-api api`.

## Estrutura

- `data/seed/`: catálogo beta de 208 cartas (60 heróis, 60 itens completos + 16 iniciais, 60 pros, 12 times). Fonte de verdade; gerado por `tools/catalog_beta.py` a partir do OpenDota e revisado à mão.
- `engine/dota86/`: motor em Python puro. Constantes de balanceamento só em `rules.py`.
- `tools/simulate.py`: simulação em lote e relatório.
- `tools/calibrate.py`: sugere ou aplica (`--apply`) a escala das curvas de herói.
- `engine/dota86/economy.py` + `tools/economy_sim.py`: parâmetros e simulação da economia (Pontos, Fragmentos, baús, fusão, reparo).
- `engine/dota86/pve.py` + `data/seed/pve_bots.json` + `tools/pve_sim.py`: circuito PvE em escada (4 circuitos × 5 etapas), coleção inicial, "Preencher com a coleção" e a calibração dos bots.
- `engine/dota86/strength.py` + `snapshot.py` + `tools/pvp_sim.py`: PvP (M2): índice de força, busca de oponente, ranking, deck de defesa congelado e a medição do matchmaking.
- `tests/`: testes `unittest` do motor, do circuito PvE e do PvP.
- `api/`: Django (app `game`: modelos, serviços, API JSON, testes). `web/`: React + Vite.
- `docker-compose.yml`: ambiente local.

## Comandos

    python -B -m unittest discover -s tests -v
    python -B tools/simulate.py --matches 20000 --seed 86          # só imprime
    python -B tools/simulate.py --matches 20000 --seed 86 --rev 6  # grava .atena/evidence/M0-balance-r6.*
    python -B tools/economy_sim.py --players 100 --days 180         # economia (E2–E5); --rev N grava ECON-rN; --no-forge compara
    python -B tools/calibrate.py --iterations 4                   # só sugere; --apply reescreve heroes.json
    python -B tools/pve_sim.py                                      # circuito PvE: critérios P1–P4; --rev N grava PVE-rN
    python -B tools/pve_sim.py --calibrate --apply                  # recalibra os bots (~4 min; reescreve pve_bots.json)
    python -B tools/pvp_sim.py                                      # matchmaking do PvP (MM1–MM6; ~20 min); --rev N grava PVP-rN
