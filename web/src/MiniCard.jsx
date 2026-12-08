import { useState } from "react";
import { RARITY_LABEL, cardInfo } from "./api.js";
import Card from "./Card.jsx";
import CardArt from "./CardArt.jsx";
import { cardStats } from "./cardStats.js";
import { rarityFrame } from "./DeckBuild.jsx";

// Miniatura de carta para comparar os dois times lado a lado (PLAN-DOTA86-074, 2º ajuste do playtest). A carta completa
// aparece ao passar o mouse (ou ao chegar pelo teclado); o clique continua sendo a ação de quem usa a miniatura.
const PREVIEW = { width: 196, height: 340 };

export default function MiniCard({ cat, card, signature, onClick }) {
  const [at, setAt] = useState(null);
  const { name } = cardInfo(cat, card);
  const st = cardStats(cat, card);
  const show = (event) => {
    if (!window.matchMedia("(hover: hover)").matches) return;        // no toque a prévia ficaria presa sobre a tela
    const box = event.currentTarget.getBoundingClientRect();
    const right = box.right + 8 + PREVIEW.width <= window.innerWidth;
    setAt({ left: right ? box.right + 8 : Math.max(8, box.left - 8 - PREVIEW.width),
      top: Math.max(8, Math.min(box.top, window.innerHeight - PREVIEW.height - 8)) });
  };
  const hide = () => setAt(null);
  const Element = onClick ? "button" : "div";
  const facts = [st.headline && `${st.headline.label} ${st.headline.value}`, st.below && `potencial ${Math.round(st.potential * 100)}%`,
    signature && "herói de assinatura", card.in_defense && "na defesa, não luta"].filter(Boolean);
  return (
    <>
      <Element className={`mini${rarityFrame(card.rarity)}${card.in_defense ? " guarding" : ""}`}
        {...(onClick ? { type: "button", onClick: () => { hide(); onClick(); } } : { tabIndex: 0, role: "group" })}
        aria-label={`${name}, ${RARITY_LABEL[card.rarity]}, ${facts.join(", ")}`}
        onMouseEnter={show} onMouseLeave={hide} onFocus={show} onBlur={hide}>
        <span className="thumb mini-art" aria-hidden="true"><CardArt as="span" cat={cat} card={card} width={150} height={52} /></span>
        <span className="mini-text">
          <b className="mini-name">{name}</b>
          <span className="mini-facts">
            {st.headline && <span>{st.headline.label} <b>{st.headline.value}</b></span>}
            {st.below && <span className="bad">{Math.round(st.potential * 100)}%</span>}
            {signature && <span className="ok">assinatura</span>}
            {card.in_defense && <span className="bad">na defesa</span>}
          </span>
        </span>
      </Element>
      {at && <div className="mini-preview" style={at} aria-hidden="true"><Card cat={cat} card={card} /></div>}
    </>
  );
}
