import { useEffect, useRef, useState } from "react";
import { FounderBanner } from "../Founder.jsx";
import { KIND_LABEL, RARITIES, RARITY_LABEL, api, vipCap } from "../api.js";
import { Glyph, PosGlyph } from "../Icons.jsx";
import { CardPicker, Coin, DayCounter } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import { useGuideProgress } from "../guide/Guide.jsx";
import OpeningOverlay from "../OpeningOverlay.jsx";
import { OWN, ownSet, preloadOpening, reducedMotion } from "../ownArt.js";
import "../shop.css";

// Loja (Pontos) em três vitrines (PLAN-DOTA86-028 B-002, SPEC-DOTA86-024): baú grátis no topo, Baú Dotinha86 (1 a 8),
// baús temáticos e pacote avulso. A compra de vários baús é uma chamada só, tudo ou nada (`count`).
// A abertura é uma sobreposição sobre o Altar (OpeningOverlay): um baú por vez.
// Pacote inicial (PLAN-DOTA86-013, D1): 5 baús comuns aleatórios; me.starter.next é o número do próximo (1–5).
const POSITIONS = [1, 2, 3, 4, 5];
const THEME_ICON = { pros: "swords", heroes: "shield-ok", items: "anvil" };
const KIND_ICON = { pro: "swords", hero: "shield-ok", team: "throne", item: "anvil" };
const MAX_SHORTCUTS = 6;

