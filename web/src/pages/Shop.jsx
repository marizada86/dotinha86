import { useEffect, useRef, useState } from "react";
import { FounderBanner } from "../Founder.jsx";
import { KIND_LABEL, RARITIES, RARITY_LABEL, api, vipCap } from "../api.js";
import { Glyph, PosGlyph } from "../Icons.jsx";
import { CardPicker, Coin, DayCounter } from "../ui.jsx";
import Tip from "../Tip.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import { useGuideProgress } from "../guide/Guide.jsx";
import OpeningOverlay from "../OpeningOverlay.jsx";
import { ChestPreview } from "../ChestOpening.jsx";
import { OWN, ownSet, preloadOpening } from "../ownArt.js";
import "../shop.css";

// Loja (Pontos) em fileiras (PLAN-DOTA86-074 lote C): pacote inicial em destaque; baú grátis, Dotinha86 e missão;
// os quatro temáticos; e a escolha de uma carta (pacote avulso). A compra de vários baús é uma chamada só (`count`).
// A abertura é uma sobreposição sobre o Altar (OpeningOverlay): um baú por vez.
// Pacote inicial (PLAN-DOTA86-013, D1): 5 baús comuns aleatórios; me.starter.next é o número do próximo (1–5).
// Pro-player e time no avulso: quem a conta já venceu na Carreira e quem não joga nela (me.single_allowed, do servidor).
const POSITIONS = [1, 2, 3, 4, 5];
const KIND_ICON = { pro: "swords", hero: "shield-ok", team: "throne", item: "anvil" };
const MAX_SHORTCUTS = 4;
const SINGLE_LABEL = { pro: "Pro", hero: "Herói", team: "Time", item: "Item" };
const BEATEN_ONLY = { pro: "pro-players", team: "times" };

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

// Chances por carta, só quando o jogador pede (mouse, teclado ou toque): gema de cada raridade (bíblia §2.4).
function Odds({ groups, note }) {
  return (
    <span className="shop-odds">
      <Tip text={(
        <>
          {groups.map(([title, odds]) => (
            <span key={title} className="odds">
              <span className="odds-title">{title} (por carta)</span>
              {RARITIES.filter((r) => odds[r] != null).map((r) => (
                <span key={r} className={`odd ${r}`}><i className="rgem" aria-hidden="true" />{RARITY_LABEL[r]} <b>{pctOdd(odds[r])}</b></span>
              ))}
            </span>
          ))}
          {note && <span className="odds-note">{note}</span>}
        </>
      )}>Chances</Tip>
    </span>
  );
}

// Cartão de um baú: arte, nome, preço, o botão e as chances sob demanda.
function ChestCard({ title, sub, art, odds, children, ...rest }) {
  return (
    <article className="chest-card" {...rest}>
      <header><h3>{title}</h3>{odds}</header>
      <div className="chest-card-body">
        {art}
        <div className="chest-card-info">
          {sub && <p className="small muted">{sub}</p>}
          {children}
        </div>
      </div>
    </article>
  );
}

