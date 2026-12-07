import { KIND_LABEL, RARITY_LABEL, cardInfo, gold } from "./api.js";
import { monogram } from "./art.js";
import CardArt from "./CardArt.jsx";
import { brokenDeadline } from "./brokenItem.js";
import { ATTR_LABEL, ATTR_SHORT, PHASES, PHASE_LABEL, cardStats, fmt1, fmtPct } from "./cardStats.js";
import { AttrGlyph, Glyph, PosGlyph } from "./Icons.jsx";

// Carta do Dota86 (bíblia visual §6): moldura chanfrada na cor da raridade, gema com forma por raridade,
// arte (procedural por enquanto), nome e os números que decidem o trunfo, já efetivos para a cópia.
// size: "s" (lista, 48 px), "m" (grade, padrão, 168 px de largura) ou "l" (detalhe, 320 px).
const ART = { m: { height: 72, width: 160 }, l: { height: 150, width: 320 } };
const TOWER = { early: "tower-1", mid: "tower-2", late: "tower-3" };

// Estados da bíblia §6.4: blocked = motivo de não poder usar na ação atual (esmaecida, com dica);
// isNew = selo NOVA; undiscovered = silhueta, só no álbum.
export default function Card({ cat, card, selected, onClick, count, children, size = "m", blocked, isNew, undiscovered, noCopy, marks }) {
  const { name } = cardInfo(cat, card);
  const st = cardStats(cat, card);
  const rar = RARITY_LABEL[card.rarity];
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
  const cls = `card ${size} ${card.rarity} ${selected ? "sel" : ""} ${card.durability === 0 ? "broken" : ""} ${blocked ? "blocked" : ""} ${card.in_defense ? "guarding" : ""}`;

  if (undiscovered || noCopy) {
    return (
      <div className={`card ${size} ${undiscovered ? "undiscovered" : "nocopy"}`} {...interactive}
        title={undiscovered ? `${name}: ainda não descoberta` : `${name}: descoberta, sem cópia agora`}>
        <div className="c-top"><span className="kind">{KIND_LABEL[card.kind]}</span><span className="spacer" /><span className="rar">?</span></div>
        <div className="art-wrap"><CardArt cat={cat} card={card} {...ART[size === "l" ? "l" : "m"]} /></div>
        <span className="name">{name}</span>
        <span className="sub">{undiscovered ? "não descoberta" : "descoberta · sem cópia"}</span>
        <div className="c-foot"><span className="small muted">{undiscovered
          ? "Aparece em baús, no pacote avulso e nas recompensas."
          : "Você já teve esta carta. Forje uma cópia na Oficina ou abra baús."}</span></div>
      </div>
    );
  }

  if (size === "s") {
    return (
      <div className={cls} {...interactive}>
        <Gem rarity={card.rarity} />
        <KindGlyph st={st} />
        <span className="name">{name}</span>
        {st.headline && (
          <span className={`head ${st.below ? "bad" : ""}`}>
            <small>{st.headline.label}</small> {st.headline.value}
          </span>
        )}
        {children}
      </div>
    );
  }

  return (
    <div className={cls} {...interactive} title={blocked || undefined} aria-disabled={blocked ? true : undefined}>
      {(card.rarity === "epic" || card.rarity === "legendary") && (
        <>{["tl", "tr", "bl", "br"].map((c) => <i key={c} className={`orn ${c}`} aria-hidden="true" />)}</>
      )}
      {card.rarity === "legendary" && <i className="shine" aria-hidden="true" />}

      <div className="c-top">
        <KindGlyph st={st} />
        <span className="kind">{KIND_LABEL[card.kind]}</span>
        <span className="spacer" />
        <span className="rar">{rar}</span>
        <Gem rarity={card.rarity} />
      </div>

      <div className="art-wrap">
        <CardArt cat={cat} card={card} {...ART[size]} />
        {count > 1 && <span className="badge">×{count}</span>}
        {isNew && <span className="seal-new">NOVA</span>}
      </div>

      <span className="name" title={name}>{name}</span>
      <Sub st={st} />
      <Band st={st} size={size} />
      {size === "l" && <Rules st={st} card={card} />}

      <div className="c-foot">
        {st.below && (
          <span className="small bad">potencial {Math.round(st.potential * 100)}% · requer {RARITY_LABEL[st.required]}</span>
        )}
        {st.kind === "pro" && st.cap < st.maxLevel && (
          <span className="small muted">teto {st.cap} · {RARITY_LABEL[st.required]} libera {st.maxLevel}</span>
        )}
        {card.durability_max ? <Durability card={card} /> : null}
        {(card.in_deck || card.in_defense || card.forged || card.locked || marks?.length > 0) && (
          <span className="seals">
            {card.in_deck && <span className="tag">no deck</span>}
            {card.in_defense && <span className="tag warn"><Glyph id="shield-ok" size={12} /> na defesa</span>}
            {card.forged && <span className="tag"><Glyph id="anvil" size={12} /> forjada</span>}
            {card.locked && <span className="tag"><Glyph id="shield-ok" size={12} /> travada</span>}
            {marks?.map((m) => <span key={m} className="tag warn">{m}</span>)}
          </span>
        )}
      </div>
      {children}
    </div>
  );
}

