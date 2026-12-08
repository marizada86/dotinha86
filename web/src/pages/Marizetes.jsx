import { MarizeteIcon } from "../Marizete.jsx";
import { useEffect, useRef, useState } from "react";
import { api, errorText, renewAccount } from "../api.js";
import { Glyph } from "../Icons.jsx";
import { FounderBanner } from "../Founder.jsx";
import "../home.css";
import HelpLink from "../guide/HelpLink.jsx";

// Dotinha+ com Marizetes (PLAN-DOTA86-004 e 007): orçamento → confirmação → entrega pela fila do central.
const STATE = {
  registered: "orçamento aberto", confirming: "confirmando", pending_delivery: "pago, entregando",
  delivered: "entregue", void: "cancelada", compensated: "estornada",
};
// Etapas visíveis da compra (bíblia §7): Orçamento → Confirmar → Entregando → Ativo.
const STEPS = [["registered", "Orçamento"], ["confirming", "Confirmar"], ["pending_delivery", "Entregando"], ["delivered", "Ativo"]];
const DIAMONDS = "dota86_diamonds";      // conversão 1:1, só ida (PLAN-DOTA86-073)
function Steps({ state, last }) {
  const at = STEPS.findIndex(([k]) => k === state);
  if (at < 0) return null;
  return (
    <ol className="steps" aria-label="Etapas da compra">
      {STEPS.map(([k, l], i) => (
        <li key={k} className={i < at ? "past" : i === at ? "now" : ""} aria-current={i === at ? "step" : undefined}>
          {i < at ? <Glyph id="shield-ok" size={14} /> : <span className="step-n">{i + 1}</span>} {k === "delivered" && last ? last : l}
        </li>
      ))}
    </ol>
  );
}
function Countdown({ until }) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t); }, []);
  const s = Math.max(0, Math.round((new Date(until).getTime() - now) / 1000));
  return <span className={s < 60 ? "bad" : "muted"}>{s ? `vale por mais ${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}` : "expirou: peça outro"}</span>;
}

const date = (iso) => new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" });
const addDays = (iso, days) => new Date(new Date(iso).getTime() + days * 86400000).toISOString();
const fmtMonth = (n) => n.toLocaleString("pt-BR", { maximumFractionDigits: 1 });

