# `tools/pve_sim.py` volta a calibrar as 25 etapas (2026-12-03)

Feito pelo mesmo assistente. Nada nos bots, no motor ou no que está no ar mudou.

- `--calibrate` passa a exigir que a mediana de poder cresça de um circuito para o outro. Com as configurações atuais ele
  **roda até o fim** (antes parava na Regional): etapas 1–24 a ≤ 1 p.p. do alvo, etapa 25 em 44% (alvo 50%).
- Em relação aos bots publicados: 14 etapas com a mesma semente; 11–16 e 21–25 escolhem outra, também perto do alvo.
  **Não aplicado**: trocar bots no ar muda a dificuldade e o índice, sem ganho que justifique.
- `--jobs N` (paralelo) e `--search 11-15` (nível 1–20, completos 0–6, iniciais 0/2/4; só mostra, não grava).
- `--search` testado numa etapa com dois níveis; a grade inteira não foi rodada por ele. Motor 204 OK.