function Gem({ rarity }) {
  return <span className="gem" role="img" aria-label={RARITY_LABEL[rarity]} title={RARITY_LABEL[rarity]} />;
}

function KindGlyph({ st }) {
  if (st.kind === "hero") return <AttrGlyph attr={st.attr} size={14} />;
  if (st.kind === "item") return <AttrGlyph attr={st.category} size={14} />;
  if (st.kind === "pro" && st.position) return <PosGlyph pos={st.position} size={14} />;
  return null;
}

function Sub({ st }) {
  let text = null;
  if (st.kind === "hero") text = `Pos ${(st.positions ?? []).join(" · ")}`;
  if (st.kind === "pro") text = `Pos ${st.position} · ${st.team}`;
  if (st.kind === "item") text = `${st.tier === "initial" ? "inicial" : "completo"} · ${gold(st.cost)} de ouro`;
  if (st.kind === "team") text = `tática: ${st.tacticLabel}`;
  return text ? <span className="sub">{text}</span> : null;
}

// Faixa central por tipo (bíblia §6.2, PLAN-DOTA86-009 §2).
function Band({ st, size }) {
  if (st.kind === "hero") {
    return (
      <div className="band">
        <div className="trio" aria-label="Poder por fase">
          {PHASES.map((ph) => (
            <span key={ph} className={ph === st.strong ? "strong" : ""} title={ph === st.strong ? "fase forte" : undefined}>
              <small><Glyph id={TOWER[ph]} size={11} /> {PHASE_LABEL[ph]}</small>
              <b>{Math.round(st.phases[ph])}</b>
            </span>
          ))}
        </div>
        <span className="small muted">
          <span className={st.strong ? "" : "hl"}>push {fmt1(st.push)}</span> · farm {fmt1(st.farm)}×
          {!st.strong && " · perfil push"}
        </span>
      </div>
    );
  }
  if (st.kind === "pro") {
    const lvl = Math.min(st.level, st.cap);
    const xpPct = st.nextLevelXp ? Math.min(100, (100 * st.xp) / st.nextLevelXp) : 0;
    return (
      <div className="band">
        <span className="line">
          <b className="num">nv {lvl}/{st.cap}</b> <span className="muted">+{fmtPct(st.levelBonus)} de poder</span>
        </span>
        <div className="bar xp" title={`${st.xp}/${st.nextLevelXp ?? "?"} XP`}><i style={{ width: `${xpPct}%` }} /></div>
        {st.level > st.cap && <span className="small muted">nível {st.level} limitado pelo teto</span>}
        <span className="sigs" aria-label={`Assinaturas: ${st.signatures.map((s) => s.name).join(", ")}`}>
          <small className="muted">assinatura +{fmtPct(st.signatureBonus)}</small>
          {size === "l"
            ? <span className="small">{st.signatures.map((s) => s.name).join(", ")}</span>
            : st.signatures.map((s) => <span key={s.id} className="sig" title={s.name}>{monogram(s.name)}</span>)}
        </span>
      </div>
    );
  }
  if (st.kind === "item") {
    return (
      <div className="band">
        <span className="chips">
          {st.attrs.map((a) => (
            <span key={a.attr} className="chip" title={ATTR_LABEL[a.attr]}>
              <AttrGlyph attr={a.attr} size={12} /> <b className="num">+{fmt1(a.value)}</b> {ATTR_SHORT[a.attr]}
            </span>
          ))}
        </span>
        {st.passiveText && <span className="small">passiva <b>{st.passiveText}</b></span>}
        {st.push > 0 && <span className="small muted">push +{fmt1(st.push)}</span>}
      </div>
    );
  }
  if (st.kind === "team") {
    const fav = st.favored ? ` no ${PHASE_LABEL[st.favored]}` : " em todas as fases";
    const counts = size === "l" ? Object.entries(st.bonusByCount) : [["5", st.bonusByCount[5]]];
    return (
      <div className="band">
        <span className="small">assinatura <b>+{fmtPct(st.signatureBonus)}</b>{fav}</span>
        <span className="small">
          {counts.map(([n, b]) => `${n} pro-players do time +${fmtPct(b)}`).join(" · ")}
        </span>
      </div>
    );
  }
  return null;
}

