import { useEffect, useMemo, useState } from "react";
import Card from "../Card.jsx";
import { KIND_LABEL, RARITIES, RARITY_LABEL, api, cardInfo, levelCap, potential } from "../api.js";

const KIND_ORDER = ["pro", "hero", "item", "team"];

// Poder da carta para ordenar o álbum, dentro do mesmo tipo (escalas diferentes entre tipos).
// Item: custo × potencial (o custo é o eixo de poder do item, PLAN-DOTA86-002). Herói: curva early+mid+late
// × potencial. Pro: nível em uso (limitado pelo teto da raridade). Time: potencial.
export function cardPower(cat, c) {
  const { def, required } = cardInfo(cat, c);
  const pot = potential(c.rarity, required, cat.rules);
  if (c.kind === "item") return (def?.cost ?? 0) * pot;
  if (c.kind === "hero") return Object.values(def?.base ?? {}).reduce((a, b) => a + b, 0) * pot;
  if (c.kind === "pro") return Math.min(c.level ?? 1, levelCap(c.rarity, required, cat.rules));
  return pot;
}

const SORTS = {
  power: ["Raridade e poder", (cat) => (a, b) =>
    RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity) ||
    KIND_ORDER.indexOf(a.kind) - KIND_ORDER.indexOf(b.kind) ||
    cardPower(cat, b) - cardPower(cat, a) ||
    cardInfo(cat, a).name.localeCompare(cardInfo(cat, b).name)],
  name: ["Nome", (cat) => (a, b) => cardInfo(cat, a).name.localeCompare(cardInfo(cat, b).name)],
  recent: ["Mais recentes", () => (a, b) => b.id - a.id],
};

// Álbum: todas as cartas, agrupadas, com filtros e seleção para desmontar.
export default function Collection({ ctx }) {
  const { cat, me, refresh, notify } = ctx;
  const [cards, setCards] = useState(null);       // null = carregando
  const [kind, setKind] = useState("all");
  const [rarity, setRarity] = useState("all");
  const [q, setQ] = useState("");
  const [sort, setSort] = useState("power");
  const [sel, setSel] = useState(new Set());
  const [error, setError] = useState("");

  const load = async () => setCards(await api("collection"));
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const shown = useMemo(() => (cards ?? []).filter((c) =>
    (kind === "all" || c.kind === kind) &&
    (rarity === "all" || c.rarity === rarity) &&
    cardInfo(cat, c).name.toLowerCase().includes(q.toLowerCase())).sort(SORTS[sort][1](cat)), [cards, kind, rarity, q, sort, cat]);

  const toggle = (c) => {
    if (c.in_deck || c.forged) return;   // cópias da Forja não se desmontam
    const s = new Set(sel);
    s.has(c.id) ? s.delete(c.id) : s.add(c.id);
    setSel(s);
  };
  const gain = (cards ?? []).filter((c) => sel.has(c.id)).reduce((n, c) => n + me.prices.dismantle[c.rarity], 0);

  const dismantle = async () => {
    const ok = await ctx.confirm({
      title: "Desmontar cartas", confirmLabel: `Desmontar ${sel.size}`, danger: true, irreversible: true,
      body: <p>{sel.size} {sel.size === 1 ? "carta" : "cartas"} → <b>+{gain} Fragmentos</b></p>,
    });
    if (!ok) return;
    try {
      await api("combat/dismantle", { cards: [...sel] });
      notify(`+${gain} Fragmentos`);
      setSel(new Set());
      await load();
      await refresh();
    } catch (e) { setError(e.message); }
  };

  if (!cards) return <div className="grid"><h1>Coleção</h1>{error ? <div className="error">{error}</div> : <p className="muted">Carregando cartas…</p>}</div>;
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
          {RARITIES.map((r) => <option key={r} value={r}>{RARITY_LABEL[r]}</option>)}
        </select>
        <select value={sort} onChange={(e) => setSort(e.target.value)} title="Ordem">
          {Object.entries(SORTS).map(([k, [l]]) => <option key={k} value={k}>Ordem: {l}</option>)}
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
