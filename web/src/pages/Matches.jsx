import { Fragment, useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { ReplayConsole } from "../MatchConsole.jsx";
import Replay from "../Replay.jsx";
import { Coin, EmptyState, Skeleton } from "../ui.jsx";
import "../home.css";
import HelpLink from "../guide/HelpLink.jsx";

// Histórico de partidas (PLAN-DOTA86-008 §2.9; PLAN-DOTA86-025 M2): não há mais a página "Partidas"; cada modo tem a sua
// aba "Histórico" (#/pve?aba=historico, #/pvp?aba=historico). Clicar numa partida a abre ali mesmo, embaixo da linha;
// o link #/<modo>?partida=<id> (de fora do histórico) leva à lista com essa partida já aberta.
// Partida casual da conta playtester (PLAN-DOTA86-011 §1, SPEC-012 PT3c): selo Teste, filtro Reais/Teste, sem
// moedas na ficha e, ao abrir, o replay com o console de eventos.
const REASON = { throne: "por trono", bar: "por pontos", pw: "no poder", tie_default: "no desempate" };
const PHASE = { early: "Early", mid: "Mid", late: "Late", superlate: "Super-late" };

export function ago(iso) {
  const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 60) return "agora";
  if (s < 3600) return `há ${Math.floor(s / 60)} min`;
  if (s < 86400) return `há ${Math.floor(s / 3600)} h`;
  if (s < 7 * 86400) return `há ${Math.floor(s / 86400)} d`;
  return new Date(iso).toLocaleDateString("pt-BR");
}

/** Rota do modo de uma partida (as de teste do playtester ficam no Modo playtester). */
export const modeRoute = (mode) => (mode === "pvp" ? "pvp" : mode === "playtest" ? "playtest" : "pve");

export function MatchChip({ m, compact = false, expanded, onToggle }) {
  return (
    <a className={`mchip ${m.won ? "won" : "lost"}`} href={`#/${modeRoute(m.mode)}?partida=${m.id}`}
      title={new Date(m.created).toLocaleString("pt-BR")} aria-expanded={onToggle ? expanded : undefined}
      onClick={onToggle && ((e) => { e.preventDefault(); onToggle(m.id); })}>
      <Glyph id={m.won ? "shield-ok" : "shield-broken"} size={18} />
      <span className="mchip-main">
        <span><b>{m.won ? "Vitória" : "Derrota"}</b> <span className="muted small">{REASON[m.reason] ?? ""} · {PHASE[m.ended_phase] ?? m.ended_phase}</span></span>
        <span className="mchip-opp">{m.mode === "playtest" ? m.opponent : `vs ${m.opponent}`}{m.mode === "pvp" && <span className="tag">Competitivo</span>}{m.casual && <span className="tag warn">Teste</span>}</span>
      </span>
      {!compact && (m.casual ? <span className="mchip-rew small muted">nada creditado</span> : (
        <span className="mchip-rew">
          <Coin kind="points" value={m.rewards.points} compact /> <Coin kind="fragments" value={m.rewards.fragments} compact />
        </span>
      ))}
      <span className="small muted mchip-when">{ago(m.created)}</span>
    </a>
  );
}

const query = () => new URLSearchParams(window.location.hash.split("?")[1] ?? "");
const wantedId = () => Number(query().get("partida")) || null;

function ModeTabs({ base, history }) {
  return (
    <nav className="chips" aria-label="Seções da página">
      <a className={`chip ${history ? "" : "on"}`} href={`#/${base}`} aria-current={history ? undefined : "page"}>Jogar</a>
      <a className={`chip ${history ? "on" : ""}`} href={`#/${base}?aba=historico`} aria-current={history ? "page" : undefined}>Histórico</a>
    </nav>
  );
}

/** Envolve a página de um modo com o histórico; `tabs` desenha as abas Jogar | Histórico (quando a seção não tem as dela). */
export function withHistory(Page, mode, title, tabs = true) {
  return function ModePage({ ctx }) {
    const history = wantedId() !== null || query().get("aba") === "historico";
    return (
      <div className="grid">
        {tabs && <ModeTabs base={mode} history={history} />}
        {history ? <History ctx={ctx} mode={mode} title={`${title}: histórico`} /> : <Page ctx={ctx} />}
      </div>
    );
  };
}

/** Modo playtester: o histórico das partidas de teste fica no fim da própria página. */
export function withTestHistory(Page) {
  return function PlaytestPage({ ctx }) {
    if (wantedId() !== null) return <History ctx={ctx} mode="playtest" title="Partidas de teste" />;
    return (
      <div className="grid">
        <Page ctx={ctx} />
        <History ctx={ctx} mode="playtest" title="Partidas de teste" />
      </div>
    );
  };
}