// Texto de regra, só no tamanho L (detalhe).
function Rules({ st, card }) {
  const lines = [];
  if (st.kind === "hero") {
    lines.push(st.strong ? `Fase forte: ${PHASE_LABEL[st.strong]}.` : "Perfil push: empurra a barra mais que a média.");
    lines.push("Abaixo do requisito, perde 15% por degrau de raridade.");
  }
  if (st.kind === "pro") {
    lines.push("Cada nível soma 1% ao poder do herói que ele joga, até o teto da raridade.");
    lines.push("Herói de assinatura no slot dele: +15%. Fora da própria posição: −10%.");
  }
  if (st.kind === "item") {
    lines.push(st.tier === "initial" ? "Inicial: vale do early em diante." : "Completo: só entra no late.");
    lines.push("Gasta durabilidade nas partidas em que é comprado; quebrado não entra.");
    if (card.durability_range) lines.push(`Durabilidade máxima ${card.durability_max}, sorteada quando a carta saiu `
      + `(${RARITY_LABEL[card.rarity]}: ${card.durability_range[0]}–${card.durability_range[1]}).`);
  }
  if (st.kind === "team") lines.push("Com 2 ou mais pro-players do time no deck, todos ganham o bônus.");
  return <div className="rules small muted">{lines.map((l) => <p key={l}>{l}</p>)}</div>;
}

// Durabilidade em barra segmentada (bíblia §6.2). O máximo é da carta, sorteado na faixa da raridade (PLAN-DOTA86-017);
// no topo da faixa a carta ganha o selo "resistente" (só o topo: o fundo da faixa não ganha selo, Q7).
export const isTopDurability = (card) => Boolean(card.durability_range && card.durability_range[0] !== card.durability_range[1]
  && card.durability_max === card.durability_range[1]);

function Durability({ card }) {
  const broken = card.durability === 0;
  const low = card.durability / card.durability_max <= 0.34;
  const range = card.durability_range;
  const title = range ? `Durabilidade máxima ${card.durability_max} (${RARITY_LABEL[card.rarity]}: ${range[0]}–${range[1]})` : undefined;
  return (
    <>
      <span className={`small ${broken ? "bad" : "muted"}`} title={title}>
        {(broken || low) && <Glyph id="gear-broken" size={13} />}{" "}
        {broken ? `quebrado${brokenDeadline(card) ? ` · ${brokenDeadline(card)}` : ""}: repare na Oficina` : `durabilidade ${card.durability}/${card.durability_max}`}
        {isTopDurability(card) && <> <span className="dur-top">resistente</span></>}
      </span>
      <span className={`segs ${low ? "low" : ""}`} aria-hidden="true">
        {Array.from({ length: card.durability_max }, (_, i) => <i key={i} className={i < card.durability ? "on" : ""} />)}
      </span>
    </>
  );
}
