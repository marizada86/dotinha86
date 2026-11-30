import { useEffect, useMemo, useState } from "react";
import Card from "../Card.jsx";
import { RARITIES, RARITY_LABEL, api, cardInfo } from "../api.js";

// Loja de combate (Fragmentos): fusão, reparo/queima e treino de pros.
export default function CombatShop({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const [cards, setCards] = useState([]);
  const [error, setError] = useState("");
  const [fodder, setFodder] = useState({});
  const load = async () => setCards(await api("collection"));
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const run = async (fn, msg) => {
    setError("");
    try { await fn(); notify(msg); await load(); await refresh(); } catch (e) { setError(e.message); }
  };

  // pares fundíveis: mesma carta e raridade, fora de deck, não lendária
  const pairs = useMemo(() => {
    const g = {};
    for (const c of cards) {
      if (c.in_deck || c.rarity === "legendary") continue;
      (g[`${c.kind}:${c.card_id}:${c.rarity}`] ??= []).push(c);
    }
    return Object.values(g).filter((l) => l.length >= 2);
  }, [cards]);
  const worn = cards.filter((c) => c.kind === "item" && c.durability < c.durability_max);
  const freeItems = cards.filter((c) => c.kind === "item" && !c.in_deck && c.durability > 0);
  const pros = cards.filter((c) => c.kind === "pro");
  const next = (r) => RARITIES[RARITIES.indexOf(r) + 1];

  return (
    <div className="grid">
      <h1>Loja de combate</h1>
      <p className="muted">Você tem <b>{me.fragments}</b> Fragmentos. Eles vêm de desmontar cartas (na Coleção) e de vitórias.</p>
      {error && <div className="error">{error}</div>}

      <div className="panel">
        <h3>Fusão: 2 cartas iguais sobem um degrau de raridade</h3>
        {pairs.length === 0 ? <p className="muted">Nenhum par disponível fora dos decks.</p> : (
          <div className="cards">
            {pairs.map((l) => {
              const [a, b] = l;
              const cost = me.prices.fusion[next(a.rarity)];
              return (
                <Card key={a.id} cat={cat} card={a} count={l.length}>
                  <button disabled={me.fragments < cost}
                    onClick={() => run(() => api("combat/fuse", { a: a.id, b: b.id }), `${cardInfo(cat, a).name} agora é ${RARITY_LABEL[next(a.rarity)]}`)}>
                    Fundir → {RARITY_LABEL[next(a.rarity)]} ({cost})
                  </button>
                </Card>
              );
            })}
          </div>
        )}
      </div>

      <div className="panel">
        <h3>Reparo: Fragmentos ou queima de outro item</h3>
        <p className="small muted">Queimar: o item queimado doa a durabilidade que ainda tem. Reparar com Fragmentos: {me.prices.repair_per_point} por ponto.</p>
        {worn.length === 0 ? <p className="muted">Nenhum item desgastado.</p> : (
          <div className="cards">
            {worn.map((c) => {
              const cost = (c.durability_max - c.durability) * me.prices.repair_per_point;
              const options = freeItems.filter((f) => f.id !== c.id);
              return (
                <Card key={c.id} cat={cat} card={c}>
                  <button disabled={me.fragments < cost} onClick={() => run(() => api("combat/repair", { card: c.id }), "Reparado")}>
                    Reparar ({cost})
                  </button>
                  <select value={fodder[c.id] ?? ""} onChange={(e) => setFodder({ ...fodder, [c.id]: e.target.value })}>
                    <option value="">queimar…</option>
                    {options.map((f) => <option key={f.id} value={f.id}>{cardInfo(cat, f).name} ({f.durability})</option>)}
                  </select>
                  <button disabled={!fodder[c.id]}
                    onClick={() => run(() => api("combat/burn", { target: c.id, burned: Number(fodder[c.id]) }), "Queimada")}>
                    Queimar
                  </button>
                </Card>
              );
            })}
          </div>
        )}
      </div>

      <div className="panel">
        <h3>Treino de pros</h3>
        <p className="small muted">1 Fragmento = {me.prices.training_xp_per_fragment} XP, até {me.prices.daily_training_xp} XP por pro por dia. O nível usado no combate respeita o teto da raridade.</p>
        {pros.length === 0 ? <p className="muted">Nenhum pro na coleção.</p> : (
          <div className="cards">
            {pros.map((c) => (
              <Card key={c.id} cat={cat} card={c}>
                <span className="small muted">próximo nível em {c.next_level_xp} XP</span>
                <div className="row">
                  {[10, 50, 100].map((f) => (
                    <button key={f} disabled={me.fragments < f}
                      onClick={() => run(() => api("combat/train", { card: c.id, fragments: f }), `+${f * me.prices.training_xp_per_fragment} XP`)}>
                      {f}
                    </button>
                  ))}
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
