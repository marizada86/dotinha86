import { KIND_LABEL, RARITY_LABEL, cardInfo, levelCap, potential } from "./api.js";

// Carta da coleção: nome, raridade, potencial em relação ao requisito, durabilidade ou nível.
export default function Card({ cat, card, selected, onClick, count, children }) {
  const { name, required, def } = cardInfo(cat, card);
  const pot = potential(card.rarity, required);
  const cap = card.kind === "pro" ? levelCap(card.rarity, required) : null;
  const durPct = card.durability_max ? (100 * card.durability) / card.durability_max : null;
  return (
    <div
      className={`card ${card.rarity} ${selected ? "sel" : ""}`}
      onClick={onClick}
      role={onClick ? "button" : undefined}
      tabIndex={onClick ? 0 : undefined}
      aria-pressed={onClick ? Boolean(selected) : undefined}
      onKeyDown={onClick ? (e) => {
        if (e.target !== e.currentTarget) return;               // não sequestra botões e selects dentro da carta
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onClick(e); }
      } : undefined}
    >
      {count > 1 && <span className="badge">×{count}</span>}
      <span className="kind">
        {KIND_LABEL[card.kind]}
        {card.kind === "item" && def ? ` · ${def.tier === "initial" ? "inicial" : "completo"}` : ""}
      </span>
      <span className="name">{name}</span>
      <span className="rar">{RARITY_LABEL[card.rarity]}</span>
      {card.kind === "pro" ? (
        <span className="pot muted">
          nível {card.level} · teto {cap} · {card.xp} XP
        </span>
      ) : (
        <span className={`pot ${pot < 1 ? "bad" : "muted"}`}>
          potencial {Math.round(pot * 100)}%{pot < 1 ? ` · requer ${RARITY_LABEL[required]}` : ""}
        </span>
      )}
      {durPct !== null && (
        <>
          <span className={`small ${card.durability === 0 ? "bad" : "muted"}`}>
            {card.durability === 0 ? "quebrado: repare na Loja de combate" : `durabilidade ${card.durability}/${card.durability_max}`}
          </span>
          <div className={`bar ${durPct <= 34 ? "low" : ""}`}><i style={{ width: `${durPct}%` }} /></div>
        </>
      )}
      {card.in_deck && <span className="tag">no deck</span>}
      {card.forged && <span className="tag">forjada</span>}
      {children}
    </div>
  );
}
