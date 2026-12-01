import Card from "../Card.jsx";
import { KIND_LABEL, RARITIES, RARITY_LABEL } from "../api.js";
import { AttrGlyph, Glyph, PosGlyph } from "../Icons.jsx";

// Guia vivo da bíblia visual (§12), rota interna #/biblia, fora do menu.
// SPEC-DOTA86-010 C2: todas as cartas (4 tipos × 4 raridades × 3 tamanhos) com dados reais do catálogo.
const KINDS = ["hero", "pro", "item", "team"];

// Exemplos fixos e variados: herói Épico com perfil de fase, herói de push, item com passiva, pro e time.
function samples(cat) {
  const pick = (list, ok) => list.find(ok) ?? list[0];
  return {
    hero: pick(cat.heroes, (h) => h.required_rarity === "epic" && h.profile === "late"),
    heroPush: pick(cat.heroes, (h) => h.profile === "push"),
    pro: pick(cat.pros, (p) => p.edition === "historic" && p.required_rarity === "epic"),
    item: pick(cat.items, (i) => i.passive && i.tier === "complete" && i.required_rarity === "epic"),
    team: pick(cat.teams, (t) => t.signature_tactic !== "balanced"),
  };
}

function fakeCard(cat, kind, def, rarity, i) {
  const c = { id: `bib-${kind}-${def.id}-${rarity}`, kind, card_id: def.id, rarity };
  if (kind === "pro") Object.assign(c, { level: 6 + i * 4, xp: 1500 + i * 2000, next_level_xp: 2100 + i * 3000 });
  if (kind === "item") {
    const max = cat.rules?.rarity_durability?.[rarity] ?? 3;
    Object.assign(c, { durability_max: max, durability: [max, max - 1, 1, 0][i], forged: i === 1 });
  }
  if (i === 2) c.in_deck = true;
  return c;
}

export default function Bible({ ctx }) {
  const { cat } = ctx;
  const ex = samples(cat);
  const defOf = { hero: ex.hero, pro: ex.pro, item: ex.item, team: ex.team };
  return (
    <div className="grid">
      <h1>Bíblia visual · guia vivo</h1>
      <p className="muted small">
        Rota interna. Mostra a carta em todos os tipos, raridades e tamanhos, com números reais do catálogo
        (VISUAL-DOTA86-001 §6, SPEC-DOTA86-010 C2). Os estados de exemplo (nível, durabilidade, selos) são fictícios.
      </p>

      <section className="panel">
        <h3>Ícones</h3>
        <div className="row small">
          {["str", "agi", "int", "uni"].map((a) => <span key={a} className="row"><AttrGlyph attr={a} size={20} />{a}</span>)}
          {[1, 2, 3, 4, 5].map((p) => <PosGlyph key={p} pos={p} size={20} />)}
          <span className="row"><Glyph id="tower-1" size={20} />early</span>
          <span className="row"><Glyph id="tower-2" size={20} />mid</span>
          <span className="row"><Glyph id="tower-3" size={20} />late</span>
          <span className="row"><Glyph id="anvil" size={20} />forjada</span>
        </div>
      </section>

      {KINDS.map((kind) => (
        <section key={kind} className="panel grid">
          <h3>{KIND_LABEL[kind]} · {defOf[kind].name} (requer {RARITY_LABEL[defOf[kind].required_rarity]})</h3>
          <div className="cards">
            {RARITIES.map((r, i) => <Card key={r} cat={cat} card={fakeCard(cat, kind, defOf[kind], r, i)} />)}
          </div>
          <div className="grid" style={{ maxWidth: 420 }}>
            {RARITIES.map((r, i) => <Card key={r} size="s" cat={cat} card={fakeCard(cat, kind, defOf[kind], r, i)} />)}
          </div>
          <div className="row" style={{ alignItems: "flex-start", gap: 16 }}>
            {RARITIES.map((r, i) => <Card key={r} size="l" cat={cat} card={fakeCard(cat, kind, defOf[kind], r, i)} />)}
          </div>
        </section>
      ))}

      <section className="panel grid">
        <h3>Herói de perfil push · {ex.heroPush.name}</h3>
        <div className="cards">
          <Card cat={cat} card={fakeCard(cat, "hero", ex.heroPush, ex.heroPush.required_rarity, 0)} />
        </div>
      </section>
    </div>
  );
}
