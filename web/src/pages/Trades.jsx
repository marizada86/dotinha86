import { useCallback, useEffect, useRef, useState } from "react";
import CardArt from "../CardArt.jsx";
import { OWN } from "../ownArt.js";
import { EmptyState } from "../ui.jsx";
import { api, cardInfo, KIND_LABEL, RARITY_LABEL } from "../api.js";
import MarketFeed from "./MarketFeed.jsx";
import "../market.css";

const STATUS = { pending: "Pendente", accepted: "Aceita", declined: "Recusada", cancelled: "Cancelada",
  countered: "Substituída", expired: "Expirada", invalid: "Invalidada" };
const TABS = [["in", "Recebidas"], ["out", "Enviadas"], ["history", "Histórico"]];
const DEFAULT_FILTER = { nick: "", card: "", kind: "", rarity: "", status: "" };
const moment = (value) => new Date(value).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });

export function MarketCard({ cat, card }) {
  return <span className="market-card">
    <span className={`thumb market-thumb rar-frame rar-${card.rarity}`}><CardArt as="span" cat={cat} card={card} width={82} height={46} /></span>
    <span><b>{cardInfo(cat, card).name}</b><br /><small>{RARITY_LABEL[card.rarity]} · {KIND_LABEL[card.kind]}
      {card.kind === "pro" && card.level != null ? ` · nível ${card.level}` : ""}
      {card.durability != null ? ` · ${card.durability}/${card.durability_max}` : ""}</small></span>
  </span>;
}