function Stepper({ label, value, max, onChange, why }) {
  return (
    <div className="stepper" role="group" aria-label={label} title={why || undefined}>
      <button type="button" aria-label="Um baú a menos" aria-disabled={value <= 1} onClick={() => value > 1 && onChange(value - 1)}>−</button>
      <output aria-live="polite">{value}</output>
      <button type="button" aria-label="Um baú a mais" aria-disabled={value >= max} onClick={() => value < max && onChange(value + 1)}>+</button>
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
  const [themePos, setThemePos] = useState(1);
  const [themedQty, setThemedQty] = useState(1);
  const inFlight = useRef(false);
  const openingTrigger = useRef(null);
  const titleRef = useRef(null);
  const freeChestRef = useRef(null);

  const loadOwned = async () => {
    const [cs, forge] = await Promise.all([api("collection"), api("combat/forge")]);
    setOwned(new Set(cs.map((c) => `${c.kind}:${c.card_id}`)));
    setFound(new Set(forge.items.filter((i) => i.owned).map((i) => i.item_id)));     // posse atual: a Forja exige a carta
    setForgeable(new Set(forge.items.filter((i) => i.forgeable).map((i) => i.item_id)));
  };
  useEffect(() => { loadOwned().catch((e) => setError(e.message)); preloadOpening(); }, []);

  // `lists`: uma lista de cartas por baú, na ordem em que saíram. O que é NOVO e o que dá para forjar é calculado AGORA, com
  // o que o jogador tinha antes (depois da abertura a coleção já inclui as cartas).
  const stage = (lists, chest = true, canHaveBonus = false, theme) => {
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of lists.flat()) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    const newItems = lists.flat().filter((c) => c.kind === "item" && !found.has(c.card_id) && forgeable.has(c.card_id));
    const batches = lists.map((cards) => ({
      cards, chest, theme, bonusId: canHaveBonus ? cards[me.prices.chest_cards]?.id : undefined,
    }));
    setOpening({ batches, isNew, forge: new Set(newItems.map((c) => c.card_id)).size });
  };

  // Um pedido por vez: o segundo clique não compra de novo.
  const send = async (work) => {
    if (inFlight.current) return;
    inFlight.current = true;
    openingTrigger.current = document.activeElement;
    setSending(true);
    setError("");
    try { await work(); } catch (e) { setError(e.message); notify(e.message, "error"); }
    try { await refresh(); guide.reload(); } finally { inFlight.current = false; setSending(false); }
  };
  // Sem aviso de sucesso: ele entregaria a carta antes de o baú abrir.
  const openChests = (source, count, extra = {}) => send(async () => {
    const lists = await api("shop/chest", { source, count, ...extra });
    stage(lists, true, ["free", "paid", "mission"].includes(source), source === "themed" ? extra.theme : undefined);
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
  // por que o botão de comprar não passa daqui (ou nem funciona)
  const buyWhy = (cost, max) => (dayLeft <= 0 ? `Limite de hoje atingido: volta às ${hour(t.resets_at)}`
    : me.points < cost ? `Faltam ${cost - me.points} Pontos`
    : max >= dayLeft ? `Máximo agora: restam ${dayLeft} hoje` : `Para ${max + 1}: faltam ${(max + 1) * cost - me.points} Pontos`);
  const chestWhy = `${buyWhy(price, maxBuy)}${!me.vip && maxChests > t.chests_cap ? ` · Dotinha+: ${maxChests} por dia` : ""}`;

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

  const buyThemed = async (theme) => {
    const themeName = theme === "position" ? `da Pos ${themePos}` : `de ${themeShort(theme)}`;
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
  // pro-player e time: só os que o servidor vende entram na lista; herói e item, todos
  const allowed = { pro: new Set(me.single_allowed?.pro), team: new Set(me.single_allowed?.team) };
  const sellable = (kind, id) => !allowed[kind] || allowed[kind].has(id);
  const boughtSingles = new Set((me.single_purchases ?? []).map(([kind, id]) => `${kind}:${id}`));
  const blockedSingle = (c) => (boughtSingles.has(`${c.kind}:${c.card_id}`) ? "Já comprada nesta janela" : null);
  const singleWhy = singlesLeft <= 0 ? `Os ${t.singles_cap} pacotes desta janela já foram comprados: renova às ${hour(t.singles_resets_at)}`
    : me.points < singlePrice ? `Faltam ${singlePrice - me.points} Pontos para um pacote` : "";
  // disponíveis primeiro, bloqueados no fim
  const pool = !picker ? [] : Object.values(cat[picker.kind])
    .filter((d) => sellable(picker.kind, d.id))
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

  const odds = me.prices;
  const bonusNote = bonusRate > 0 ? `${pctOdd(bonusRate)} de chance de uma carta extra Rara ou melhor (nunca um item).` : "";
  const bothOdds = [["Heróis, pros e times", odds.chest_odds], ["Itens", odds.item_odds]];
  const themedOdds = { items: [["Itens", odds.item_odds]], pros: [["Pro-players", odds.chest_odds]],
    heroes: [["Heróis", odds.chest_odds]], position: [["Pros e heróis", odds.chest_odds]] };
  const missions = Math.min(me.mission_chests ?? 0, maxChests);
  const opened = starter.total - starter.left;

  const openingReturnTarget = () => {
    const trigger = openingTrigger.current;
    if (trigger?.isConnected && trigger !== document.body && !trigger.matches(":disabled")) return trigger;
    const freeChest = freeChestRef.current;
    return freeChest?.isConnected && !freeChest.disabled ? freeChest : titleRef.current;
  };

  return (
    <div className="grid shop shop-page">
      <div className="row shop-head">
        <div className="row page-head"><h1 ref={titleRef} tabIndex={-1} style={{ margin: 0 }}>Loja</h1><HelpLink ctx={ctx} place="loja" /></div>
        <span className="small muted">Gasta Pontos · você tem <Coin kind="points" value={me.points} /></span>
      </div>
      <FounderBanner ctx={ctx} />
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      {starter.left > 0 && (
        <section className="panel starter-pack" data-guide="loja.starter" aria-labelledby="shop-starter-title">
          <div className="row shop-head">
            <h3 id="shop-starter-title">Pacote inicial · {opened}/{starter.total} abertos · grátis</h3>
            <div className="row">
              <button className="primary" data-guide="loja.starter-open" disabled={busy} onClick={() => send(async () => stage([await api("shop/chest", { source: "starter" })]))}>
                <Glyph id="chest" size={16} /> Abrir o baú {starter.next}
              </button>
              {starter.left > 1 && <button disabled={busy} onClick={() => openChests("starter", starter.left)}>{starter.left === starter.total ? `Abrir os ${starter.left}` : `Abrir os ${starter.left} restantes`}</button>}
            </div>
          </div>
          <ol className="starter-chests">
            {Array.from({ length: starter.total }, (_, i) => (
              <li key={i} className={i < opened ? "done" : i === opened ? "next" : ""}>
                <Art name={i < opened ? OWN.chest.open : OWN.chest.closed} size="var(--starter-art)" />
                <span className="small">Baú {i + 1} · {i < opened ? "aberto" : "fechado"}</span>
              </li>
            ))}
          </ol>
        </section>
      )}

      <div className="shop-row shop-row-3">
        <ChestCard title="Baú grátis" sub={`${odds.chest_cards} cartas · ${t.free_chests_cap} por dia`}
          art={<Art name={freeLeft > 0 ? OWN.chest.closed : OWN.chest.open} size="var(--card-art)" />}
          odds={<Odds groups={bothOdds} note={bonusNote} />}>
          <button ref={freeChestRef} type="button" className="primary shop-free" data-guide="loja.free-chest" disabled={freeLeft <= 0 || busy}
            onClick={() => openChests("free", freeLeft)}>
            <Glyph id="chest" size={18} />
            {freeLeft > 1 ? `Abrir os ${freeLeft} de hoje` : freeLeft === 1 ? "Abrir o de hoje" : `Aberto · volta às ${hour(t.resets_at)}`}
          </button>
        </ChestCard>

        <ChestCard title="Baú Dotinha86" data-guide="loja.chests" sub={<>{odds.chest_cards} cartas · {price} Pontos · <span title={`Baús comprados hoje, comuns e temáticos${vipCap(me, "chests")}`}>hoje {t.chests_bought}/{t.chests_cap}</span></>}
          art={<Art name={OWN.chest.closed} size="var(--card-art)" />}
          odds={<Odds groups={bothOdds} note={bonusNote} />}>
          <div className="row buy-row">
            <Stepper label="Quantos baús" value={q} max={maxBuy} onChange={setQty} why={chestWhy} />
            <button type="button" className="primary buy" disabled={busy || maxBuy <= 0} onClick={buyChests}>
              <Glyph id="coin" size={18} /> {q * price}
              <span className="sr-only"> Pontos: comprar {plural(q, "baú", "baús")}</span>
            </button>
          </div>
          {maxBuy <= 0 && <p className="small muted">{chestWhy}</p>}
        </ChestCard>

        <ChestCard title="Baú de missão" sub={`${odds.chest_cards} cartas · ganho nas missões`}
          art={<Art name={OWN.chest.closed} size="var(--card-art)" />}
          odds={<Odds groups={bothOdds} note={bonusNote} />}>
          <button type="button" className="primary" disabled={busy || missions <= 0} onClick={() => openChests("mission", missions)}>
            <Glyph id="chest" size={18} />
            {missions <= 0 ? "Nenhum para abrir" : me.mission_chests > maxChests ? `Abrir ${maxChests} de ${me.mission_chests}`
              : missions === 1 ? "Abrir 1" : `Abrir os ${missions}`}
          </button>
        </ChestCard>
      </div>

      {me.pity?.enabled && (
        <div className="panel pity-strip" title="Vale para todos os baús. O pacote inicial e a carta bônus ficam fora. A garantia nunca cai no meio de um baú.">
          <b className="small">Sorte acumulada</b>
          <PityBar label="Épica ou melhor" x={me.pity.epic} tone="epica" />
          <PityBar label="Lendária" x={me.pity.legendary} tone="lendaria" />
        </div>
      )}

      {th && (
        <section className="shop-themed" data-guide="loja.themed" aria-labelledby="shop-themed-title">
          <div className="row shop-head">
            <h3 id="shop-themed-title">Temáticos · {th.cards} cartas · {th.price} Pontos</h3>
            <div className="row">
              <span className="small muted">{themedMax > 0 ? (tq >= themedMax ? buyWhy(th.price, themedMax) : "Contam no limite de baús do dia") : buyWhy(th.price, themedMax)}</span>
              <Stepper label="Quantos baús temáticos" value={tq} max={themedMax} onChange={setThemedQty} />
            </div>
          </div>
          <div className="shop-row shop-row-4">
            {Object.keys(th.chests).map((k) => (
              <ChestCard key={k} title={themeShort(k)}
                art={Object.hasOwn(OWN.chestThemes, k) ? <ChestPreview theme={k} size={56} />
                  : k === "position" ? <PosGlyph pos={themePos} size={40} /> : <Glyph id={THEME_ICON[k] ?? "chest"} size={40} />}
                odds={<Odds groups={themedOdds[k] ?? bothOdds} />}>
                {k === "position" && (
                  <div className="lanes-pick" role="group" aria-label="Posição">
                    {POSITIONS.map((p) => (
                      <button key={p} type="button" className={themePos === p ? "on" : ""} aria-pressed={themePos === p} aria-label={`Posição ${p}`} onClick={() => setThemePos(p)}>{p}</button>
                    ))}
                  </div>
                )}
                <button type="button" className="buy" disabled={busy || themedMax <= 0} onClick={() => buyThemed(k)}>
                  <Glyph id="coin" size={18} /> {tq * th.price}
                  <span className="sr-only"> Pontos: comprar {plural(tq, "baú", "baús")} de {themeShort(k)}</span>
                </button>
              </ChestCard>
            ))}
          </div>
        </section>
      )}

      <section className="panel shop-single" aria-labelledby="shop-single-title">
        <Art name={OWN.pack.case} size="var(--pack-art)" />
        <div className="grid">
          <div className="row shop-head">
            <h3 id="shop-single-title">Escolher uma carta · {singlePrice} Pontos</h3>
            <div className="row" title={`O limite renova de 8 em 8 horas (00h, 08h e 16h de Brasília). Próxima: ${hour(t.singles_resets_at)}`}>
              <DayCounter label="Nesta janela" value={t.singles_bought} cap={t.singles_cap} hint={`Até ${t.singles_cap} cartas diferentes por janela de 8 h`} />
              <span className="small muted">Renova às {hour(t.singles_resets_at)}</span>
            </div>
          </div>
          <p className="small muted" style={{ margin: 0 }}>{singleWhy || "A cópia Comum que você escolher. Pro e Time da Carreira: só depois de vencer."}</p>
          <div className="row">
            {Object.entries(SINGLE_LABEL).map(([k, l]) => (
              <button key={k} type="button" className="single-kind" disabled={busy || !!singleWhy} onClick={() => setPicker({ kind: k, onlyNew: false })}>
                <Glyph id={KIND_ICON[k]} size={20} /> {l}
              </button>
            ))}
            {!singleWhy && shortcuts.length > 0 && (
              <span className="row gaps">
                <b className="small">Falta no seu deck:</b>
                {shortcuts.slice(0, MAX_SHORTCUTS).map((s) => (
                  <button key={s.key} type="button" className="chip" disabled={busy}
                    onClick={() => setPicker({ kind: s.kind, pos: s.pos, usable: s.usable, onlyNew: s.kind !== "item" })}>{s.label.replace(/^Escolher /, "")}</button>
                ))}
                {shortcuts.length > MAX_SHORTCUTS && <span className="small muted">e mais {shortcuts.length - MAX_SHORTCUTS}</span>}
              </span>
            )}
          </div>
        </div>
      </section>

      {opening && (
        <OpeningOverlay cat={cat} batches={opening.batches} isNew={opening.isNew} forgeCount={opening.forge}
          openAll={!!me.perks?.includes("open_all")}
          skipChest={!!me.perks?.includes("skip_open")}
          flipAll={!!me.perks?.includes("flip_all")} ctx={ctx}
          returnFocus={openingReturnTarget}
          onSettled={() => loadOwned().catch(() => {})}
          onClose={(pending) => { setOpening(null); if (pending === true) notify("As cartas já estão na sua Coleção"); }} />
      )}

      <CardPicker open={!!picker} onClose={() => setPicker(null)} cat={cat}
        title={picker ? `Pacote avulso: ${KIND_LABEL[picker.kind]}${picker.pos ? ` da Pos ${picker.pos}` : ""}` : "Pacote avulso"}
        cards={pool} onPick={buySingle} rarityFilter={false}
        toolbar={picker && (
          <>
            <div className="chips">
              <button type="button" className={`chip ${picker.onlyNew ? "on" : ""}`} aria-pressed={picker.onlyNew}
                onClick={() => setPicker((p) => ({ ...p, onlyNew: !p.onlyNew }))}>Só as que não tenho</button>
            </div>
            {BEATEN_ONLY[picker.kind] && (
              <p className="small muted" style={{ margin: 0 }}>
                Aqui estão os {BEATEN_ONLY[picker.kind]} que não jogam no Modo Carreira e os que você já venceu nele.
                {picker.kind === "team" && " Times da Carreira aparecem a partir do Campeonato Regional."}
              </p>
            )}
          </>
        )}
        blocked={blockedSingle}
        reason={(c) => (isOwned(c.kind, c.card_id) ? "você já tem" : "nova para o álbum")} />
    </div>
  );
}
