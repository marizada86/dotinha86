import WeeklyNotice from "./WeeklyNotice.jsx";
import { StrictMode, useCallback, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
import "./own-art.css";
import "./nav.css";
import { ERROR_TEXT, api, indexCatalog } from "./api.js";
import Dashboard from "./pages/Dashboard.jsx";
import Collection from "./pages/Collection.jsx";
import Shop from "./pages/Shop.jsx";
import VipShop, { diamonds } from "./pages/VipShop.jsx";
import DiamondPvp from "./pages/DiamondPvp.jsx";
import { CardSkins } from "./CardArt.jsx";
import CombatShop from "./pages/CombatShop.jsx";
import Decks from "./pages/Decks.jsx";
import Roster from "./pages/Roster.jsx";
import Pve from "./pages/Pve.jsx";
import { OldMatches, withHistory, withTestHistory } from "./pages/Matches.jsx";
import GuidePage from "./pages/GuidePage.jsx";
import Achievements from "./pages/Achievements.jsx";
import Requests from "./pages/Requests.jsx";
import PvpPage from "./pages/PvpPage.jsx";
import Marizetes from "./pages/Marizetes.jsx";
import Bible from "./pages/Bible.jsx";
import Log from "./pages/Log.jsx";
import Playtest from "./pages/Playtest.jsx";
import { Glyph, IconSprite } from "./Icons.jsx";
import { skips } from "./sure.js";
import { pts } from "./sponsorship.js";
import "./sponsorship.css";
import BattleLockGate from "./battle/BattleLockGate.jsx";
import { ClockMenu, useClockRefresh } from "./GameClock.jsx";
import { noteClock } from "./clock.js";
import UnseenBattles from "./battle/UnseenBattles.jsx";
import { setLockPlayer } from "./battle/battleLock.js";
import { Coin, ConfirmProvider, DayCounter, ToastZone, useConfirm, useDismissOutside, useToasts } from "./ui.jsx";
import { OFFICIAL_NOTICE, loadArtManifest } from "./art.js";
import { GuideProvider, useGuide } from "./guide/Guide.jsx";
import { TitleTag } from "./Title.jsx";
import LockedPage from "./Locked.jsx";
import NickDialog from "./NickDialog.jsx";
import { NavDeckPower } from "./deckPower.jsx";
import { NavChestDot, NavPolls, NavQueue, NavRating, NavWheelSpins } from "./navMarks.jsx";
import AccountCard from "./AccountCard.jsx";
import Community from "./pages/Community.jsx";
import PanelCommunity from "./pages/PanelCommunity.jsx";
import PanelPosts from "./pages/PanelPosts.jsx";
import RecentPlayers from "./RecentPlayers.jsx";
import Profile from "./pages/Profile.jsx";
import Friends from "./pages/Friends.jsx";
import Chat from "./Chat.jsx";
import Trades from "./pages/Trades.jsx";
import Auctions from "./pages/Auctions.jsx";
import Wheel from "./pages/Wheel.jsx";
import Moderation from "./pages/Moderation.jsx";
import PilotOperations from "./pages/PilotOperations.jsx";
import PanelAccounts from "./pages/PanelAccounts.jsx";

// Modos com a aba "Histórico" (PLAN-DOTA86-025 M2).
const PveMode = withHistory(Pve, "pve", "Modo Carreira");
const PvpMode = withHistory(PvpPage, "pvp", "Ranked");
const PlaytestMode = withTestHistory(Playtest);

// Navegação agrupada (PLAN-DOTA86-032 B-001, SPEC-DOTA86-026): [grupo, [[id, rótulo, página, glifo?]]]. Grupo null =
// sem título. A ordem é a de uso: jogar, cuidar do time, comprar, o resto.
const NAV = [
  [null, [["inicio", "Início", Dashboard]]],
  ["Jogar", [["pve", "Modo Carreira", PveMode], ["pvp", "Ranked", PvpMode], ["pvp-diamantes", "Duelo de teste", DiamondPvp]]],
  ["Meu time", [["decks", "Decks", Decks], ["colecao", "Coleção", Collection], ["elenco", "Elenco", Roster], ["combate", "Oficina", CombatShop]]],
  ["Loja", [["loja", "Loja", Shop], ["loja-vip", "Loja VIP", VipShop, "crystal"], ["roleta", "Roleta", Wheel], ["marizetes", "Dotinha+", Marizetes, "crown-plus"]]],
  ["Social", [["comunidade", "Comunidade", Community], ["amigos", "Amigos", Friends], ["trocas", "Trocas", Trades], ["leilao", "Leilão", Auctions]]],
  ["Mais", [["conquistas", "Conquistas", Achievements], ["pedidos", "Pedir personagem", Requests], ["log", "Log", Log]]],
];
// Modo playtester (PLAN-DOTA86-011, SPEC-012 PT3): grupo do menu só para contas com a permissão.
const PLAYTEST_NAV = ["Teste", [["playtest", "Modo playtester", PlaytestMode]]];
const PANEL_NAV = ["Painel", [["painel/moderacao", "Moderação", Moderation], ["painel/operacao", "Operação", PilotOperations],
  ["painel/contas", "Contas", PanelAccounts], ["painel/comunidade", "Comunidade", PanelCommunity],
  ["painel/mural", "Mural", PanelPosts]]];
const PAGES = [...NAV, PLAYTEST_NAV, PANEL_NAV].flatMap(([, items]) => items);
// Apelidos das rotas (PLAN-DOTA86-025 §13, Q13): as rotas internas continuam #/pve e #/pvp.
const ALIAS = { carreira: "pve", ranked: "pvp", novidades: "log" };
// Rotas internas, fora do menu (guia vivo da bíblia visual, §12).
const HIDDEN_PAGES = [["biblia", "Bíblia visual", Bible], ["partidas", "Partidas", OldMatches], ["avisos", "Avisos", Community],
  ["perfil", "Perfil", Profile]];

const DISCLAIMER = "Dotinha86 é um fan game sem afiliação com a Valve. Dota 2 é marca da Valve Corporation.";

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
    <div className="login-scene" style={{ display: "grid", placeItems: "center", height: "100%" }}>
      <div className="panel grid" style={{ width: 360 }}>
        <div className="brand" style={{ margin: 0 }}>Dotinha<span>86</span></div>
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
  const route = useHash(guardRef, confirm).split("?")[0];
  const page = ALIAS[route] ?? route;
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
  // Guia na lateral direita (pedido do dono, 2026-12-01): abre e fecha pelo botão do topo e lembra o estado.
  // Em tela larga empurra o conteúdo; em tela estreita cobre por cima, com fundo para fechar. Começar um
  // tutorial fecha a lateral (o holofote precisa da tela). O link antigo #/guia só abre a lateral.
  const [guideOpen, setGuideOpenRaw] = useState(() => localStorage.getItem("dota86.guide-open") === "1");
  const setGuideOpen = useCallback((v) => {
    setGuideOpenRaw(v);
    try { localStorage.setItem("dota86.guide-open", v ? "1" : "0"); } catch { /* sem armazenamento */ }
  }, []);
  const guideBtnRef = useRef(null);
  const drawerRef = useRef(null);
  const guideWasOpen = useRef(false);
  const guideReturn = useRef(null);
  // aba da lateral (PLAN-DOTA86-016): Tarefas ou Manual, com a seção pedida (#/guia/manual/<seção> ou ctx.openManual)
  const [guideView, setGuideView] = useState({ tab: "tarefas" });
  useEffect(() => {
    if (page !== "guia" && !page.startsWith("guia/")) return;
    const [, tab, section] = page.split("/");
    if (tab === "manual") setGuideView({ tab: "manual", section: section || null, nonce: Date.now() });
    setGuideOpen(true);
    window.location.hash = "/inicio";
  }, [page, setGuideOpen]);
  useEffect(() => {
    if (guideOpen) {
      if (guideWasOpen.current === "click") drawerRef.current?.querySelector("button, a")?.focus();
      guideWasOpen.current = true;
      const onKey = (e) => { if (e.key === "Escape" && !guide.active) setGuideOpen(false); };
      document.addEventListener("keydown", onKey);
      return () => document.removeEventListener("keydown", onKey);
    }
    if (guideWasOpen.current) {
      guideWasOpen.current = false;
      // quem abriu pelo "?" de uma tela recebe o foco de volta (MAN2); senão, o botão Guia do topo
      const back = guideReturn.current;
      guideReturn.current = null;
      (back?.isConnected ? back : guideBtnRef.current)?.focus();
    }
  }, [guideOpen, guide.active, setGuideOpen]);
  // Clicar fora da lateral fecha (PLAN-DOTA86-022 U1), em qualquer largura. Não fecha durante um tutorial (o holofote e o
  // balão ficam por cima), nem ao clicar no botão Guia, no "?" que abre o Manual ou em diálogos/avisos.
  useDismissOutside(guideOpen && !guide.active, () => setGuideOpen(false), drawerRef, ".guide-toggle, .help-q, .guide-balloon, .guide-spot, .toast-zone");
  const [me, setMe] = useState(null);
  const [nickOpen, setNickOpen] = useState(false);
  const [cat, setCat] = useState(null);
  const [state, setState] = useState("loading");

  const refresh = useCallback(async () => {
    try {
      const data = await api("me");
      noteClock(data.clock);
      setMe(data);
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
  // virada de horário (PLAN-DOTA86-065): relê sem trocar de tela; falha de rede mantém o que está na tela
  const reloadAtReset = useCallback(async () => {
    try {
      const data = await api("me");
      noteClock(data.clock);
      setMe(data);
    } catch { /* tenta de novo na próxima ação ou ao voltar para a aba */ }
  }, []);
  useClockRefresh(me?.clock, reloadAtReset);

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

  useEffect(() => { setLockPlayer(state === "ready" ? me?.player : null); }, [state, me?.player]);   // trava da batalha é por conta
  if (state === "loading") return <p className="muted" style={{ padding: 20 }}>Carregando…</p>;
  if (state === "login") return <Login onDone={refresh} />;
  if (state === "error" || !me || !cat) return <p className="bad" style={{ padding: 20 }}>A API não respondeu. Ela está rodando?</p>;

  const profileNick = page.startsWith("perfil/") ? page.slice("perfil/".length) : null;
  const marketTarget = page.startsWith("trocas/") ? page.slice("trocas/".length) : null;
  const auctionKey = /^leilao\/([1-9]\d{0,17})$/.exec(page)?.[1] ?? null;
  const Page = profileNick !== null ? Profile : marketTarget !== null ? Trades : auctionKey !== null ? Auctions :
    ([...PAGES, ...HIDDEN_PAGES].find(([id]) => id === page) ?? PAGES[0])[2];
  const tour = { ...guide, start: (id) => { setGuideOpen(false); guide.start(id); } };
  const toggleGuide = () => { if (!guideOpen) guideWasOpen.current = "click"; setGuideOpen(!guideOpen); };
  // "Sim, tenho certeza": a janela de um grupo desligado já responde sim (o resultado sai no aviso de sempre)
  const ask = (opts) => (skips(me, opts.sure) ? Promise.resolve(true) : confirm(opts));
  const ctx = { me, cat, refresh, notify, confirm: ask, guide: tour, touring: Boolean(guide.active), openNick: () => setNickOpen(true), logout: async () => { await api("auth/logout", {}); setState("login"); }, go: (id) => (window.location.hash = `/${id}`),
    openGuide: () => { guideWasOpen.current = "click"; setGuideOpen(true); },
    openManual: (section) => { guideReturn.current = document.activeElement; guideWasOpen.current = "click"; setGuideView({ tab: "manual", section: section ?? null, nonce: Date.now() }); setGuideOpen(true); },
    setLeaveGuard: (fn) => { guardRef.current = fn; } };
  const t = me.today;
  const panelPermissions = { "painel/moderacao": me.moderation?.view, "painel/operacao": me.pilot_operations,
    "painel/contas": me.manage_panel_accounts, "painel/comunidade": me.community?.manage,
    "painel/mural": me.community?.posts?.moderate };
  const panelLinks = PANEL_NAV[1].filter(([id]) => panelPermissions[id]);
  const navigation = [...NAV, ...(me.playtester ? [PLAYTEST_NAV] : []), ...(panelLinks.length ? [[PANEL_NAV[0], panelLinks]] : [])];
  return (
    <div className={`shell ${navOpen ? "nav-open" : ""} ${guideOpen ? "guide-open" : ""} ${me.playtester ? "pt" : ""}`}>
      <IconSprite />
      {me.playtester && (
        <div className="pt-band" role="note" inert={navOpen || undefined}>
          <Glyph id="alert" size={14} /> <b>MODO PLAYTESTER</b> · partidas não contam
        </div>
      )}
      <nav className="side" id="menu" aria-label="Menu principal" ref={sideRef}>
        <div className="brand">Dotinha<span>86</span></div>
        <AccountCard me={me} current={page === "perfil"} />
        {navigation.map(([group, items]) => (
          <div key={group ?? "inicio"} className="nav-group">
            {group && <span className="nav-title">{group}</span>}
            {items.filter(([id]) => (id !== "roleta" || me.wheel) && (id !== "loja-vip" || me.vip_shop)
              && (id !== "pvp-diamantes" || me.diamond_pvp) && (id !== "comunidade" || me.community)).map(([id, label, , icon]) => (
              <a key={id} data-guide={`nav.${id}`} className={`nav ${page === id ? "on" : ""}`} href={`#/${id}`} aria-current={page === id ? "page" : undefined}>
                <span>{label}</span>{icon && <Glyph id={icon} size={16} className="nav-ico" />}
                {(id === "trocas" || id === "leilao") && !me.market && <span className="nav-lock">por convite</span>}
                {id === "pve" && !me.locks?.pve && <NavDeckPower version={me} />}
                {id === "pvp" && !me.locks?.pvp && <NavRating value={me.rating} />}
                {id === "loja" && <NavChestDot me={me} />}
                {id === "comunidade" && <NavPolls community={me.community} />}
                {id === "painel/mural" && <NavQueue posts={me.community?.posts} />}
                {id === "roleta" && <NavWheelSpins wheel={me.wheel} />}
                {me.locks?.[id] && <span className="nav-lock">trancada<span className="sr-only">: precisa da conquista {me.locks[id].name}</span></span>}
              </a>
            ))}
          </div>
        ))}
        <div style={{ flex: 1 }} />
        {/* abaixo de 400 px os contadores saem do topo (TOP-r1); aqui ficam depois da navegação. O baú grátis é o ponto
            no item Loja. */}
        <div className="nav-days">
          <DayCounter label="Partidas cheias" value={t.full_reward_matches} cap={t.full_reward_cap} doneText="esgotadas" />
        </div>
        <div className="nav-foot">
          <RecentPlayers page={page} navOpen={navOpen} />
          <p className="disclaimer">Fan game sem afiliação com a Valve.</p>
          <details className="nav-credits">
            <summary>Créditos</summary>
            <p className="disclaimer">{DISCLAIMER}{cat.art === "official" ? ` ${OFFICIAL_NOTICE}` : ""}</p>
          </details>
          <button className="ghost small" onClick={ctx.logout}>Sair</button>
        </div>
      </nav>
      <button type="button" className="nav-backdrop" aria-label="Fechar menu" tabIndex={-1} onClick={() => setNavOpen(false)} />
      <header className="top" inert={navOpen || undefined}>
        <button type="button" data-guide="nav.menu" ref={menuBtnRef} className="ghost icon menu-btn" aria-label="Abrir menu" aria-controls="menu"
          aria-expanded={navOpen} onClick={() => setNavOpen(true)}><Glyph id="menu" size={20} /></button>
        <span className="brand top-brand">Dotinha<span>86</span></span>
        <Coin kind="points" value={me.points} />
        <Coin kind="fragments" value={me.fragments} />
        <DayCounter label="Baú grátis" value={t.free_chests_claimed} cap={t.free_chests_cap}
          onClick={() => ctx.go(me.perks?.includes("quick_open") ? "loja?abrir-gratis" : "loja")}
          hint={me.perks?.includes("quick_open") ? "Baú grátis do dia: um clique abre." : "Baú grátis do dia: abra na Loja."} />
        <DayCounter label="Partidas cheias" value={t.full_reward_matches} cap={t.full_reward_cap} doneText="esgotadas"
          hint={`Partidas de hoje com recompensa cheia. Depois do limite, a recompensa cai para ${Math.round(me.prices.after_cap_mult * 100)}%.${me.vip ? "" : ` Com Dotinha+: ${me.vip_offer.limits.full_reward_matches} por dia.`}`} />
        {me.sponsorship && (
          <a className="pill sponsor-pill" href="#/elenco"
            title={me.sponsorship.windows > 0 ? `Patrocínio: ${me.sponsorship.windows === 1 ? "1 janela pronta" : `${me.sponsorship.windows} janelas prontas`} para resgatar no Elenco ou no Início.` : "Patrocínio: Pontos por dia das suas cartas de time e pro-player."}
            aria-label={`Patrocínio: ${pts(me.sponsorship.daily_cp)} Pontos por dia${me.sponsorship.windows > 0 ? `, ${me.sponsorship.windows} para resgatar` : ""}. Abrir Elenco`}>
            <Glyph id="coin" size={18} />
            <b>+{pts(me.sponsorship.daily_cp)}</b>
            <span className="sponsor-label">/dia</span>
            {me.sponsorship.windows > 0 && <span className="sponsor-ready" aria-hidden="true" />}
          </a>
        )}
        <span className="spacer" />
        {me.title && <a href="#/conquistas" className="top-title" aria-label={`Título: ${me.title.text}. Abrir conquistas`}><TitleTag title={me.title} small /></a>}
        {me.vip_shop && <a className="pill vip-balance" href="#/loja-vip" aria-label={`${diamonds(me.vip_shop.available)}. Abrir Loja VIP`}>
          <Glyph id="crystal" size={18} />
          <b>{me.vip_shop.available}</b>
          <span className="vip-balance-label">{me.vip_shop.available === 1 ? "Diamante" : "Diamantes"}</span>
        </a>}
        {/* no celular (< 420 px) o selo fica só com a coroa; o nome segue no rótulo acessível (TOP-r1) */}
        {me.vip
          ? <span className="seal" title="Assinante Dotinha+" role="img" aria-label="Assinante Dotinha+">
              <Glyph id="crown-plus" size={16} /> <span className="seal-text" aria-hidden="true">Dotinha+</span></span>
          : <a className="seal ghost" href={me.vip_shop ? "#/loja-vip" : "#/marizetes"} aria-label="Dotinha+: conhecer a assinatura"
               title={`Dotinha+: +50% de recompensa, ${me.vip_offer.limits.full_reward_matches} partidas cheias por dia e limites maiores`}>
              <Glyph id="crown-plus" size={16} /> <span className="seal-text">Dotinha+</span>
            </a>}
        <ClockMenu clock={me.clock} page={page} />
        <button type="button" ref={guideBtnRef} data-guide="nav.guia" className={`guide-toggle ${guideOpen ? "on" : ""}`}
          aria-controls="guia" aria-expanded={guideOpen} onClick={toggleGuide}>
          <Glyph id={guideOpen ? "close" : "pos"} size={16} /> Guia
        </button>
      </header>
      <main className="main" inert={navOpen || undefined}>
        {page === "pve" && me.locks?.pve
          ? <LockedPage ctx={ctx} lock={me.locks.pve} page="Modo Carreira" guide="pve.lock" />
          : <CardSkins.Provider value={page === "colecao" ? me.vip_shop?.skins : null}>
            <Page ctx={ctx} profileNick={profileNick} marketTarget={marketTarget} auctionKey={auctionKey} key={marketTarget ?? auctionKey ?? undefined} />
          </CardSkins.Provider>}
      </main>
      <Chat key={me.player} cat={cat} marketEnabled={me.market} hidden={navOpen || Boolean(guide.active)} />
      <button type="button" className="guide-backdrop" aria-label="Fechar o Guia" tabIndex={-1} onClick={() => setGuideOpen(false)} />
      <aside id="guia" className="guide-drawer" aria-label="Guia" ref={drawerRef} hidden={!guideOpen} inert={navOpen || undefined}>
        {guideOpen && <GuidePage ctx={ctx} onClose={() => setGuideOpen(false)} view={guideView} onView={setGuideView} />}
      </aside>
      {me.needs_nick ? <NickDialog required ctx={ctx} /> : nickOpen && <NickDialog ctx={ctx} onClose={() => setNickOpen(false)} />}
      <ToastZone items={toasts.items} dismiss={toasts.dismiss} />
      <BattleLockGate cat={cat} perks={me.perks} />
      <UnseenBattles player={me.player} cat={cat} perks={me.perks} />
      {/* aviso da renovação semanal de Marizetes (SPEC-DOTA86-018): só conta Marizverso, e nunca por cima do Guia/tour */}
      <WeeklyNotice active={me.account === "marizverso" && !guideOpen && !guide.active} onSeen={refresh} />
    </div>
  );
}

// Faixa de ambiente de teste (dota86-dev, passagem do site B-D0 §5): ligada no build com VITE_DOTA86_ENV=test
// (o Dockerfile.web liga); no desenvolvimento local fica desligada.
const ENV_TEST = import.meta.env.VITE_DOTA86_ENV === "test";
function EnvBand() {
  return <div className="env-band" role="note">Ambiente de teste: os dados podem ser zerados.</div>;
}

createRoot(document.getElementById("root")).render(<StrictMode>{ENV_TEST && <EnvBand />}<App /></StrictMode>);