export default function Marizetes({ ctx }) {
  const { me, refresh, notify } = ctx;
  const [data, setData] = useState(null);
  const [quote, setQuote] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [errorCode, setErrorCode] = useState("");
  const [amount, setAmount] = useState("1");
  const timer = useRef(null);

  const fail = (e) => { setError(e.message); setErrorCode(e.code ?? ""); };
  const clear = () => { setError(""); setErrorCode(""); };
  const load = () => api("wallet").then(setData).catch(fail);
  useEffect(() => { load(); return () => clearInterval(timer.current); }, []);

  // O token da conta Marizverso dura 15 minutos (SPEC-DOTA86-018): vencido, o jogo continua e o jogador renova aqui.
  const expired = data?.snapshot_error === "federation_token_expired" || errorCode === "federation_token_expired";
  const renew = async () => { clear(); try { await renewAccount("marizetes"); } catch (e) { fail(e); } };
  const ask = async (product, quantity) => {
    clear(); setBusy(true);
    try { setQuote((await api("wallet/intents", quantity ? { product, quantity } : { product })).intent); } catch (e) { fail(e); }
    setBusy(false);
  };
  const confirm = async () => {
    clear(); setBusy(true);
    try {
      const path = `wallet/intents/${quote.id}`;
      const store = `dotinha86:wallet:${quote.id}`;
      let key = sessionStorage.getItem(store);
      if (!key && quote.state === "registered") {
        key = crypto.randomUUID();
        sessionStorage.setItem(store, key);
      }
      let { intent } = await api(path, key && !quote.purchase_id ? { key } : undefined);
      setQuote(intent);
      // a entrega vem pela fila do central; acompanhar por até ~30 s
      let tries = 0;
      clearInterval(timer.current);
      if (intent.state !== "delivered") {
        timer.current = setInterval(async () => {
          tries += 1;
          try { intent = (await api(path)).intent; setQuote(intent); } catch { /* tenta de novo */ }
          if (["delivered", "void", "compensated"].includes(intent.state)) sessionStorage.removeItem(store);
          if (["delivered", "void", "compensated"].includes(intent.state) || tries >= 15) {
            clearInterval(timer.current); load(); refresh();
          }
        }, 2000);
      } else {
        sessionStorage.removeItem(store);
        notify(intent.product === DIAMONDS ? `+${intent.quantity} Diamantes na sua conta` : `Compra entregue: ${intent.label}`);
      }
      await load(); await refresh();
    } catch (e) { fail(e); }
    setBusy(false);
  };

  // com a porta aberta (`vip_only`) a tela é só do Dotinha+; a carteira Marizverso vira parte do bloco "Converter"
  const heading = <div className="row page-head"><h1 style={{ margin: 0 }}>{data?.vip_only ? "Dotinha+" : "Dotinha+ e Marizetes"}</h1><HelpLink ctx={ctx} place="marizetes" /></div>;
  const founder = <FounderBanner ctx={ctx} />;
  if (!data) return <div className="grid">{heading}{founder}{error && <div className="error">{error}</div>}</div>;
  // `plans` traz o catálogo inteiro; `products` fica vazio quando os planos passam para a Loja VIP
  const plus = data.plans?.dota86_vip ?? data.products.dota86_vip;
  // os três planos aparecem sempre (PLAN-DOTA86-024 F0); o botão só compra o que a Central já vende (`available`)
  const plans = data.plans ?? Object.fromEntries(Object.entries(data.products).map(([k, v]) => [k, { ...v, available: true }]));
  // pacotes (PLAN-DOTA86-014): preços do servidor (economy.MARIZETE_PRODUCTS); o central confirma no orçamento
  const offers = Object.entries(plans).sort((x, y) => x[1].months - y[1].months);
  // "melhor preço" só se o maior pacote tiver desconto de verdade (hoje os pacotes não têm: PLAN-DOTA86-023)
  const top = offers[offers.length - 1]?.[1];
  const best = offers.length > 1 && top.full_price > top.price ? offers[offers.length - 1][0] : null;
  const noDiscount = offers.every(([, o]) => o.full_price === o.price);
  const free = me.vip_offer.free_limits;        // números do motor (economy.DAILY_LIMITS), nunca copiados aqui
  const vip = me.vip_offer.limits;
  const ROWS = [
    ["Recompensa por partida (Pontos, Fragmentos, XP)", "100%", `${Math.round(me.vip_offer.reward_mult * 100)}%`],
    ["Partidas com recompensa cheia por dia", free.full_reward_matches, vip.full_reward_matches],
    ["Baús grátis por dia", free.free_chests, vip.free_chests],
    ["Baús comprados por dia", free.chests, vip.chests],
    ["Forja por dia", free.forges, vip.forges],
    ["Pacotes avulsos a cada 8 horas", free.singles, vip.singles],
    ["Treino de XP por pro-player, por dia", free.training_xp, vip.training_xp],
    ["1ª vitória no Modo Carreira", "100%", `${Math.round(me.vip_offer.first_clear_mult * 100)}%`],
  ];
  const central = me.account === "marizverso";
  const vipOnly = data.vip_only;           // planos só em Diamantes (conversão aberta); antes disso, os dois meios
  const converting = quote?.product === DIAMONDS;
  const canConvert = data.enabled && data.diamonds?.conversion_available && central;
  const limit = data.snapshot?.convertible ?? data.snapshot?.balance;      // quanto este ambiente pode converter
  const wanted = /^\d+$/.test(amount) ? Number(amount) : 0;
  const unfinished = data.intents.filter((i) => i.product === DIAMONDS && ["confirming", "pending_delivery"].includes(i.state));
  // orçamento, confirmação e etapas: aparecem no painel de onde o pedido saiu
  const progress = quote && (
    <>
      {quote.state === "registered" && (
        <div className="row">
          <span>
            {converting ? <>Converter <b>{quote.price} Marizetes</b> em <b>{quote.quantity} Diamantes</b></>
              : <>Orçamento ({quote.label}): <b>{quote.price} {quote.currency}</b></>} · <Countdown until={quote.expires_at} />
          </span>
          <button className="primary" disabled={busy} onClick={confirm}>{converting ? "Confirmar conversão" : "Confirmar compra"}</button>
          <button disabled={busy} onClick={() => setQuote(null)}>Cancelar</button>
        </div>
      )}
      {["confirming", "pending_delivery"].includes(quote.state) && (
        <button type="button" disabled={busy || expired} onClick={confirm}>{converting ? "Retomar conversão" : "Retomar compra"}</button>
      )}
      <Steps state={quote.state} last={converting ? "Creditado" : null} />
      {!STEPS.some(([k]) => k === quote.state) && <p className="small">{converting ? "Conversão" : "Compra"}: <b>{STATE[quote.state] ?? quote.state}</b></p>}
    </>
  );
  const wallet = !central ? (
    <p className="muted">Entre com a conta Marizverso para {vipOnly ? "converter" : "usar"} Marizetes.</p>
  ) : (
    <>
      <div className="stat"><MarizeteIcon size={28} /> {data.snapshot?.balance ?? "—"} <span className="small muted">Marizetes</span></div>
      {data.snapshot_error && <p className="small bad">{errorText(data.snapshot_error)}</p>}
      {expired && <button type="button" className="primary" onClick={renew}>Renovar conta Marizverso</button>}
    </>
  );
  return (
    <div className="grid">
      {heading}
      {founder}
      <div className="panel">
        <h3>Gratuito × Dotinha+</h3>
        <p className="small muted">O Dotinha+ progride cerca de 1,5× mais rápido. A partida é a mesma para todos: o Dotinha+ chega antes a cartas melhores.</p>
        <div className="plans">
          {[["Gratuito", 1, false], ["Dotinha+", 2, true]].map(([name, col, plus]) => (
            <div key={name} className={`plan ${plus ? "plus" : ""}`}>
              <h4>{plus && <Glyph id="crown-plus" size={16} />} {name}{plus && me.vip && <span className="tag">seu plano</span>}{!plus && !me.vip && <span className="tag">seu plano</span>}</h4>
              <dl>
                {ROWS.map((r) => (
                  <div key={r[0]}><dt>{r[0]}</dt><dd>{plus ? <b>{r[col]}</b> : r[col]}</dd></div>
                ))}
              </dl>
            </div>
          ))}
        </div>
        {/* celular (TELAS-r1): uma tabela só, com as duas colunas lado a lado, no lugar dos dois cartões empilhados */}
        <table className="plans-table">
          <thead>
            <tr>
              <td />
              <th scope="col">Gratuito{!me.vip && <span className="tag">seu plano</span>}</th>
              <th scope="col" className="plus"><Glyph id="crown-plus" size={14} /> Dotinha+{me.vip && <span className="tag">seu plano</span>}</th>
            </tr>
          </thead>
          <tbody>
            {ROWS.map((r) => (
              <tr key={r[0]}><th scope="row">{r[0]}</th><td>{r[1]}</td><td className="plus"><b>{r[2]}</b></td></tr>
            ))}
          </tbody>
        </table>
      </div>
      {error && <div className="error">{error}</div>}
      <div className={`grid ${data.enabled && !vipOnly ? "cols-2" : ""}`}>
        <div className="panel">
          <h3>Sua assinatura</h3>
          {data.subscriber
            ? <p><b className="ok">Dotinha+ ativo</b>{data.subscriber_until && <> até <b>{date(data.subscriber_until)}</b></>}</p>
            : <p className="muted">Você não é assinante.</p>}
          <p className="small muted">
            {vipOnly ? "O Dotinha+ é comprado com Diamantes, na aba Diamantes da Loja." :
              "Marizetes vêm de doações ao Marizverso e nunca compram Pontos, Fragmentos ou cartas avulsas."}
          </p>
          {!data.enabled && !me.vip_shop && <p className="small muted">A compra do Dotinha+ com Marizetes ainda não está disponível neste ambiente.</p>}
        </div>
        {data.enabled && !vipOnly && <div className="panel">
          <h3>Carteira Marizverso</h3>
          {wallet}
        </div>}
      </div>

      {(canConvert || unfinished.length > 0 || converting || (vipOnly && data.enabled)) && (
        <div className="panel grid">
          <h3 style={{ margin: 0 }}>Converter Marizetes em Diamantes</h3>
          <p className="small muted" style={{ margin: 0 }}>
            1 Marizete vira 1 Diamante, para usar na aba Diamantes da Loja. Não dá para voltar atrás: Diamante não volta a ser Marizete.
            {data.diamonds?.conversion_test && " Nesta fase de testes, os Diamantes são zerados na estreia do jogo."}
          </p>
          {vipOnly && data.enabled && <div>{wallet}</div>}
          {me.vip_shop && <p style={{ margin: 0 }}>Você tem <b>{me.vip_shop.available} Diamantes</b>. <a href="#/loja-vip">Ir à aba Diamantes</a></p>}
          {canConvert && (
            <form className="row" onSubmit={(e) => { e.preventDefault(); ask(DIAMONDS, wanted); }}>
              <label>Quantidade <input type="number" min="1" max={limit ?? 32767} step="1" inputMode="numeric" value={amount}
                onChange={(e) => setAmount(e.target.value)} /></label>
              <button className="primary" disabled={busy || expired || wanted < 1 || wanted > (limit ?? 32767) || quote?.state === "registered"}>
                Pedir orçamento
              </button>
              {limit != null && <span className="small muted">Dá para converter até {limit}.</span>}
            </form>
          )}
          {unfinished.filter((i) => i.id !== quote?.id).map((i) => (
            <div className="row" key={i.id}>
              <span>{i.quantity} Diamantes · {STATE[i.state]}</span>
              <button type="button" disabled={busy || expired} onClick={() => { clear(); setQuote(i); }}>Acompanhar conversão</button>
            </div>
          ))}
          {converting && progress}
        </div>
      )}

      <div className="panel grid">
        <h3 style={{ margin: 0 }}>{!data.enabled ? "Planos do Dotinha+" : data.subscriber ? "Estender o Dotinha+" : "Assinar o Dotinha+"}</h3>
        <p className="small muted" style={{ margin: 0 }}>
          Cada compra soma os dias ao que restar da assinatura (mês de {plus.days} dias). Sem renovação automática e sem
          reembolso. Você compra dias de Dotinha+: se as regras do Dotinha+ mudarem, valem as novas.
        </p>
        {me.vip_shop && <a href="#/loja-vip">Ver ofertas na aba Diamantes</a>}
        {!vipOnly && <div className="vip-offers">
          {offers.map(([id, o]) => {
            const save = o.full_price - o.price;
            const chosen = quote?.product === id && quote.state === "registered";
            const soon = !data.enabled || !o.available;      // ainda não dá para comprar este plano
            return (
              <div key={id} className={`panel vip-offer${id === best ? " best" : ""}${chosen ? " chosen" : ""}`}>
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <h4 style={{ margin: 0 }}>{o.months === 1 ? "1 mês" : `${o.months} meses`}</h4>
                  {id === best && <span className="tag warn">melhor preço</span>}
                </div>
                <div className="stat"><MarizeteIcon size={22} /> {o.price} <span className="small muted">Marizetes</span></div>
                <span className="small">
                  {save > 0
                    ? <>{fmtMonth(o.price / o.months)} por mês · economiza <b>{save}</b> ({Math.round((100 * save) / o.full_price)}%)</>
                    : <>{fmtMonth(o.price / o.months)} por mês</>}
                </span>
                <span className="small muted">+{o.days} dias{data.subscriber_until && data.subscriber ? `, até ${date(addDays(data.subscriber_until, o.days))}` : ""}</span>
                <button className={id === best ? "primary" : ""} disabled={busy || soon || !central || expired || (quote?.state === "registered")}
                  onClick={() => ask(id)}>
                  {soon ? "Em breve" : o.months === 1 ? (data.subscriber ? "Estender 1 mês" : "Assinar 1 mês") : `Comprar ${o.months} meses`}
                </button>
              </div>
            );
          })}
        </div>}
        {!vipOnly && noDiscount && offers.length > 1 && (
          <p className="small muted" style={{ margin: 0 }}>Os pacotes não têm desconto: o mês custa o mesmo, só que pago de uma vez.</p>
        )}
        {vipOnly && central && data.legacy_open?.length > 0 && (
          <div className="grid">
            <h4>Cotações e compras em andamento em Marizetes</h4>
            {data.legacy_open.map((intent) => <div className="row" key={intent.id}>
              <span>{intent.label} · {intent.price} {intent.currency} · {STATE[intent.state]}</span>
              <button type="button" disabled={busy || expired} onClick={() => { clear(); setQuote(intent); }}>
                {intent.state === "registered" ? "Abrir cotação" : "Acompanhar compra"}
              </button>
            </div>)}
          </div>
        )}
        {!converting && progress}
      </div>

      {data.intents.length > 0 && (
        <div className="panel">
          <h3>Histórico</h3>
          {data.intents.map((i) => (
            <div className="li" key={i.id}>
              <span className="grow">{i.product === DIAMONDS ? `${i.quantity} Diamantes` : i.label}</span>
              <span className="small muted">{i.price} {i.currency}</span>
              <span className="tag">{STATE[i.state] ?? i.state}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
