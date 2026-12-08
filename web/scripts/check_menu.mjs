// Menu de 10 itens, abas e lista "Agora" (PLAN-DOTA86-074 lote B). Uso: npm run test:menu
import { readFileSync } from "node:fs";
import { ALIAS, SECTION_TABS, sectionOf, tabsFor } from "../src/sections.js";
import { todayCount, todayRows } from "../src/today.js";

const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const eq = (where, got, want) => check(where, JSON.stringify(got) === JSON.stringify(want), `veio ${JSON.stringify(got)}, esperado ${JSON.stringify(want)}`);

// ---- rotas: tudo o que existia antes do lote B continua com página
const main = readFileSync(new URL("../src/main.jsx", import.meta.url), "utf8");
const block = (from, to) => main.slice(main.indexOf(from), main.indexOf(to));
const ids = (text) => [...text.matchAll(/\["([a-z/-]+)", "[^"]+", [A-Z]\w+/g)].map((m) => m[1]);
const menu = ids(block("const NAV = [", "const TAB_PAGES"));
const pages = [...ids(block("const NAV = [", "const PAGES =")), ...ids(block("const HIDDEN_PAGES", "const DISCLAIMER"))];
eq("menu de 10 itens", menu, ["inicio", "pve", "pvp", "decks", "elenco", "colecao", "combate", "loja", "trocas", "comunidade"]);
for (const route of ["inicio", "pve", "pvp", "pvp-diamantes", "decks", "colecao", "elenco", "combate", "loja", "loja-vip", "roleta", "marizetes",
  "comunidade", "amigos", "trocas", "leilao", "conquistas", "pedidos", "log", "biblia", "partidas", "avisos", "perfil", "playtest",
  "painel/moderacao", "painel/operacao", "painel/contas", "painel/comunidade", "painel/mural"]) {
  check(`rota ${route}`, pages.includes(route), "sem página");
}
eq("apelidos antigos", [ALIAS.carreira, ALIAS.ranked, ALIAS.novidades], ["pve", "pvp", "log"]);
for (const target of Object.values(ALIAS)) check(`apelido para ${target}`, pages.includes(target));
for (const [section, tabs] of Object.entries(SECTION_TABS)) {
  check(`seção ${section} no menu`, menu.includes(section));
  for (const [route] of tabs) check(`aba ${route}`, pages.includes(route.split("?")[0]));
}

// ---- seções e abas
for (const [page, section] of [["pvp-diamantes", "pvp"], ["marizetes", "loja"], ["roleta", "loja"], ["leilao/12", "trocas"],
  ["trocas/fulano", "trocas"], ["avisos", "comunidade"], ["log", "comunidade"], ["decks", "decks"], ["inicio", "inicio"], ["perfil/x", "perfil/x"]]) {
  eq(`seção de ${page}`, sectionOf(page), section);
}
const nothing = {}, all = { diamond_pvp: true, vip_shop: {}, wheel: {}, community: {} };
const labels = (page, me, history) => tabsFor(page, me, history).map((t) => `${t.label}${t.on ? "*" : ""}`);
eq("Competitivo sem duelo", labels("pvp", nothing), ["Ranqueado*", "Histórico"]);      // mover o duelo não o liga
eq("Competitivo com duelo", labels("pvp-diamantes", all), ["Ranqueado", "Desafio apostado*", "Histórico"]);
eq("Competitivo no histórico", labels("pvp", nothing, true), ["Ranqueado", "Histórico*"]);
eq("Loja sem extras", labels("loja", nothing), ["Baús*", "Dotinha+"]);
eq("Loja completa", labels("roleta", all), ["Baús", "Diamantes", "Dotinha+", "Roleta*"]);
eq("Mercado", labels("leilao/3", nothing), ["Trocas", "Leilão*"]);
eq("Comunidade desligada", labels("avisos", nothing)[0], "Avisos*");
eq("Comunidade ligada", labels("conquistas", all), ["Comunidade", "Amigos", "Conquistas*", "Pedir personagem", "Log"]);
eq("sem abas", labels("decks", all), []);

// ---- Agora
const me = {
  points: 130, prices: { chest: 100 }, perks: [], locks: {},
  today: { free_chests_claimed: 0, free_chests_cap: 1, forges: 0, forges_cap: 1, full_reward_matches: 2, full_reward_cap: 8,
    chests_bought: 0, chests_cap: 5 },
};
const card = (id, more) => ({ id, kind: "hero", card_id: "axe", rarity: "common", locked: false, in_deck: false, ...more });
const extra = {
  forge: { items: [{ item_id: "x", forgeable: true, owned: true }] },
  cards: [card(1), card(2), card(3, { kind: "item", card_id: "x", durability: 0, durability_max: 10, rarity: "rare" })],
  sets: { sets: [{ complete: true, claimed: false }, { complete: true, claimed: true }] },
};
const rows = todayRows(me, extra);
eq("linhas", rows.map((r) => r.id), ["free-chest", "forge", "matches", "broken", "sets", "fuse", "buy-chests"]);
eq("número: só o grátis ou esperando, por linha", todayCount(rows), 5);
eq("comprar", rows.at(-1).note, { ok: true, text: "Pontos para 1" });
eq("sem Pontos", todayRows({ ...me, points: 40 }).at(-1).note, { ok: false, text: "faltam 60 Pontos" });
eq("carregando", todayRows(me).map((r) => r.id), ["free-chest", "matches", "buy-chests"]);
eq("Quick abrir", todayRows({ ...me, perks: ["quick_open"] })[0].href, "#/loja?abrir-gratis");
eq("Carreira trancada", todayRows({ ...me, locks: { pve: {} } }).map((r) => r.id), ["free-chest", "buy-chests"]);
eq("forja sem item", todayRows(me, { ...extra, forge: { items: [] } }).some((r) => r.id === "forge"), false);
const busy = todayRows({ ...me, starter: { left: 5 }, mission_chests: 2, wheel: { spins: 1 }, sponsorship: { windows: 2, daily_cp: 212 },
  community: { pending: 1 }, requests: { unseen: 1 } });
eq("tudo o que vem do me", busy.map((r) => r.id),
  ["starter", "free-chest", "mission-chest", "matches", "wheel", "sponsorship", "polls", "requests", "buy-chests"]);
eq("Patrocínio sem carta", todayRows({ ...me, sponsorship: { windows: 1, daily_cp: 0 } }).some((r) => r.id === "sponsorship"), false);
for (const r of [...rows, ...busy]) check(`destino de ${r.id}`, pages.includes(r.href.slice(2).split("?")[0]), r.href);

if (fails.length) {
  console.error(fails.map((f) => `FALHA ${f}`).join("\n"));
  process.exit(1);
}
console.log(`ok: menu (${menu.length} itens), ${pages.length} rotas, abas e Agora`);
