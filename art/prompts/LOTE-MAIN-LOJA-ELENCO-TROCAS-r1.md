# Lote visual da main · Loja, Elenco e Trocas · r1

Referência de base `d82dcac`. Lote local de teste, em rascunho, com a [bíblia visual](../../.atena/vault/canon/VISUAL-DOTA86-001-biblia-visual.md) como referência e a [atualização 2026-12-08.4](../../.atena/evidence/LOTE-A-074.md) como contexto. Arte original de objetos estáticos, sem identidade de personagens aplicável. O Baú de Itens terá aplicação no tema selecionado. Elenco e Vitrine terão aplicação apenas no estado vazio correspondente. Render de 56–64 CSS px com alfa e WebP de 96/192 px, até 30 KiB por peça em 2×. As imagens ficam junto do texto ou dentro da área de estado vazio, sem cobrir cartas e controles.


## Produção e origem

Modo integrado ImageGen, um master PNG por peça. Os masters estão em `art/raw/LOTE-MAIN-LOJA-ELENCO-TROCAS-r1/`.

| Master | SHA-256 |
| --- | --- |
| bau-itens.png | `34d8e8e6acff735c3057aa38affd79bc2a4cbac15c86306bc9bb2de9a9cca4ac` |
| elenco-vazio.png | `2c5a61ab3f9725549b878fb1745db99fc47345ce8aea6c292d392a1a89a0e093` |
| vitrine-trocas.png | `4540bfe811cd390375e3db66e26b30e49ae22f368041d66e7f3d9e3b018b5bed` |

Cada prompt começa com este prefixo.

> Use case: stylized-concept. Decorative cutout for the Dotinha86 UI, a fantasy card manager.

### bau-itens

> A compact closed basalt and gunmetal equipment chest, recognizable at 54 pixels, on a transparent background. Broad bronze hasp with a simple embossed crossed tool motif, consisting of a small hammer and spanner silhouette, shallow fitted bands like a field armourer's strongbox, a modest warm copper edge light. Front three-quarter view from slightly above. Single object, low horizontal profile, original dark fantasy game prop. No glowing gems, no coins, no premium currency marks.

### elenco-vazio

> Single original dark-fantasy card manager prop: a low, carved basalt roster stand, a small portrait rack with three broad recessed empty slots side by side and a restrained deep-bronze rim. Each empty slot is simply black inset slate, no person, no letters, no game emblems. Frontal three-quarter view, strong coherent silhouette, at thumbnail size. The short support and very soft contact shadow vanish into genuine transparency.

### vitrine-trocas

> Single original dark-fantasy prop for an empty card trading display: a small low open-front brass merchant display cabinet with two empty flat shelves and a rolled dark-green fabric skirt along its lowest edge. Wide coherent silhouette, a distinct gently arched outer shape, faint warm edge highlights, weathered dark stone base. No cards, coins, characters, storefront background, pricing, words or trade symbols. Three-quarter frontal view.

Cada prompt termina com este sufixo.

> Render as painterly physically grounded 3D game inventory art, dark graphite slate, antique brass, lightly worn textures, legible silhouette and real alpha. Keep all sides well within frame, centered, transparent margins, contact shadows fading all the way to zero opacity. No floor or backdrop, no image of a UI, no checkerboard, no text or logos, no affiliated game marks.

