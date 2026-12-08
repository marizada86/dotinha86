// Cliente da API: mesma origem (proxy do Vite), sessão por cookie e CSRF do Django.
export function csrf() {
  return document.cookie.split("; ").find((c) => c.startsWith("csrftoken="))?.split("=")[1] ?? "";
}

// Códigos da API (conta, carteira) → texto para o jogador. Os erros de jogo já vêm em português.
export const ERROR_TEXT = {
  account_disabled: "Esta conta está bloqueada.",
  identity_link_conflict: "Esta conta Marizverso já está ligada a outro jogador.",
  federation_session_revoked: "A sessão da conta Marizverso expirou. Saia e entre de novo.",
  federation_session_required: "Entre com a conta Marizverso para usar Marizetes.",
  federation_token_expired: "A conexão com a conta Marizverso venceu (dura 15 minutos). Renove para usar Marizetes.",
  federation_failed: "Não foi possível entrar com a conta Marizverso.",
  federation_unavailable: "A conta Marizverso está indisponível agora. Tente de novo em instantes.",
  insufficient_balance: "Marizetes insuficientes.",
  intent_expired: "O orçamento expirou. Peça outro.",
  wallet_unavailable: "A carteira Marizverso está indisponível agora.",
  wallet_price_mismatch: "O preço do Dotinha+ está sendo atualizado na carteira. Nenhuma compra foi cobrada.",
  perk_unavailable: "Esta Melhoria não está à venda por Marizetes agora.",
  perk_owned: "Você já tem esta Melhoria.",
  purchase_pending: "Há uma compra com Marizetes em andamento. Espere a entrega.",
  wallet_product_migrated: "Esta oferta agora é em Diamantes, na aba Diamantes da Loja.",
  wallet_invalid_quantity: "Quantidade inválida.",
  diamond_conversion_unavailable: "A conversão em Diamantes não está disponível agora. Nada foi cobrado.",
  diamond_quote_refused: "Este saldo não pode ser convertido neste ambiente. Nada foi cobrado.",
};
export const errorText = (code) => ERROR_TEXT[code] ?? code;

export async function api(path, body, method = "POST") {
  return send(path, body
    ? { method, headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() }, body: JSON.stringify(body) }
    : {});
}

// Envio de arquivo (FormData): o navegador monta o Content-Type.
export async function apiUpload(path, data) {
  return send(path, { method: "POST", headers: { "X-CSRFToken": csrf() }, body: data });
}

async function send(path, opts) {
  let r;
  try {
    r = await fetch(`/api/${path}`, { credentials: "same-origin", ...opts });
  } catch {
    const err = new Error("Sem conexão com o servidor. Confira a internet e tente de novo.");
    err.status = 0;
    throw err;
  }
  let data = null;
  try { data = await r.json(); } catch { data = {}; }
  if (!r.ok) {
    const msg = r.status >= 500 ? "Algo deu errado do nosso lado. Tente de novo em instantes."
      : r.status === 403 && !data.error ? "Sessão expirada. Recarregue a página."
      : data.error ? errorText(data.error) : "Não deu certo. Tente de novo.";
    const err = new Error(msg);
    err.status = r.status;
    err.code = data.error;
    throw err;
  }
  return data;
}

// Renova a conexão com a conta Marizverso sem sair do jogo: refaz o login na Central e volta para `returnTo`
// (só destinos conhecidos pelo servidor; "marizetes" e "bancada"). SPEC-DOTA86-018 e 051.
export async function renewAccount(returnTo) {
  const { authorization_url } = await api("auth/federation/begin", { return_to: returnTo });
  window.location.assign(authorization_url);
}

export const RARITY_LABEL = { common: "Comum", rare: "Rara", epic: "Épica", legendary: "Lendária" };
export const KIND_LABEL = { pro: "Pro-player", hero: "Herói", team: "Time", item: "Item" };
export const RARITIES = ["common", "rare", "epic", "legendary"];

// Regras vindas de GET /api/catalog (`cat.rules`, gerado por engine/dota86/export.py). O padrão abaixo só
// cobre o instante antes do catálogo carregar; a fonte é sempre o motor.
export const DEFAULT_RULES = { potential_step: 0.15, max_level: 20, pro_level_cap_step: 5 };

// Potencial (PLAN-DOTA86-003): 100% no requisito ou acima; −15% por degrau abaixo.
export function potential(rarity, required, rules = DEFAULT_RULES) {
  const gap = RARITIES.indexOf(required) - RARITIES.indexOf(rarity);
  return gap <= 0 ? 1 : Math.max(0, 1 - rules.potential_step * gap);
}
export function levelCap(rarity, required, rules = DEFAULT_RULES) {
  const gap = Math.max(0, RARITIES.indexOf(required) - RARITIES.indexOf(rarity));
  return rules.max_level - rules.pro_level_cap_step * gap;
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

// Dotinha+ (PLAN-DOTA86-007): para quem não é Dotinha+, mostra o limite Dotinha+ ao lado ("10/10 · Dotinha+: 15").
export function vipCap(me, key) {
  return me.vip ? "" : ` · Dotinha+: ${me.vip_offer.limits[key]}`;
}
