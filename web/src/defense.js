// Cartas na defesa (PLAN-DOTA86-067): não lutam em outro lugar enquanto defendem. A coleção marca `in_defense`; o
// servidor é quem recusa. Funções sem React.

/** Cartas de uma formação (rascunho ou deck salvo) que estão na defesa. `cards` é a coleção. */
export function defenseCards(deck, cards) {
  if (!deck || !cards) return [];
  const ids = new Set([deck.team_card, ...(deck.slots ?? []).flatMap((s) => [s.pro, s.hero, ...(s.starting ?? []), ...(s.mid_items ?? []), ...(s.items ?? [])])]);
  return cards.filter((c) => c.in_defense && ids.has(c.id));
}

/** Decks que podem ser opção de ataque: todos menos os que são a defesa (`defending`, vindo da API). */
export const attackDecks = (decks) => (decks ?? []).filter((d) => !d.defending);

export const NO_ATTACK_DECK = "Seu deck está na defesa. Monte um deck de ataque com outras cartas ou tire a defesa no Competitivo.";

const NAMES = { item: "item", hero: "hero", pro: "pro", team: "team" };

/** Aviso para a preparação do desafio, ou "" quando a formação está livre. Mostra até três nomes. */
export function defenseWarning(cat, deck, cards) {
  const used = defenseCards(deck, cards);
  if (!used.length) return "";
  const names = used.slice(0, 3).map((c) => cat?.[NAMES[c.kind]]?.[c.card_id]?.name ?? c.card_id);
  const more = used.length > 3 ? ` e mais ${used.length - 3}` : "";
  return `Cartas na defesa não lutam: ${names.join(", ")}${more}. Tire a defesa no Competitivo ou use outras cartas.`;
}
