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

## Revisão das cartas (2026-12-01, pedido do dono: "algumas imagens um pouco quebradas")

Mosaico das 208 cartas da Coleção (Edge, 1440 px, DPR 1 e 2): todas as 207 imagens carregam, nenhuma falha.
O que estava estranho e o que foi feito:

- **Rosto cortado em cima** (33, DM, Mira, Miposhka): o `photo_focus` virava `object-position` direto, e o corte
  mudava com o formato da foto e o tamanho da carta. Agora `CardArt` calcula o corte ao carregar a foto, pondo o
  rosto a 42% da altura da faixa (sem sair da foto). Conferido de novo no mosaico dos 60 pros.
- **Edição sobre foto clara** (Larl, rue, Collapse): sombra no texto da edição quando a arte é foto.
- **Não mexido**: ícones de item têm 88 × 64 px na fonte (ficam um pouco suaves em tela 2×; o CDN não tem maior);
  a imagem da Drow Ranger no CDN é 128 × 72 (as outras 59 são 256 × 144; a versão `crops/` maior tem outro
  enquadramento).
- **Linha de assinatura quebrada** (apontada pelo dono na carta do Ferrari_430): "assinatura +15%" e as 3 siglas não
  cabiam em ~163 px e a 3ª sigla descia de linha, em todas as 7 cartas de pro com a faixa. Agora é uma linha só
  (espaço entre siglas de 4 para 3 px, sem quebra; se faltar espaço, o rótulo encolhe com reticências e as siglas
  ficam inteiras). Conferido: 7/7 numa linha, rótulo inteiro a 1440 px.
- **Foto da lendária por cima da moldura** (apontada pelo dono): a faixa de arte ia até 4 px da borda e o filete
  dourado interno da lendária fica entre 4 e 5 px, então a arte cobria o filete (visível com foto clara). Nas
  lendárias a arte agora para a 5 px (M) e 5 px (L, margem −9 com padding 14): o filete aparece inteiro dos dois lados.
