// Cliente da API: mesma origem (proxy do Vite), sessão por cookie e CSRF do Django.
export function csrf() {
  return document.cookie.split("; ").find((c) => c.startsWith("csrftoken="))?.split("=")[1] ?? "";
}

export async function api(path, body) {
  const opts = body
    ? { method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() }, body: JSON.stringify(body) }
    : {};
  const r = await fetch(`/api/${path}`, { credentials: "same-origin", ...opts });
  let data = null;
  try { data = await r.json(); } catch { data = {}; }
  if (!r.ok) {
    const err = new Error(data.error || r.statusText);
    err.status = r.status;
    throw err;
  }
  return data;
}

export const RARITY_LABEL = { common: "Comum", rare: "Rara", epic: "Épica", legendary: "Lendária" };
export const KIND_LABEL = { pro: "Pro", hero: "Herói", team: "Time", item: "Item" };
export const RARITIES = ["common", "rare", "epic", "legendary"];

// Potencial (PLAN-DOTA86-003): 100% no requisito ou acima; −15% por degrau abaixo.
export function potential(rarity, required) {
  const gap = RARITIES.indexOf(required) - RARITIES.indexOf(rarity);
  return gap <= 0 ? 1 : Math.max(0, 1 - 0.15 * gap);
}
export function levelCap(rarity, required) {
  const gap = Math.max(0, RARITIES.indexOf(required) - RARITIES.indexOf(rarity));
  return 20 - 5 * gap;
}

export function indexCatalog(cat) {
  const by = (list) => Object.fromEntries(list.map((x) => [x.id, x]));
  return { ...cat, hero: by(cat.heroes), item: by(cat.items), pro: by(cat.pros), team: by(cat.teams) };
}

export function cardInfo(cat, card) {
  const def = cat[card.kind]?.[card.card_id];
  return { def, name: def?.name ?? card.card_id, required: def?.required_rarity ?? "common" };
}

export const gold = (n) => Math.round(n).toLocaleString("pt-BR");

// VIP (PLAN-DOTA86-007): para quem não é VIP, mostra o limite VIP ao lado ("10/10 · VIP: 15").
export function vipCap(me, key) {
  return me.vip ? "" : ` · VIP: ${me.vip_offer.limits[key]}`;
}
