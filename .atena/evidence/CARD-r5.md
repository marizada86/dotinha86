---
id: CARD-r5
plan: PLAN-DOTA86-015 §8 (foto original dos pros só em testes, decisão do dono em 2026-12-01)
date: 2026-12-01
---

# CARD-r5: foto original dos pros

## Resultado

- `python -B tools/art_fetch.py`: heróis 60/60, itens 76/76, times 9/9, **fotos de pro 56/56** (60 cartas; Yatoro,
  Saksa, skiter e Mira aparecem em duas edições), faltando 0. 3,4 MB, fora do git (`.gitignore`).
- Páginas da Liquipedia conferidas pelo nome real; corrigidas à mão no seed: MinD_ContRoL → "MinD ContRoL",
  Fear → "Fear (Clinton Loomis)" (o título sem desambiguação é uma mecânica do jogo), zai → "Zai", Maladych → "Malady",
  UNiVeRsE → "Universe", Ws` → "Ws".
- Enquadramento: as fotos variam (retrato de estúdio, foto de palco, close); o rosto fica de 12% a 48% da altura.
  `photo_focus` por foto, conferido numa folha de contato com as 56.

## Verificação

- Navegador (Edge, 1440 e 390 px), Coleção, aba Pros: 60/60 cartas com foto carregada, 0 jogadores genéricos
  (a 1440 px as de baixo carregam sob demanda ao rolar). Guia vivo `#/biblia`: amostra do XBOCT nas 4 raridades.
- Console: só os 401 da checagem de sessão antes do login.
- Testes: motor 126, `npm run test:cards` e `test:guide`, `vite build`, API (`CardArtTests`: pros agora têm `art_key`).

## Para o dono

- **Patrocinadores de apostas nas camisas**: várias fotos mostram casas de apostas, como no logo da Aurora:
  **1XBET** (Mira, TORONTOTOKYO, Mikoto), **BetBoom** (Yatoro, Collapse, Larl, Miposhka, rue) e **1win** (33).
  Em teste fechado não muda nada; no lançamento aberto as fotos saem de qualquer forma.
- Edições históricas usam a foto atual do jogador (ex.: Puppey com a camisa da PARIVISION na carta da NaVi TI1).
