import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import OpeningOverlay from "../OpeningOverlay.jsx";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { preloadOpening, reducedMotion } from "../ownArt.js";
import { Coin } from "../ui.jsx";
import { PRIZE_NAMES as NAME, prizeName, readWheelRequest, saveWheelRequest, wheelSlices, wheelStop } from "../wheel.js";
import "../shop.css";
import "../wheel.css";

// Roleta (SPEC-DOTA86-047, B-003): giros grátis, iguais para todos. O servidor sorteia e paga; aqui a roda só mostra o
// resultado. As fatias têm o mesmo tamanho: a chance de cada prêmio é a da tabela, e a tela diz isso.
const SPIN_MS = 3600;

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

const point = (angle, radius) => {
  const a = (angle * Math.PI) / 180;
  return `${(radius * Math.sin(a)).toFixed(2)} ${(-radius * Math.cos(a)).toFixed(2)}`;
};

function WheelArt({ slices, rotation, spinning, winner, onStop }) {
  const size = 360 / slices.length;
  return (
    <div className="wheel-art">
      <span className={`wheel-pointer ${winner ? "winner" : ""}`} aria-hidden="true" />
      <svg viewBox="-102 -102 204 204" role="img" aria-label="Roleta de prêmios">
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
          <circle r="100" className="wheel-rim" />
        </g>
        <circle r="17" className="wheel-hub" />
        <text className="wheel-hub-text" y="5">86</text>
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
      cards, chest: r.prize !== "weekly", bonusId: r.chests ? cards[me.prices.chest_cards]?.id : undefined,
    })));
    if (!batches.length) return false;
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of batches.flatMap((b) => b.cards)) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    setOpening({ isNew, batches, all });
    return true;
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
    if (!showCards([got.result], false)) notify(`Roleta: ${prizeText(got.result)}`);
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
        <p className="wheel-result" role="status">
          {phase === "idle" && result && <>Você ganhou: <b>{prizeText(result)}</b></>}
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
            {many && (
              <div className="wheel-many" role="status">
                <b>{many.length} {many.length === 1 ? "giro" : "giros"}
                  {many.some((r) => r.amount) && <> · {many.reduce((n, r) => n + (r.amount ?? 0), 0)} Fragmentos</>}</b>
                <ul>{many.map((r, i) => <li key={i}>{prizeText(r)}</li>)}</ul>
              </div>
            )}
            <p className="small muted wheel-when">
              {wheel.per_window} giros a cada {wheel.window_hours} horas (00h, 08h e 16h), guardando até {wheel.cap}.
              Próximos às {hour(wheel.next_window_at)}.
            </p>
          </>
        )}
        {!result && wheel.last && phase === "idle" && (
          <p className="small muted wheel-when">Último prêmio: {prizeText(wheel.last)} ({day(wheel.last.at)}).</p>
        )}
      </section>

      <section className="panel grid vitrine" aria-labelledby="wheel-pool-title">
        <h3 id="wheel-pool-title">Pool da semana · troca em {day(wheel.pool.ends_at)}</h3>
        <p className="small muted" style={{ margin: 0 }}>
          Ao ganhar a carta da semana, sai uma destas. Raridade:{" "}
          {Object.entries(wheel.pool.rarity_odds).map(([r, v]) => `${RARITY_LABEL[r]} ${chance(v * 100)}`).join(", ")}.
          Item sai sempre {RARITY_LABEL[wheel.pool.item_rarity]}.
        </p>
        <div className="reveal wheel-pool">
          {wheel.pool.cards.map((c) => (
            <Card key={`${c.kind}:${c.card_id}`} cat={cat} card={{ id: `pool:${c.kind}:${c.card_id}`, ...c, rarity: "rare" }} />
          ))}
        </div>
      </section>

      <section className="panel grid vitrine" aria-labelledby="wheel-odds-title">
        <h3 id="wheel-odds-title">Chances por giro</h3>
        <p className="small muted" style={{ margin: 0 }}>
          As fatias da roda têm o mesmo tamanho; a chance de cada prêmio é a desta tabela.
        </p>
        <table className="wheel-odds">
          <thead><tr><th scope="col">Prêmio</th><th scope="col">Chance</th></tr></thead>
          <tbody>
            {[...odds.entries()].sort((a, b) => b[1] - a[1]).map(([id, v]) => (
              <tr key={id}><td>{prizeName(id, diamonds)}</td><td>{chance(v)}</td></tr>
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
