// Arte própria do Dota86 (PLAN-DOTA86-018, PLAN-DOTA86-022 A2): ilustrações e efeitos em web/public/art/own/.
// Peça = nome sem extensão e sem "@2x". Todas têm par 1x/2x (conferido por tools/art_own_manifest.py).
// Efeitos são cinza sobre preto: o CSS os tinge com o token de raridade (mix-blend-mode: screen).
// Ícone de interface de 20 px continua SVG (bíblia §5); isto aqui é para ilustração grande.

export const OWN_DIR = "/art/own";

export const OWN = {
  chest: { closed: "abertura/BAU-BASE-fechado", ajar: "abertura/BAU-BASE-entreaberto-r2", open: "abertura/BAU-BASE-aberto" },
  chestThemes: {
    pros: "baus-tematicos-r2/pros",
    heroes: "baus-tematicos-r2/heroes",
    items: "baus-tematicos-r2/items",
    position: "baus-tematicos-r2/position",
  },
  wheelRim: "baus-tematicos-r2/wheel-rim",
  fx: {
    sparksCommon: "efeitos/FX-FAISCAS-ABERTURA-comum",
    sparksBig: "efeitos/FX-FAISCAS-ABERTURA-maior-raridade",
    rays: "efeitos/FX-RAIOS-ABERTURA-03",
    dust: "efeitos/FX-POEIRA-ABERTURA-03",
    light: "efeitos/FX-LUZ-ABERTURA",            // atlas 5 × 4, 17 quadros úteis
  },
  // variantes aprovadas para teste (B-003); a escolhida vira a padrão em PLAN-022 Q2
  pack: { envelope: "objetos/PACOTE-BASE-01", case: "objetos/PACOTE-BASE-02" },
  coin: { disc: "objetos/MOEDA-BASE-01", token: "objetos/MOEDA-BASE-02" },
  crystal: { prism: "objetos/CRISTAL-BASE-01", raw: "objetos/CRISTAL-BASE-02" },
  corner: { stone: "objetos/VINHETA-BASE-01", iron: "objetos/VINHETA-BASE-02" },
  scene: { altar: "cenarios/CENA-ALTAR-01", entrance: "cenarios/CENA-ENTRADA-01" },
  battle: {
    tactics: "lote-main/mesa-tatica",
    defense: "lote-main/escudo-defesa",
    victory: "lote-main/insignia-vitoria",
    defeat: "lote-main/insignia-derrota",
  },
  collection: {
    emptyRoster: "lote-loja-elenco-trocas/elenco-vazio",
    emptyShowcase: "lote-loja-elenco-trocas/vitrine-trocas",
  },
  journey: {
    starterChest: "carreira/bau-pacote-inicial-r2",
    firstDeck: "carreira/cartas-primeiro-deck-r2",
    display: "colecao/expositor-vazio",
    anvil: "colecao/bigorna-fria",
    cardBack: "colecao/verso-pedra",
  },
};

// Atlas da luz de abertura: grade e cadência do MANIFEST (17 quadros, 25 quadros por segundo, uma vez).
export const LIGHT_ATLAS = { cols: 5, rows: 4, frames: 17, fps: 25 };
// Sequência do baú (ms): entreaberto, início do atlas de luz e apresentação das cartas.
export const CHEST_TIMELINE = { ajar: 3200, lightStart: 4300, open: 5000 };

export const ownUrl = (name, scale = 1) => `${OWN_DIR}/${name}${scale === 2 ? "@2x" : ""}.webp`;
/** Atributos de <img> com 1x e 2x. */
export const ownSet = (name) => ({ src: ownUrl(name), srcSet: `${ownUrl(name)} 1x, ${ownUrl(name, 2)} 2x` });

/** Posição (em %) do quadro `i` num atlas de `cols` × `rows` com background-size `cols*100%` × `rows*100%`. */
export function atlasPosition(i, { cols, rows } = LIGHT_ATLAS) {
  const col = i % cols, row = Math.floor(i / cols);
  return `${cols > 1 ? (col / (cols - 1)) * 100 : 0}% ${rows > 1 ? (row / (rows - 1)) * 100 : 0}%`;
}

export const reducedMotion = () => typeof window !== "undefined" && !!window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

/** Carrega antes as peças da abertura (chamar ao entrar na Loja: ≈ 460 KB, só em 1x ou 2x conforme a tela). */
export function preloadOpening() {
  const dpr = typeof window !== "undefined" && window.devicePixelRatio > 1.25 ? 2 : 1;
  const names = [...Object.values(OWN.chest), OWN.fx.light, OWN.fx.rays, OWN.fx.sparksCommon, OWN.fx.sparksBig, OWN.fx.dust];
  for (const n of names) { const im = new Image(); im.decoding = "async"; im.src = ownUrl(n, dpr); }
}
