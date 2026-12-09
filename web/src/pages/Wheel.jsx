import { useCallback, useEffect, useId, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import OpeningOverlay from "../OpeningOverlay.jsx";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { OWN, ownUrl, preloadOpening, reducedMotion } from "../ownArt.js";
import { Coin } from "../ui.jsx";
import { PRIZE_NAMES as NAME, prizeName, readWheelRequest, saveWheelRequest, wheelSlices, wheelStop } from "../wheel.js";
import "../shop.css";
import "../wheel.css";

// Roleta (SPEC-DOTA86-047, B-003): giros grátis, iguais para todos. O servidor sorteia e paga; aqui a roda só mostra o
// resultado. As fatias têm o mesmo tamanho: a chance de cada prêmio é a da tabela, e a tela diz isso.
const SPIN_MS = 3600;
const RESULT_ICON = { frag: "crystal", chest: "chest", vip: "crown-plus" };

const chance = (v) => `${v.toLocaleString("pt-BR", { maximumFractionDigits: 2 })}%`;
const hour = (iso) => new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
const day = (iso) => new Date(iso.length === 10 ? `${iso}T12:00:00` : iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
const newRequestId = () => crypto.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(36).slice(2, 12)}`;

function prizeText(r) {
  if (!r) return "";
  if (r.amount) return `${r.amount} ${r.amount === 1 ? "Fragmento" : "Fragmentos"}`;
  if (r.prize === "pack_position") return `${NAME[r.prize]} (Pos ${r.position})`;
  if (r.diamonds) return `${r.diamonds} Diamantes`;
  if (r.prize === "vip" && r.subscriber_until) return `1 mês de Dotinha+, válido até ${day(r.subscriber_until)}`;
  return NAME[r.prize] ?? r.prize;
}

function WheelBatchResult({ results }) {
  const counts = new Map();
  let fragments = 0;
  for (const result of results) {
    const label = prizeText(result);
    counts.set(label, (counts.get(label) ?? 0) + 1);
    fragments += result.amount ?? 0;
  }

  return (
    <div className="wheel-many" role="status">
      <div className="wheel-many-heading">
        <span className="wheel-result-icon"><Glyph id="trophy" size={18} /></span>
        <span className="wheel-result-caption">
          Resultado de {results.length} {results.length === 1 ? "giro" : "giros"}
          {fragments > 0 && <b>{fragments} {fragments === 1 ? "Fragmento" : "Fragmentos"} no total</b>}
        </span>
      </div>
      <ul role="list">
        {[...counts].map(([label, count]) => (
          <li key={label}>
            <span>{label}</span>
            {count > 1 && <b>{count}×</b>}
          </li>
        ))}
      </ul>
    </div>
  );
}

const point = (angle, radius) => {
  const a = (angle * Math.PI) / 180;
  return `${(radius * Math.sin(a)).toFixed(2)} ${(-radius * Math.cos(a)).toFixed(2)}`;
};

function WheelArt({ slices, rotation, spinning, winner, onStop }) {
  const decorationId = useId();
  const edgeShade = `${decorationId}-edge`;
  const hubMetal = `${decorationId}-metal`;
  const hubStone = `${decorationId}-stone`;
  const size = 360 / slices.length;
  return (
    <div className="wheel-art">
      <span className={`wheel-pointer ${winner ? "winner" : ""}`} aria-hidden="true" />
      <svg viewBox="-102 -102 204 204" role="img" aria-label="Roleta de prêmios">
        <defs>
          <radialGradient id={edgeShade}>
            <stop offset="70%" stopColor="var(--ouro)" stopOpacity="0" />
            <stop offset="84%" stopColor="var(--ouro)" stopOpacity=".08" />
            <stop offset="93%" stopColor="var(--pedra-900)" stopOpacity=".32" />
            <stop offset="100%" stopColor="var(--pedra-950)" stopOpacity=".74" />
          </radialGradient>
          <linearGradient id={hubMetal} x1="0%" x2="18%" y1="0%" y2="100%">
            <stop offset="0%" stopColor="var(--texto)" />
            <stop offset="42%" stopColor="var(--ouro)" />
            <stop offset="62%" stopColor="#d69853" />
            <stop offset="100%" stopColor="#f4cf87" />
          </linearGradient>
          <radialGradient id={hubStone} cx="38%" cy="30%" r="76%">
            <stop offset="0%" stopColor="var(--pedra-700)" />
            <stop offset="100%" stopColor="var(--pedra-950)" />
          </radialGradient>
        </defs>
        <g className={`wheel-disc ${spinning ? "spinning" : ""}`} style={{ transform: `rotate(${rotation}deg)`, "--wheel-ms": `${SPIN_MS}ms` }}
          onTransitionEnd={(event) => {
            if (spinning && event.target === event.currentTarget && event.propertyName === "transform") onStop();
          }}>
          {slices.map(([id, short, , tone], i) => (
            <g key={id} className={`wheel-slice ${tone} ${i % 2 ? "odd" : ""} ${id === winner ? "winner" : ""}`}>
              <path d={`M0 0 L${point(i * size, 100)} A100 100 0 0 1 ${point((i + 1) * size, 100)} Z`} />
              <text transform={`rotate(${(i + 0.5) * size}) translate(0 -64) rotate(-90)`}>{short}</text>
            </g>
          ))}
          <circle r="100" className="wheel-edge-shade" fill={`url(#${edgeShade})`} aria-hidden="true" />
          <circle r="100" className="wheel-rim" />
          <image className="wheel-rim-art" href={ownUrl(OWN.wheelRim, 2)} x="-102" y="-102" width="204" height="204" aria-hidden="true" />
        </g>
        <g className="wheel-hub" aria-hidden="true">
          <circle r="20" className="wheel-hub-seat" />
          <circle r="18.7" fill={`url(#${hubMetal})`} />
          <circle r="16.7" className="wheel-hub-face" fill={`url(#${hubStone})`} />
          <circle cx="-14.2" r=".85" className="wheel-hub-rivet" />
          <circle cx="14.2" r=".85" className="wheel-hub-rivet" />
          <text className="wheel-hub-text" y="5.6" fill={`url(#${hubMetal})`}>86</text>
        </g>
      </svg>
    </div>
  );
}

