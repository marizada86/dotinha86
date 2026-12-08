import { useEffect, useMemo, useRef, useState } from "react";
import { RARITY_LABEL } from "./api.js";
import Replay from "./Replay.jsx";
import { Glyph, PosGlyph } from "./Icons.jsx";
import { reportPackage, reportText } from "./report.js";
import { LANES, TYPES, checkDuel, duelKey, filterEvents, heroProduct, n1, x2 } from "./trace.js";

// Console de eventos da partida de teste (PLAN-DOTA86-011 §4, SPEC-DOTA86-012 PT3b): a lista do Match.trace com
// filtros e o detalhe do evento escolhido, com a conta completa do motor. `selected` é o seq do evento;
// a seleção é compartilhada com o replay pelo componente pai (duelo ↔ linha do ReplayBoard).
const PHASE = { early: "Early", mid: "Mid", late: "Late", superlate: "Super-late" };
const TYPE_LABEL = Object.fromEntries(TYPES);
const REASON = { throne: "trono derrubado", bar: "barra no fim do late", pw: "poder acumulado", tie_default: "desempate" };
const SIDE = { A: "A (você)", B: "B" };
const phaseOf = (ev) => (ev.phase ? PHASE[ev.phase] : "Antes do early");
const gold = (x) => Math.round(x).toLocaleString("pt-BR");
const pad = (n) => String(n).padStart(3, "0");

export default function MatchConsole({ match, cat, selected, onSelect }) {
  const events = match.trace ?? [];
  const [types, setTypes] = useState(() => new Set(TYPES.map(([t]) => t)));
  const [lane, setLane] = useState("");
  const [side, setSide] = useState("");
  const [q, setQ] = useState("");
  const listRef = useRef(null);
  const shown = useMemo(() => filterEvents(events, { types, lane, side, q }, cat), [events, types, lane, side, q, cat]);
  const sel = events.find((e) => e.seq === selected) ?? null;

  const detailRef = useRef(null);
  useEffect(() => {
    if (selected == null) return;
    listRef.current?.querySelector(`[data-seq="${selected}"]`)?.scrollIntoView({ block: "nearest" });
    // telas estreitas: o console fica abaixo do replay, então leva a conta para a vista
    if (window.matchMedia("(max-width: 1100px)").matches) detailRef.current?.scrollIntoView({ block: "nearest" });
  }, [selected]);

  const toggle = (t) => setTypes((s) => { const n = new Set(s); if (n.has(t)) n.delete(t); else n.add(t); return n; });
  if (!events.length) return <p className="small muted">Esta partida não tem o registro de eventos do motor.</p>;

  return (
    <section className="panel console" aria-label="Console de eventos">
      <header className="console-head">
        <h2 style={{ margin: 0 }}>Console</h2>
        <span className="small muted">
          Partida #{match.id} · {match.replay?.playtest?.no_variance ? "sem variação" : `seed ${match.seed}`} · {events.length} eventos
        </span>
        <CopyReport text={() => reportText(reportPackage(match, sel))} label={sel ? "Copiar para relatório (com o evento)" : "Copiar para relatório"} />
      </header>
      <div className="console-filters">
        <div className="chips" role="group" aria-label="Tipos de evento">
          {TYPES.map(([t, l]) => (
            <button key={t} type="button" className={`chip ${types.has(t) ? "on" : ""}`} aria-pressed={types.has(t)} onClick={() => toggle(t)}>{l}</button>
          ))}
        </div>
        <div className="row">
          <select aria-label="Filtrar por lane" value={lane} onChange={(e) => setLane(e.target.value)}>
            <option value="">Todas as lanes</option>
            {LANES.map(([id, l]) => <option key={id} value={id}>{l}</option>)}
          </select>
          <select aria-label="Filtrar por lado" value={side} onChange={(e) => setSide(e.target.value)}>
            <option value="">Os dois lados</option>
            <option value="A">Lado A (você)</option>
            <option value="B">Lado B</option>
          </select>
          <input type="search" placeholder="buscar herói" aria-label="Buscar herói" value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
      </div>

      <ol className="console-list" ref={listRef} aria-label="Eventos">
        {shown.length === 0 && <li className="small muted">Nenhum evento com esses filtros.</li>}
        {shown.map((ev) => (
          <li key={ev.seq} data-seq={ev.seq}>
            <button type="button" className={`console-ev t-${ev.type} ${winClass(ev)}`} aria-pressed={ev.seq === selected}
              onClick={() => onSelect(ev.seq === selected ? null : ev.seq)}>
              <span className="seq">{pad(ev.seq)}</span>
              <span className="type">{TYPE_LABEL[ev.type]}</span>
              <span className="what">{phaseOf(ev)} · {ev.summary}</span>
            </button>
          </li>
        ))}
      </ol>

      <div className="console-detail" aria-live="polite" ref={detailRef}>
        {sel ? <Detail ev={sel} cat={cat} side={side} match={match} />
          : <p className="small muted" style={{ margin: 0 }}>Escolha um evento (ou um duelo no replay) para ver a conta.</p>}
      </div>
    </section>
  );
}