export default function Trades({ ctx, marketTarget }) {
  const [data, setData] = useState(null);
  const [own, setOwn] = useState([]);
  const [query, setQuery] = useState(marketTarget || "");
  const [other, setOther] = useState(null);
  const [tab, setTab] = useState("in");
  const [view, setView] = useState("trades");
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState(DEFAULT_FILTER);
  const [applied, setApplied] = useState(DEFAULT_FILTER);
  const [selected, setSelected] = useState(null);
  const [draft, setDraft] = useState(null);
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const retry = useRef(null);
  const enabled = ctx.me.market;
  const load = useCallback(async () => {
    const query = new URLSearchParams({ ...applied, history: page });
    const [state, inv] = await Promise.all([api(`market/trades?${query}`), api("market/trades/inventory")]);
    setData(state);
    setOwn(inv.cards);
  }, [applied, page]);
  useEffect(() => {
    if (enabled) load().catch((err) => setError(err.message));
  }, [enabled, load]);
  useEffect(() => {
    if (!enabled || !marketTarget || !/^[A-Za-z0-9_-]{1,16}$/.test(marketTarget)) return;
    let active = true;
    api(`market/trades/inventory?nick=${encodeURIComponent(marketTarget)}`).then((result) => { if (active) setOther(result); })
      .catch((err) => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [enabled, marketTarget]);
  useEffect(() => {
    setReady(false);
    if (!selected?.review_until) return;
    const timer = setTimeout(() => setReady(true), Math.max(0, new Date(selected.review_until).getTime() - Date.now()));
    return () => clearTimeout(timer);
  }, [selected]);

  async function run(action) {
    if (busy) return;
    setBusy(true);
    setError("");
    setStatus("");
    try { await action(); }
    catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  async function action(trade, kind) {
    const result = await api("market/trades/action", { trade_id: trade.id, action: kind });
    setSelected(result);
    await load();
  }

  function compose(cards, parent = null) {
    setDraft({ cards, parent, offered: [], requested: [] });
    setSelected(null);
  }

  function proposeFromFeed(entry) {
    setView("trades");
    compose({ nick: entry.nick, cards: [entry.card] });
    setDraft((old) => ({ ...old, requested: [entry.card.id] }));
  }

  function toggle(side, id) {
    setDraft((old) => ({ ...old, [side]: old[side].includes(id) ? old[side].filter((key) => key !== id) : [...old[side], id] }));
  }

  if (!enabled) return <section className="panel"><h1>Trocas</h1><p>Trocas estão disponíveis para as contas convidadas do piloto.</p></section>;
  let rows = [];
  if (data) rows = tab === "history" ? data.history : data.pending.filter((trade) => trade.sent === (tab === "out"));

  const sections = ctx.me.market_feed && <nav className="market-tabs" aria-label="Seção do Mercado">{[["trades", "Trocas"], ["feed", "Feed de drops"]].map(([key, label]) =>
    <button key={key} type="button" aria-pressed={view === key} onClick={() => setView(key)}>{label}</button>)}</nav>;
  if (view === "feed" && ctx.me.market_feed) return <div className="grid market-page"><h1>Trocas</h1>{sections}
    {error && <p className="bad" role="alert">{error}</p>}
    <MarketFeed ctx={ctx} onPropose={proposeFromFeed} /></div>;

  return <div className="grid market-page">
    <h1>Trocas</h1>
    {sections}
    {error && <p className="bad" role="alert">{error}</p>}
    {status && <p role="status">{status}</p>}
    <section className="panel grid">
      <form className="market-actions" onSubmit={(event) => {
        event.preventDefault();
        void run(async () => { setOther(null); setOther(await api(`market/trades/inventory?nick=${encodeURIComponent(query.trim())}`)); });
      }}>
        <label>Vitrine de um jogador <input value={query} onChange={(event) => setQuery(event.target.value)} maxLength={16} placeholder="Nick" /></label>
        <button disabled={busy || !query.trim()}>Ver cartas</button>
      </form>
      {other && <div className="grid">
        <h2>Cartas de {other.nick}</h2>
        {other.cards.length ? <><div className="market-cards">{other.cards.map((card) => <MarketCard key={card.id} cat={ctx.cat} card={card} />)}</div>
          <button type="button" onClick={() => compose(other)}>Propor troca</button></> : <p>Nenhuma carta disponível.</p>}
      </div>}
      <details>
        <summary>Minha vitrine</summary>
        <label>Quem pode propor <select value={data?.policy ?? "none"} disabled={!data || busy}
          onChange={(event) => { const policy = event.target.value; void run(async () => { await api("market/trades/preferences", { policy }); await load(); }); }}>
          <option value="none">Ninguém</option><option value="friends">Só amigos</option><option value="public">Qualquer jogador</option>
        </select></label>
        {data?.policy === "none" && <p className="small warn" id="market-policy-reason">Para disponibilizar cartas, escolha antes em "Quem pode propor" quem pode enviar propostas.</p>}
        <div className="market-cards">
          {own.map((card) => <article key={card.id} className="market-tile"><MarketCard cat={ctx.cat} card={card} />
            {card.listed && !card.eligible && <p className="small warn">Parada: a carta está em deck, na defesa, travada ou quebrada.</p>}
            <button type="button" disabled={busy || (!card.listed && (!card.eligible || data?.policy === "none"))}
              aria-describedby={!card.listed && data?.policy === "none" ? "market-policy-reason" : undefined} onClick={() => run(async () => {
              await api("market/trades/listing", { card_id: card.id, listed: !card.listed }); await load();
            })}>{card.listed ? "Retirar da vitrine" : "Disponibilizar"}</button>
            {ctx.me.market_chat && card.listed && card.eligible && data?.policy !== "none" && <button type="button" onClick={() => {
              window.dispatchEvent(new CustomEvent("market-chat-share", { detail: { channel: "trades", id: card.id, title: cardInfo(ctx.cat, card).name } }));
            }}>Compartilhar carta</button>}</article>)}
        </div>
        {data && !own.length && <EmptyState art={OWN.collection.emptyShowcase} text="Nenhuma carta elegível." />}
      </details>
    </section>
    {draft && <form className="panel grid" onSubmit={(event) => {
      event.preventDefault();
      void run(async () => {
        const body = { nick: draft.cards.nick, parent: draft.parent, offered: draft.offered, requested: draft.requested };
        const key = JSON.stringify(body);
        if (retry.current?.key !== key) retry.current = { key, nonce: crypto.randomUUID() };
        await api("market/trades/create", { ...body, nonce: retry.current.nonce });
        retry.current = null;
        setDraft(null); setTab("out"); setStatus("Proposta enviada."); await load();
      });
    }}>
      <h2>{draft.parent ? "Contraproposta" : "Nova proposta"}</h2>
      <div className="market-columns">
        {[ ["offered", "Você entrega", own.filter((card) => card.eligible)], ["requested", "Você recebe", draft.cards.cards] ].map(([key, label, cards]) =>
          <fieldset key={key}><legend>{label} · valor {cards.filter((card) => draft[key].includes(card.id)).reduce((sum, card) => sum + card.value, 0)}</legend>
            {cards.map((card) => <label key={card.id} className="market-choice"><input type="checkbox" checked={draft[key].includes(card.id)}
              onChange={() => toggle(key, card.id)} /><MarketCard cat={ctx.cat} card={card} /></label>)}
          </fieldset>)}
      </div>
      <p className="muted">Pro-players negociados voltam ao nível 1. A proposta expira em 24 h.</p>
      <div className="market-actions"><button disabled={busy || !draft.offered.length || !draft.requested.length || draft.offered.length + draft.requested.length > 40}>Enviar proposta</button>
        <button type="button" onClick={() => setDraft(null)}>Cancelar edição</button></div>
    </form>}
    <nav className="market-tabs" aria-label="Propostas">{TABS.map(([key, label]) => <button key={key} type="button" aria-pressed={key === tab}
      onClick={() => { setTab(key); setSelected(null); }}>{label}</button>)}</nav>
    {tab === "history" && <form className="market-actions" onSubmit={(event) => { event.preventDefault(); setPage(1); setApplied(filter); }}>
      {[["nick", "Jogador"], ["card", "Carta"]].map(([key, label]) => <label key={key}>{label} <input value={filter[key]}
        onChange={(event) => setFilter({ ...filter, [key]: event.target.value })} /></label>)}
      {[["kind", "Tipo", KIND_LABEL], ["rarity", "Raridade", RARITY_LABEL], ["status", "Estado", STATUS]].map(([key, label, options]) =>
        <select key={key} aria-label={label} value={filter[key]} onChange={(event) => setFilter({ ...filter, [key]: event.target.value })}>
          <option value="">{label}</option>{Object.entries(options).map(([value, text]) => <option key={value} value={value}>{text}</option>)}
        </select>)}
      <button type="submit">Filtrar</button>
      <button type="button" disabled={page === 1} onClick={() => setPage(page - 1)}>Anteriores</button>
      <button type="button" disabled={!data?.more_history} onClick={() => setPage(page + 1)}>Próximas</button>
    </form>}
    {data && !rows.length && <p className="muted">{tab === "in" ? "Nenhuma proposta para você. Use a vitrine de um jogador para começar." : "Nenhuma proposta nesta visualização."}</p>}
    <div className="market-grid">{rows.map((trade) => <section className="panel grid" key={trade.id}>
      <b>{trade.sender} → {trade.recipient}</b>
      <span>{STATUS[trade.status]} · {trade.closed ? moment(trade.closed) : `vence em ${moment(trade.expires)}`}</span>
      <span>{trade.offered.length} × {trade.requested.length} cartas</span>
      <button onClick={() => setSelected(trade)}>Ver proposta #{trade.id}</button>
    </section>)}</div>
    {selected && <section className="panel grid">
      <h2>Proposta #{selected.id} · {STATUS[selected.status]}</h2>
      <div className="market-columns">{[["Você entrega", selected.sent ? selected.offered : selected.requested],
        ["Você recebe", selected.sent ? selected.requested : selected.offered]].map(([label, cards]) => <div className="grid" key={label}>
          <h3>{label} · valor {cards.reduce((sum, card) => sum + card.value, 0)}</h3>
          {cards.map((card) => <MarketCard key={card.id} cat={ctx.cat} card={card} />)}
        </div>)}</div>
      <div className="market-actions">
        {selected.status === "pending" && (selected.sent ? <button disabled={busy} onClick={() => run(() => action(selected, "cancel"))}>Cancelar proposta</button> : <>
          <button disabled={busy} onClick={() => run(() => action(selected, "decline"))}>Recusar</button>
          <button disabled={busy} onClick={() => compose({ nick: selected.sender, cards: selected.offered }, selected.id)}>Contrapropor</button>
          {selected.review_until ? <button disabled={busy || !ready} onClick={() => run(() => action(selected, "accept"))}>Confirmar troca</button>
            : <button disabled={busy} onClick={() => run(() => action(selected, "prepare"))}>Revisar aceite</button>}
        </>)}
        <button type="button" onClick={() => setSelected(null)}>Fechar detalhes</button>
      </div>
    </section>}
  </div>;
}
