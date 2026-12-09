# Lote visual para teste na main · r1

Rascunho para o snapshot `d82dcac` e a atualização `2026-12-08.4`. Referência de linguagem visual na [bíblia visual vigente](../../.atena/vault/canon/VISUAL-DOTA86-001-biblia-visual.md). Referência funcional na [evidência da atualização](../../.atena/evidence/LOTE-A-074.md).

| Peça | Uso | Encaixe |
| --- | --- | --- |
| Mesa tática | Cabeçalho de Preparar desafio | Junto ao título, sem sobrepor cartas |
| Escudo da defesa | Cabeçalho de Sua defesa na Ranked | Mesmo painel dos controles existentes |
| Insígnia de vitória | Janela de resultado | Ao lado do título textual |
| Insígnia de derrota | Janela de resultado | Mesmo tamanho e posição da vitória |

Ilustrações originais de objetos estáticos, com carvão, metal gasto e acentos semânticos. Identidade de personagens não se aplica. Âncora central, recorte alfa, WebP de 96 e 192 px, orçamento de 30 KiB para cada versão de alta densidade. A arte é decorativa. O teste confere carregamento, rótulos, foco e ações em celular e desktop. Baixar a main e testar a compilação no workspace são as etapas autorizadas neste pedido.


## Geração e proveniência

Modo integrado ImageGen, uma geração por peça, com fundo transparente. Os masters PNG estão em `art/raw/LOTE-MAIN-VISUAL-r1/`. Os exports WebP mantêm o alfa e incluem 1× e 2×. São ilustrações originais de objetos, sem insígnias de jogos existentes.

| Master PNG | SHA-256 |
| --- | --- |
| mesa-tatica.png | `60216dc1a12d3caa7edadb299418015c4162474aaf9ef3484e21363623d76908` |
| escudo-defesa.png | `fa2c1a708748c5e54e4481eea115f181dfc184fe79e2446dd29cb9008ca2039c` |
| insignia-vitoria.png | `6f89d925b47346746b3743f7b83a6aead0775e0afaf848251aced3ee8569be5e` |
| insignia-derrota.png | `bfe5049041dcd17f8025b120f2b0d6b149b12fd5d6c7ec7ca85c3916e7d80f6e` |

Prefixo comum de cada prompt:

> Use case: stylized-concept. Asset: standalone game UI cutout.

### mesa-tatica

> Original strategy-room prop for a dark medieval fantasy card manager. An overhead three-quarter view of a small slate command table with three broad engraved lanes and five chunky bronze formation markers, one understated amber marker. Readable silhouette, compact oval-ish form, no loose peripherals. Slight warm side lighting; base and extremities softly fade to real alpha. The overall motif is a carved playing stone with meaning at thumbnail scale.

### escudo-defesa

> Original dark medieval fantasy defense prop for a card manager, a broad dark forged-iron kite shield resting against a single low stone plinth. One simple inlaid dark-teal lozenge centered on the shield; bronze side rivets, believable worn alloy. Three-quarter slight top view, compact sculptural silhouette. The lowest shadow softly fades to real alpha. Keep it plainly a shield, with restrained highlights.

### insignia-vitoria

> Original victory relief carved out of dark gray slate, octagonal compact face, a wide vertical bronze tower with one clean leaf on each side, a subtle muted olive-green inset and a narrow warm rim. Game result dialog prop, readable at 60px. Square crop and centered near-straight-on angle, sculptural low relief, moderate contrast, slightly weathered. The stone has beveled edges and a very soft shadow that vanishes into real alpha.

### insignia-derrota

> Original defeat relief carved out of dark gray slate, compact octagonal face with a single strong diagonal fracture and a fallen bronze tower rendered as a broad simple silhouette, one subdued deep brick-red accent inside the crack. Game result dialog prop, readable at 60px. Square crop and centered near-straight-on angle, sculptural low relief, moderate contrast, slightly weathered. The stone has beveled edges and a very soft shadow that vanishes into real alpha.

Sufixo comum:

> Hand-painted physically based 3D still life, dark fantasy, grounded craft, weathered basalt and metal. Centered with comfortable fully transparent margin on all sides, no panel or background, no checkerboard pixels, no writing, no numbers, no watermark, no existing game symbols. One isolated asset.