const winClass = (ev) => {
  const w = ev.type === "duelo" ? ev.detail.winner : ev.type === "resultado" || ev.type === "trono" ? ev.detail.winner : null;
  return w === "A" ? "win" : w === "B" ? "lose" : "";
};

function Detail({ ev, cat, side, match }) {
  const head = <h3 className="console-dh">Detalhe {pad(ev.seq)} · {TYPE_LABEL[ev.type]} · {phaseOf(ev)}</h3>;
  const sides = side ? [side] : ["A", "B"];
  const d = ev.detail;
  if (ev.type === "duelo") return <>{head}<DuelDetail d={d} cat={cat} sides={sides} /></>;
  if (ev.type === "loja") {
    return (
      <>{head}
        <p className="small muted" style={{ margin: 0 }}>Loja {d.shop} · {d.tier === "initial" ? "itens iniciais" : "itens completos"}</p>
        {sides.map((s) => (
          <table key={s} className="console-table">
            <caption>Lado {SIDE[s]}</caption>
            <thead><tr><th>Pos</th><th>Herói</th><th>Ouro</th><th>Comprou</th><th>Sobra</th><th>Próximo</th></tr></thead>
            <tbody>
              {d.purchases.filter((r) => r.side === s).map((r) => (
                <tr key={r.pos}>
                  <td><PosGlyph pos={r.pos} size={12} /> {r.pos}</td><td>{r.hero}</td><td className="num">{gold(r.gold)}</td>
                  <td>{r.bought.length ? r.bought.join(", ") : "—"}{r.skipped.length > 0 && <span className="bad"> · pula quebrado: {r.skipped.join(", ")}</span>}</td>
                  <td className="num">{gold(r.left)}</td><td>{r.next ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ))}
      </>
    );
  }
  if (ev.type === "ouro") {
    return (
      <>{head}
        <p className="small muted" style={{ margin: 0 }}>{d.behind ? `Lado ${d.behind} estava atrás e ganha o bônus de comeback.` : "Barra no zero: sem comeback."}</p>
        {sides.map((s) => (
          <table key={s} className="console-table">
            <caption>Lado {SIDE[s]} · tática {x2(d[s].tactic_mult)} · comeback {x2(d[s].comeback_mult)}</caption>
            <thead><tr><th>Pos</th><th>Herói</th><th>Ouro da posição</th><th>Farm do herói</th><th>Ouro</th></tr></thead>
            <tbody>
              {Object.entries(d[s].positions).map(([pos, r]) => (
                <tr key={pos}>
                  <td><PosGlyph pos={Number(pos)} size={12} /> {pos}</td><td>{r.hero}</td><td className="num">{gold(r.position_gold)}</td>
                  <td className="num">{x2(r.hero_farm)}</td><td className="num"><b>+{gold(r.gold)}</b></td>
                </tr>
              ))}
            </tbody>
          </table>
        ))}
      </>
    );
  }
  if (ev.type === "fase") return <>{head}<p style={{ margin: 0 }}>Barra ao fim da fase: <b>{signed(d.bar)}</b> (positivo = rumo ao trono de B).</p></>;
  if (ev.type === "trono") return <>{head}<p style={{ margin: 0 }}>Lado <b>{SIDE[d.winner]}</b> derrubou o trono no duelo {d.duel} (barra {signed(d.bar)}).</p></>;
  const w = match.rewards?.would_get;
  return (
    <>{head}
      <p style={{ margin: 0 }}>Lado <b>{SIDE[d.winner]}</b> venceu por {REASON[d.reason] ?? d.reason}, no {PHASE[d.ended_phase]?.toLowerCase()}.</p>
      <p className="small" style={{ margin: 0 }}>Barra final {signed(d.bar)} · poder acumulado A {n1(d.pw_total.A)} × {n1(d.pw_total.B)} B</p>
      {w && (
        <p className="small muted" style={{ margin: 0 }}>
          Teria ganho numa conta normal: +{w.points} Pontos · +{w.fragments} Fragmentos · +{w.pro_xp} XP por pro-player Rara ou melhor
          {!w.full_reward && " (depois do limite de recompensa cheia do dia)"}
          {w.first_clear && ` · 1ª vitória na etapa: +${w.first_clear.points} Pontos e +${w.first_clear.fragments} Fragmentos`}
          {w.circuit_clear && ` · fecha o ${w.circuit_clear.circuit}: ${w.circuit_clear.chests} baú(s) e +${w.circuit_clear.fragments} Fragmentos`}.
        </p>
      )}
    </>
  );
}

const signed = (x) => `${x >= 0 ? "+" : "−"}${n1(Math.abs(x))}`;

/** Botão "Copiar para relatório" (PT4): copia o pacote de reprodução; avisa por 2 s, com papel de status. */
export function CopyReport({ text, label = "Copiar para relatório" }) {
  const [done, setDone] = useState("");
  useEffect(() => { if (!done) return undefined; const t = setTimeout(() => setDone(""), 2000); return () => clearTimeout(t); }, [done]);
  const copy = async () => {
    try { await navigator.clipboard.writeText(text()); setDone("Copiado"); } catch { setDone("Não deu para copiar"); }
  };
  return (
    <span className="row" style={{ gap: 6 }}>
      <button type="button" className="ghost small" onClick={copy}
        title="JSON com os decks, a seed, as versões do motor e do catálogo e o evento escolhido: refaz a partida">
        {label}
      </button>
      <span className="small muted" role="status">{done}</span>
    </span>
  );
}

function DuelDetail({ d, cat, sides }) {
  const check = checkDuel(d);
  const name = (kind, id) => cat[kind]?.[id]?.name ?? id;
  return (
    <div className="console-duel">
      <p className="small muted" style={{ margin: 0 }}>{d.label} · Pos {d.pos_a.join("+")} × Pos {d.pos_b.join("+")}</p>
      {sides.map((s) => {
        const side = d[s];
        const c = check.sides[s];
        return (
          <div key={s} className={`console-side ${d.winner === s ? "won" : ""}`}>
            <b>Lado {SIDE[s]}</b>
            {side.heroes.map((f, i) => (
              <div key={i} className="console-hero">
                <div>
                  <b>{name("hero", f.hero)}</b> <span className="muted">({RARITY_LABEL[f.hero_rarity]})</span> · pro {name("pro", f.pro)}{" "}
                  <span className="muted">({RARITY_LABEL[f.pro_rarity]}, nv {f.pro_level})</span>
                </div>
                <div className="math">
                  (base {n1(f.base)} × potencial {x2(f.hero_potential)} + itens {n1(f.item_sum)} + fixo {n1(f.flat)}) = {n1(f.raw)}
                  {" "}× passivo {x2(f.passive_mult)} × nível {x2(f.level_mult)} × sinergia {x2(f.synergy)}
                  <span className="muted"> ({f.synergy_label})</span> × tática {x2(f.tactic_mult)} × time {x2(f.team_mult)} = <b>{n1(f.pw)}</b>
                  {Math.abs(heroProduct(f) - f.pw) > 0.05 && <span className="bad"> (não fecha: {n1(heroProduct(f))})</span>}
                </div>
                {f.items.length > 0 && (
                  <div className="small muted">
                    itens ativos: {f.items.map((it) => `${it.name} (${RARITY_LABEL[it.rarity]}) +${n1(it.attr)}`).join(" · ")}
                  </div>
                )}
              </div>
            ))}
            <div className="math">
              soma {n1(c.sum)} × rolagem {x2(side.roll)} = <b>{n1(side.pw)}</b>{" "}
              {c.ok ? <span className="ok"><Glyph id="shield-ok" size={12} /> a conta fecha</span>
                : <span className="bad"><Glyph id="alert" size={12} /> não fecha ({n1(c.total)})</span>}
              <span className="muted"> · push médio {n1(side.avg_push)}</span>
            </div>
          </div>
        );
      })}
      <div className="math">
        {d.winner ? (
          <>
            Margem {d.margin.toLocaleString("pt-BR", { maximumFractionDigits: 3 })} · peso {n1(d.lane_weight)} · push do vencedor {n1(d.winner_push)}
            {" "}→ empurrão {n1(d.push_before_high_ground)}
            {d.high_ground && <> · high ground: rende {n1(Math.abs(d.push))}</>}
            {d.gold > 0 && <> · +{gold(d.gold)} de ouro para Pos {d.gold_to.join(", ")}</>}
          </>
        ) : "Empate: ninguém empurra."}
        <br />Barra {signed(d.bar_before)} → <b>{signed(d.bar_after)}</b>
      </div>
    </div>
  );
}

/**
 * Replay e console lado a lado, com a seleção do duelo compartilhada (U6). Usado na partida de teste e ao abrir
 * uma partida casual em Partidas (PLAN-011 §4.1: o console aparece em toda partida da conta playtester).
 */
export function ReplayConsole({ match, cat, intro, actions }) {
  const [sel, setSel] = useState(null);         // seq do evento no console
  useEffect(() => { setSel(null); }, [match.id]);
  const events = match.trace ?? [];
  const selKey = useMemo(() => { const ev = events.find((e) => e.seq === sel); return ev?.type === "duelo" ? duelKey(ev) : null; }, [events, sel]);
  const fromReplay = (key) => { const ev = events.find((e) => e.type === "duelo" && duelKey(e) === key); setSel(ev ? ev.seq : null); };
  const pt = match.replay?.playtest;
  const shown = pt ? { ...match, opponent: pt.b_name, seed: pt.no_variance ? "— (sem variação)" : match.seed } : match;
  if (match.replay?.version === 2) {          // o console ainda não lê a partida por lutas: só o minimapa
    return (
      <div className="grid">
        {intro}
        <div className="panel"><Replay key={match.id} match={shown} cat={cat} actions={actions} /></div>
        <p className="small muted">O console de eventos ainda não lê a partida por lutas.</p>
      </div>
    );
  }
  return (
    <div className="pt-result">
      <div className="pt-replay">
        {intro}
        <Replay key={match.id} match={shown} selected={selKey} onSelect={fromReplay} actions={actions} />
      </div>
      <MatchConsole match={match} cat={cat} selected={sel} onSelect={setSel} />
    </div>
  );
}
