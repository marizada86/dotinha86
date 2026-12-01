import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import Replay from "../Replay.jsx";
import { Coin, EmptyState, Skeleton } from "../ui.jsx";
import "../home.css";

// Partidas (PLAN-DOTA86-008 §2.9): fichas com resultado, fase e recompensa; replay em rota própria (#/partidas?id).
const REASON = { throne: "por trono", bar: "por pontos", pw: "no poder", tie_default: "no desempate" };
const PHASE = { early: "Early", mid: "Mid", late: "Late" };

export function ago(iso) {
  const s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 60) return "agora";
  if (s < 3600) return `há ${Math.floor(s / 60)} min`;
  if (s < 86400) return `há ${Math.floor(s / 3600)} h`;
  if (s < 7 * 86400) return `há ${Math.floor(s / 86400)} d`;
  return new Date(iso).toLocaleDateString("pt-BR");
}

export function MatchChip({ m, compact = false }) {
  return (
    <a className={`mchip ${m.won ? "won" : "lost"}`} href={`#/partidas?${m.id}`}
      title={new Date(m.created).toLocaleString("pt-BR")}>
      <Glyph id={m.won ? "shield-ok" : "shield-broken"} size={18} />
      <span className="mchip-main">
        <span><b>{m.won ? "Vitória" : "Derrota"}</b> <span className="muted small">{REASON[m.reason] ?? ""} · {PHASE[m.ended_phase] ?? m.ended_phase}</span></span>
        <span className="mchip-opp">vs {m.opponent}{m.mode === "pvp" && <span className="tag">PvP</span>}{m.casual && <span className="tag warn">Teste</span>}</span>
      </span>
      {!compact && (
        <span className="mchip-rew">
          <Coin kind="points" value={m.rewards.points} compact /> <Coin kind="fragments" value={m.rewards.fragments} compact />
        </span>
      )}
      <span className="small muted mchip-when">{ago(m.created)}</span>
    </a>
  );
}

const wantedId = () => Number(window.location.hash.split("?")[1]) || null;

export default function Matches() {
  const [list, setList] = useState(null);
  const [openId, setOpenId] = useState(wantedId);
  const [open, setOpen] = useState(null);
  const [filter, setFilter] = useState("all");
  const [error, setError] = useState("");

  useEffect(() => { api("matches").then(setList).catch((e) => setError(e.message)); }, []);
  useEffect(() => {
    const on = () => setOpenId(wantedId());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  useEffect(() => {
    setOpen(null);
    if (openId) api(`matches/${openId}`).then(setOpen).catch((e) => setError(e.message));
  }, [openId]);

  if (openId) {
    return (
      <div className="grid">
        <div className="row">
          <a className="button-like small" href="#/partidas">← Partidas</a>
          <h1 style={{ margin: 0 }}>Replay</h1>
        </div>
        {error && <div className="error">{error}</div>}
        {open ? <div className="panel"><Replay key={open.id} match={open} /></div> : !error && <Skeleton lines={6} />}
      </div>
    );
  }

  const shown = (list ?? []).filter((m) => filter === "all" || (filter === "won") === m.won);
  const wins = (list ?? []).filter((m) => m.won).length;
  return (
    <div className="grid">
      <h1>Partidas</h1>
      {error && <div className="error">{error}</div>}
      {!list && !error ? <Skeleton lines={5} /> : list.length === 0 ? (
        <EmptyState icon="swords" text="Nenhuma partida ainda." action={{ label: "Jogar o circuito", onClick: () => (window.location.hash = "/pve") }} />
      ) : (
        <>
          <div className="row">
            <div className="chips" role="group" aria-label="Filtro">
              {[["all", `Todas (${list.length})`], ["won", `Vitórias (${wins})`], ["lost", `Derrotas (${list.length - wins})`]].map(([k, l]) => (
                <button key={k} type="button" className={`chip ${filter === k ? "on" : ""}`} aria-pressed={filter === k} onClick={() => setFilter(k)}>{l}</button>
              ))}
            </div>
            <span className="small muted">Últimas {list.length} partidas</span>
          </div>
          <div className="mlist">{shown.map((m) => <MatchChip key={m.id} m={m} />)}</div>
        </>
      )}
    </div>
  );
}
