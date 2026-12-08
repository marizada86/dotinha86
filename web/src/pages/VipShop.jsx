import { useEffect, useRef, useState } from "react";
import { api, cardInfo } from "../api.js";
import CardArt from "../CardArt.jsx";
import { Glyph } from "../Icons.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import "./vip-shop.css";

export const diamonds = (price) => `${price} ${price === 1 ? "Diamante" : "Diamantes"}`;

// Compra em Diamantes com confirmação. O hook serve ao botão da Loja VIP e aos controles bloqueados de outras telas
// (o baú, a Oficina): quem chama decide onde o gatilho fica, a regra de compra é uma só.
export function useDiamondBuy(ctx, sku, { inline = false, onPurchase } = {}) {
  const active = useRef(false);
  const storageKey = `dotinha86:vip:${ctx?.me?.player}:${ctx?.me?.vip_shop?.sandbox ? "test" : "live"}:${sku}`;
  const [busy, setBusy] = useState(false);
  const [quote, setQuote] = useState(null);
  const quoteRegion = useRef(null);
  useEffect(() => { if (quote) quoteRegion.current?.focus(); }, [quote]);
  const buy = async (confirmInline = false) => {
    if (active.current) return;
    active.current = true;
    setBusy(true);
    try {
      const wallet = await api("vip-shop");
      const item = wallet.offers?.find((row) => row.sku === sku);
      if (!item) throw new Error("Oferta indisponível.");
      if (item.owned) {
        sessionStorage.removeItem(storageKey);
        await ctx.refresh();
        await onPurchase?.();
        return;
      }
      if (item.legacy_pending) {
        await ctx.confirm({ title: item.label, confirmLabel: "Ver compra",
          body: <p>Há uma compra em Marizetes em andamento para esta oferta.</p> })
          && ctx.go("marizetes");
        return;
      }
      const missing = item.price - wallet.available;
      const previous = JSON.parse(sessionStorage.getItem(storageKey) ?? "null");
      const retry = previous?.price === item.price;
      if (inline && (!confirmInline || item.price !== quote?.price || (missing > 0 && !retry))) {
        setQuote({ price: item.price, available: wallet.available, retry, convert: wallet.conversion_available });
        return;
      }
      const ok = inline || await ctx.confirm({
        title: item.label,
        confirmLabel: missing > 0 && !retry ? (wallet.conversion_available ? "Converter Marizetes" : "Entendi")
          : `Confirmar por ${diamonds(item.price)}`,
        body: <>
          {item.description && <p>{item.description}</p>}
          {item.benefits && <ul>{item.benefits.map((name) => <li key={name}>{name}</li>)}</ul>}
          {item.days && <p>Adiciona {item.days} dias ao Dotinha+.</p>}
          <p>Preço <b>{diamonds(item.price)}</b> · Saldo <b>{diamonds(wallet.available)}</b></p>
          {missing > 0 && <p className="warn">Faltam {diamonds(missing)}.{!wallet.conversion_available
            && " A conversão de Marizetes está indisponível."}</p>}
        </>,
      });
      if (ok && missing > 0 && !retry && wallet.conversion_available) ctx.go("marizetes");
      if (!ok || (missing > 0 && !retry)) return;
      const attempt = retry ? previous : { key: crypto.randomUUID(), price: item.price };
      sessionStorage.setItem(storageKey, JSON.stringify(attempt));
      await api("vip-shop/checkout", { sku, ...attempt });
      sessionStorage.removeItem(storageKey);
      setQuote(null);
      ctx.notify(`Compra concluída: ${item.label}`);
      await ctx.refresh();
      await onPurchase?.();
    } catch (error) {
      if (error.status >= 400 && error.status < 500) sessionStorage.removeItem(storageKey);
      ctx.notify(error.message, "error");
    } finally {
      setBusy(false);
      active.current = false;
    }
  };
  return { buy, busy, quote, setQuote, quoteRegion };
}

export function DiamondBuy({ ctx, sku, offer, label, onPurchase, inline = false }) {
  const { buy, busy, quote, setQuote, quoteRegion } = useDiamondBuy(ctx, sku, { inline, onPurchase });
  if (quote) {
    const balanceAfter = quote.available - quote.price;
    return <section className="vip-skin-checkout" aria-label={`Compra de ${offer.label}`} ref={quoteRegion} tabIndex={-1}>
      <div className="row vip-skin-totals">
        <span>Preço <b>{diamonds(quote.price)}</b></span>
        <span>Saldo <b>{diamonds(quote.available)}</b></span>
        {balanceAfter >= 0 && !quote.retry && <span>Saldo após a compra <b>{diamonds(balanceAfter)}</b></span>}
      </div>
      {balanceAfter < 0 && !quote.retry && <p className="warn">Faltam {diamonds(-balanceAfter)}.
        {quote.convert && <> <a href="#/marizetes">Converter Marizetes</a></>}</p>}
      <div className="row">
        <button type="button" className="primary" disabled={busy || (balanceAfter < 0 && !quote.retry)} onClick={() => buy(true)}>
          {busy ? "Aguarde…" : `Confirmar compra por ${diamonds(quote.price)}`}
        </button>
        <button type="button" className="ghost" disabled={busy} onClick={() => setQuote(null)}>Cancelar</button>
      </div>
    </section>;
  }
  return <button type="button" disabled={busy || offer?.owned} className="primary vip-buy" onClick={() => buy()}>
    <Glyph id="crystal" size={15} /> {busy ? "Aguarde…" : label ?? `Comprar por ${diamonds(offer?.price ?? 1)}`}
  </button>;
}