/** Rota antiga #/partidas (links e replays guardados): leva ao modo certo. */
export function OldMatches() {
  useEffect(() => {
    const id = Number(window.location.hash.split("?")[1]) || null;
    const go = (route) => window.location.replace(`#/${route}`);
    if (!id) go("pve?aba=historico");
    else api(`matches/${id}`).then((m) => go(`${modeRoute(m.mode)}?partida=${id}`), () => go("pve?aba=historico"));
  }, []);
  return <Skeleton lines={3} />;
}

function History({ ctx, mode, title }) {
  const [list, setList] = useState(null);
  const [openId, setOpenId] = useState(wantedId);
  const [open, setOpen] = useState(null);
  const [filter, setFilter] = useState("all");
  const [kind, setKind] = useState("all");      // "all" | "real" | "test" (só aparece com partida casual)
  const [error, setError] = useState("");

  useEffect(() => { api(`matches?mode=${mode}`).then(setList).catch((e) => setError(e.message)); }, [mode]);
  useEffect(() => {
    const on = () => setOpenId(wantedId());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  useEffect(() => {
    setOpen(null);
    setError("");
    if (openId) api(`matches/${openId}`).then(setOpen).catch((e) => setError(e.message));
  }, [openId]);
  // chegando por um link de fora, a partida pedida pode estar no meio da lista: rola até ela
  const linked = useRef(wantedId());
  const detail = useRef(null);
  useEffect(() => {
    if (open && list && linked.current === open.id) { linked.current = null; detail.current?.scrollIntoView({ block: "nearest" }); }
  }, [open, list]);
  const toggle = (id) => setOpenId((v) => (v === id ? null : id));

  const panel = openId && (
    <div className="grid mopen" ref={detail}>
      {error && <div className="error">{error}</div>}
      {!open || open.id !== openId ? !error && <Skeleton lines={6} />
        : (
          <>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <h2 style={{ margin: 0 }}>{open.replay?.version === 2 ? "Resumo da partida" : "Replay"}</h2>
              <HelpLink ctx={ctx} place="replay" />
            </div>
            {open.casual && open.trace?.length && open.replay?.version !== 2 ? <ReplayConsole match={open} cat={ctx.cat} />
              : <div className="panel"><Replay key={open.id} match={open} cat={ctx.cat} summary /></div>}
          </>
        )}
    </div>
  );

  const hasTest = (list ?? []).some((m) => m.casual);
  const ofKind = (list ?? []).filter((m) => kind === "all" || (kind === "test") === !!m.casual);
  const shown = ofKind.filter((m) => filter === "all" || (filter === "won") === m.won);
  const wins = ofKind.filter((m) => m.won).length;
  const tests = (list ?? []).filter((m) => m.casual).length;
  const listed = shown.some((m) => m.id === openId);          // link para partida antiga ou fora do filtro
  return (
    <div className="grid">
      <div className="row page-head"><h1 style={{ margin: 0 }}>{title}</h1><HelpLink ctx={ctx} place="partidas" /></div>
      {error && !openId && <div className="error">{error}</div>}
      {list && !listed && panel}
      {!list && !error ? <Skeleton lines={5} /> : list.length === 0 ? (
        <EmptyState icon="swords" text="Nenhuma partida ainda." action={mode === "playtest" ? undefined : { label: "Jogar agora", onClick: () => (window.location.hash = `/${mode}`) }} />
      ) : (
        <>
          <div className="row">
            {hasTest && (
              <div className="chips" role="group" aria-label="Partidas reais ou de teste">
                {[["all", `Todas (${list.length})`], ["real", `Reais (${list.length - tests})`], ["test", `Teste (${tests})`]].map(([k, l]) => (
                  <button key={k} type="button" className={`chip ${kind === k ? "on" : ""}`} aria-pressed={kind === k} onClick={() => setKind(k)}>{l}</button>
                ))}
              </div>
            )}
            <div className="chips" role="group" aria-label="Resultado">
              {[["all", `Todas (${ofKind.length})`], ["won", `Vitórias (${wins})`], ["lost", `Derrotas (${ofKind.length - wins})`]].map(([k, l]) => (
                <button key={k} type="button" className={`chip ${filter === k ? "on" : ""}`} aria-pressed={filter === k} onClick={() => setFilter(k)}>{l}</button>
              ))}
            </div>
            <span className="small muted">Últimas {list.length} partidas</span>
          </div>
          <div className="mlist">
            {shown.map((m) => (
              <Fragment key={m.id}>
                <MatchChip m={m} expanded={m.id === openId} onToggle={toggle} />
                {m.id === openId && panel}
              </Fragment>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