const pctOdd = (p) => `${(p * 100).toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;
const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;
const hour = (iso) => (iso ? new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) : "");

// Sorte acumulada (PLAN-DOTA86-019 B-002): quantas cartas de baú faltam para a garantia, que vira a 1ª carta do próximo baú.
// U4 (PLAN-DOTA86-022): barra de progresso por garantia, com o texto ao lado (a barra sozinha não diz o número).
const pityText = (x) => (x.due ? "garantida na 1ª carta do próximo baú" : `faltam ${x.need - x.have} cartas`);
function PityBar({ label, x, tone }) {
  const pct = Math.min(100, Math.round((100 * x.have) / x.need));
  return (
    <div className={`pity-row ${x.due ? "due" : ""}`}>
      <span className="pity-label">{label}</span>
      <span className="pity-bar" role="progressbar" aria-label={`${label}: ${x.have} de ${x.need} cartas`} aria-valuemin={0} aria-valuemax={x.need} aria-valuenow={Math.min(x.have, x.need)}>
        <i style={{ width: `${pct}%`, background: `var(--${tone})` }} />
      </span>
      <span className="small pity-text">{x.have}/{x.need} · {pityText(x)}</span>
    </div>
  );
}

// Chances por carta: ficha com a gema de cada raridade (bíblia §2.4), sempre visíveis antes da compra.
function Odds({ title, odds }) {
  return (
    <div className="odds">
      <span className="odds-title">{title}</span>
      <ul aria-label={`Chances por carta: ${title}`}>
        {RARITIES.filter((r) => odds[r] != null).map((r) => (
          <li key={r} className={r}><i className="rgem" aria-hidden="true" />{RARITY_LABEL[r]} <b>{pctOdd(odds[r])}</b></li>
        ))}
      </ul>
    </div>
  );
}

// Vitrine sem o que vender agora: diz o motivo e quando volta, no lugar de botões apagados.
function SoldOut({ title, children }) {
  return (
    <div className="soldout">
      <Glyph id="alert" size={18} />
      <div><b>{title}</b><p className="small">{children}</p></div>
    </div>
  );
}

const Art = ({ name, size }) => <img className="own-img shop-art" style={{ "--own-size": size }} {...ownSet(name)} alt="" aria-hidden="true" draggable={false} />;

export default function Shop({ ctx }) {
  const { me, cat, refresh, notify, confirm } = ctx;
  const t = me.today;
  const guide = useGuideProgress();               // buracos do deck, calculados pelo motor (collector)
  const [owned, setOwned] = useState(null);       // Set "kind:card_id" antes da abertura (selo NOVA)
  const [found, setFound] = useState(new Set());  // itens que o jogador possui agora (cópia que não é da Forja)
  const [forgeable, setForgeable] = useState(new Set());
  const [opening, setOpening] = useState(null);   // { batches: [{ cards, chest }], isNew: Set, forge: n }
  const [picker, setPicker] = useState(null);     // { kind, pos?, usable?, onlyNew }
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  const [qty, setQty] = useState(1);
  const [theme, setTheme] = useState("pros");
  const [themePos, setThemePos] = useState(1);
  const [themedQty, setThemedQty] = useState(1);
  const inFlight = useRef(false);
  const chestsRef = useRef(null);
  const themedRef = useRef(null);
  const singleRef = useRef(null);

  const loadOwned = async () => {
    const [cs, forge] = await Promise.all([api("collection"), api("combat/forge")]);
    setOwned(new Set(cs.map((c) => `${c.kind}:${c.card_id}`)));
    setFound(new Set(forge.items.filter((i) => i.owned).map((i) => i.item_id)));     // posse atual: a Forja exige a carta
    setForgeable(new Set(forge.items.filter((i) => i.forgeable).map((i) => i.item_id)));
  };
  useEffect(() => { loadOwned().catch((e) => setError(e.message)); preloadOpening(); }, []);

  // `lists`: uma lista de cartas por baú, na ordem em que saíram. O que é NOVO e o que dá para forjar é calculado AGORA, com
  // o que o jogador tinha antes (depois da abertura a coleção já inclui as cartas).
  const stage = (lists, chest = true, canHaveBonus = false) => {
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of lists.flat()) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    const newItems = lists.flat().filter((c) => c.kind === "item" && !found.has(c.card_id) && forgeable.has(c.card_id));
    const batches = lists.map((cards) => ({
      cards, chest, bonusId: canHaveBonus ? cards[me.prices.chest_cards]?.id : undefined,
    }));
    setOpening({ batches, isNew, forge: new Set(newItems.map((c) => c.card_id)).size });
  };

  // Um pedido por vez: o segundo clique não compra de novo.
  const send = async (work) => {
    if (inFlight.current) return;
    inFlight.current = true;
    setSending(true);
    setError("");
    try { await work(); } catch (e) { setError(e.message); notify(e.message, "error"); }
    try { await refresh(); guide.reload(); } finally { inFlight.current = false; setSending(false); }
  };
  // Sem aviso de sucesso: ele entregaria a carta antes de o baú abrir.
  const openChests = (source, count, extra = {}) => send(async () => {
    const lists = await api("shop/chest", { source, count, ...extra });
    stage(lists, true, ["free", "paid", "mission"].includes(source));
  });

  const busy = !!opening || sending;
  const starter = me.starter ?? { left: 0, total: 0 };
  const freeLeft = t.free_chests_cap - t.free_chests_claimed;
  // Quick abrir (SPEC-DOTA86-028): o contador do topo chega aqui com "?abrir-gratis"; vale uma vez
  useEffect(() => {
    const open = () => {
      if (!window.location.hash.endsWith("?abrir-gratis")) return;
      window.history.replaceState(null, "", "#/loja");
      if (me.perks?.includes("quick_open") && freeLeft > 0 && !busy) openChests("free", freeLeft);
    };
    open();
    window.addEventListener("hashchange", open);
    return () => window.removeEventListener("hashchange", open);
  });
  const maxChests = me.vip_offer.limits.chests;            // 8: o seletor mostra até o limite Dotinha+
  const dayLeft = Math.max(0, t.chests_cap - t.chests_bought);

  // ----- Baú Dotinha86
  const price = me.prices.chest;
  const bonusRate = me.prices.chest_bonus_rate;
  const affordable = Math.floor(me.points / price);
  const maxBuy = Math.min(dayLeft, affordable);
  const q = Math.min(qty, Math.max(1, maxBuy));
  const lockOf = (n) => {
    if (n > t.chests_cap) return "só Dotinha+";
    if (n > dayLeft) return `restam ${dayLeft} hoje`;
    if (n > affordable) return `faltam ${n * price - me.points} Pontos`;
    return null;
  };
  const lockNotes = [
    t.chests_cap < maxChests && `${t.chests_cap + 1} a ${maxChests}: Dotinha+`,
    dayLeft < t.chests_cap && `restam ${dayLeft} hoje`,
    affordable < Math.min(dayLeft, t.chests_cap) && `para ${affordable + 1}: faltam ${(affordable + 1) * price - me.points} Pontos`,
  ].filter(Boolean);

  const buyChests = async () => {
    if (q > 1) {
      const ok = await confirm({ sure: "compras", title: `Comprar ${q} baús`, confirmLabel: `Comprar por ${q * price} Pontos`,
        body: <p><b>{q} baús</b> com {me.prices.chest_cards} cartas cada{bonusRate > 0 ? " e chance de bônus" : ""}, abertos um de cada vez, por <b>{q * price} Pontos</b>.
          Contam no limite diário de baús (restarão {dayLeft - q} hoje).</p> });
      if (!ok) return;
    }
    openChests("paid", q);
  };

  // ----- Baús temáticos
  const th = me.prices.themed;
  const themeShort = (k) => th.chests[k].replace(/^Baú (de )?/, "");
  const themedMax = th ? Math.min(dayLeft, Math.floor(me.points / th.price)) : 0;
  const tq = Math.min(themedQty, Math.max(1, themedMax));
  const themeName = !th ? "" : theme === "position" ? `da Pos ${themePos}` : `de ${themeShort(theme)}`;
  const themedWhy = !th || tq < themedMax ? ""
    : themedMax >= dayLeft ? `máximo agora: restam ${dayLeft} hoje`
    : `para ${themedMax + 1}: faltam ${(themedMax + 1) * th.price - me.points} Pontos`;

  const buyThemed = async () => {
    const what = `${plural(tq, "baú", "baús")} ${themeName}`;
    const ok = await confirm({ sure: "compras", title: "Comprar baú temático", confirmLabel: `Comprar por ${tq * th.price} Pontos`,
      body: <p><b>{what}</b>: {th.cards} cartas do tema{tq > 1 ? " em cada um" : ""}, com as chances normais de raridade, por
        {" "}<b>{tq * th.price} Pontos</b>. Contam no limite diário de baús.</p> });
    if (!ok) return;
    openChests("themed", tq, theme === "position" ? { theme, position: themePos } : { theme });
  };

  // ----- Pacote avulso
  const singlePrice = me.prices.single;
  const singlesLeft = Math.max(0, t.singles_cap - t.singles_bought);
  const gaps = guide.progress?.deck?.gaps ?? [];
  const itemGaps = gaps.filter((g) => g.need === "item").length;
  const shortcuts = [
    ...gaps.filter((g) => g.need !== "item").map((g) => ({
      key: `${g.need}-${g.pos}`, kind: g.need, pos: g.pos, label: `Escolher ${KIND_LABEL[g.need].toLowerCase()} da Pos ${g.pos}` })),
    ...(itemGaps ? [{ key: "item", kind: "item", usable: true, label: `Escolher item (${plural(itemGaps, "lane sem", "lanes sem")})` }] : []),
  ];
  const isOwned = (kind, id) => !!owned?.has(`${kind}:${id}`);
  const lockedPro = (c) => (c.kind === "pro" && me.single_locks?.[c.card_id] ? `vença a etapa ${me.single_locks[c.card_id]} do Modo Carreira` : null);
  const boughtSingles = new Set((me.single_purchases ?? []).map(([kind, id]) => `${kind}:${id}`));
  const blockedSingle = (c) => boughtSingles.has(`${c.kind}:${c.card_id}`) ? "Já comprada nesta janela" : lockedPro(c);
  // disponíveis primeiro, bloqueados no fim
  const pool = !picker ? [] : Object.values(cat[picker.kind])
    .filter((d) => !picker.pos || (picker.kind === "pro" ? d.position === picker.pos : d.positions?.includes(picker.pos)))
    .filter((d) => !picker.usable || d.tier === "complete" || d.cost <= cat.rules.starting_gold)
    .filter((d) => !picker.onlyNew || !isOwned(picker.kind, d.id))
    .map((d) => ({ id: `cat:${picker.kind}:${d.id}`, kind: picker.kind, card_id: d.id, rarity: "common" }))
    .sort((a, b) => Number(!!blockedSingle(a)) - Number(!!blockedSingle(b)));

  const buySingle = async (card) => {
    const def = cat[card.kind][card.card_id];
    const ok = await confirm({ sure: "compras", title: "Comprar pacote avulso", confirmLabel: `Comprar por ${singlePrice} Pontos`,
      body: <p>Uma cópia <b>Comum</b> de <b>{def.name}</b> ({KIND_LABEL[card.kind]}) por <b>{singlePrice} Pontos</b>.</p> });
    if (!ok) return;
    send(async () => stage([[await api("shop/single", { kind: card.kind, card_id: card.card_id })]], false));
  };

  const jump = (ref) => {
    ref.current?.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "start" });
    ref.current?.focus({ preventScroll: true });
  };

  return (
    <div className="grid shop">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head"><h1 style={{ margin: 0 }}>Loja</h1><HelpLink ctx={ctx} place="loja" /></div>
        <span className="small muted">Gasta Pontos · você tem <Coin kind="points" value={me.points} /></span>
      </div>
      <FounderBanner ctx={ctx} />
      <nav className="shop-jump" aria-label="Ir para a vitrine">
        <button type="button" onClick={() => jump(chestsRef)}>Baús</button>
        {th && <button type="button" onClick={() => jump(themedRef)}>Temáticos</button>}
        <button type="button" onClick={() => jump(singleRef)}>Avulso</button>
      </nav>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      {starter.left > 0 && (
        <section className="panel grid starter-pack" data-guide="loja.starter">
          <div className="row panel-head"><h3>Pacote inicial · {starter.total - starter.left}/{starter.total} abertos</h3><Art name={OWN.chest.closed} size="88px" /></div>
          <p className="small muted" style={{ margin: 0 }}>
            Seus primeiros {starter.total} baús são grátis e aleatórios. Eles trazem a base do time; o que faltar, o
            Guia mostra como completar com a Forja, o pacote avulso e os baús temáticos.
          </p>
          <ol className="starter-steps">
            {Array.from({ length: starter.total }, (_, i) => (
              <li key={i} className={i < starter.total - starter.left ? "done" : i + 1 === starter.next ? "next" : ""}>
                {i < starter.total - starter.left ? <span aria-hidden="true">✓</span> : <Glyph id="chest" size={14} />} Baú {i + 1}{i < starter.total - starter.left && <span className="sr-only"> (aberto)</span>}
              </li>
            ))}
          </ol>
          <div className="row">
            <button className="primary" data-guide="loja.starter-open" disabled={busy} onClick={() => send(async () => stage([await api("shop/chest", { source: "starter" })]))}>
              <Glyph id="chest" size={16} /> Abrir o baú {starter.next}
            </button>
            {starter.left > 1 && <button disabled={busy} onClick={() => openChests("starter", starter.left)}>{starter.left === starter.total ? `Abrir os ${starter.left}` : `Abrir os ${starter.left} restantes`}</button>}
          </div>
        </section>
      )}

      {me.mission_chests > 0 && (
        <section className="panel grid" aria-labelledby="mission-chests-title">
          <h3 id="mission-chests-title">Baús de missão</h3>
          <button type="button" className="primary" disabled={busy}
            onClick={() => openChests("mission", Math.min(me.mission_chests, maxChests))}>
            <Glyph id="chest" size={16} />
            {me.mission_chests > maxChests ? `Abrir ${maxChests} de ${me.mission_chests} baús de missão`
              : me.mission_chests === 1 ? "Abrir baú de missão" : `Abrir ${me.mission_chests} baús de missão`}
          </button>
        </section>
      )}
      <button type="button" className="primary shop-free" data-guide="loja.free-chest" disabled={freeLeft <= 0 || busy}
        onClick={() => openChests("free", freeLeft)}>
        <Glyph id="chest" size={20} />
        {freeLeft > 1 ? `Abrir os ${freeLeft} baús grátis de hoje` : freeLeft === 1 ? "Abrir o baú grátis de hoje"
          : `Baú grátis de hoje aberto · volta às ${hour(t.resets_at)}`}
      </button>
      {bonusRate > 0 && <p className="small muted">Cada baú comum, incluindo o grátis, tem {pctOdd(bonusRate)} de chance de trazer uma carta extra Rara ou melhor. A carta extra nunca é um item.</p>}

      <section ref={chestsRef} tabIndex={-1} className="panel grid vitrine main-chest" data-guide="loja.chests" aria-labelledby="shop-chest-title">
        <h3 id="shop-chest-title">Baú Dotinha86 · {me.prices.chest_cards} cartas · {price} Pontos</h3>
        <div className="chest-body">
          <Art name={OWN.chest.closed} size="var(--chest-art)" />
          <div className="grid chest-info">
            <Odds title="Heróis, pros e times" odds={me.prices.chest_odds} />
            <Odds title="Itens" odds={me.prices.item_odds} />
            {me.pity?.enabled && (
              <div className="pity grid" title="O pacote inicial e a carta bônus ficam fora da sorte acumulada. A garantia nunca cai no meio de um baú.">
                <b className="small">Sorte acumulada</b>
                <PityBar label="Épica ou melhor" x={me.pity.epic} tone="epica" />
                <PityBar label="Lendária" x={me.pity.legendary} tone="lendaria" />
              </div>
            )}
            {maxBuy > 0 ? (
              <>
                <div className="qty" role="group" aria-label="Quantos baús" aria-describedby="shop-qty-why">
                  {Array.from({ length: maxChests }, (_, i) => i + 1).map((n) => (
                    <button key={n} type="button" className={n === q ? "on" : ""} aria-pressed={n === q} disabled={!!lockOf(n)}
                      aria-label={`${plural(n, "baú", "baús")}${lockOf(n) ? `, indisponível: ${lockOf(n)}` : ""}`}
                      title={lockOf(n) ?? undefined} onClick={() => setQty(n)}>{n}</button>
                  ))}
                </div>
                <p id="shop-qty-why" className="small muted why-line">{lockNotes.join(" · ")}</p>
                <div className="row buy-row">
                  <button type="button" className="primary buy" disabled={busy} onClick={buyChests}>
                    <Glyph id="coin" size={18} /> Comprar {plural(q, "baú", "baús")} · {q * price} Pontos
                  </button>
                  <DayCounter label="Comprados hoje" value={t.chests_bought} cap={t.chests_cap} hint={`Baús comprados hoje${vipCap(me, "chests")}`} />
                </div>
              </>
            ) : dayLeft <= 0 ? (
              <SoldOut title={`Os ${t.chests_cap} baús de hoje já foram comprados`}>
                Volta às {hour(t.resets_at)}. Comuns e temáticos contam juntos.{!me.vip && ` Dotinha+: ${maxChests} por dia.`}
              </SoldOut>
            ) : (
              <SoldOut title={`Faltam ${price - me.points} Pontos para um baú`}>Os Pontos vêm das partidas.</SoldOut>
            )}
          </div>
        </div>
      </section>

      {th && (
        <section ref={themedRef} tabIndex={-1} className="panel grid vitrine" data-guide="loja.themed" aria-labelledby="shop-themed-title">
          <h3 id="shop-themed-title">Baús temáticos · {th.cards} cartas · {th.price} Pontos</h3>
          <p className="small muted" style={{ margin: 0 }}>Cartas de um tipo só, com as chances normais de raridade. Contam no limite de baús do dia.</p>
          <div className="tiles" role="group" aria-label="Tema do baú">
            {Object.keys(th.chests).map((k) => (
              <button key={k} type="button" className={`tile ${theme === k ? "on" : ""}`} aria-pressed={theme === k} aria-label={themeShort(k)} onClick={() => setTheme(k)}>
                {k === "position" ? <PosGlyph pos={themePos} size={28} /> : <Glyph id={THEME_ICON[k] ?? "chest"} size={28} />}
                <span aria-hidden="true">{themeShort(k)}</span>
              </button>
            ))}
          </div>
          {theme === "position" && (
            <div className="lanes-pick" role="group" aria-label="Posição">
              {POSITIONS.map((p) => (
                <button key={p} type="button" className={themePos === p ? "on" : ""} aria-pressed={themePos === p} aria-label={`Posição ${p}`} onClick={() => setThemePos(p)}>
                  <PosGlyph pos={p} size={20} /> <span aria-hidden="true">Pos {p}</span>
                </button>
              ))}
            </div>
          )}
          {themedMax > 0 ? (
            <>
              <div className="row buy-row">
                <div className="stepper" role="group" aria-label="Quantos baús temáticos">
                  <span className="small" aria-hidden="true">Quantos?</span>
                  <button type="button" aria-label="Um baú a menos" aria-disabled={tq <= 1} onClick={() => tq > 1 && setThemedQty(tq - 1)}>−</button>
                  <output aria-live="polite">{tq}</output>
                  <button type="button" aria-label="Um baú a mais" aria-disabled={tq >= themedMax} onClick={() => tq < themedMax && setThemedQty(tq + 1)}>+</button>
                </div>
                <button type="button" className="buy" disabled={busy} onClick={buyThemed}>
                  <Glyph id="coin" size={18} /> Comprar {plural(tq, "baú", "baús")} {themeName} · {tq * th.price} Pontos
                </button>
              </div>
              {themedWhy && <p className="small muted why-line">{themedWhy}</p>}
            </>
          ) : dayLeft <= 0 ? (
            <SoldOut title="Limite de baús de hoje atingido">Volta às {hour(t.resets_at)}. Comuns e temáticos contam juntos.</SoldOut>
          ) : (
            <SoldOut title={`Faltam ${th.price - me.points} Pontos para um baú temático`}>Os Pontos vêm das partidas.</SoldOut>
          )}
        </section>
      )}

      <section ref={singleRef} tabIndex={-1} className="panel grid vitrine" aria-labelledby="shop-single-title">
        <h3 id="shop-single-title">Pacote avulso · você escolhe a carta · {singlePrice} Pontos</h3>
        <div className="single-body">
          <Art name={OWN.pack.case} size="var(--pack-art)" />
          <div className="grid">
            <p className="small muted" style={{ margin: 0 }}>A cópia Comum da carta que você escolher. Pro-player que é adversário no
              Modo Carreira só depois de você vencê-lo. O limite renova de 8 em 8 horas (00h, 08h e 16h de Brasília).</p>
            <div className="row">
              <DayCounter label="Nesta janela" value={t.singles_bought} cap={t.singles_cap} hint={`Até ${t.singles_cap} cartas diferentes por janela de 8 h`} />
              <span className="small muted">Renova às {hour(t.singles_resets_at)}</span>
            </div>
          </div>
        </div>
        {singlesLeft <= 0 ? (
          <SoldOut title={`Os ${t.singles_cap} pacotes desta janela já foram comprados`}>Renova às {hour(t.singles_resets_at)}.</SoldOut>
        ) : me.points < singlePrice ? (
          <SoldOut title={`Faltam ${singlePrice - me.points} Pontos para um pacote`}>Os Pontos vêm das partidas.</SoldOut>
        ) : (
          <>
            <div className="tiles">
              {Object.entries(KIND_LABEL).map(([k, l]) => (
                <button key={k} type="button" className="tile" disabled={busy} onClick={() => setPicker({ kind: k, onlyNew: false })}>
                  <Glyph id={KIND_ICON[k]} size={28} />
                  <span>Escolher {l.toLowerCase()}</span>
                </button>
              ))}
            </div>
            {shortcuts.length > 0 && (
              <div className="gaps">
                <b className="small">Falta no seu deck</b>
                <div className="row">
                  {shortcuts.slice(0, MAX_SHORTCUTS).map((s) => (
                    <button key={s.key} type="button" className="chip" disabled={busy}
                      onClick={() => setPicker({ kind: s.kind, pos: s.pos, usable: s.usable, onlyNew: s.kind !== "item" })}>{s.label}</button>
                  ))}
                  {shortcuts.length > MAX_SHORTCUTS && <span className="small muted">e mais {shortcuts.length - MAX_SHORTCUTS}: veja o Guia</span>}
                </div>
              </div>
            )}
          </>
        )}
      </section>

      {opening && (
        <OpeningOverlay cat={cat} batches={opening.batches} isNew={opening.isNew} forgeCount={opening.forge}
          openAll={!!me.perks?.includes("open_all")}
          skipChest={!!me.perks?.includes("skip_open")}
          flipAll={!!me.perks?.includes("flip_all")} ctx={ctx}
          onSettled={() => loadOwned().catch(() => {})}
          onClose={(pending) => { setOpening(null); if (pending === true) notify("As cartas já estão na sua Coleção"); }} />
      )}

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat}
        title={picker ? `Pacote avulso: ${KIND_LABEL[picker.kind]}${picker.pos ? ` da Pos ${picker.pos}` : ""}` : "Pacote avulso"}
        cards={pool} onPick={buySingle} rarityFilter={false}
        toolbar={picker && (
          <div className="chips">
            <button type="button" className={`chip ${picker.onlyNew ? "on" : ""}`} aria-pressed={picker.onlyNew}
              onClick={() => setPicker((p) => ({ ...p, onlyNew: !p.onlyNew }))}>Só as que não tenho</button>
          </div>
        )}
        blocked={blockedSingle}
        reason={(c) => (isOwned(c.kind, c.card_id) ? "você já tem" : "nova para o álbum")} />
    </div>
  );
}