export default function VipShop({ ctx }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(null);
  const load = () => api("vip-shop").then(setData, (e) => setError(e.message));
  useEffect(() => { load(); }, []);
  const equip = async (sku, equipped) => {
    setEditing(sku);
    try {
      await api("vip-shop/skin", { sku, equipped });
      await ctx.refresh();
      await load();
      ctx.notify(equipped ? "Skin equipada" : "Arte padrão restaurada");
    } catch (e) {
      ctx.notify(e.message, "error");
    } finally {
      setEditing(null);
    }
  };
  const checkout = (item, inline = false) => <DiamondBuy ctx={ctx} sku={item.sku} offer={item} onPurchase={load} inline={inline} />;

  return <div className="grid vip-shop">
    <header className="row page-head"><h1>Diamantes</h1><HelpLink ctx={ctx} place="loja-vip" /></header>
    {error && <p className="error" role="alert">{error}</p>}
    {data && !data.enabled && <p className="muted">Compra em Diamantes indisponível neste ambiente.</p>}
    {data?.enabled && <>
      <section className="panel row vip-wallet" aria-label="Carteira de Diamantes">
        <p><Glyph id="crystal" size={20} /> <b>{diamonds(data.available)}</b>{data.sandbox && " · saldo de teste"}</p>
        <a href="#/marizetes">{data.conversion_available ? "Converter Marizetes" : "Carteira Marizverso"}</a>
      </section>
      <section className="grid" aria-labelledby="vip-plus">
        <h2 id="vip-plus">Dotinha+</h2>
        <a href="#/marizetes">Ver benefícios e validade da assinatura</a>
        <div className="vip-products">
          {data.offers.filter((item) => item.days).map((item) => <article className="panel vip-product" key={item.sku}>
            <h3>{item.days} dias</h3>
            {checkout(item)}
          </article>)}
        </div>
      </section>
      <section className="grid" aria-labelledby="vip-skins">
        <h2 id="vip-skins">Skins</h2>
        <div className="vip-products">
          {data.offers.filter((item) => item.style).map((item) => {
            const card = { kind: item.kind, card_id: item.card_id, rarity: "common" };
            return <article className="panel vip-product" key={item.sku}>
              <h3>{cardInfo(ctx.cat, card).name} · {item.label}</h3>
              <div className="vip-preview" aria-label="Comparação das artes">
                <figure>
                  <div className="thumb"><CardArt cat={ctx.cat} card={card} height={96} /></div>
                  <figcaption>Padrão</figcaption>
                </figure>
                <figure>
                  <div className="thumb"><CardArt cat={ctx.cat} card={card} height={96} skin={item.sku} /></div>
                  <figcaption>{item.label}</figcaption>
                </figure>
              </div>
              {item.owned
                ? <button type="button" disabled={editing !== null} onClick={() => equip(item.sku, !item.equipped)}>
                  {item.equipped ? "Restaurar arte padrão" : "Equipar skin"}
                </button>
                : checkout(item, true)}
            </article>;
          })}
        </div>
      </section>
      <section className="grid" aria-labelledby="vip-chest">
        <h2 id="vip-chest">Baú</h2>
        <div className="vip-products">
          {data.offers.filter((item) => item.pack).map((item) => <article className="panel vip-product" key={item.sku}>
            <h3>{item.label}</h3>
            <p>{item.description}</p>
            <ul>{item.benefits.map((name) => <li key={name}>{name}</li>)}</ul>
            {item.owned ? <span className="ok">Liberada</span> : checkout(item)}
          </article>)}
        </div>
      </section>
      <section className="grid" aria-labelledby="vip-workshop">
        <h2 id="vip-workshop">Melhorias da Oficina</h2>
        <div className="vip-products">
          {data.offers.filter((item) => item.perk).map((item) => <article className="panel vip-product" key={item.sku}>
            <h3>{item.group} · {item.label}</h3>
            <p>{item.description}</p>
            {item.slots != null && <p className="small muted">Você tem {item.slots} de {item.slots_max} vagas.</p>}
            {item.owned ? <span className="ok">Liberada</span> : checkout(item)}
          </article>)}
        </div>
      </section>
    </>}
  </div>;
}
