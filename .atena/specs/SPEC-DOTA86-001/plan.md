# Plano de execução — SPEC-DOTA86-001 (M0)

1. Dados-semente: `data/seed/{heroes,items,pros,teams}.json` (40/48/30/6).
2. `engine/dota86/`: `rules.py` (constantes), `model.py`, `catalog.py` (carga + validação), `power.py` (PW), `match.py` (fases, push, log), `durability.py` (consumo + queima), `builders.py` (montagem aleatória e com critério).
3. Testes `unittest` em `tests/`: validação do catálogo, fórmula, sinergia, time, push/trono, determinismo, durabilidade, A5.
4. `tools/simulate.py`: lote de partidas → `.atena/evidence/M0-balance-rN.{json,md}`.
5. Ajustar `rules.py` até os critérios A1–A8 passarem ou ficarem documentados como pendentes, sem forçar números.

Comandos:

    python -B -m unittest discover -s tests -v
    python -B tools/simulate.py --matches 20000 --seed 86
