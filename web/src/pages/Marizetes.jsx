import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";

// VIP com Marizetes (PLAN-DOTA86-004 e 007): orçamento → confirmação → entrega pela fila do central.
const STATE = {
  registered: "orçamento aberto", confirming: "confirmando", pending_delivery: "pago, entregando",
  delivered: "entregue", void: "cancelada", compensated: "estornada",
};
const ERRORS = {
  insufficient_balance: "Marizetes insuficientes.",
  intent_expired: "O orçamento expirou. Peça outro.",
  federation_session_revoked: "A sessão da conta Marizverso expirou. Saia e entre de novo.",
  federation_session_required: "Entre com a conta Marizverso para usar Marizetes.",
  wallet_unavailable: "A carteira Marizverso está indisponível agora.",
};
const date = (iso) => new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });

export default function Marizetes({ ctx }) {
  const { me, refresh, notify } = ctx;
  const [data, setData] = useState(null);
  const [quote, setQuote] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const timer = useRef(null);

  const load = () => api("wallet").then(setData).catch((e) => setError(ERRORS[e.message] ?? e.message));
  useEffect(() => { load(); return () => clearInterval(timer.current); }, []);

  const fail = (e) => setError(ERRORS[e.message] ?? e.message);
  const ask = async (product) => {
    setError(""); setBusy(true);
    try { setQuote((await api("wallet/intents", { product })).intent); } catch (e) { fail(e); }
    setBusy(false);
  };
  const confirm = async () => {
    setError(""); setBusy(true);
    try {
      let { intent } = await api(`wallet/intents/${quote.id}`, { key: crypto.randomUUID() });
      setQuote(intent);
      // a entrega vem pela fila do central; acompanhar por até ~30 s
      let tries = 0;
      clearInterval(timer.current);
      if (intent.state !== "delivered") {
        timer.current = setInterval(async () => {
          tries += 1;
          try { intent = (await api(`wallet/intents/${quote.id}`)).intent; setQuote(intent); } catch { /* tenta de novo */ }
          if (intent.state === "delivered" || tries >= 15) { clearInterval(timer.current); load(); refresh(); }
        }, 2000);
      } else { notify("VIP ativado"); }
      await load(); await refresh();
    } catch (e) { fail(e); }
    setBusy(false);
  };

  if (!data) return <div className="grid"><h1>VIP e Marizetes</h1>{error && <div className="error">{error}</div>}</div>;
  const plus = data.products.dota86_vip;
  const free = { full_reward_matches: 10, chests: 5, free_chests: 1, forges: 1, singles: 4, training_xp: 500 };
  const vip = me.vip_offer.limits;
  const ROWS = [
    ["Recompensa por partida (Pontos, Fragmentos, XP)", "100%", `${Math.round(me.vip_offer.reward_mult * 100)}%`],
    ["Partidas com recompensa cheia por dia", free.full_reward_matches, vip.full_reward_matches],
    ["Baús grátis por dia", free.free_chests, vip.free_chests],
    ["Baús comprados por dia", free.chests, vip.chests],
    ["Forja por dia", free.forges, vip.forges],
    ["Cartas avulsas por dia", free.singles, vip.singles],
    ["Treino de XP por pro, por dia", free.training_xp, vip.training_xp],
    ["1ª vitória no circuito PvE", "100%", "150%"],
  ];
  const central = me.account === "marizverso";
  return (
    <div className="grid">
      <h1>VIP e Marizetes</h1>
      <div className="panel">
        <h3>Gratuito × VIP</h3>
        <p className="small muted">O VIP progride cerca de 1,5× mais rápido. A partida é a mesma para todos: o VIP chega antes a cartas melhores.</p>
        <table className="cmp"><thead><tr><th></th><th>Gratuito</th><th>VIP</th></tr></thead>
          <tbody>{ROWS.map(([k, a, b]) => <tr key={k}><td>{k}</td><td>{a}</td><td><b>{b}</b></td></tr>)}</tbody>
        </table>
      </div>
      {error && <div className="error">{error}</div>}
      <div className="grid cols-2">
        <div className="panel">
          <h3>Sua assinatura</h3>
          {data.subscriber
            ? <p><b className="ok">VIP ativo</b>{data.subscriber_until && <> até <b>{date(data.subscriber_until)}</b></>}</p>
            : <p className="muted">Você não é assinante.</p>}
          <p className="small muted">
            Marizetes vêm de doações ao Marizverso e nunca compram Pontos, Fragmentos ou cartas avulsas: o VIP compra ritmo.
          </p>
        </div>
        <div className="panel">
          <h3>Carteira Marizverso</h3>
          {!data.enabled ? (
            <p className="muted">A compra com Marizetes ainda não está ligada neste ambiente.</p>
          ) : !central ? (
            <p className="muted">Entre com a conta Marizverso para usar Marizetes.</p>
          ) : (
            <>
              <div className="stat">{data.snapshot?.balance ?? "—"} <span className="small muted">Marizetes</span></div>
              {data.snapshot_error && <p className="small bad">{ERRORS[data.snapshot_error] ?? data.snapshot_error}</p>}
            </>
          )}
        </div>
      </div>

      <div className="panel">
        <h3>{plus.label}</h3>
        <p>{plus.price} Marizetes · soma {plus.days} dias ao que restar da assinatura.</p>
        {!quote || quote.state !== "registered" ? (
          <button className="primary" disabled={busy || !data.enabled || !central} onClick={() => ask("dota86_vip")}>
            {data.subscriber ? "Estender assinatura" : "Assinar"}
          </button>
        ) : (
          <div className="row">
            <span>Orçamento: <b>{quote.price} {quote.currency}</b> · vale até {new Date(quote.expires_at).toLocaleTimeString("pt-BR")}</span>
            <button className="primary" disabled={busy} onClick={confirm}>Confirmar compra</button>
            <button disabled={busy} onClick={() => setQuote(null)}>Cancelar</button>
          </div>
        )}
        {quote && quote.state !== "registered" && <p className="small">Compra: <b>{STATE[quote.state] ?? quote.state}</b></p>}
      </div>

      {data.intents.length > 0 && (
        <div className="panel">
          <h3>Histórico</h3>
          {data.intents.map((i) => (
            <div className="li" key={i.id}>
              <span className="grow">{i.label}</span>
              <span className="small muted">{i.price} {i.currency}</span>
              <span className="tag">{STATE[i.state] ?? i.state}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
