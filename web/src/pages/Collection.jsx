import { useEffect, useMemo, useState } from "react";
import Card from "../Card.jsx";
import { KIND_LABEL, RARITIES, api, cardInfo } from "../api.js";

// Álbum: todas as cartas, agrupadas, com filtros e seleção para desmontar.
export default function Collection({ ctx }) {
  const { cat, me, refresh, notify } = ctx;
  const [cards, setCards] = useState([]);
  const [kind, setKind] = useState("all");
  const [rarity, setRarity] = useState("all");
  const [q, setQ] = useState("");
  const [sel, setSel] = useState(new Set());
  const [error, setError] = useState("");

  const load = async () => setCards(await api("collection"));
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const shown = useMemo(() => cards.filter((c) =>
    (kind === "all" || c.kind === kind) &&
    (rarity === "all" || c.rarity === rarity) &&
    cardInfo(cat, c).name.toLowerCase().includes(q.toLowerCase())), [cards, kind, rarity, q, cat]);

  const toggle = (c) => {
    if (c.in_deck || c.forged) return;   // cópias da Forja não se desmontam
    const s = new Set(sel);
    s.has(c.id) ? s.delete(c.id) : s.add(c.id);
    setSel(s);
  };
  const gain = cards.filter((c) => sel.has(c.id)).reduce((n, c) => n + me.prices.dismantle[c.rarity], 0);

  const dismantle = async () => {
    if (!window.confirm(`Desmontar ${sel.size} cartas por ${gain} Fragmentos? Não dá para desfazer.`)) return;
    try {
      await api("combat/dismantle", { cards: [...sel] });
      notify(`+${gain} Fragmentos`);
      setSel(new Set());
      await load();
      await refresh();
    } catch (e) { setError(e.message); }
  };

  const counts = Object.fromEntries(Object.keys(KIND_LABEL).map((k) => [k, cards.filter((c) => c.kind === k).length]));
  return (
    <div className="grid">
      <h1>Coleção</h1>
      {error && <div className="error">{error}</div>}
      <div className="panel row">
        <select value={kind} onChange={(e) => setKind(e.target.value)}>
          <option value="all">Todos os tipos ({cards.length})</option>
          {Object.entries(KIND_LABEL).map(([k, l]) => <option key={k} value={k}>{l} ({counts[k]})</option>)}
        </select>
        <select value={rarity} onChange={(e) => setRarity(e.target.value)}>
          <option value="all">Todas as raridades</option>
          {RARITIES.map((r) => <option key={r} value={r}>{r}</option>)}
        </select>
        <input placeholder="buscar" value={q} onChange={(e) => setQ(e.target.value)} />
        <span className="spacer" style={{ flex: 1 }} />
        <span className="small muted">Clique para selecionar e desmontar (cartas fora de deck).</span>
        <button disabled={!sel.size} onClick={dismantle}>Desmontar {sel.size || ""} {sel.size ? `(+${gain})` : ""}</button>
      </div>
      <div className="cards">
        {shown.map((c) => <Card key={c.id} cat={cat} card={c} selected={sel.has(c.id)} onClick={() => toggle(c)} />)}
      </div>
      {!shown.length && <p className="muted">Nenhuma carta com esse filtro.</p>}
    </div>
  );
}
