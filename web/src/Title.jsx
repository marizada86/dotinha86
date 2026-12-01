import { RARITY_LABEL } from "./api.js";
import "./achievements.css";

// Título da conta (PLAN-DOTA86-013 D10): texto na cor da raridade da conquista, com a raridade escrita para
// leitores de tela (U2: nunca só pela cor). title = { id, text, rarity } | null.
export function TitleTag({ title, small = false }) {
  if (!title) return null;
  return (
    <span className={`title-tag r-${title.rarity}${small ? " small" : ""}`} title={`Título ${RARITY_LABEL[title.rarity]}`}>
      {title.text}<span className="sr-only"> (título {RARITY_LABEL[title.rarity]})</span>
    </span>
  );
}
