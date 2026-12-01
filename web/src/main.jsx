import { MarizeteBalance } from "./Marizete.jsx";
import { StrictMode, useCallback, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import { ERROR_TEXT, api, indexCatalog } from "./api.js";
import Dashboard from "./pages/Dashboard.jsx";
import Collection from "./pages/Collection.jsx";
import Shop from "./pages/Shop.jsx";
import CombatShop from "./pages/CombatShop.jsx";
import Decks from "./pages/Decks.jsx";
import Pve from "./pages/Pve.jsx";
import Matches from "./pages/Matches.jsx";
import GuidePage from "./pages/GuidePage.jsx";
import Achievements from "./pages/Achievements.jsx";
import PvpPage from "./pages/PvpPage.jsx";
import Marizetes from "./pages/Marizetes.jsx";
import Bible from "./pages/Bible.jsx";
import Playtest from "./pages/Playtest.jsx";
import { Glyph, IconSprite } from "./Icons.jsx";
import { Coin, ConfirmProvider, DayCounter, ToastZone, useConfirm, useToasts } from "./ui.jsx";
import { OFFICIAL_NOTICE, loadArtManifest } from "./art.js";
import { GuideProvider, useGuide } from "./guide/Guide.jsx";
import { TitleTag } from "./Title.jsx";

// Navegação agrupada (PLAN-DOTA86-008 G3): [grupo, [[id, rótulo, página, glifo da moeda?]]].
const NAV = [
  ["Jogar", [["inicio", "Início", Dashboard], ["pve", "Jogar PvE", Pve], ["pvp", "Arena PvP", PvpPage], ["partidas", "Partidas", Matches], ["guia", "Guia", GuidePage], ["conquistas", "Conquistas", Achievements]]],
  ["Cartas", [["colecao", "Coleção", Collection], ["decks", "Decks", Decks]]],
  ["Gastar", [["loja", "Loja", Shop, "coin"], ["combate", "Oficina", CombatShop, "crystal"]]],
  ["Conta", [["marizetes", "DOTA86+ e Marizetes", Marizetes, "crown-plus"]]],
];
// Modo playtester (PLAN-DOTA86-011, SPEC-012 PT3): grupo do menu só para contas com a permissão.
const PLAYTEST_NAV = ["Teste", [["playtest", "Modo playtester", Playtest]]];
const PAGES = [...NAV, PLAYTEST_NAV].flatMap(([, items]) => items);
// Rotas internas, fora do menu (guia vivo da bíblia visual, §12).
const HIDDEN_PAGES = [["biblia", "Bíblia visual", Bible]];

const DISCLAIMER = "Dota86 é um fan game sem afiliação com a Valve. Dota 2 é marca da Valve Corporation.";

// Rota pelo hash. Se a página registrou uma guarda (alterações não salvas), pergunta antes de sair
// (PLAN-DOTA86-008 §2.6): volta o hash, abre o modal e só segue se o jogador confirmar.
function useHash(guardRef, confirm) {
  const read = () => window.location.hash.replace(/^#\/?/, "") || "inicio";
  const [hash, setHash] = useState(read);
  const cur = useRef(hash);
  useEffect(() => {
    const on = async () => {
      const next = read();
      if (next === cur.current) return;
      if (guardRef.current?.()) {
        window.history.replaceState(null, "", `#/${cur.current}`);
        const ok = await confirm({ title: "Sair sem salvar?", confirmLabel: "Sair sem salvar", danger: true,
          body: <p>As alterações desta página ainda não foram salvas e vão se perder.</p> });
        if (!ok) return;
        guardRef.current = null;
        window.history.replaceState(null, "", `#/${next}`);
      }
      cur.current = next;
      setHash(next);
    };
    const unload = (e) => { if (guardRef.current?.()) { e.preventDefault(); e.returnValue = ""; } };
    window.addEventListener("hashchange", on);
    window.addEventListener("beforeunload", unload);
    return () => { window.removeEventListener("hashchange", on); window.removeEventListener("beforeunload", unload); };
  }, [confirm, guardRef]);
  return hash;
}

function Login({ onDone }) {
  const [mode, setMode] = useState(null);
  const [name, setName] = useState("");
  const [error, setError] = useState(() => {
    const code = new URLSearchParams(window.location.hash.split("?")[1] ?? "").get("conta_erro");
    return code ? ERROR_TEXT[code] ?? ERROR_TEXT.federation_failed : "";
  });
  useEffect(() => { api("auth/mode").then(setMode).catch(() => setMode({ central: false, dev: false })); }, []);

  const central = async () => {
    setError("");
    try {
      const { authorization_url } = await api("auth/federation/begin", {});
      window.location.assign(authorization_url);        // volta em /api/auth/federation/callback
    } catch (err) { setError(err.message); }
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
        <p className="small muted disclaimer">{DISCLAIMER}</p>
      </div>
    </div>
  );
}

function App() {
  return <ConfirmProvider><GuideProvider><Shell /></GuideProvider></ConfirmProvider>;
}

function Shell() {
  const confirm = useConfirm();
  const guide = useGuide();
  const guardRef = useRef(null);
  const page = useHash(guardRef, confirm).split("?")[0];
  const toasts = useToasts();
  const [navOpen, setNavOpen] = useState(false);
  useEffect(() => { setNavOpen(false); }, [page]);
  // F2 (UI-r7, U1): gaveta do celular abre com foco no 1º link, fecha com Esc, deixa o resto inerte
  // e devolve o foco ao botão do menu.
  const menuBtnRef = useRef(null);
  const sideRef = useRef(null);
  const wasOpen = useRef(false);
  useEffect(() => {
    if (navOpen) {
      wasOpen.current = true;
      sideRef.current?.querySelector("a.nav")?.focus();
      const onKey = (e) => { if (e.key === "Escape") { e.preventDefault(); setNavOpen(false); } };
      document.addEventListener("keydown", onKey);
      return () => document.removeEventListener("keydown", onKey);
    }
    if (wasOpen.current) { wasOpen.current = false; menuBtnRef.current?.focus(); }
  }, [navOpen]);
  const [me, setMe] = useState(null);
  const [cat, setCat] = useState(null);
  const [state, setState] = useState("loading");

  const refresh = useCallback(async () => {
    try {
      setMe(await api("me"));
      if (!cat) {
        const c = indexCatalog(await api("catalog"));
        if (c.art === "official") c.artManifest = await loadArtManifest();   // PLAN-009 C3
        setCat(c);
      }
      setState("ready");
    } catch (e) {
      setState(e.status === 401 ? "login" : "error");
    }
  }, [cat]);
  useEffect(() => { refresh(); }, [refresh]);

  const notify = toasts.notify;

  // Aviso de conquista desbloqueada (PLAN-DOTA86-013 K3): um toast por conquista nova, depois marca como vista.
  const fresh = me?.achievements_new ?? [];
  const freshKey = fresh.map((a) => a.id).join(",");
  const told = useRef(new Set());
  useEffect(() => {
    if (!freshKey) return;
    for (const a of fresh) {
      if (told.current.has(a.id)) continue;
      told.current.add(a.id);
      notify(`Conquista desbloqueada: ${a.name}. Novo título: ${a.title}.`);
    }
    api("achievements", { seen: freshKey.split(",") }).catch(() => {});
  }, [freshKey]); // eslint-disable-line react-hooks/exhaustive-deps

  if (state === "loading") return <p className="muted" style={{ padding: 20 }}>Carregando…</p>;
  if (state === "login") return <Login onDone={refresh} />;
  if (state === "error" || !me || !cat) return <p className="bad" style={{ padding: 20 }}>A API não respondeu. Ela está rodando?</p>;

  const Page = ([...PAGES, ...HIDDEN_PAGES].find(([id]) => id === page) ?? PAGES[0])[2];
  const ctx = { me, cat, refresh, notify, confirm, guide, go: (id) => (window.location.hash = `/${id}`),
    setLeaveGuard: (fn) => { guardRef.current = fn; } };
  const t = me.today;
  return (
    <div className={`shell ${navOpen ? "nav-open" : ""} ${me.playtester ? "pt" : ""}`}>
      <IconSprite />
      {me.playtester && (
        <div className="pt-band" role="note" inert={navOpen || undefined}>
          <Glyph id="alert" size={14} /> <b>MODO PLAYTESTER</b> · partidas não contam
        </div>
      )}
      <nav className="side" id="menu" aria-label="Menu principal" ref={sideRef}>
        <div className="brand">DOTA<span>86</span></div>
        <div className="nav-days">
          <DayCounter label="Baú grátis" value={t.free_chests_claimed} cap={t.free_chests_cap}
            onClick={() => ctx.go("loja")} hint="Baú grátis do dia: abra na Loja." />
          <DayCounter label="Partidas cheias" value={t.full_reward_matches} cap={t.full_reward_cap} doneText="esgotadas" />
        </div>
        {(me.playtester ? [...NAV, PLAYTEST_NAV] : NAV).map(([group, items]) => (
          <div key={group} className="nav-group">
            <span className="nav-title">{group}</span>
            {items.map(([id, label, , icon]) => (
              <a key={id} data-guide={`nav.${id}`} className={`nav ${page === id ? "on" : ""}`} href={`#/${id}`} aria-current={page === id ? "page" : undefined}>
                <span>{label}</span>{icon && <Glyph id={icon} size={16} className="nav-ico" />}
                {id === "pvp" && !me.arena && <span className="nav-lock">trancada<span className="sr-only">: precisa da conquista Pronto para a Arena</span></span>}
              </a>
            ))}
          </div>
        ))}
        <div style={{ flex: 1 }} />
        <p className="disclaimer">{DISCLAIMER}{cat.art === "official" ? ` ${OFFICIAL_NOTICE}` : ""}</p>
        <button className="ghost small" onClick={async () => { await api("auth/logout", {}); setState("login"); }}>Sair ({me.username})</button>
      </nav>
      <button type="button" className="nav-backdrop" aria-label="Fechar menu" tabIndex={-1} onClick={() => setNavOpen(false)} />
      <header className="top" inert={navOpen || undefined}>
        <button type="button" data-guide="nav.menu" ref={menuBtnRef} className="ghost icon menu-btn" aria-label="Abrir menu" aria-controls="menu"
          aria-expanded={navOpen} onClick={() => setNavOpen(true)}><Glyph id="menu" size={20} /></button>
        <span className="brand top-brand">DOTA<span>86</span></span>
        <Coin kind="points" value={me.points} />
        <Coin kind="fragments" value={me.fragments} />
        <DayCounter label="Baú grátis" value={t.free_chests_claimed} cap={t.free_chests_cap}
          onClick={() => ctx.go("loja")} hint="Baú grátis do dia: abra na Loja." />
        <DayCounter label="Partidas cheias" value={t.full_reward_matches} cap={t.full_reward_cap} doneText="esgotadas"
          hint={`Partidas de hoje com recompensa cheia. Depois do limite, a recompensa cai para ${Math.round(me.prices.after_cap_mult * 100)}%.${me.vip ? "" : ` Com DOTA86+: ${me.vip_offer.limits.full_reward_matches} por dia.`}`} />
        <span className="spacer" />
        {me.title && <a href="#/conquistas" className="top-title" aria-label={`Título: ${me.title.text}. Abrir conquistas`}><TitleTag title={me.title} small /></a>}
        {/* DOTA86+ e Marizetes ficam à direita (pedido do dono, 2026-11-30) */}
        <MarizeteBalance version={me} />
        {me.vip
          ? <span className="seal" title="Assinante DOTA86+"><Glyph id="crown-plus" size={16} /> DOTA86+</span>
          : <a className="seal ghost" href="#/marizetes"
               title={`DOTA86+: +50% de recompensa, ${me.vip_offer.limits.full_reward_matches} partidas cheias por dia e limites maiores`}>
              <Glyph id="crown-plus" size={16} /> DOTA86+
            </a>}
      </header>
      <main className="main" inert={navOpen || undefined}><Page ctx={ctx} /></main>
      <ToastZone items={toasts.items} dismiss={toasts.dismiss} />
    </div>
  );
}

createRoot(document.getElementById("root")).render(<StrictMode><App /></StrictMode>);
