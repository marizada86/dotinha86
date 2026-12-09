# PLAN-DOTA86-076 · Refazer o mapa da batalha com a área de high-ground · r1 (RASCUNHO)

Estende o PLAN-075 (barracas, ancient, high-ground) e o adendo E3 (farm e ondas no mapa). Pedido do dono (2026-12-09), com uma
imagem de referência de minimapa. Só tela, atrás de `COMBAT_V2`; nada aqui foi implementado. Estado: **aprovado (★ D1 a D8) e implementado em 2026-12-09; evidência em .atena/evidence/PLAN-076-mapa-highground.md**.

## 1. O que você pediu

Refazer o mapa do combate de modo que a **área do high-ground exista no desenho**: hoje o high-ground aparece só como um círculo
tracejado e a etiqueta "HG" em volta da luta. Você quer ver o terreno alto onde ficam barracas, ancient e trono.

**Como li a imagem:** é só referência de *composição* (rio na diagonal, três rotas, base elevada em cada canto, rampas de
acesso, mata e áreas de farm). Não vamos copiar a arte nem o nome de nada (bíblia §1.2: sem minimapa oficial). O mapa será
desenho próprio em SVG, com as cores e os tokens do Dotinha86.

## 2. O que existe hoje (conferido no código)

- [`BattleMap.jsx`](web/src/battle/BattleMap.jsx) desenha um quadrado de 600×600: rio diagonal, três linhas de rota, torres em
  fração da rota (T1 0,40 / T2 0,27 / T3 0,14), barraca em 0,075, duas torres do ancient e o trono em círculo no canto.
- Não há terreno alto: barraca, ancient e trono ficam no mesmo plano que a rota. O high-ground é um anel ao redor da luta
  (`f.high`, com `on` verdadeiro ou falso por lado).
- O motor **não tem posição**: a luta é desenhada no ponto médio entre as torres de pé da rota. Isso continua valendo.
- Mega creeps tiram o high-ground do ancient e a barraca dá a defesa ×0,75 enquanto há defensor vivo (já no replay).
- Toda a geometria (rotas, frações, posições do ancient) está solta no topo do componente, sem arquivo próprio.

## 3. Proposta

### 3.1 Geometria num arquivo só (M1)

Novo `web/src/battle/mapGeometry.js`, com tudo em coordenadas do `viewBox`:

| Peça | Conteúdo |
|---|---|
| `LOW` | o chão baixo: fundo, rio na diagonal, mata, "bolsões" de farm (só decoração) |
| `PLATEAU.A` e `.B` | polígono do terreno alto de cada base (cantos opostos, simétrico por rotação de 180°) |
| `RAMP[lane][side]` | uma rampa por rota e por lado, ligando o chão baixo ao alto; a T3 fica **antes** da rampa e a barraca **depois** |
| `PATHS`, `AT`, `RACKS_AT`, `ANC`, `BASE` | os valores de hoje, movidos para cá e ajustados para respeitar o polígono |
| `DECOR` | árvores, pedras e áreas de farm sem efeito de jogo |

`BattleMap`, `FarmCell` e os testes leem desse arquivo. O desenho muda sem tocar o motor nem o replay.

### 3.2 O terreno alto (M2)

- Cada base vira um **platô**: fundo mais claro que o chão, borda de penhasco (sombra e traço grosso) e três rampas
  desenhadas como cunhas. Dentro dele ficam as 3 barracas, as 2 torres do ancient e o trono, como no canon do plano 075.
- As rotas de cima e de baixo contornam o platô e entram por suas rampas; a do meio entra pela rampa da diagonal.
- Dois níveis bastam: chão e platô. O ancient ganha só um realce (degrau interno) para lembrar que o trono é o ponto mais alto.

### 3.3 Luta com altura (M2)

Hoje a luta é desenhada no meio entre as duas frentes. Com platô:

- Enquanto há torre de pé na rota, tudo continua como hoje (luta no chão baixo).
- Quando a luta é na barraca ou no ancient, os **atacantes ficam na base da rampa e os defensores no topo**, com a rampa entre eles.
  A vantagem do defensor passa a ser vista no desenho, sem número novo.

