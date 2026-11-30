// Front mínimo do M1.1: login de desenvolvimento, carteira e coleção. O M1.2 traz o front completo.
import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";

function csrf() {
  return document.cookie.split("; ").find((c) => c.startsWith("csrftoken="))?.split("=")[1] ?? "";
}

async function api(path, body) {
  const opts = body
    ? { method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() }, body: JSON.stringify(body) }
    : {};
  const r = await fetch(`/api/${path}`, { credentials: "same-origin", ...opts });
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}

function App() {
  const [me, setMe] = useState(null);
  const [cards, setCards] = useState([]);
  const [name, setName] = useState("");
  const [error, setError] = useState("");

  const refresh = async () => {
    try {
      setMe(await api("me"));
      setCards(await api("collection"));
      setError("");
    } catch (e) {
      setMe(null);
      if (e.message !== "login necessário") setError(e.message);
    }
  };
  useEffect(() => { refresh(); }, []);

  const act = (fn) => async () => {
    try { await fn(); await refresh(); } catch (e) { setError(e.message); }
  };

  if (!me) {
    return (
      <main style={{ fontFamily: "system-ui", padding: 24 }}>
        <h1>Dota86</h1>
        <p>Login de desenvolvimento (a conta Marizverso entra depois).</p>
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="usuário" />
        <button onClick={act(async () => { await api("me").catch(() => {}); await api("auth/dev-login", { username: name }); })}>
          Entrar
        </button>
        {error && <p style={{ color: "crimson" }}>{error}</p>}
      </main>
    );
  }
  return (
    <main style={{ fontFamily: "system-ui", padding: 24 }}>
      <h1>Dota86</h1>
      <p>
        {me.username} · {me.points} Pontos · {me.fragments} Fragmentos ·{" "}
        baú grátis {me.today.free_chests_claimed}/{me.today.free_chests_cap}
      </p>
      <button onClick={act(() => api("shop/chest", { source: "free" }))}>Abrir baú grátis</button>{" "}
      <button onClick={act(() => api("shop/chest", { source: "paid" }))}>Comprar baú ({me.prices.chest} Pontos)</button>
      {error && <p style={{ color: "crimson" }}>{error}</p>}
      <h2>Coleção ({cards.length})</h2>
      <ul>
        {cards.map((c) => (
          <li key={c.id}>
            {c.kind} · {c.card_id} · {c.rarity}
            {c.kind === "item" && ` · durabilidade ${c.durability}/${c.durability_max}`}
          </li>
        ))}
      </ul>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<StrictMode><App /></StrictMode>);
