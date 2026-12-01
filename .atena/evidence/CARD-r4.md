---
id: CARD-r4
plan: PLAN-DOTA86-015 (aprovado em 2026-12-01; Q2 mudada pelo dono: cor e emblema originais dos times)
date: 2026-12-01
---

# CARD-r4: arte das cartas de pro e de time

## Resultado

| Tipo | Antes | Agora (chave `DOTA86_ART=official`) | Sem a chave (beta aberto) |
|---|---|---|---|
| Pro (60) | silhueta escura igual para todos + monograma | jogador genérico na camisa do time (cores originais), número da posição, logo do time no peito, herói de assinatura ao fundo | jogador na camisa do time, brasão gerado no peito, gradiente do atributo do herói |
| Time (12) | escudo cinza + monograma | logo original sobre a cor escura do time | brasão gerado nas duas cores originais + iniciais |

Nenhuma foto, avatar ou retrato de pro (K4 mantido para pro). Logos baixados para pasta fora do git, só PNG dos
hosts da Steam, atrás da mesma chave das imagens de herói e item.

## Verificação

- Navegador, conta nova, 1440 e 390 px, Coleção (abas Pros e Times) e guia vivo `#/biblia` (S, M e L nas 4
  raridades): 60/60 pros e 12/12 times com a arte nova, sem erro de console; chave ligada e desligada
  (`DOTA86_ART=procedural`, API reiniciada só para a conferência e devolvida para `official`).
- Corrigido na conferência: fundo do time saía cinza (o gradiente usava o tom neutro); cabeça do jogador sumia no
  fundo escuro (contorno na cor do time); iniciais do brasão no peito pretas sobre preto nos times preto e branco
  (Spirit, Tundra, iG) (agora na cor mais clara do time).
- Testes: motor 123 (fixture das cartas regenerada: ela inclui os times), `npm run test:cards` e `test:guide`,
  `vite build`; API com `CardArtTests` atualizado.

## Para o dono

- **Logos com patrocinador**: o logo que o OpenDota tem da **Aurora** traz **1XBET** (casa de apostas) num banner, e o
  da **OG** traz a marca da Red Bull. O da **EG** vem dentro de um banner escuro. Recomendação: trocar a Aurora pelo
  brasão gerado (só tirar o `art_key` dela) até achar um logo limpo; OG e EG podem ficar. **Aprovado e feito
  (2026-12-01)**: Aurora sem `art_key` (brasão gerado nas cores originais); 11 de 12 times com o logo.
- Edições históricas (NaVi TI1, Liquid TI7…) usam o logo atual da organização.
