// "Agora" (PLAN-DOTA86-074 §2.2): o que há para fazer, no botão do topo e no Início. Sem React: `npm run test:menu`.
// Só mostra; cada ação segue com a própria regra na tela de destino. `counts` = grátis ou esperando por você (o número do
// botão é a quantidade dessas linhas); o que custa Pontos ou Fragmentos aparece na lista, mas não conta.
import { fusionGroups } from "./album.js";
import { isBroken } from "./brokenItem.js";

const plural = (n, one, many) => `${n.toLocaleString("pt-BR")} ${n === 1 ? one : many}`;

/** `extra` = { cards, forge, sets } do servidor; null enquanto carrega (as linhas que dependem dele ficam de fora). */
export function todayRows(me, extra = null) {
  const t = me.today;
  const rows = [];
  const add = (id, n, text, action, href, more = {}) => { if (n > 0) rows.push({ id, n, text, action, href, counts: true, ...more }); };

  const starter = me.starter?.left ?? 0;
  add("starter", starter, plural(starter, "baú do pacote inicial", "baús do pacote inicial"), "Abrir", "#/loja");
  const free = t.free_chests_cap - t.free_chests_claimed;
  add("free-chest", free, plural(free, "baú grátis", "baús grátis"), "Abrir",
    me.perks?.includes("quick_open") ? "#/loja?abrir-gratis" : "#/loja");
  const mission = me.mission_chests ?? 0;
  add("mission-chest", mission, plural(mission, "baú de missão", "baús de missão"), "Abrir", "#/loja");

  if (extra?.forge?.items.some((i) => i.forgeable && i.owned)) {
    const forges = t.forges_cap - t.forges;
    add("forge", forges, plural(forges, "forja livre", "forjas livres"), "Forjar", "#/combate?forja");
  }
  if (!me.locks?.pve) {
    const matches = t.full_reward_cap - t.full_reward_matches;
    add("matches", matches, plural(matches, "partida com recompensa cheia", "partidas com recompensa cheia"), "Jogar", "#/pve");
  }
  const spins = me.wheel?.spins ?? 0;
  add("wheel", spins, plural(spins, "giro na Roleta", "giros na Roleta"), "Girar", "#/roleta");
  // sem carta que renda não há o que resgatar, mesmo com a janela aberta
  const windows = me.sponsorship?.daily_cp > 0 ? me.sponsorship.windows : 0;
  add("sponsorship", windows, plural(windows, "janela do Patrocínio", "janelas do Patrocínio"), "Resgatar", "#/elenco");

  if (extra) {
    const broken = extra.cards.filter(isBroken).length;
    add("broken", broken, plural(broken, "item quebrado", "itens quebrados"), "Consertar", "#/combate?reparo", { bad: true });
    const sets = extra.sets.sets.filter((s) => s.complete && !s.claimed).length;
    add("sets", sets, plural(sets, "coleção para resgatar", "coleções para resgatar"), "Resgatar", "#/colecao?sets");
  }
  const polls = me.community?.pending ?? 0;
  add("polls", polls, plural(polls, "votação esperando o seu voto", "votações esperando o seu voto"), "Votar", "#/comunidade?aba=equipe");
  const replies = me.requests?.unseen ?? 0;
  add("requests", replies, plural(replies, "resposta a pedido seu", "respostas a pedidos seus"), "Ver", "#/pedidos");

  if (extra) {
    const pairs = fusionGroups(extra.cards).reduce((n, l) => n + Math.floor(l.length / 2), 0);
    add("fuse", pairs, plural(pairs, "par para fundir", "pares para fundir"), "Fundir", "#/combate?fusao", { counts: false });
  }
  const buy = Math.max(0, t.chests_cap - t.chests_bought);
  if (buy > 0) {
    const price = me.prices.chest;
    const can = Math.min(buy, Math.floor(me.points / price));
    rows.push({ id: "buy-chests", n: buy, counts: false, action: "Comprar", href: "#/loja",
      text: plural(buy, "baú para comprar hoje", "baús para comprar hoje"),
      note: can > 0 ? { ok: true, text: can === buy ? "Pontos bastam" : `Pontos para ${can}` }
        : { ok: false, text: `faltam ${(price - me.points).toLocaleString("pt-BR")} Pontos` } });
  }
  return rows;
}

export const todayCount = (rows) => rows.filter((r) => r.counts).length;
