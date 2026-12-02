// Resolvedor único da arte da carta (PLAN-DOTA86-009 §3.4, bíblia §6.6).
// Procedural sempre; com a chave DOTA86_ART=official (cat.art) e o arquivo listado no manifesto, herói e item
// ganham a imagem oficial (C3) e o time ganha o logo original (PLAN-DOTA86-015). Pro: foto original do jogador
// enquanto o jogo estiver em testes (decisão do dono, 2026-12-01; baixada por art_fetch, fora do git); sem a chave
// ou sem a foto, jogador genérico na camisa do time, com o herói de assinatura ao fundo.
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

export const OFFICIAL_NOTICE = "Imagens de heróis, itens e medalhas de patente © Valve Corporation. Logos de times © das respectivas organizações. Fotos dos jogadores: Liquipedia, © dos fotógrafos.";
const ART_DIR = { hero: "heroes", item: "items", team: "teams" };
const FIT = { hero: "cover", item: "icon", team: "logo" };

/** Manifesto das imagens baixadas por tools/art_fetch.py; null se não existir (a carta cai na procedural). */
export async function loadArtManifest() {
  try {
    const r = await fetch("/art/official/art_manifest.json", { cache: "no-cache" });
    if (!r.ok) return null;
    const m = await r.json();
    return {
      hero: new Set(m.heroes ?? []), item: new Set(m.items ?? []), team: new Set(m.teams ?? []),
      pro: new Map(Object.entries(m.pros ?? {})),           // art_key → { file (jpg, png ou webp), focus }
      rank: new Set(m.ranks ?? []),                         // rank0..rank8 e pip1..pip5 (PLAN-DOTA86-029)
    };
  } catch {
    return null;
  }
}

// Patentes na ordem do motor (strength.RANKS e economy.MMR_MEDALS): rank1..rank8; rank0 é "sem patente".
const RANK_NAMES = ["Arauto", "Guardião", "Cruzado", "Arconte", "Lenda", "Ancestral", "Divino", "Imortal"];

/** Camadas da medalha oficial (medalha e, se houver, estrelas), de baixo para cima; null sem a chave ou sem arquivo.
 *  `rank` vazio = sem patente. */
export function rankLayers(cat, rank, stars = 0) {
  if (cat.art !== "official") return null;
  const n = rank ? RANK_NAMES.indexOf(rank) + 1 : 0;
  if (rank && !n) return null;
  const keys = [`rank${n}`, ...(stars > 0 ? [`pip${Math.min(5, stars)}`] : [])];
  if (!keys.every((k) => cat.artManifest?.rank?.has(k))) return null;
  return keys.map((k) => `/art/official/ranks/${k}.png`);
}

function officialImage(cat, card, def) {
  if (cat.art !== "official" || !ART_DIR[card.kind] || !def?.art_key) return null;
  if (!cat.artManifest?.[card.kind]?.has(def.art_key)) return null;
  return { src: `/art/official/${ART_DIR[card.kind]}/${def.art_key}.png`, fit: FIT[card.kind] };
}

const imageOf = (cat, kind, id) => officialImage(cat, { kind, card_id: id }, cat[kind]?.[id]);

function proPhoto(cat, def) {
  const p = cat.art === "official" && def?.art_key ? cat.artManifest?.pro?.get(def.art_key) : null;
  if (!p?.file) return null;
  const focus = Math.min(1, Math.max(0, Number(p.focus ?? 0.3)));   // altura do rosto: enquadra a faixa da carta
  return { src: `/art/official/pros/${p.file}`, fit: "photo", focus };
}

/** Arte da carta: { kind, seed, monogram, tone, motif, edition, image }. `image` só com a chave ligada. */
export function artFor(cat, card) {
  const def = cat[card.kind]?.[card.card_id];
  const name = def?.name ?? card.card_id;
  const attr = attrOf(cat, card);
  let edition = null;
  if (card.kind === "team") edition = def?.edition ?? null;
  if (card.kind === "pro") edition = cat.team?.[def?.team]?.edition ?? null;
  const team = card.kind === "team" ? def : card.kind === "pro" ? cat.team?.[def?.team] : null;
  const colors = team?.colors?.length === 2 ? team.colors : null;     // cores originais do time
  const signature = card.kind === "pro" ? def?.signature_pool?.[0] : null;
  const image = card.kind === "pro" ? proPhoto(cat, def) : officialImage(cat, card, def);
  const sigAttr = signature ? attrOf(cat, { kind: "hero", card_id: signature }) : null;
  return {
    kind: image ? "image" : "procedural",
    image,
    seed: hashId(`${card.kind}:${card.card_id}`),
    monogram: monogram(name),
    tone: attr ? ATTR_TONE[attr] : sigAttr ? ATTR_TONE[sigAttr] : "var(--texto-2)",
    motif: card.kind === "pro" ? "player" : card.kind === "team" ? "crest" : "stone",
    edition,
    colors,
    // pro: herói de assinatura ao fundo e logo do time no peito (com a chave); sem a chave, null → procedural
    backdrop: signature && !image ? imageOf(cat, "hero", signature) : null,
    badge: team ? imageOf(cat, "team", team.id) : null,
    teamMonogram: team ? monogram(team.name) : null,
    position: card.kind === "pro" ? def?.position : null,
  };
}
