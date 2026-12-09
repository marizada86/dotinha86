// Menu de 10 itens com telas irmãs em abas (PLAN-DOTA86-074 §2.1). Sem React: conferido por `npm run test:menu`.
// Cada rota antiga continua existindo; o item do menu fica marcado em qualquer rota da sua seção.
// Aba: [rota, rótulo, quando aparece?]. A chave da seção é a rota do item no menu.
export const SECTION_TABS = {
  pvp: [["pvp", "Ranqueado"], ["pvp-diamantes", "Desafio apostado", (me) => Boolean(me.diamond_pvp)], ["pvp?aba=historico", "Histórico"]],
  loja: [["loja", "Baús"], ["loja-vip", "VIP", (me) => Boolean(me.vip_shop)], ["marizetes", "Dotinha+"],
    ["roleta", "Roleta", (me) => Boolean(me.wheel)]],
  trocas: [["trocas", "Trocas"], ["feed", "Feed de drops", (me) => Boolean(me.market_feed)], ["leilao", "Leilão"]],
  comunidade: [["comunidade", "Comunidade"], ["amigos", "Amigos"], ["conquistas", "Conquistas"], ["pedidos", "Pedir personagem"], ["log", "Log"]],
};

// Apelidos de rota: as antigas (#/carreira, #/ranked, #/novidades) e os nomes novos do menu.
export const ALIAS = { carreira: "pve", ranked: "pvp", competitivo: "pvp", mercado: "trocas", novidades: "log" };

const routeOf = (tab) => tab[0].split("?")[0];

/** Seção (rota do item do menu) de uma página; a própria página quando ela não tem abas. */
export function sectionOf(page) {
  const base = page === "avisos" ? "comunidade" : page.split("/")[0];
  const found = Object.entries(SECTION_TABS).find(([, tabs]) => tabs.some((t) => routeOf(t) === base));
  return found ? found[0] : page;
}

/** Abas da página, já filtradas pelo que a conta vê. `history`: a rota está mostrando o histórico de partidas. */
export function tabsFor(page, me, history = false) {
  const tabs = SECTION_TABS[sectionOf(page)];
  if (!tabs) return [];
  const base = page === "avisos" ? "comunidade" : page.split("/")[0];
  const current = base === "pvp" && history ? "pvp?aba=historico" : base;
  return tabs.filter((t) => !t[2] || t[2](me)).map(([route, label]) => ({
    route, on: route === current,
    label: route === "comunidade" && !me.community ? "Avisos" : label,     // Comunidade desligada: a rota mostra os Avisos
  }));
}
