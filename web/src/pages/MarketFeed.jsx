import { useCallback, useEffect, useRef, useState } from "react";
import { api, KIND_LABEL, RARITY_LABEL } from "../api.js";
import { MarketCard } from "./Trades.jsx";
import "../market.css";

const RARITIES = ["rare", "epic", "legendary"];
const KINDS = ["hero", "pro", "team", "item"];
const REFRESH_MS = 30000;
const ago = (value) => {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(value).getTime()) / 60000));
  if (minutes < 1) return "agora";
  if (minutes < 60) return `há ${minutes} min`;
  const hours = Math.round(minutes / 60);
  return hours < 24 ? `há ${hours} h` : `há ${Math.round(hours / 24)} d`;
};

export default function MarketFeed({ ctx, onPropose }) {
  const [filter, setFilter] = useState({ rarity: "", kind: "", q: "", tradable: true });
  const [applied, setApplied] = useState(filter);
  const [data, setData] = useState(null);
  const [rows, setRows] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const latest = useRef(0);

  const query = useCallback((extra = {}) => new URLSearchParams({
    rarity: applied.rarity, kind: applied.kind, q: applied.q, tradable: applied.tradable ? "1" : "0", ...extra }), [applied]);

  const refresh = useCallback(async () => {
    const ticket = ++latest.current;
    try {
      const result = await api(`market/feed?${query()}`);
      if (ticket !== latest.current) return;
      setData(result);
      setRows(result.entries);
      setError("");
    } catch (err) {
      if (ticket === latest.current) setError(err.message);
    }
  }, [query]);

  useEffect(() => {
    void refresh();
    const timer = setInterval(() => { if (!document.hidden) void refresh(); }, REFRESH_MS);
    return () => clearInterval(timer);
  }, [refresh]);

  async function more() {
    if (busy || !data?.next) return;
    setBusy(true);
    try {
      const result = await api(`market/feed?${query({ before: data.next })}`);
      setRows((old) => [...old, ...result.entries.filter((entry) => !old.some((known) => known.id === entry.id))]);
      setData(result);
    } catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  async function autolist(value) {
    if (busy) return;
    setBusy(true);
    try { await api("market/feed/preferences", { autolist: value }); await refresh(); }
    catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  return <section className="panel grid market-feed">
    <h2>Feed de drops</h2>
    <p className="muted">Cartas Raras ou melhores que jogadores de perfil público tiraram nos últimos 7 dias. Só dá para propor troca quando o dono colocou a carta na vitrine.</p>
    {error && <p className="bad" role="alert">{error}</p>}
    <form className="market-actions" onSubmit={(event) => { event.preventDefault(); setApplied(filter); }}>
      <label>Carta <input value={filter.q} maxLength={32} onChange={(event) => setFilter({ ...filter, q: event.target.value })} /></label>
      <select aria-label="Raridade" value={filter.rarity} onChange={(event) => setFilter({ ...filter, rarity: event.target.value })}>
        <option value="">Raridade</option>{RARITIES.map((key) => <option key={key} value={key}>{RARITY_LABEL[key]}</option>)}
      </select>
      <select aria-label="Tipo" value={filter.kind} onChange={(event) => setFilter({ ...filter, kind: event.target.value })}>
        <option value="">Tipo</option>{KINDS.map((key) => <option key={key} value={key}>{KIND_LABEL[key]}</option>)}
      </select>
      <label><input type="checkbox" checked={filter.tradable} onChange={(event) => setFilter({ ...filter, tradable: event.target.checked })} /> Só negociáveis</label>
      <button type="submit">Filtrar</button>
      <button type="button" onClick={() => void refresh()}>Atualizar</button>
    </form>
    {data && <label className="small">
      <input type="checkbox" checked={data.autolist} disabled={busy || data.policy !== "public"} onChange={(event) => void autolist(event.target.checked)} />
      {" "}Colocar na vitrine automaticamente as cartas Raras ou melhores que eu tirar de baús
      {data.policy !== "public" && <span className="warn"> (precisa de "Quem pode propor: Qualquer jogador")</span>}
    </label>}
    {data && data.profile !== "public" && <p className="small warn">Seu perfil não é público: seus drops não aparecem no Feed.</p>}
    {data && !rows.length && <p className="muted">{applied.tradable ? "Nenhum drop negociável agora. Desmarque \"Só negociáveis\" para ver todos os drops." : "Nenhum drop recente."}</p>}
    <ul className="market-cards" aria-label="Drops recentes">
      {rows.map((entry) => <li key={entry.id} className="market-tile">
        <MarketCard cat={ctx.cat} card={entry.card} />
        <span className="small"><a href={`#/perfil/${encodeURIComponent(entry.nick)}`}>{entry.nick}</a> · {ago(entry.created)}</span>
        {entry.tradable
          ? <><button type="button" onClick={() => onPropose(entry)}>Propor troca</button>
            {entry.proposals > 0 && <span className="small muted">{entry.proposals} {entry.proposals === 1 ? "proposta pendente" : "propostas pendentes"}</span>}</>
          : <span className="small warn">{entry.reason}</span>}
      </li>)}
    </ul>
    {data?.next && <button type="button" disabled={busy} onClick={() => void more()}>Carregar mais</button>}
  </section>;
}