export default function Wheel({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const [wheel, setWheel] = useState(null);
  const [owned, setOwned] = useState(null);
  const [error, setError] = useState("");
  const [phase, setPhase] = useState("idle");        // idle | sending | spinning
  const [frame, setFrame] = useState(null);
  const [result, setResult] = useState(null);
  const [opening, setOpening] = useState(null);
  const pending = useRef(null);                      // resposta já paga, esperando a roda parar
  const [request, setRequest] = useState(() => readWheelRequest(me.player));
  const active = useRef(false);
  const sending = useRef(false);
  const timer = useRef(null);
  const [many, setMany] = useState(null);             // resultados do "Girar todas"
  const oddsTitle = useRef(null);

  const loadOwned = useCallback(() => api("collection")
    .then((cs) => setOwned(new Set(cs.map((c) => `${c.kind}:${c.card_id}`)))), []);
  const load = useCallback(() => api("wheel").then(setWheel).catch((e) => setError(e.message)), []);
  useEffect(() => { load(); loadOwned().catch(() => {}); preloadOpening(); }, [load, loadOwned]);
  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
      clearTimeout(timer.current);
      if (pending.current) refresh();
    };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  // quando a próxima janela chega, os giros novos aparecem sozinhos
  useEffect(() => {
    if (!wheel?.next_window_at) return undefined;
    const wait = new Date(wheel.next_window_at).getTime() - Date.now() + 1000;
    const t = setTimeout(() => { load(); refresh(); }, Math.max(1000, wait));
    return () => clearTimeout(t);
  }, [wheel?.next_window_at]); // eslint-disable-line react-hooks/exhaustive-deps

  const odds = useMemo(() => new Map((wheel?.odds ?? []).map((o) => [o.id, o.chance])), [wheel]);
  const diamonds = wheel?.vip?.diamonds;
  const slices = useMemo(() => wheelSlices(odds, undefined, diamonds), [odds, diamonds]);

  const recordRequest = (value) => {
    saveWheelRequest(me.player, value);
    setRequest(value);
  };
  const showCards = (results, all) => {
    const batches = results.flatMap((r) => (r.chests ?? (r.cards ? [r.cards] : [])).filter((cards) => cards.length).map((cards) => ({
      cards, chest: r.prize !== "weekly",
      theme: r.prize.startsWith("pack_") ? r.prize.slice(5) : undefined,
      bonusId: r.chests ? cards[me.prices.chest_cards]?.id : undefined,
    })));
    if (!batches.length) return;
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of batches.flatMap((b) => b.cards)) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    setOpening({ isNew, batches, all });
  };
  const reveal = () => {
    const got = pending.current;
    if (!got) return;
    pending.current = null;
    clearTimeout(timer.current);
    recordRequest(null);
    sending.current = false;
    setPhase("idle");
    setResult(got.result);
    setWheel(got.state);
    refresh();
    showCards([got.result], false);
  };
  const revealRef = useRef(reveal);
  revealRef.current = reveal;

  const canSpinAll = !!me.perks?.includes("wheel_multi");
  const spin = async (mode) => {
    if (sending.current || phase !== "idle" || opening || (request && request.mode !== mode)) return;
    if (!request && (wheel.locked || wheel.spins <= 0 || (mode === "all" && !canSpinAll))) return;
    sending.current = true;
    setMany(null);
    setPhase("sending");
    setError("");
    setResult(null);
    const current = request ?? { mode, id: newRequestId() };
    recordRequest(current);
    try {
      const got = await api(mode === "all" ? "wheel/spin-all" : "wheel/spin", { request_id: current.id });
      if (!active.current) return;
      if (!got?.state || (mode === "all" ? !Array.isArray(got.results) : !got.result?.prize)) {
        throw new Error("Resultado indisponível. Retome o giro para consultar o prêmio.");
      }
      if (mode === "all") {
        recordRequest(null);
        sending.current = false;
        setWheel(got.state);
        setMany(got.results);
        setFrame(null);
        setPhase("idle");
        refresh();
        showCards(got.results, true);
        return;
      }
      pending.current = got;
      const landed = wheelSlices(odds, got.result.prize, got.result.diamonds ?? diamonds);
      const rotation = wheelStop(landed, got.result.prize, frame?.rotation);
      if (rotation === null) {
        setFrame(null);
        revealRef.current();
        return;
      }
      setFrame({ slices: landed, rotation, winner: got.result.prize });
      setPhase("spinning");
      // transitionend encerra no último quadro. O relógio cobre movimento reduzido e transições canceladas.
      timer.current = setTimeout(() => revealRef.current(), reducedMotion() ? 0 : SPIN_MS + 150);
    } catch (e) {
      if (!active.current) return;
      if (e.status === 400 && e.code) recordRequest(null);
      sending.current = false;
      setPhase("idle");
      setError(e.message);
      load();
    }
  };

  if (!me.wheel) return <p className="muted">A Roleta não está disponível agora.</p>;
  if (!wheel) return error ? <div className="error" role="alert">{error}</div> : <p className="muted">Carregando…</p>;

  const left = wheel.spins;
  const prizeTones = new Map(slices.map(([id, , , tone]) => [id, tone]));
  const visibleResult = phase === "idle" ? result : null;
  const resultTone = visibleResult && (frame?.slices ?? slices).find(([id]) => id === visibleResult.prize)?.[3];
  const resultIcon = visibleResult?.diamonds ? "crystal" : (RESULT_ICON[resultTone] ?? "trophy");
  return (
    <div className="grid shop wheel-page">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div className="row page-head">
          <h1 style={{ margin: 0 }}>Roleta</h1>
          <button type="button" className="ghost small" onClick={() => ctx.openManual("roleta")}>Como funciona</button>
        </div>
        <span className="small muted">Giros grátis · você tem <Coin kind="fragments" value={me.fragments} /></span>
      </div>
      {error && <div className="error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}

      <section className="panel grid wheel-stage" aria-label="Girar">
        <WheelArt slices={frame?.slices ?? slices} rotation={frame?.rotation ?? 0} spinning={phase === "spinning"}
          winner={phase === "idle" && result ? frame?.winner : null} onStop={reveal} />
        <p className={`wheel-result${visibleResult ? " has-prize" : ""}`} role="status">
          {visibleResult && (
            <>
              <span className="wheel-result-icon"><Glyph id={resultIcon} size={18} /></span>
              <span className="wheel-result-caption">Você ganhou: <b>{prizeText(visibleResult)}</b></span>
            </>
          )}
          {phase === "spinning" && "Girando…"}
          {phase === "sending" && "Consultando o giro…"}
        </p>
        {wheel.locked && !request ? (
          <div className="soldout">
            <Glyph id="alert" size={18} />
            <div><b>Abra o pacote inicial primeiro</b><p className="small"><a href="#/loja">Ir para a Loja</a></p></div>
          </div>
        ) : (
          <>
            <div className="wheel-availability">
              <dl>
                <div>
                  <dt>Giros disponíveis</dt>
                  <dd>{left}</dd>
                </div>
                <div>
                  <dt><Glyph id="clock" size={14} /> Próxima reposição</dt>
                  <dd><time dateTime={wheel.next_window_at}>{hour(wheel.next_window_at)}</time></dd>
                </div>
              </dl>
              <p className="small muted wheel-when">
                {wheel.per_window} {wheel.per_window === 1 ? "giro" : "giros"} a cada {wheel.window_hours} h · Até {wheel.cap} acumulados
              </p>
            </div>
            {phase === "spinning"
              ? <button type="button" className="primary wheel-go" onClick={reveal}>Pular</button>
              : <button type="button" className="primary wheel-go" disabled={(!request && left <= 0) || phase !== "idle" || !!opening}
                  onClick={() => spin(request?.mode ?? "single")}>
                  {request ? "Retomar giro" : left > 0 ? `Girar · ${left} ${left === 1 ? "giro" : "giros"}` : "Sem giros agora"}
                </button>}
            {phase !== "spinning" && !request && (canSpinAll
              ? <button type="button" className="wheel-all" disabled={left <= 0 || phase !== "idle" || !!opening} onClick={() => spin("all")}>
                  Girar todas ({left})
                </button>
              : <button type="button" className="wheel-all wheel-all-locked" aria-disabled="true">
                  <span><Glyph id="lock" size={12} /> Girar todas</span><small>libere na Oficina › Bancada</small>
                </button>)}
            {many && <WheelBatchResult results={many} />}
          </>
        )}
        {!result && wheel.last && phase === "idle" && (
          <p className="small muted wheel-when">Último prêmio: {prizeText(wheel.last)} ({day(wheel.last.at)}).</p>
        )}
        <button type="button" className="ghost small wheel-odds-jump" onClick={() => oddsTitle.current?.focus()}>
          Ver chances por giro
        </button>
      </section>

      <section className="panel grid vitrine" aria-labelledby="wheel-pool-title">
        <header className="wheel-pool-header">
          <h3 id="wheel-pool-title">Pool da semana</h3>
          <span className="wheel-pool-date">
            <Glyph id="clock" /> Troca em <time dateTime={wheel.pool.ends_at}>{day(wheel.pool.ends_at)}</time>
          </span>
        </header>
        <p className="small muted wheel-when">A Carta da Semana é sorteada entre as cartas abaixo.</p>
        <ul className="wheel-pool-odds" aria-label="Chances de raridade de heróis, pro-players e times" role="list">
          {Object.entries(wheel.pool.rarity_odds).map(([rarity, value]) => (
            <li key={rarity}>
              <span className={`rar-name rar-${rarity}`}>{RARITY_LABEL[rarity]}</span>
              <b>{chance(value * 100)}</b>
            </li>
          ))}
        </ul>
        <p className="small muted wheel-when">
          Itens saem sempre na raridade {RARITY_LABEL[wheel.pool.item_rarity]}. As demais cartas aparecem como Raras na prévia.
        </p>
        <div className="reveal wheel-pool">
          {wheel.pool.cards.map((c) => (
            <Card key={`${c.kind}:${c.card_id}`} cat={cat}
              card={{ id: `pool:${c.kind}:${c.card_id}`, ...c, rarity: c.kind === "item" ? wheel.pool.item_rarity : "rare" }} />
          ))}
        </div>
      </section>

      <section className="panel grid vitrine" aria-labelledby="wheel-odds-title">
        <h3 id="wheel-odds-title" ref={oddsTitle} tabIndex={-1}>Chances por giro</h3>
        <p id="wheel-odds-note" className="small muted" style={{ margin: 0 }}>
          As fatias da roda têm o mesmo tamanho; a chance de cada prêmio é a desta tabela.
        </p>
        <table className="wheel-odds" aria-labelledby="wheel-odds-title" aria-describedby="wheel-odds-note">
          <thead><tr><th scope="col">Prêmio</th><th scope="col">Chance</th></tr></thead>
          <tbody>
            {[...odds.entries()].sort((a, b) => b[1] - a[1]).map(([id, v]) => (
              <tr key={id}>
                <th scope="row">
                  <span className={`wheel-odds-prize ${prizeTones.get(id) ?? ""}`}>
                    <span className="wheel-odds-marker" aria-hidden="true" />
                    {prizeName(id, diamonds)}
                  </span>
                </th>
                <td>{chance(v)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {wheel.vip.reason === "amateur" && (
          <p className="small muted">{diamonds ? `O prêmio de ${diamonds} Diamantes` : "O mês de Dotinha+"} entra na sua roda depois que você fechar o Campeonato Regional. Até lá, a chance dele é dividida entre os pacotes, os baús e a Carta da Semana.</p>
        )}
        {wheel.vip.reason === "cooldown" && (
          <p className="small muted">{diamonds ? `O prêmio de ${diamonds} Diamantes` : "O mês de Dotinha+"} volta à sua roda em {day(wheel.vip.again_on)}. Até lá, a chance dele é dividida entre os pacotes, os baús e a Carta da Semana.</p>
        )}
        <p className="small muted" style={{ margin: 0 }}>
          Baús e pacotes da roleta não gastam o limite diário de baús e não contam na sorte acumulada. Giro não se compra.
        </p>
      </section>

      {opening && (
        <OpeningOverlay cat={cat} batches={opening.batches} isNew={opening.isNew} openAll={!!me.perks?.includes("open_all")}
          skipChest={!!me.perks?.includes("skip_open")} flipAll={!!me.perks?.includes("flip_all")} ctx={ctx} startAll={!!opening.all}
          onSettled={() => loadOwned().catch(() => {})}
          onClose={(unseen) => { setOpening(null); if (unseen === true) notify("As cartas já estão na sua Coleção"); }} />
      )}
    </div>
  );
}
