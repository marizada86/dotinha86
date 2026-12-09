import MarketFeed from "./MarketFeed.jsx";

// Aba "Feed de drops" do Mercado (PLAN-DOTA86-080): "Propor troca" leva à tela de Trocas com a carta já pedida.
export default function FeedPage({ ctx }) {
  if (!ctx.me.market_feed) return <section className="panel"><h1>Feed de drops</h1><p>O Feed de drops não está disponível para esta conta.</p></section>;
  return <div className="grid market-page">
    <h1>Feed de drops</h1>
    <MarketFeed ctx={ctx} onPropose={(entry) => ctx.go(`trocas/${encodeURIComponent(entry.nick)}/${entry.card.id}`)} />
  </div>;
}
