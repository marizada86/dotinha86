import { useEffect, useMemo, useState } from "react";
import { RARITIES, RARITY_LABEL, api, cardInfo, levelCap, potential } from "../api.js";

const POS_LABEL = { 1: "Pos 1 · Safe", 2: "Pos 2 · Mid", 3: "Pos 3 · Off", 4: "Pos 4 · Sup", 5: "Pos 5 · Hard sup" };
const emptySlots = () => [1, 2, 3, 4, 5].map((position) => ({ position, pro: null, hero: null, starting: [], items: [] }));

function label(cat, c) {
  if (!c) return "";
  const { name, required } = cardInfo(cat, c);
  const extra = c.kind === "pro" ? ` · teto ${levelCap(c.rarity, required)}` : ` · ${Math.round(potential(c.rarity, required) * 100)}%`;
  return `${name} (${RARITY_LABEL[c.rarity]}${extra})`;
}

export default function Decks({ ctx }) {
  const { cat, notify } = ctx;
  const [cards, setCards] = useState([]);
  const [decks, setDecks] = useState([]);
  const [deck, setDeck] = useState({ id: null, name: "Meu deck", tactic: "balanced", team_card: null, slots: emptySlots() });
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    setCards(await api("collection"));
    const ds = await api("decks");
    setDecks(ds);
    const wanted = Number(window.location.hash.split("?")[1]);
    const d = ds.find((x) => x.id === wanted) ?? (wanted ? null : ds[0]);
    if (d) edit(d);
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const byId = useMemo(() => Object.fromEntries(cards.map((c) => [c.id, c])), [cards]);
  const used = useMemo(() => {
    const s = new Set(deck.team_card ? [deck.team_card] : []);
    for (const sl of deck.slots) [sl.pro, sl.hero, ...sl.starting, ...sl.items].forEach((x) => x && s.add(x));
    return s;
  }, [deck]);
  const pool = (kind, tier) => cards.filter((c) => c.kind === kind && (!tier || cat.item[c.card_id]?.tier === tier));
  const free = (list, keep) => list.filter((c) => !used.has(c.id) || c.id === keep);

  const edit = async (d) => {
    setDeck({ ...d, slots: d.slots.map((s) => ({ starting: [], items: [], ...s })) });
    setPreview(await api(`decks/${d.id}/preview`).catch(() => null));
  };
  const setSlot = (pos, patch) => setDeck({ ...deck, slots: deck.slots.map((s) => (s.position === pos ? { ...s, ...patch } : s)) });
  const move = (pos, lst, i, d) => {
    const s = deck.slots.find((x) => x.position === pos);
    const arr = [...s[lst]];
    [arr[i], arr[i + d]] = [arr[i + d], arr[i]];
    setSlot(pos, { [lst]: arr });
  };

  // Preenche o deck com o que há na coleção (ajuda o jogador novo a começar rápido).
  const autofill = () => {
    const taken = new Set();
    const best = (list) => [...list].sort((a, b) => RARITIES.indexOf(b.rarity) - RARITIES.indexOf(a.rarity));
    const take = (c) => { if (c) taken.add(c.id); return c?.id ?? null; };
    const heroesTaken = new Set();
    const slots = [1, 2, 3, 4, 5].map((position) => {
      const pro = best(pool("pro")).find((c) => !taken.has(c.id) && cat.pro[c.card_id]?.position === position)
        ?? best(pool("pro")).find((c) => !taken.has(c.id));
      const heroes = best(pool("hero")).filter((c) => !taken.has(c.id) && !heroesTaken.has(c.card_id));
      const hero = heroes.find((c) => cat.hero[c.card_id]?.positions.includes(position)) ?? heroes[0];
      if (hero) heroesTaken.add(hero.card_id);
      const byCost = (tier) => pool("item", tier).filter((c) => !taken.has(c.id) && c.durability > 0)
        .sort((a, b) => cat.item[a.card_id].cost - cat.item[b.card_id].cost);
      const starting = byCost("initial").slice(0, 3).map(take);
      const items = byCost("complete").slice(0, position <= 2 ? 3 : 2).map(take);
      return { position, pro: take(pro), hero: take(hero), starting, items };
    });
    const team = best(pool("team"))[0];
    setDeck({ ...deck, slots, team_card: team?.id ?? null });
  };

  const save = async () => {
    setError("");
    try {
      const d = await api("decks", deck);
      notify("Deck salvo");
      await load();
      await edit(d);
    } catch (e) { setError(e.message); }
  };

  const ItemList = ({ slot, lst, tier }) => (
    <div className="list">
      {slot[lst].map((id, i) => {
        const c = byId[id];
        const fc = preview?.build?.[slot.position]?.[lst]?.[i];
        return (
          <div className="li" key={id}>
            <span className="grow">{i + 1}. {label(cat, c)} {c && <span className="muted">· {cat.item[c.card_id]?.cost}</span>}</span>
            {fc && <span className={`tag ${fc.loja === "não chega" ? "warn" : ""}`}>{fc.loja}</span>}
            <button disabled={i === 0} onClick={() => move(slot.position, lst, i, -1)}>↑</button>
            <button disabled={i === slot[lst].length - 1} onClick={() => move(slot.position, lst, i, 1)}>↓</button>
            <button onClick={() => setSlot(slot.position, { [lst]: slot[lst].filter((x) => x !== id) })}>×</button>
          </div>
        );
      })}
      {slot[lst].length < 6 && (
        <select value="" onChange={(e) => e.target.value && setSlot(slot.position, { [lst]: [...slot[lst], Number(e.target.value)] })}>
          <option value="">+ {tier === "initial" ? "item inicial" : "item completo"}</option>
          {free(pool("item", tier)).map((c) => <option key={c.id} value={c.id}>{label(cat, c)} · dur {c.durability}</option>)}
        </select>
      )}
    </div>
  );

  const pv = preview?.potenciais;
  return (
    <div className="grid">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h1>Decks</h1>
        <div className="row">
          {decks.map((d) => <button key={d.id} className={deck.id === d.id ? "primary" : ""} onClick={() => edit(d)}>{d.name}</button>)}
          <button onClick={() => { setDeck({ id: null, name: "Novo deck", tactic: "balanced", team_card: null, slots: emptySlots() }); setPreview(null); }}>+ Novo</button>
        </div>
      </div>
      {error && <div className="error">{error}</div>}
      <div className="panel row">
        <input value={deck.name} onChange={(e) => setDeck({ ...deck, name: e.target.value })} />
        <select value={deck.tactic} onChange={(e) => setDeck({ ...deck, tactic: e.target.value })}>
          {Object.entries(cat.tactics).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
        </select>
        <select value={deck.team_card ?? ""} onChange={(e) => setDeck({ ...deck, team_card: e.target.value ? Number(e.target.value) : null })}>
          <option value="">sem carta de time</option>
          {free(pool("team"), deck.team_card).map((c) => <option key={c.id} value={c.id}>{label(cat, c)}</option>)}
        </select>
        <button onClick={autofill}>Preencher com a coleção</button>
        <span style={{ flex: 1 }} />
        {pv && <span className="pill">Poder efetivo <b>{pv.poder_efetivo}</b></span>}
        <button className="primary" onClick={save}>Salvar</button>
      </div>
      <div className="panel">
        <p className="small muted">A ordem dos itens é a ordem de compra. Iniciais: loja inicial (600 de ouro) e fim do early. Completos: só na loja do late. Depois de salvar, cada item mostra em que loja deve chegar.</p>
        {deck.slots.map((s) => (
          <div className="slot" key={s.position}>
            <div><b>{POS_LABEL[s.position]}</b></div>
            <div className="list">
              <select value={s.pro ?? ""} onChange={(e) => setSlot(s.position, { pro: Number(e.target.value) || null })}>
                <option value="">pro…</option>
                {free(pool("pro"), s.pro).map((c) => <option key={c.id} value={c.id}>{label(cat, c)} · pos {cat.pro[c.card_id]?.position}</option>)}
              </select>
              <select value={s.hero ?? ""} onChange={(e) => setSlot(s.position, { hero: Number(e.target.value) || null })}>
                <option value="">herói…</option>
                {free(pool("hero"), s.hero).map((c) => <option key={c.id} value={c.id}>{label(cat, c)} · pos {cat.hero[c.card_id]?.positions.join("/")}</option>)}
              </select>
              {pv?.slots?.[s.position] && (
                <span className="small muted">
                  pro nível {pv.slots[s.position].pro.nivel} (teto {pv.slots[s.position].pro.teto_nivel}) ·
                  herói {Math.round(pv.slots[s.position].hero.potencial * 100)}%
                </span>
              )}
            </div>
            <div className="grid" style={{ gap: 6 }}>
              <ItemList slot={s} lst="starting" tier="initial" />
              <ItemList slot={s} lst="items" tier="complete" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
