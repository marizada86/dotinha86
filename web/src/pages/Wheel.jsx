import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import OpeningOverlay from "../OpeningOverlay.jsx";
import { RARITY_LABEL, api } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { preloadOpening, reducedMotion } from "../ownArt.js";
import { Coin } from "../ui.jsx";
import "../shop.css";
import "../wheel.css";

// Roleta (SPEC-DOTA86-047, B-003): giros grátis, iguais para todos. O servidor sorteia e paga; aqui a roda só mostra o
// resultado. As fatias têm o mesmo tamanho: a chance de cada prêmio é a da tabela, e a tela diz isso.
// [id, rótulo na fatia, nome na tabela, cor]. A ordem é a da roda, com as cores intercaladas.
const PRIZES = [
  ["fragments_1", "1 frag.", "1 Fragmento", "frag"],
  ["pack_pros", "Pros", "Pacote de Pro-players", "pack"],
  ["fragments_3", "3 frag.", "3 Fragmentos", "frag"],
  ["chest_1", "1 baú", "1 baú", "chest"],
  ["pack_heroes", "Heróis", "Pacote de Heróis", "pack"],
  ["fragments_10", "10 frag.", "10 Fragmentos", "frag"],
  ["weekly", "Semana", "Carta do pool da semana", "week"],
  ["pack_items", "Itens", "Pacote de Itens", "pack"],
  ["vip", "Dotinha+", "1 mês de Dotinha+", "vip"],
  ["pack_position", "Posição", "Pacote de Posição", "pack"],
  ["chest_2", "2 baús", "2 baús", "chest"],
];
const NAME = Object.fromEntries(PRIZES.map(([id, , name]) => [id, name]));
const SPIN_MS = 3600;

