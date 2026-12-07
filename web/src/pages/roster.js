// Regras de tela do Elenco (PLAN-DOTA86-066, B-006), sem React: ordem, filtros e com qual cópia fundir.
// Nada aqui decide preço ou limite: isso vem da API. Confere: npm run test:workshop
import { levelsUp } from "./workshop/plan.js";

/** A cópia livre (do mesmo par fundível) que custa menos XP: a de menor XP, fora a própria. `groups` = fusionGroups. */
export function partnerFor(card, groups) {
  const group = groups.find((l) => l.some((c) => c.id === card.id));
  if (!group) return null;
  return group.filter((c) => c.id !== card.id).sort((a, b) => (a.xp ?? 0) - (b.xp ?? 0))[0] ?? null;
}

export const FILTERS = [["all", "Todos"], ["deck", "No deck"], ["train", "Dá para treinar"], ["fuse", "Dá para fundir"]];

export const matchesFilter = (card, filter, { trainable, groups }) => (
  filter === "deck" ? Boolean(card.in_deck)
    : filter === "train" ? trainable(card)
      : filter === "fuse" ? partnerFor(card, groups) !== null
        : true);

/** Dá para treinar hoje primeiro; depois quem sobe de nível, os de deck e o maior nível. */
export const rosterOrder = (pros, trainable) => pros.slice().sort((a, b) =>
  (Number(trainable(b)) - Number(trainable(a))) || (Number(levelsUp(b)) - Number(levelsUp(a)))
  || (Number(Boolean(b.in_deck)) - Number(Boolean(a.in_deck))) || (b.level - a.level) || (a.id - b.id));
