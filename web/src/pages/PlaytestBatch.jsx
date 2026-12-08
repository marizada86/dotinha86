import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { CopyReport } from "../MatchConsole.jsx";
import { batchPackage, reportText } from "../report.js";

// Lote de partidas do modo playtester (PLAN-DOTA86-011 §3, SPEC-DOTA86-012 PT4): N partidas com seeds seguidas, com
// os mesmos lados da partida de teste. Mostra o agregado (vitórias, motivo, fase final, barra média por fase) e
// abre qualquer seed do lote como partida de teste, com console. O servidor guarda os decks como estavam no lote.
const REASON = { throne: "Trono", bar: "Barra no fim", pw: "Poder", tie_default: "Desempate" };
const PHASE = { early: "Early", mid: "Mid", late: "Late", superlate: "Super-late" };
const pct = (x) => `${(x * 100).toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;
const num = (x) => x.toLocaleString("pt-BR");
const PAGE = 30;

export default function PlaytestBatch({ a, b, disabled, onOpen, active }) {
  const [info, setInfo] = useState(null);       // {used_today, daily, sizes}
  const [n, setN] = useState(200);
  const [seed, setSeed] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [batch, setBatch] = useState(null);
  const [filter, setFilter] = useState("all");
  const [limit, setLimit] = useState(PAGE);
  const [opening, setOpening] = useState(null);

  useEffect(() => {
    if (!active) return;
    api("playtest/batch").then(async (r) => {
      setInfo(r);
      if (!batch && r.batches[0]) setBatch(await api(`playtest/batch/${r.batches[0].id}`));
    }).catch((e) => setError(e.message));
  }, [active]); // eslint-disable-line react-hooks/exhaustive-deps

  const run = async () => {
    setError("");
    setBusy(true);
    try {
      const r = await api("playtest/batch", { a, b, n, seed: seed === "" ? null : seed });
      setBatch(r);
      setInfo((i) => ({ ...i, used_today: r.used_today, daily: r.daily }));
      setFilter("all");
      setLimit(PAGE);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const open = async (s) => {
    setOpening(s);
    try { onOpen(await api(`playtest/batch/${batch.id}/open`, { seed: s })); } catch (e) { setError(e.message); } finally { setOpening(null); }
  };

  const left = info ? info.daily - info.used_today : null;
  const s = batch?.summary;
  const rows = (s?.matches ?? []).filter(([, won]) => filter === "all" || (filter === "won") === !!won);
  return (
    <section className="panel pt-batch" aria-labelledby="pt-batch-t">
      <h2 id="pt-batch-t" style={{ margin: 0 }}>Lote</h2>
      <p className="small muted" style={{ margin: 0 }}>
        Os mesmos lados da partida de teste, em N partidas com seeds seguidas. Nada vira partida até você abrir uma.
      </p>
      <div className="row">
        <div className="chips" role="group" aria-label="Partidas no lote">
          {(info?.sizes ?? [50, 200, 1000]).map((k) => (
            <button key={k} type="button" className={`chip ${n === k ? "on" : ""}`} aria-pressed={n === k} onClick={() => setN(k)}>{num(k)}</button>
          ))}
        </div>
        <label className="field pt-batch-seed">
          <span>Seed inicial</span>
          <input inputMode="numeric" placeholder="sorteada" value={seed} onChange={(e) => setSeed(e.target.value.replace(/\D/g, "").slice(0, 18))} />
        </label>
        <button type="button" className="primary" disabled={disabled || busy || (left != null && left < n)} onClick={run}>
          {busy ? "Simulando…" : `Simular ${num(n)} partidas`}
        </button>
        {info && <span className="small muted">Hoje: {num(info.used_today)} de {num(info.daily)} partidas de lote</span>}
      </div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      {batch && s && (
        <div className="pt-batch-result" aria-live="polite">
          <div className="row" style={{ justifyContent: "space-between" }}>
            <p style={{ margin: 0 }}>
              <b>{batch.a_name}</b> × <b>{batch.b_name}</b>: A venceu <b>{num(s.wins)} de {num(s.n)}</b> ({pct(s.win_rate)})
              <span className="small muted"> · seeds {num(batch.seed0)}–{num(batch.seed0 + batch.n - 1)}</span>
            </p>
            <CopyReport text={() => reportText(batchPackage(batch))} label="Copiar lote para relatório" />
          </div>
          <div className="pt-batch-stats">
            <Stat title="Motivo" data={s.reasons} labels={REASON} n={s.n} />
            <Stat title="Fase final" data={s.ended_phase} labels={PHASE} n={s.n} />
            <div>
              <h3 className="small">Barra média ao fim da fase</h3>
              <ul className="pt-batch-list small">
                {Object.entries(s.bar_by_phase).map(([ph, v]) => (
                  <li key={ph}><span>{PHASE[ph]}</span><b>{v.mean >= 0 ? "+" : "−"}{Math.abs(v.mean).toLocaleString("pt-BR", { maximumFractionDigits: 1 })}</b><span className="muted">{num(v.n)} partidas</span></li>
                ))}
              </ul>
              <p className="small muted" style={{ margin: 0 }}>positivo = A empurrando</p>
            </div>
          </div>
          <div className="row">
            <div className="chips" role="group" aria-label="Partidas do lote">
              {[["all", `Todas (${num(s.n)})`], ["won", `Vitórias de A (${num(s.wins)})`], ["lost", `Derrotas de A (${num(s.n - s.wins)})`]].map(([k, l]) => (
                <button key={k} type="button" className={`chip ${filter === k ? "on" : ""}`} aria-pressed={filter === k} onClick={() => { setFilter(k); setLimit(PAGE); }}>{l}</button>
              ))}
            </div>
          </div>
          <table className="pt-batch-table small">
            <thead><tr><th scope="col">Seed</th><th scope="col">Resultado</th><th scope="col">Motivo</th><th scope="col">Fase</th><th scope="col"><span className="sr-only">Abrir</span></th></tr></thead>
            <tbody>
              {rows.slice(0, limit).map(([sd, won, reason, phase]) => (
                <tr key={sd}>
                  <td>{sd}</td>
                  <td>{won ? "A venceu" : "B venceu"}</td>
                  <td>{REASON[reason] ?? reason}</td>
                  <td>{PHASE[phase] ?? phase}</td>
                  <td><button type="button" className="ghost small" disabled={opening != null} onClick={() => open(sd)}
                    aria-label={`Abrir a partida da seed ${sd}`}>{opening === sd ? "Abrindo…" : "Abrir"}</button></td>
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length > limit && (
            <button type="button" className="ghost small" onClick={() => setLimit((l) => l + PAGE)}>
              Mostrar mais {Math.min(PAGE, rows.length - limit)} (de {num(rows.length)})
            </button>
          )}
        </div>
      )}
    </section>
  );
}

function Stat({ title, data, labels, n }) {
  return (
    <div>
      <h3 className="small">{title}</h3>
      <ul className="pt-batch-list small">
        {Object.entries(data).sort((x, y) => y[1] - x[1]).map(([k, v]) => (
          <li key={k}><span>{labels[k] ?? k}</span><b>{num(v)}</b><span className="muted">{pct(v / n)}</span></li>
        ))}
      </ul>
    </div>
  );
}
