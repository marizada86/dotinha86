import { StrictMode, useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import { api, indexCatalog } from "./api.js";
import Dashboard from "./pages/Dashboard.jsx";
import Collection from "./pages/Collection.jsx";
import Shop from "./pages/Shop.jsx";
import CombatShop from "./pages/CombatShop.jsx";
import Decks from "./pages/Decks.jsx";
import Pve from "./pages/Pve.jsx";
import Matches from "./pages/Matches.jsx";
import Marizetes from "./pages/Marizetes.jsx";

const PAGES = [
  ["inicio", "Início", Dashboard],
  ["colecao", "Coleção", Collection],
  ["loja", "Loja de colecionáveis", Shop],
  ["combate", "Loja de combate", CombatShop],
  ["decks", "Decks", Decks],
  ["pve", "Jogar PvE", Pve],
  ["partidas", "Partidas", Matches],
  ["marizetes", "VIP e Marizetes", Marizetes],
];

function useHash() {
  const read = () => window.location.hash.replace(/^#\/?/, "") || "inicio";
  const [hash, setHash] = useState(read);
  useEffect(() => {
    const on = () => setHash(read());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return hash;
}

const ACCOUNT_ERRORS = {
  account_disabled: "Esta conta está desativada.",
  identity_link_conflict: "Esta conta Marizverso já está ligada a outro jogador.",
  federation_session_revoked: "A sessão da conta Marizverso expirou. Entre de novo.",
  federation_failed: "Não foi possível entrar com a conta Marizverso.",
  federation_unavailable: "A conta Marizverso está indisponível agora.",
};

function Login({ onDone }) {
  const [mode, setMode] = useState(null);
  const [name, setName] = useState("");
  const [error, setError] = useState(() => {
    const code = new URLSearchParams(window.location.hash.split("?")[1] ?? "").get("conta_erro");
    return code ? ACCOUNT_ERRORS[code] ?? ACCOUNT_ERRORS.federation_failed : "";
  });
  useEffect(() => { api("auth/mode").then(setMode).catch(() => setMode({ central: false, dev: false })); }, []);

  const central = async () => {
    setError("");
    try {
      const { authorization_url } = await api("auth/federation/begin", {});
      window.location.assign(authorization_url);        // volta em /api/auth/federation/callback
    } catch (err) { setError(ACCOUNT_ERRORS[err.message] ?? err.message); }
  };
  const dev = async (e) => {
    e.preventDefault();
    try {
      await api("auth/dev-login", { username: name });
      onDone();
    } catch (err) { setError(err.message); }
  };
  return (
    <div style={{ display: "grid", placeItems: "center", height: "100%" }}>
      <div className="panel grid" style={{ width: 360 }}>
        <div className="brand" style={{ margin: 0 }}>DOTA<span>86</span></div>
        {error && <div className="error">{error}</div>}
        {!mode ? <p className="muted">Carregando…</p> : (
          <>
            {mode.central && <button className="primary" onClick={central}>Entrar com a conta Marizverso</button>}
            {!mode.central && !mode.dev && <p className="muted">O login ainda não está disponível.</p>}
            {mode.dev && (
              <form onSubmit={dev} className="grid" style={{ gap: 6 }}>
                <span className="small muted">Login de desenvolvimento (só no ambiente local)</span>
                <div className="row">
                  <input autoFocus={!mode.central} value={name} onChange={(e) => setName(e.target.value)} placeholder="usuário" style={{ flex: 1 }} />
                  <button disabled={!name.trim()}>Entrar</button>
                </div>
              </form>
            )}
          </>
        )}
      </div>
    </div>
  );
}

function App() {
  const page = useHash().split("?")[0];
  const [me, setMe] = useState(null);
  const [cat, setCat] = useState(null);
  const [state, setState] = useState("loading");
  const [toast, setToast] = useState("");

  const refresh = useCallback(async () => {
    try {
      setMe(await api("me"));
      if (!cat) setCat(indexCatalog(await api("catalog")));
      setState("ready");
    } catch (e) {
      setState(e.status === 401 ? "login" : "error");
    }
  }, [cat]);
  useEffect(() => { refresh(); }, [refresh]);

  const notify = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(""), 2600);
  };

  if (state === "loading") return <p className="muted" style={{ padding: 20 }}>Carregando…</p>;
  if (state === "login") return <Login onDone={refresh} />;
  if (state === "error" || !me || !cat) return <p className="bad" style={{ padding: 20 }}>A API não respondeu. Ela está rodando?</p>;

  const Page = (PAGES.find(([id]) => id === page) ?? PAGES[0])[2];
  const ctx = { me, cat, refresh, notify, go: (id) => (window.location.hash = `/${id}`) };
  const t = me.today;
  return (
    <div className="shell">
      <nav className="side">
        <div className="brand">DOTA<span>86</span></div>
        {PAGES.map(([id, label]) => (
          <a key={id} className={`nav ${page === id ? "on" : ""}`} href={`#/${id}`}>{label}</a>
        ))}
        <div style={{ flex: 1 }} />
        <button className="ghost small" onClick={async () => { await api("auth/logout", {}); setState("login"); }}>Sair ({me.username})</button>
      </nav>
      <header className="top">
        <span className="pill">Pontos <b>{me.points}</b></span>
        <span className="pill">Fragmentos <b>{me.fragments}</b></span>
        <span className="pill small">recompensa cheia {t.full_reward_matches}/{t.full_reward_cap}{me.vip ? "" : ` · VIP: ${me.vip_offer.limits.full_reward_matches}`}</span>
        {me.vip ? <span className="pill small"><b>VIP</b></span>
          : <button className="small" onClick={() => ctx.go("marizetes")}>Seja VIP: +50%</button>}
        <span className="spacer" />
        <button onClick={() => ctx.go("loja")} disabled={t.free_chests_claimed >= t.free_chests_cap}>
          Baú grátis {t.free_chests_claimed}/{t.free_chests_cap}
        </button>
        <button className="primary" onClick={() => ctx.go("pve")}>Jogar</button>
      </header>
      <main className="main"><Page ctx={ctx} /></main>
      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}

createRoot(document.getElementById("root")).render(<StrictMode><App /></StrictMode>);
