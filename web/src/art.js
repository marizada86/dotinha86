// Resolvedor único da arte da carta (PLAN-DOTA86-009 §3.4, bíblia §6.6).
// Procedural sempre; com a chave DOTA86_ART=official (cat.art) e o arquivo listado no manifesto, herói e item
// ganham a imagem oficial (C3). Pro e time nunca têm imagem (K4).
// O Card nunca monta URL nem escolhe fonte sozinho: pergunta aqui.

export const ATTR_TONE = { str: "var(--forca)", agi: "var(--agilidade)", int: "var(--inteligencia)", uni: "var(--texto-2)" };

// FNV-1a 32 bits: mesmo id → mesma arte em qualquer tela.
export function hashId(s) {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

// Gerador determinístico (mulberry32).
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function monogram(name) {
  const words = (name ?? "?").replace(/[^\p{L}\p{N}\s-]/gu, "").split(/[\s-]+/).filter(Boolean);
  if (words.length >= 2) return (words[0][0] + words[1][0]).toUpperCase();
  const w = words[0] ?? "?";
  return (w.length > 1 ? w[0] + w[1] : w[0]).toUpperCase();
}

// Atributo do herói ou categoria do item, normalizado (o catálogo usa "uni" no herói e "universal" no item).
export function attrOf(cat, card) {
  const def = cat[card.kind]?.[card.card_id];
  if (!def) return null;
  const a = card.kind === "hero" ? def.attr : card.kind === "item" ? def.category : null;
  return a === "universal" ? "uni" : a;
}

export const OFFICIAL_NOTICE = "Imagens de heróis e itens © Valve Corporation.";
const ART_DIR = { hero: "heroes", item: "items" };

/** Manifesto das imagens baixadas por tools/art_fetch.py; null se não existir (a carta cai na procedural). */
export async function loadArtManifest() {
  try {
    const r = await fetch("/art/official/art_manifest.json", { cache: "no-cache" });
    if (!r.ok) return null;
    const m = await r.json();
    return { hero: new Set(m.heroes ?? []), item: new Set(m.items ?? []) };
  } catch {
    return null;
  }
}

function officialImage(cat, card, def) {
  if (cat.art !== "official" || !ART_DIR[card.kind] || !def?.art_key) return null;
  if (!cat.artManifest?.[card.kind]?.has(def.art_key)) return null;
  return { src: `/art/official/${ART_DIR[card.kind]}/${def.art_key}.png`, fit: card.kind === "hero" ? "cover" : "icon" };
}

/** Arte da carta: { kind, seed, monogram, tone, motif, edition, image }. `image` só com a chave ligada. */
export function artFor(cat, card) {
  const def = cat[card.kind]?.[card.card_id];
  const name = def?.name ?? card.card_id;
  const attr = attrOf(cat, card);
  let edition = null;
  if (card.kind === "team") edition = def?.edition ?? null;
  if (card.kind === "pro") edition = cat.team?.[def?.team]?.edition ?? null;
  const image = officialImage(cat, card, def);
  return {
    kind: image ? "image" : "procedural",
    image,
    seed: hashId(`${card.kind}:${card.card_id}`),
    monogram: monogram(name),
    tone: attr ? ATTR_TONE[attr] : "var(--texto-2)",
    motif: card.kind === "pro" ? "silhouette" : card.kind === "team" ? "crest" : "stone",
    edition,
  };
}
