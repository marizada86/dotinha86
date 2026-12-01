import { useEffect, useRef, useState } from "react";
import Card from "../Card.jsx";
import { KIND_LABEL, RARITY_LABEL, api, vipCap } from "../api.js";

// Loja de colecionáveis (Pontos): baús e carta avulsa. Abertura animada, pulável e em lote.
export default function Shop({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const [opened, setOpened] = useState([]);
  const [shown, setShown] = useState(0);
  const [error, setError] = useState("");
  const [kind, setKind] = useState("item");
  const [cardId, setCardId] = useState("");
  const timer = useRef(null);
  const t = me.today;

  useEffect(() => () => clearInterval(timer.current), []);

  const reveal = (cards) => {
    clearInterval(timer.current);
    setOpened(cards);
    setShown(0);
    let i = 0;
    timer.current = setInterval(() => {
      i += 1;
      setShown(i);
      if (i >= cards.length) clearInterval(timer.current);
    }, 380);
  };
  const skip = () => { clearInterval(timer.current); setShown(opened.length); };

  const open = async (source, n = 1) => {
    setError("");
    const all = [];
    try {
      for (let k = 0; k < n; k++) all.push(...(await api("shop/chest", { source })));
    } catch (e) { setError(e.message); }
    if (all.length) reveal(all);
    await refresh();
  };

  const buySingle = async () => {
    try {
      const c = await api("shop/single", { kind, card_id: cardId });
      notify(`Comprada: ${cat[kind][c.card_id]?.name}`);
      reveal([c]);
      await refresh();
    } catch (e) { setError(e.message); }
  };

  const freeLeft = t.free_chests_cap - t.free_chests_claimed;
  const paidLeft = Math.min(t.chests_cap - t.chests_bought, Math.floor(me.points / me.prices.chest));
  const options = Object.values(cat[kind]).sort((a, b) => a.name.localeCompare(b.name));
  return (
    <div className="grid">
      <h1>Loja de colecionáveis</h1>
      {error && <div className="error">{error}</div>}
      <div className="grid cols-2">
        <div className="panel">
          <h3>Baús</h3>
          <p className="small muted">
            {me.prices.chest_cards} cartas por baú. Chances por carta:{" "}
            {Object.entries(me.prices.chest_odds).map(([r, p]) => `${RARITY_LABEL[r]} ${Math.round(p * 100)}%`).join(" · ")}.
          </p>
          <div className="row">
            <button className="primary" disabled={freeLeft <= 0} onClick={() => open("free", freeLeft)}>
              Abrir grátis ({freeLeft})
            </button>
            <button disabled={paidLeft <= 0} onClick={() => open("paid")}>Comprar 1 ({me.prices.chest} Pontos)</button>
            <button disabled={paidLeft <= 1} onClick={() => open("paid", paidLeft)}>
              Comprar {paidLeft > 1 ? paidLeft : ""} em lote
            </button>
          </div>
          <p className="small muted">Comprados hoje: {t.chests_bought}/{t.chests_cap}{vipCap(me, "chests")}</p>
        </div>
        <div className="panel">
          <h3>Carta avulsa</h3>
          <p className="small muted">Cópia Comum da carta que você escolher: {me.prices.single} Pontos · hoje {t.singles_bought}/{t.singles_cap}{vipCap(me, "singles")}.</p>
          <div className="row">
            <select value={kind} onChange={(e) => { setKind(e.target.value); setCardId(""); }}>
              {Object.entries(KIND_LABEL).map(([k, l]) => <option key={k} value={k}>{l}</option>)}
            </select>
            <select value={cardId} onChange={(e) => setCardId(e.target.value)} style={{ minWidth: 200 }}>
              <option value="">escolha…</option>
              {options.map((o) => <option key={o.id} value={o.id}>{o.name}</option>)}
            </select>
            <button disabled={!cardId || me.points < me.prices.single || t.singles_bought >= t.singles_cap} onClick={buySingle}>
              Comprar
            </button>
          </div>
        </div>
      </div>
      {opened.length > 0 && (
        <div className="panel">
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h3>Você recebeu {opened.length} cartas</h3>
            {shown < opened.length && <button onClick={skip}>Pular animação</button>}
          </div>
          <div className="reveal">
            {opened.map((c, i) => (
              <div key={c.id} className={`flip ${i < shown ? "shown" : ""}`}><Card cat={cat} card={c} /></div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
