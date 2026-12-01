import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { ReplayConsole } from "../MatchConsole.jsx";
import { Glyph } from "../Icons.jsx";
import PlaytestBatch from "./PlaytestBatch.jsx";

// Partida de teste do modo playtester (PLAN-DOTA86-011 §3, SPEC-DOTA86-012 PT3b): A = deck do sandbox ou deck real,
// B = bot de qualquer etapa ou outro deck do sandbox (espelho). Seed fixa ou sorteada, "rejogar com a mesma seed"
// e "sem variação". O replay e o console de eventos ficam lado a lado e compartilham a seleção do duelo.
// Os decks entram pela versão salva: para testar uma mudança, salve no Sandbox e rejogue com a mesma seed.
const parse = (v) => { const [k, id] = v.split(":"); return { [k]: Number(id) }; };

export default function PlaytestMatch({ ctx, active, prefer }) {
  const { cat } = ctx;
  const [opts, setOpts] = useState(null);
  const [a, setA] = useState("");
  const [b, setB] = useState("bot:1");
  const [seed, setSeed] = useState("");
  const [noVar, setNoVar] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [match, setMatch] = useState(null);
  const resultRef = useRef(null);

  const load = useCallback(async () => {
    const [sb, real, circ] = await Promise.all([api("playtest/decks"), api("decks"), api("pve/circuits")]);
    setOpts({ sb, real, stages: circ.circuits.flatMap((c) => c.stages.map((s) => ({ ...s, circuit_name: c.name }))) });
  }, []);
  // ao abrir a aba, relê os decks (o Sandbox pode ter salvo um novo)
  useEffect(() => { if (active) load().catch((e) => setError(e.message)); }, [active, load]);
  // defesas reais como lado B (PT5b): ordenadas pela distância ao índice do lado A
  const [defs, setDefs] = useState(null);
  useEffect(() => {
    if (!active || !a) return;
    const [k, id] = a.split(":");
    api(`playtest/defenses?${k}=${id}`).then(setDefs).catch(() => setDefs({ defenses: [], index: null }));
  }, [active, a]);
  useEffect(() => {
    if (!opts) return;
    const ok = (v) => (v.startsWith("sandbox:") ? opts.sb : opts.real).some((d) => `${v.split(":")[0]}:${d.id}` === v);
    setA((cur) => (cur && ok(cur) ? cur
      : prefer && opts.sb.some((d) => d.id === prefer) ? `sandbox:${prefer}`
        : opts.sb[0] ? `sandbox:${opts.sb[0].id}` : opts.real[0] ? `deck:${opts.real[0].id}` : ""));
    setB((cur) => (cur.startsWith("bot:") || cur.startsWith("defense:") || ok(cur) ? cur : "bot:1"));
  }, [opts, prefer]);

  // sem variação: o servidor guarda seed 0 e marca `replay.playtest.no_variance` (PT2)
  const isNoVar = (m) => !!m?.replay?.playtest?.no_variance;
  const play = async (fixedSeed, forceNoVar) => {
    setError("");
    setBusy(true);
    try {
      const nv = forceNoVar ?? noVar;
      const s = fixedSeed !== undefined ? fixedSeed : seed;
      const m = await api("playtest/battle", { a: parse(a), b: parse(b), seed: nv || s === "" ? null : s, no_variance: nv });
      setMatch(m);
      if (fixedSeed !== undefined) setSeed(String(fixedSeed));
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  };

  if (!opts) return error ? <div className="error" role="alert">{error}</div> : <p className="muted">Carregando…</p>;
  const sideName = (v) => {
    if (v.startsWith("bot:")) return `Bot da etapa ${v.split(":")[1]}`;
    const [k, id] = v.split(":");
    return (k === "sandbox" ? opts.sb : opts.real).find((d) => d.id === Number(id))?.name ?? v;
  };
  const noA = !opts.sb.length && !opts.real.length;
  const pt = match?.replay?.playtest;

  return (
    <div className="grid">
      <section className="panel pt-match" aria-label="Partida de teste">
        <label className="field">
          <span>Lado A (você)</span>
          <select value={a} onChange={(e) => setA(e.target.value)} disabled={noA}>
            {noA && <option value="">Salve um deck no Sandbox</option>}
            {opts.sb.length > 0 && <optgroup label="Sandbox">{opts.sb.map((d) => <option key={d.id} value={`sandbox:${d.id}`}>{d.name}</option>)}</optgroup>}
            {opts.real.length > 0 && <optgroup label="Decks reais">{opts.real.map((d) => <option key={d.id} value={`deck:${d.id}`}>{d.name}</option>)}</optgroup>}
          </select>
        </label>
        <label className="field">
          <span>Lado B</span>
          <select value={b} onChange={(e) => setB(e.target.value)}>
            <optgroup label="Bots (qualquer etapa)">
              {opts.stages.map((s) => <option key={s.stage} value={`bot:${s.stage}`}>Etapa {s.stage} · {s.circuit_name} {s.index}/{s.of} · poder {Math.round(s.power)}</option>)}
            </optgroup>
            {opts.sb.length > 0 && <optgroup label="Sandbox (espelho)">{opts.sb.map((d) => <option key={d.id} value={`sandbox:${d.id}`}>{d.name}</option>)}</optgroup>}
            {defs?.defenses.length > 0 && (
              <optgroup label="Defesas reais (o defensor não é afetado)">
                {defs.defenses.map((d) => (
                  <option key={d.id} value={`defense:${d.id}`}>
                    {d.name} · {cat.team?.[d.team]?.name ?? d.team ?? "sem time"} · índice {d.index.toLocaleString("pt-BR", { maximumFractionDigits: 1 })}
                  </option>
                ))}
              </optgroup>
            )}
          </select>
        </label>
        <div className="field">
          <label htmlFor="pt-seed"><span>Seed</span></label>
          <input id="pt-seed" inputMode="numeric" placeholder="sorteada" value={noVar ? "" : seed} disabled={noVar}
            onChange={(e) => setSeed(e.target.value.replace(/\D/g, "").slice(0, 18))} />
          <button type="button" className={`chip ${noVar ? "on" : ""}`} aria-pressed={noVar} onClick={() => setNoVar((v) => !v)}
            title="Desliga a rolagem de ±10% em cada duelo: o resultado puro dos números">
            Sem variação
          </button>
        </div>
        <div className="deck-actions">
          <button type="button" className="primary" disabled={!a || busy} onClick={() => play()}>
            {busy ? "Jogando…" : "Jogar partida de teste"}
          </button>
          {match && !match.replay?.playtest?.batch && (
            <button type="button" disabled={busy} onClick={() => (isNoVar(match) ? play("", true) : play(match.seed, false))}
              title="Mesmos lados e mesma seed, com a versão salva dos decks: mostra o efeito de uma mudança isolada">
              {isNoVar(match) ? "Rejogar sem variação" : `Rejogar com a seed ${match.seed}`}
            </button>
          )}
        </div>
      </section>
      <p className="small muted" style={{ margin: 0 }}>
        A partida usa a versão salva dos decks. Para medir uma mudança, salve no Sandbox e rejogue com a mesma seed.
      </p>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      <PlaytestBatch a={a ? parse(a) : null} b={parse(b)} disabled={!a} active={active}
        onOpen={(m) => { setMatch(m); requestAnimationFrame(() => resultRef.current?.scrollIntoView({ block: "start" })); }} />

      <div ref={resultRef} />
      {match && (
        <ReplayConsole match={match} cat={cat} intro={(
          <p className="small muted" style={{ margin: 0 }}>
            Lado A: <b>{pt?.a_name ?? sideName(a)}</b>{pt?.no_variance ? " · sem variação (sem rolagem)" : ""}
            {pt?.batch ? ` · partida do lote #${pt.batch}, com os decks como estavam no lote` : ""}
          </p>
        )} />
      )}
    </div>
  );
}
