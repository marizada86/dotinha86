import { Glyph } from "../Icons.jsx";
import { TIP_TASK, TIP_TOOL_LABEL } from "./tasks.js";
import "../achievements.css";

// Dicas do caminho do colecionador (PLAN-DOTA86-013 D5): o servidor lê o que falta no melhor deck possível e
// devolve uma dica por buraco com a ferramenta mais barata. "Mostrar como" abre o roteiro daquela ferramenta.
// O guia nunca compra nem confirma pelo jogador (GT5). deck = progress.deck ({ gaps, tips, complete }).
const NEED = { pro: "pro-player", hero: "herói", item: "item", "pro+hero": "pro-player e herói", rarity: "melhoria" };

export default function DeckTips({ deck, tour, guide, compact = false }) {
  if (!deck) return null;
  if (deck.complete) {
    return (
      <section className="panel grid" data-guide={guide}>
        <h3 style={{ margin: 0 }}><Glyph id="shield-ok" size={16} /> Sua coleção já fecha um deck completo</h3>
        <p className="small" style={{ margin: 0 }}>
          Em Decks, use Preencher com a coleção e salve: o deck completo dá a conquista Deck completo.
        </p>
      </section>
    );
  }
  const fill = deck.tips.filter((t) => t.need !== "rarity");
  const extra = deck.tips.filter((t) => t.need === "rarity");
  return (
    <section className="panel grid" data-guide={guide}>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h3 style={{ margin: 0 }}>Para o deck completo, faltam {deck.gaps.length}</h3>
        {!compact && <span className="small muted">pro da posição, herói apto e um item em cada lane</span>}
      </div>
      <ol className="deck-tips">
        {[...fill, ...extra].map((t, n) => (
          <li key={n}>
            <span className="tip-pos">{t.pos ? `Pos ${t.pos}` : "Extra"} · {NEED[t.need] ?? t.need}</span>
            <span className="small">{t.text} <span className="tip-tool">({TIP_TOOL_LABEL[t.tool] ?? t.tool})</span></span>
            {TIP_TASK[t.tool] && (
              <button type="button" className={n === 0 ? "primary small" : "small"} onClick={() => tour.start(TIP_TASK[t.tool])}>
                Mostrar como
              </button>
            )}
          </li>
        ))}
      </ol>
    </section>
  );
}
