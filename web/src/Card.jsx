import { KIND_LABEL, RARITY_LABEL, cardInfo, gold } from "./api.js";
import { ATTR_LABEL, ATTR_SHORT, PHASES, PHASE_LABEL, cardStats, fmt1, fmtPct } from "./cardStats.js";

// Carta: nome, raridade e os números que decidem o trunfo, já efetivos para a cópia (SPEC-DOTA86-010 C1).
// size "m" (grade, padrão) ou "s" (lista: gema, nome e um número). Bíblia visual §6.2 e §6.3.
export default function Card({ cat, card, selected, onClick, count, children, size = "m" }) {
  const { name } = cardInfo(cat, card);
  const st = cardStats(cat, card);
  const durPct = card.durability_max ? (100 * card.durability) / card.durability_max : null;
  const attr = st.kind === "hero" ? st.attr : st.kind === "item" ? st.category : null;
  const interactive = onClick ? {
    onClick,
    role: "button",
    tabIndex: 0,
    "aria-pressed": Boolean(selected),
    onKeyDown: (e) => {
      if (e.target !== e.currentTarget) return;               // não sequestra botões e selects dentro da carta
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onClick(e); }
    },
  } : {};

  if (size === "s") {
    return (
      <div className={`card s ${card.rarity} ${selected ? "sel" : ""}`} {...interactive}>
        <span className="gem" aria-label={RARITY_LABEL[card.rarity]} title={RARITY_LABEL[card.rarity]} />
        <span className="name">{name}</span>
        {st.headline && (
          <span className={`head ${st.below ? "bad" : ""}`}>
            <small>{st.headline.label}</small> {st.headline.value}
          </span>
        )}
      </div>
    );
  }

  return (
    <div className={`card ${card.rarity} ${selected ? "sel" : ""}`} {...interactive}>
      {count > 1 && <span className="badge">×{count}</span>}
      <span className="kind">
        {KIND_LABEL[card.kind]}
        {attr && ATTR_SHORT[attr] && <> · <b className={`attr ${attr}`} title={ATTR_LABEL[attr]}>{ATTR_SHORT[attr]}</b></>}
        {st.kind === "item" && ` · ${st.tier === "initial" ? "inicial" : "completo"}`}
      </span>
      <span className="name">{name}</span>
      <span className="rar">{RARITY_LABEL[card.rarity]}</span>

      <Band st={st} />

      {st.below && (
        <span className="small bad">potencial {Math.round(st.potential * 100)}% · requer {RARITY_LABEL[st.required]}</span>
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

// Faixa central por tipo (PLAN-DOTA86-009 §2).
function Band({ st }) {
  if (st.kind === "hero") {
    return (
      <div className="band">
        <div className="trio" aria-label="Poder por fase">
          {PHASES.map((ph) => (
            <span key={ph} className={ph === st.strong ? "strong" : ""} title={ph === st.strong ? "fase forte" : undefined}>
              <small>{PHASE_LABEL[ph]}</small>
              <b>{Math.round(st.phases[ph])}</b>
            </span>
          ))}
        </div>
        <span className="small muted">
          Pos {st.positions.join(", ")} · push {fmt1(st.push)} · farm {fmt1(st.farm)}×
        </span>
      </div>
    );
  }
  if (st.kind === "pro") {
    const lvl = Math.min(st.level, st.cap);
    return (
      <div className="band">
        <span className="line">
          <b>Pos {st.position}</b> · nv {lvl}/{st.cap} <span className="muted">(+{fmtPct(st.levelBonus)})</span>
        </span>
        {st.cap < st.maxLevel && (
          <span className="small muted">teto {st.cap} · {RARITY_LABEL[st.required]} libera {st.maxLevel}</span>
        )}
        {st.level > st.cap && <span className="small muted">nível {st.level} limitado pelo teto</span>}
        <span className="small muted">{st.nextLevelXp ? `${st.xp}/${st.nextLevelXp} XP` : `${st.xp} XP`}</span>
        <span className="small">
          <span className="muted">Assinaturas (+{fmtPct(st.signatureBonus)}):</span>{" "}
          {st.signatures.map((s) => s.name).join(", ")}
        </span>
        <span className="small muted">{st.team}{st.edition === "historic" ? "" : ` · ${st.edition}`}</span>
      </div>
    );
  }
  if (st.kind === "item") {
    return (
      <div className="band">
        {st.attrs.map((a) => (
          <span key={a.attr} className="line">
            <b>+{fmt1(a.value)}</b> <span className={`attr ${a.attr}`}>{ATTR_LABEL[a.attr] ?? a.attr}</span>
          </span>
        ))}
        {st.passiveText && <span className="small">passiva {st.passiveText}</span>}
        {st.push > 0 && <span className="small">push +{fmt1(st.push)}</span>}
        <span className="small muted">{gold(st.cost)} de ouro</span>
      </div>
    );
  }
  if (st.kind === "team") {
    const fav = st.favored ? ` no ${PHASE_LABEL[st.favored]}` : " em todas as fases";
    return (
      <div className="band">
        <span className="line">Tática: <b>{st.tacticLabel}</b></span>
        <span className="small muted">assinatura +{fmtPct(st.signatureBonus)}{fav}</span>
        <span className="small">
          <span className="muted">pros do time:</span>{" "}
          {Object.entries(st.bonusByCount).map(([n, b]) => `${n} → +${fmtPct(b)}`).join(" · ")}
        </span>
        <span className="small muted">{st.edition}</span>
      </div>
    );
  }
  return null;
}
