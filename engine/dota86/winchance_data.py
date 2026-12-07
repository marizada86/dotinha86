"""Coeficientes da chance de vitória. Reescrito por `python -B tools/win_chance_fit.py --write`; não editar à mão."""
# calibrado em 2026-12-06: 6000 partidas de treino (seeds a partir de 1, times de bot e decks mistos), validadas em 3000 (a partir de 1000001)
# variáveis: towers, throne, kills, alive, gold, power
MODEL = {"coef": {'early': (0.0, 0.0, 0.0, 0.0, 0.722, 0.0), 'mid': (0.0, 1.2974, 0.0, 0.0478, 0.9178, 0.0), 'late': (0.0, 1.5201, 0.0, 0.9996, 0.3305, 6.8882)}}
