# Dota86

Jogo colecionável de combate do Marizverso, irmão do CS86: o CS86 simula, o Dota86 compara ("super trunfo" em 3 fases).

**Estado (2026-11-30):** planos 001 (jogo), 002 (farm) e 003 (moedas e raridade) aprovados. Motor offline completo (fases, push, farm, lojas, ordem de build, raridade com potencial, variação com seed) e simulador de economia calibrado. Evidências: [motor r5](.atena/evidence/M0-balance-r5.md) e [economia r1](.atena/evidence/ECON-r1.md), todos os critérios passam. Sem site, banco, VPS, dependências, commits ou publicação.

- [Plano aprovado](.atena/vault/canon/PLAN-DOTA86-001.md)
- [Spec M0](.atena/specs/SPEC-DOTA86-001/spec.md) · [plano de execução](.atena/specs/SPEC-DOTA86-001/plan.md)
- [Plano do farm](.atena/vault/canon/PLAN-DOTA86-002-farm.md) · [spec do farm](.atena/specs/SPEC-DOTA86-002/spec.md)
- [Plano de moedas e raridade](.atena/vault/canon/PLAN-DOTA86-003-economia-raridade.md) · [spec](.atena/specs/SPEC-DOTA86-003/spec.md)
- [Relatório do motor r5](.atena/evidence/M0-balance-r5.md) (r1–r4 mantidos) · [Relatório de economia r1](.atena/evidence/ECON-r1.md)

## Rodar o site local (M1, em construção)

Requer Docker Desktop.

    docker compose up -d                                   # db + api + web
    # front: http://127.0.0.1:5173  ·  admin: http://127.0.0.1:8000/admin
    docker compose run --rm api python manage.py test game  # testes da API
    docker compose down                                    # parar (os dados ficam no volume dbdata)

Login de desenvolvimento só funciona com DEBUG; a conta Marizverso entra depois.

## Estrutura

- `data/seed/`: pool de testes de 140 cartas (40 heróis, 48 itens completos + 16 iniciais, 30 pros, 6 times). Fonte de verdade; editar à mão.
- `engine/dota86/`: motor em Python puro. Constantes de balanceamento só em `rules.py`.
- `tools/simulate.py`: simulação em lote e relatório.
- `tools/calibrate.py`: sugere ou aplica (`--apply`) a escala das curvas de herói.
- `engine/dota86/economy.py` + `tools/economy_sim.py`: parâmetros e simulação da economia (Pontos, Fragmentos, baús, fusão, reparo).
- `tests/`: testes `unittest` do motor.
- `api/`: Django (app `game`: modelos, serviços, API JSON, testes). `web/`: React + Vite.
- `docker-compose.yml`: ambiente local.

## Comandos

    python -B -m unittest discover -s tests -v
    python -B tools/simulate.py --matches 20000 --seed 86          # só imprime
    python -B tools/simulate.py --matches 20000 --seed 86 --rev 6  # grava .atena/evidence/M0-balance-r6.*
    python -B tools/economy_sim.py --players 100 --days 180         # economia; --rev N grava ECON-rN
    python -B tools/calibrate.py --iterations 4                   # só sugere; --apply reescreve heroes.json