### 3.4 Estado do high-ground no próprio terreno (M3)

Substitui os círculos tracejados do `f.high`:

- **Platô com high-ground ativo:** borda acesa na cor do dono e etiqueta "HG" na rampa da luta.
- **Sem high-ground** (mega creep abriu o caminho, ou todos os defensores mortos): a rampa fica aberta (traço tracejado, etiqueta
  "sem HG") e o platô perde o brilho.
- Tiro das torres do ancient continua saindo das torres, agora de dentro do platô.
- As ondas de creeps (E3-c) sobem a rampa quando a rota fica sem barraca (mega perto da barraca é mais visível).

### 3.5 Acabamento e acessibilidade (M4)

- Leitura em 375 px (celular), contraste do platô e dos marcadores, `aria-label` do mapa descrevendo "luta na rampa de cima, com high-ground".
- Respeitar `prefers-reduced-motion` (sem pulsar a borda).
- Replay antigo (sem `high`, sem barracas) abre como hoje, no mapa novo sem platô aceso.

## 4. Lotes

| Lote | Entrega | Verificação |
|---|---|---|
| M1 | `mapGeometry.js` + `BattleMap` lendo dele, mapa visual igual ao de hoje | `check_battle.mjs` (geometria) e build; nenhum teste antigo muda |
| M2 | platôs, rampas, estruturas dentro do platô, luta com altura | teste de geometria + captura de tela no navegador |
| M3 | estado do high-ground no terreno, rampa aberta, ondas sobem a rampa | teste de timeline + captura de tela |
| M4 | acabamento, celular, acessibilidade, evidência | capturas em 375 px e desktop |

Testes novos de geometria (em `check_battle.mjs`): toda torre de rota fica fora do platô do dono; barraca, ancient e trono ficam
dentro; cada rota tem uma rampa por lado; nada sai do `viewBox`; os dois lados são simétricos por rotação.

## 5. Fora do escopo

- Posição real dos heróis (o motor continua sem coordenadas) e qualquer mudança de balanceamento.
- Arte rasterizada, assets do jogo oficial, Roshan e runas.
- Mudança de motor ou de replay (só se D8 pedir, e então só campo opcional).

## 6. Decisões

| # | Pergunta | ★ Recomendação | Alternativa |
|---|---|---|---|
| D1 | Estilo do mapa | ★ Desenho próprio em SVG, estilizado, só com a composição da imagem como referência | Pintar uma arte raster (precisa de pipeline de arte, mais pesado e fica fora do tema por token) |
| D2 | Simetria | ★ Rotação de 180° (você embaixo à esquerda, como hoje) | Espelhado na diagonal |
| D3 | Onde fica o high-ground | ★ Um platô por base, com barracas, ancient e trono dentro | Um platô pequeno só para as barracas, e o ancient separado |
| D4 | Luta com altura | ★ Atacante na base da rampa e defensor no topo quando a luta é na barraca ou no ancient | Manter a luta sempre no ponto médio e só acender o platô |
| D5 | Indicador de high-ground | ★ Borda acesa e etiqueta na rampa, no lugar dos círculos | Manter os círculos e acrescentar o platô |
| D6 | Decoração | ★ Rio, mata e bolsões de farm, sem efeito de jogo | Mapa limpo, só rotas e platôs |
| D7 | Geometria | ★ Arquivo único `mapGeometry.js` | Continuar dentro do componente |
| D8 | Escopo | ★ Só front; se o replay não trouxer qual estrutura está sendo atacada, acrescento um campo opcional `kind` em `high` | Também levar posição ao motor (descartado: muda o motor sem ganho) |

## 7. Riscos e pendências

- O desenho precisa do seu olho: a validação visual só vem do playtest, e eu confiro por captura de tela, não por teste.
- Rampas e platô ocupam espaço: se o mapa ficar apertado, o platô encolhe em vez de espremer as rotas.
- Sem commit, push ou dependência nova. Qualquer commit só com a sua autorização.