const chance = (v) => `${v.toLocaleString("pt-BR", { maximumFractionDigits: 2 })}%`;
const hour = (iso) => new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
const day = (iso) => new Date(iso.length === 10 ? `${iso}T12:00:00` : iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
const newRequestId = () => crypto.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(36).slice(2, 12)}`;

function prizeText(r) {
  if (!r) return "";
  if (r.amount) return `${r.amount} ${r.amount === 1 ? "Fragmento" : "Fragmentos"}`;
  if (r.prize === "pack_position") return `${NAME[r.prize]} (Pos ${r.position})`;
  if (r.prize === "vip" && r.subscriber_until) return `1 mês de Dotinha+, válido até ${day(r.subscriber_until)}`;
  return NAME[r.prize] ?? r.prize;
}

const point = (angle, radius) => {
  const a = (angle * Math.PI) / 180;
  return `${(radius * Math.sin(a)).toFixed(2)} ${(-radius * Math.cos(a)).toFixed(2)}`;
};

function WheelArt({ slices, rotation, spinning }) {
  const size = 360 / slices.length;
  return (
    <div className="wheel-art">
      <span className="wheel-pointer" aria-hidden="true" />
      <svg viewBox="-102 -102 204 204" role="img" aria-label="Roleta de prêmios">
        <g className={`wheel-disc ${spinning ? "spinning" : ""}`} style={{ transform: `rotate(${rotation}deg)`, "--wheel-ms": `${SPIN_MS}ms` }}>
          {slices.map(([id, short, , tone], i) => (
            <g key={id} className={`wheel-slice ${tone} ${i % 2 ? "odd" : ""}`}>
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
  const [rotation, setRotation] = useState(0);
  const [result, setResult] = useState(null);
  const [opening, setOpening] = useState(null);
  const pending = useRef(null);                      // resposta já paga, esperando a roda parar
  const requestId = useRef(null);                    // mantido se a resposta se perder: repetir não paga de novo
  const timer = useRef(null);
  const allId = useRef(null);
  const [many, setMany] = useState(null);             // resultados do "Girar todas"

  const loadOwned = useCallback(() => api("collection")
    .then((cs) => setOwned(new Set(cs.map((c) => `${c.kind}:${c.card_id}`)))), []);
  const load = useCallback(() => api("wheel").then(setWheel).catch((e) => setError(e.message)), []);
  useEffect(() => { load(); loadOwned().catch(() => {}); preloadOpening(); }, [load, loadOwned]);
  // sair da tela no meio do giro: o prêmio já está pago, só falta atualizar os saldos
  useEffect(() => () => { clearTimeout(timer.current); if (pending.current) refresh(); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  // quando a próxima janela chega, os giros novos aparecem sozinhos
  useEffect(() => {
    if (!wheel?.next_window_at) return undefined;
    const wait = new Date(wheel.next_window_at).getTime() - Date.now() + 1000;
    const t = setTimeout(() => { load(); refresh(); }, Math.max(1000, wait));
    return () => clearTimeout(t);
  }, [wheel?.next_window_at]); // eslint-disable-line react-hooks/exhaustive-deps

  const odds = useMemo(() => new Map((wheel?.odds ?? []).map((o) => [o.id, o.chance])), [wheel]);
  const slices = useMemo(() => PRIZES.filter(([id]) => odds.has(id)), [odds]);

  const reveal = () => {
    const got = pending.current;
    if (!got) return;
    pending.current = null;
    clearTimeout(timer.current);
    const { result: r, state } = got;
    setPhase("idle");
    setResult(r);
    setWheel(state);
    refresh();
    const lists = r.chests ?? (r.cards ? [r.cards] : []);
    if (!lists.length) { notify(`Roleta: ${prizeText(r)}`); return; }
    const seen = new Set(owned ?? []);
    const isNew = new Set();
    for (const c of lists.flat()) {
      const k = `${c.kind}:${c.card_id}`;
      if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
    }
    setOpening({
      isNew,
      batches: lists.map((cards, i) => ({
        cards, chest: r.prize !== "weekly",
        bonusId: r.chests ? cards[me.prices.chest_cards]?.id : undefined,
      })),
    });
  };
  const revealRef = useRef(reveal);
  revealRef.current = reveal;

  const canSpinAll = !!me.perks?.includes("wheel_multi");
  const spinAll = async () => {
    if (phase !== "idle" || !canSpinAll) return;
    setPhase("sending");
    setError("");
    setResult(null);
    setMany(null);
    allId.current ??= newRequestId();
    try {
      const { results, state } = await api("wheel/spin-all", { request_id: allId.current });
      allId.current = null;
      setWheel(state);
      setMany(results);
      refresh();
      const seen = new Set(owned ?? []);
      const isNew = new Set();
      const batches = results.flatMap((r) => (r.chests ?? (r.cards ? [r.cards] : [])).map((cards) => ({
        cards, chest: r.prize !== "weekly", bonusId: r.chests ? cards[me.prices.chest_cards]?.id : undefined,
      })));
      for (const c of batches.flatMap((b) => b.cards)) {
        const k = `${c.kind}:${c.card_id}`;
        if (!seen.has(k)) { isNew.add(c.id); seen.add(k); }
      }
      if (batches.length) setOpening({ isNew, batches, summary: true });
    } catch (e) {
      if (e.status && e.status < 500) allId.current = null;
      setError(e.message);
      load();
    }
    setPhase("idle");
  };

  const spin = async () => {
    if (phase !== "idle") return;
    setMany(null);
    setPhase("sending");
    setError("");
    setResult(null);
    requestId.current ??= newRequestId();
    let got;
    try {
      got = await api("wheel/spin", { request_id: requestId.current });
    } catch (e) {
      if (e.status && e.status < 500) requestId.current = null;       // recusado: o próximo clique é um giro novo
      setPhase("idle");
      setError(e.message);
      load();
      return;
    }
    requestId.current = null;
    pending.current = got;
    // a roda é desenhada com a tabela de ANTES do giro (ganhar o Dotinha+ tira a fatia dela só depois)
    const i = slices.findIndex(([id]) => id === got.result.prize);
    const target = 360 - ((i + 0.5) * 360) / slices.length;
    setRotation((r) => r - (r % 360) + 360 * 5 + target);
    setPhase("spinning");
    timer.current = setTimeout(() => revealRef.current(), reducedMotion() ? 0 : SPIN_MS);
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
        <WheelArt slices={slices} rotation={rotation} spinning={phase === "spinning"} />
        <p className="wheel-result" role="status">
          {phase === "idle" && result && <>Você ganhou: <b>{prizeText(result)}</b></>}
          {phase === "spinning" && "Girando…"}
        </p>
        {wheel.locked ? (
          <div className="soldout">
            <Glyph id="alert" size={18} />
            <div><b>Abra o pacote inicial primeiro</b><p className="small"><a href="#/loja">Ir para a Loja</a></p></div>
          </div>
        ) : (
          <>
            {phase === "spinning"
              ? <button type="button" className="primary wheel-go" onClick={reveal}>Pular</button>
              : <button type="button" className="primary wheel-go" disabled={left <= 0 || phase !== "idle" || !!opening} onClick={spin}>
                  {left > 0 ? `Girar · ${left} ${left === 1 ? "giro" : "giros"}` : "Sem giros agora"}
                </button>}
            {phase !== "spinning" && (canSpinAll
              ? <button type="button" className="wheel-all" disabled={left <= 0 || phase !== "idle" || !!opening} onClick={spinAll}>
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
              <tr key={id}><td>{NAME[id] ?? id}</td><td>{chance(v)}</td></tr>
            ))}
          </tbody>
        </table>
        {wheel.vip.reason === "amateur" && (
          <p className="small muted">O mês de Dotinha+ entra na sua roda depois que você fechar o Circuito Amador. Até lá, a chance dele soma nos 10 Fragmentos.</p>
        )}
        {wheel.vip.reason === "cooldown" && (
          <p className="small muted">Você já ganhou o mês de Dotinha+. Ele volta à sua roda em {day(wheel.vip.again_on)}; até lá, a chance dele soma nos 10 Fragmentos.</p>
        )}
        <p className="small muted" style={{ margin: 0 }}>
          Baús e pacotes da roleta não gastam o limite diário de baús e não contam na sorte acumulada. Giro não se compra.
        </p>
      </section>

      {opening && (
        <OpeningOverlay cat={cat} batches={opening.batches} isNew={opening.isNew} openAll={!!me.perks?.includes("open_all")}
          skipChest={!!me.perks?.includes("skip_open")} startSummary={!!opening.summary}
          onSettled={() => loadOwned().catch(() => {})}
          onClose={(unseen) => { setOpening(null); if (unseen === true) notify("As cartas já estão na sua Coleção"); }} />
      )}
    </div>
  );
}
