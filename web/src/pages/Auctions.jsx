import { useEffect, useRef, useState } from "react";
import { api, cardInfo, gold, KIND_LABEL, RARITY_LABEL } from "../api.js";
import { MarketCard } from "./Trades.jsx";
import "../market.css";

const TABS = [["open", "Em leilão"], ["mine", "Meus anúncios"], ["bids", "Meus lances"], ["closed", "Encerrados"]];
const STATUS = { open: "Ativo", sold: "Vendido", expired: "Expirado", cancelled: "Retirado" };
const DEFAULT_FILTERS = { q: "", kind: "", rarity: "", sort: "ending", min: "", max: "" };

function timing(row, now) {
  const left = Math.ceil((new Date(row.ends).getTime() - now) / 60000);
  if (row.status !== "open") return STATUS[row.status];
  if (left <= 0) return "Encerrando";
  return left >= 60 ? `${Math.floor(left / 60)} h ${left % 60} min` : `${left} min`;
}

export default function Auctions({ ctx, auctionKey }) {
  const [tab, setTab] = useState("open");
  const [filters, setFilters] = useState(DEFAULT_FILTERS);
  const [query, setQuery] = useState(DEFAULT_FILTERS);
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [selected, setSelected] = useState(null);
  const [stock, setStock] = useState(null);
  const [card, setCard] = useState("");
  const [minimum, setMinimum] = useState("");
  const [amount, setAmount] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");
  const [now, setNow] = useState(Date.now);
  const refresh = useRef(0);
  const retry = useRef(null);
  const enabled = ctx.me.market;
  const queryString = new URLSearchParams({ ...query, tab, page: String(page) }).toString();

  useEffect(() => {
    if (!enabled) return;
    let active = true;
    const load = () => api(`market/auctions?${queryString}`).then((value) => { if (active) setData(value); })
      .catch((err) => { if (active) setError(err.message); });
    void load();
    const timer = setInterval(() => { if (!document.hidden) void load(); }, 15000);
    return () => { active = false; clearInterval(timer); };
  }, [enabled, queryString]);
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 15000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    if (!auctionKey || !enabled) return;
    let current = true;
    api(`market/auctions/${auctionKey}`).then((row) => { if (current) setSelected(row); })
      .catch((err) => { if (current) setError(err.message); });
    return () => { current = false; };
  }, [auctionKey, enabled]);

  async function run(fn) {
    if (busy) return;
    setBusy(true); setError(""); setStatus("");
    try { await fn(); }
    catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  async function transaction(endpoint, body, note) {
    const operation = `${endpoint}:${JSON.stringify(body)}`;
    if (retry.current?.operation !== operation) retry.current = { operation, nonce: crypto.randomUUID() };
    const result = await api(`market/auctions/${endpoint}`, { ...body, nonce: retry.current.nonce });
    retry.current = null;
    setStatus(note);
    return result;
  }

  async function check(id) {
    const sequence = ++refresh.current;
    setAmount("");
    const row = await api(`market/auctions/${id}`);
    if (refresh.current === sequence) setSelected(row);
  }

  async function updateList() {
    const value = await api(`market/auctions?${queryString}`);
    setData(value);
    await ctx.refresh();
  }

  if (!enabled) return <section className="panel"><h1>Leilão</h1><p>O Leilão está disponível para as contas convidadas do piloto.</p></section>;
  const chosen = stock?.find((entry) => String(entry.id) === card);
  const allowed = selected?.status === "open" && new Date(selected.ends).getTime() > now;
  const next = selected ? (selected.amount ? selected.amount + 1 : selected.minimum) : 0;
  const available = (data?.points ?? ctx.me.points) + (selected?.leading ? selected.amount : 0);
  const items = (rows) => <div className="market-grid">{rows.map((row) => <article className="panel grid" key={row.id}>
    <MarketCard cat={ctx.cat} card={row.card} />
    <span>{row.amount ? "Maior lance" : "Lance inicial"} · <b>{gold(row.amount || row.minimum)} Pontos</b></span>
    <small>{row.seller} · {timing(row, now)} · {row.bids} lance(s)</small>
    {row.my_bid && <small>Seu lance: {gold(row.my_bid)} · {row.leading ? (row.status === "sold" ? "Venceu" : "Liderando") : (row.status === "open" ? "Coberto" : "Encerrado")}</small>}
    <button type="button" disabled={busy} onClick={() => run(() => check(row.id))}>Ver anúncio</button>
  </article>)}</div>;

  return <div className="grid market-page">
    <h1>Leilão</h1>
    {error && <p className="bad" role="alert">{error}</p>}
    {status && <p role="status">{status}</p>}
    <nav className="market-tabs" aria-label="Leilões">{TABS.map(([key, label]) => <button type="button" key={key}
      aria-pressed={tab === key} onClick={() => { setPage(1); setTab(key); }}>{label}</button>)}</nav>
    <div className="market-actions">
      {data && <span>{data.limits.open}/{data.limits.slots} abertos · {data.limits.recent}/{data.limits.recent_limit} anúncios em 72 h · {data.limits.leading}/{data.limits.leading_limit} liderados</span>}
      <button type="button" disabled={busy} onClick={() => run(async () => {
        const inv = await api("market/trades/inventory");
        setStock(inv.cards.filter((entry) => entry.eligible)); setCard(""); setMinimum("");
      })}>Leiloar uma carta</button>
    </div>
    {stock && <form className="panel grid" onSubmit={(event) => {
      event.preventDefault(); void run(async () => {
        const row = await transaction("create", { card_id: Number(card), minimum: Number(minimum) }, "Anúncio criado.");
        setStock(null); setSelected(row); await updateList();
      });
    }}><h2>Novo anúncio</h2>
      <label>Carta <select value={card} required onChange={(event) => {
        const key = event.target.value;
        setCard(key); const entry = stock.find((row) => String(row.id) === key);
        setMinimum(entry ? String(data?.floors?.[entry.rarity] ?? "") : "");
      }}><option value="">Escolha</option>{stock.map((entry) => <option key={entry.id} value={entry.id}>
        {cardInfo(ctx.cat, entry).name} · {RARITY_LABEL[entry.rarity]} · #{entry.id}</option>)}</select></label>
      {chosen && <MarketCard cat={ctx.cat} card={chosen} />}
      <label>Lance inicial <input type="number" min={chosen ? data?.floors?.[chosen.rarity] : 1} max="2000000000" value={minimum}
        required onChange={(event) => setMinimum(event.target.value)} /></label>
      <p className="muted">Prazo de 24 h. Líquido estimado no lance inicial: {gold(Number(minimum) - Math.ceil(Number(minimum) * 5 / 100))} Pontos. Pro-players são negociados no nível 1.</p>
      <div className="market-actions"><button disabled={busy || !chosen}>Publicar anúncio</button><button type="button" onClick={() => setStock(null)}>Cancelar</button></div>
    </form>}
    {selected && <section className="panel grid">
      <h2>Anúncio #{selected.id}</h2><MarketCard cat={ctx.cat} card={selected.card} />
      <p>{selected.seller} · {timing(selected, now)} · {gold(selected.amount || selected.minimum)} Pontos</p>
      {selected.own && selected.status === "sold" && <p>Taxa de {gold(selected.fee)} Pontos. Líquido de {gold(selected.amount - selected.fee)} Pontos.</p>}
      {allowed && !selected.own && <form className="market-actions" onSubmit={(event) => {
        event.preventDefault(); void run(async () => {
          const value = Number(amount);
          if (!await ctx.confirm({ title: "Confirmar lance?", confirmLabel: "Reservar Pontos", body: <p>Seu lance total será de {gold(value)} Pontos.</p> })) return;
          await transaction("bid", { auction_id: selected.id, amount: value }, "Lance registrado.");
          await check(selected.id); await updateList();
        });
      }}><label>Lance em Pontos <input type="number" required min={next} max={available} value={amount} onChange={(event) => setAmount(event.target.value)} /></label>
        <span>{gold(data?.points ?? ctx.me.points)} disponíveis{selected.leading ? ` · ${gold(selected.amount)} reservados` : ""}</span>
        <button disabled={busy || available < next}>Dar lance</button></form>}
      <div className="market-actions">
        {allowed && ctx.me.market_chat && <button type="button" onClick={() => {
          window.dispatchEvent(new CustomEvent("market-chat-share", { detail: { channel: "auctions", id: selected.id,
            title: cardInfo(ctx.cat, selected.card).name } }));
        }}>Compartilhar anúncio</button>}
        {allowed && selected.own && !selected.bids && <button type="button" disabled={busy} onClick={() => run(async () => {
          setSelected(await api("market/auctions/cancel", { auction_id: selected.id })); setStatus("Anúncio retirado."); await updateList();
        })}>Retirar anúncio</button>}
        <button type="button" onClick={() => { refresh.current += 1; setSelected(null); }}>Fechar detalhes</button>
      </div>
    </section>}
    {tab === "open" && data && <div className="market-columns">
      {[["Terminando em breve", data.ending, "ending"], ["Recém-abertos", data.recent, "recent"]].map(([label, rows, sort]) =>
        <section className="grid panel" key={sort}><h2>{label}</h2>{rows.length ? items(rows) : <p className="muted">Nenhum anúncio.</p>}
          <button type="button" onClick={() => { setQuery({ ...DEFAULT_FILTERS, sort }); setFilters({ ...DEFAULT_FILTERS, sort }); setPage(1); document.getElementById("auction-filter")?.focus(); }}>Ver todos</button></section>)}
    </div>}
    <form className="market-actions panel" onSubmit={(event) => { event.preventDefault(); setPage(1); setQuery(filters); }}>
      <input id="auction-filter" aria-label="Buscar carta" placeholder="Buscar carta" value={filters.q} onChange={(event) => setFilters({ ...filters, q: event.target.value })} />
      {[["kind", "Tipo", KIND_LABEL], ["rarity", "Raridade", RARITY_LABEL], ["sort", "Ordem", { ending: "Terminando", recent: "Recém-abertos" }]].map(([key, label, options]) =>
        <select key={key} aria-label={label} value={filters[key]} onChange={(event) => setFilters({ ...filters, [key]: event.target.value })}>
          {key !== "sort" && <option value="">{label}</option>}
          {Object.entries(options).map(([value, text]) => <option key={value} value={value}>{text}</option>)}
        </select>)}
      <input type="number" min="0" aria-label="Mínimo em Pontos" placeholder="Pontos mín." value={filters.min} onChange={(event) => setFilters({ ...filters, min: event.target.value })} />
      <input type="number" min="0" aria-label="Máximo em Pontos" placeholder="Pontos máx." value={filters.max} onChange={(event) => setFilters({ ...filters, max: event.target.value })} />
      <button type="submit">Filtrar</button>
    </form>
    {data?.items.length ? items(data.items) : <p className="muted">{data ? "Nenhum anúncio nesta visualização." : "Carregando anúncios."}</p>}
    <div className="market-actions"><button type="button" disabled={page === 1} onClick={() => setPage(page - 1)}>Anteriores</button>
      <button type="button" disabled={!data?.more} onClick={() => setPage(page + 1)}>Próximos</button></div>
  </div>;
}
