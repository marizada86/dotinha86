import { useState } from "react";
import Card from "../Card.jsx";
import { KIND_LABEL, RARITIES, RARITY_LABEL } from "../api.js";
import { AttrGlyph, Glyph, PosGlyph } from "../Icons.jsx";
import { CardPicker, Coin, DayCounter, EmptyState, Skeleton, Tabs } from "../ui.jsx";
import { BalloonSample } from "../guide/Guide.jsx";
import { TitleTag } from "../Title.jsx";
import { LockPanel } from "../Locked.jsx";
import ChestOpening from "../ChestOpening.jsx";
import { OWN, ownSet, ownUrl } from "../ownArt.js";
import "../shop.css";
import "../opening.css";

const TOKENS = [
  ["pedra-950", "fundo"], ["pedra-900", "lateral, topo"], ["pedra-800", "painel"], ["pedra-700", "elevado, campo"],
  ["pedra-600", "linhas"], ["pedra-500", "bordas fortes"], ["texto", "texto"], ["texto-2", "texto secundário"],
  ["luz", "seu lado, ação principal"], ["sombra", "adversário, erro, destrutivo"], ["ouro", "Pontos, foco, seleção"],
  ["fragmento", "Fragmentos"], ["brasa", "marca e ornamento"], ["forca", "Força"], ["agilidade", "Agilidade"],
  ["inteligencia", "Inteligência"], ["comum", "Comum"], ["rara", "Rara"], ["epica", "Épica"], ["lendaria", "Lendária"],
];
const ICONS = ["coin", "crystal", "gem", "chest", "anvil", "tower-1", "tower-2", "tower-3", "throne", "swords", "shield-ok",
  "shield-broken", "crown-plus", "gear-broken", "alert", "menu", "close"];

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
    const range = cat.rules?.rarity_durability_range?.[rarity];
    const max = i === 0 && range ? range[1] : (cat.rules?.rarity_durability?.[rarity] ?? 3);   // 1ª cópia: topo (selo)
    Object.assign(c, { durability_max: max, durability_range: range, durability: [max, max - 1, 1, 0][i], forged: i === 1 });
  }
  if (i === 2) c.in_deck = true;
  return c;
}

function Foundation({ ctx }) {
  const { cat, notify, confirm } = ctx;
  const [tab, setTab] = useState("forja");
  const [picker, setPicker] = useState(false);
  const [picked, setPicked] = useState(null);
  const pool = RARITIES.flatMap((r, i) => cat.heroes.slice(i * 3, i * 3 + 3).map((h) => (
    { id: `pick-${h.id}-${r}`, kind: "hero", card_id: h.id, rarity: r })));
  return (
    <>
      <section className="panel grid">
        <h3>Cores (§2)</h3>
        <div className="swatches">
          {TOKENS.map(([t, use]) => (
            <span key={t} className="swatch"><i style={{ background: `var(--${t})` }} /><span><b>--{t}</b><br /><span className="muted">{use}</span></span></span>
          ))}
        </div>
      </section>

      <section className="panel grid">
        <h3>Tipografia (§3)</h3>
        <h1 style={{ margin: 0 }}>Título de página em Cinzel</h1>
        <h2 style={{ margin: 0 }}>Subtítulo em Barlow 600</h2>
        <p style={{ margin: 0 }}>Texto em Barlow 400, 15 px. Termos do Dota em inglês: early, mid, late, push, farm.</p>
        <span className="stat">1.250 <span className="small muted">números em Barlow Semi Condensed</span></span>
      </section>

      <section className="panel grid">
        <h3>Ícones (§5)</h3>
        <div className="row small">
          {["str", "agi", "int", "uni"].map((a) => <span key={a} className="row"><AttrGlyph attr={a} size={20} />{a}</span>)}
          {[1, 2, 3, 4, 5].map((p) => <PosGlyph key={p} pos={p} size={20} />)}
          {ICONS.map((id) => <span key={id} className="row"><Glyph id={id} size={20} />{id}</span>)}
        </div>
      </section>

      <section className="panel grid">
        <h3>Botões, moedas, contadores e selos (§7)</h3>
        <div className="row">
          <button className="primary">Desafiar</button>
          <button>Secundário</button>
          <button className="ghost">Fantasma</button>
          <button className="danger">Desmontar</button>
          <button className="primary" disabled>Desabilitado</button>
        </div>
        <div className="row">
          <Coin kind="points" value={1250} /> <Coin kind="fragments" value={84} />
          <DayCounter label="Partidas cheias" value={3} cap={10} hint="exemplo" />
          <DayCounter label="Baú grátis" value={1} cap={1} doneText="aberto" />
          <span className="tag">no deck</span> <span className="tag warn">atenção</span>
          <span className="tag ok">vitória</span> <span className="tag bad">derrota</span>
          <span className="seal"><Glyph id="crown-plus" size={16} /> Dotinha+</span>
        </div>
        <div className="error"><Glyph id="alert" size={16} /> Faltam 12 Fragmentos. Desmonte cartas repetidas na Coleção.</div>
      </section>

      <section className="panel grid">
        <h3>Abas, modal, toast e seletor de carta (§7)</h3>
        <Tabs label="Oficina" value={tab} onChange={setTab}
          tabs={[{ id: "forja", label: "Forja", count: "1/1" }, { id: "fusao", label: "Fusão" }, { id: "reparo", label: "Reparo" }, { id: "treino", label: "Treino", count: "0/300" }]} />
        <p className="small muted" style={{ margin: 0 }}>Aba ativa: {tab}. Setas ← → trocam de aba.</p>
        <div className="row">
          <button className="danger" onClick={async () => {
            const ok = await confirm({ title: "Desmontar cartas", body: <p>7 cartas → <b>+84 Fragmentos</b></p>,
              confirmLabel: "Desmontar 7", danger: true, irreversible: true });
            notify(ok ? "Confirmado (exemplo, nada mudou)" : "Cancelado");
          }}>Abrir modal de confirmação</button>
          <button onClick={() => notify("+4 Fragmentos (exemplo)")}>Toast de sucesso</button>
          <button onClick={() => notify("Faltam 12 Fragmentos (exemplo)", "error")}>Toast de erro</button>
          <button onClick={() => setPicker(true)}>Abrir seletor de carta</button>
          {picked && <span className="small">escolhida: <b>{cat.hero[picked.card_id]?.name}</b> ({RARITY_LABEL[picked.rarity]})</span>}
        </div>
        <CardPicker open={picker} onClose={() => setPicker(false)} cat={cat} cards={pool} onPick={setPicked}
          title="Escolher herói (exemplo)" reason={(c) => `apto para Pos ${cat.hero[c.card_id]?.positions.join(", ")}`} />
      </section>

      <section className="panel grid">
        <h3>Holofote e balão de guia (§7, PLAN-DOTA86-010)</h3>
        <p className="small muted" style={{ margin: 0 }}>
          O tutorial escurece a tela, recorta o alvo marcado com <code>data-guide</code> e explica num balão. Passos de
          leitura avançam com Próximo; passos de ação esperam o clique no destaque. Esc ou Sair fecham.
        </p>
        <div className="row" style={{ alignItems: "flex-start", gap: 24 }}>
          <BalloonSample title="Montar o primeiro time" count="5/7" figure="phases"
            text="Poder soma as 5 lanes nas três fases. É o número que você compara com o do bot antes de desafiar." />
          <div className="grid" style={{ gap: 10 }}>
            <span className="tag" data-guide="biblia.guide-a">Alvo de leitura</span>
            <button type="button" data-guide="biblia.guide-b" onClick={() => notify("Clique recebido (exemplo)")}>Alvo de ação</button>
            <button type="button" className="primary" onClick={() => ctx.guide.start("demo")}>Testar o holofote</button>
          </div>
        </div>
      </section>

      <section className="panel grid">
        <h3>Título da conta e cartão de conquista (§7 r6, PLAN-DOTA86-013)</h3>
        <div className="row" style={{ gap: 10, flexWrap: "wrap" }}>
          {RARITIES.map((r) => <TitleTag key={r} title={{ text: `Título ${RARITY_LABEL[r]}`, rarity: r }} />)}
          {RARITIES.map((r) => <TitleTag key={`s-${r}`} small title={{ text: RARITY_LABEL[r], rarity: r }} />)}
        </div>
        <div className="ach-grid">
          <article className="ach r-common done">
            <div className="ach-head">
              <Glyph id="throne" size={18} /><b>Pronto para o Competitivo</b>
              <span className="ach-state ok"><Glyph id="shield-ok" size={12} /> Desbloqueada</span>
            </div>
            <span className="small">Ter um deck completo e vencer o Campeonato Regional. Destrava o Competitivo.</span>
            <div className="ach-foot"><span className="small muted">Título: <TitleTag small title={{ text: "Desafiante", rarity: "common" }} /></span></div>
          </article>
          <article className="ach r-epic locked">
            <div className="ach-head">
              <Glyph id="lock" size={18} /><b>Forja diária</b><span className="ach-state">Bloqueada</span>
            </div>
            <span className="small">Forjar em 30 dias diferentes.</span>
            <div className="ach-bar" role="progressbar" aria-valuemin={0} aria-valuemax={30} aria-valuenow={12} aria-label="Progresso (exemplo)">
              <span style={{ width: "40%" }} />
            </div>
            <span className="small muted">12/30</span>
            <div className="ach-foot"><span className="small muted">Título: <TitleTag small title={{ text: "Mestre da Forja", rarity: "epic" }} /></span></div>
          </article>
          <article className="ach r-legendary locked">
            <div className="ach-head"><Glyph id="lock" size={18} /><b>???</b><span className="ach-state">Bloqueada</span></div>
            <span className="small">Conquista secreta.</span>
            <div className="ach-foot"><span className="small muted">Título secreto · {RARITY_LABEL.legendary}</span></div>
          </article>
        </div>
      </section>

      <section className="panel grid">
        <h3>Lateral do Guia e painel de trava (§7 r7)</h3>
        <p className="small muted" style={{ margin: 0 }}>
          A lateral do Guia abre pelo botão Guia do topo (teste aqui). O painel de trava aparece nas páginas trancadas por
          conquista; o exemplo abaixo usa dados fictícios.
        </p>
        <div className="row"><button type="button" className="guide-toggle" onClick={() => ctx.openGuide?.()}>Abrir a lateral do Guia</button></div>
        <LockPanel ctx={ctx} page="Modo Carreira" lock={{ name: "Primeiro deck", condition: "Salvar o seu primeiro deck. Destrava o Modo Carreira.",
          title: "Estrategista", title_rarity: "common", done: 1, total: 2,
          steps: [{ label: "Abrir os baús do pacote inicial", value: 5, target: 5, done: true },
                  { label: "Montar e salvar um deck (pro-player e herói nas 5 lanes)", done: false }] }} />
      </section>

      <section className="panel grid cols-2">
        <div>
          <h3>Estado vazio</h3>
          <EmptyState icon="swords" text="Você ainda não tem deck." action={{ label: "Montar meu primeiro time", onClick: () => notify("exemplo") }} />
        </div>
        <div>
          <h3>Esqueleto</h3>
          <Skeleton lines={4} />
        </div>
      </section>
    </>
  );
}

// Componentes da Loja e da abertura (bíblia §7, r11), com as classes reais e dados fictícios.
function ShopParts() {
  const [q, setQ] = useState(2);
  return (
    <div className="grid shop">
      <section className="panel grid vitrine main-chest">
        <h3>Vitrine de produto · 7 cartas · 100 Pontos</h3>
        <div className="qty" role="group" aria-label="Seletor de quantidade (exemplo)">
          {[1, 2, 3, 4, 5, 6, 7, 8].map((n) => (
            <button key={n} type="button" className={n === q ? "on" : ""} aria-pressed={n === q} disabled={n > 4} onClick={() => setQ(n)}>{n}</button>
          ))}
        </div>
        <p className="small muted why-line">5 a 8: Dotinha+</p>
        <div className="row buy-row">
          <button type="button" className="primary buy"><Glyph id="coin" size={18} /> Comprar {q} · {q * 100} Pontos</button>
        </div>
      </section>
      <section className="panel grid">
        <h3>Aviso de esgotado</h3>
        <div className="soldout">
          <Glyph id="alert" size={18} />
          <div><b>Os baús de hoje já foram comprados</b><p>Volta às 00:00.</p></div>
        </div>
      </section>
      <section className="panel grid">
        <h3>Barra de ação da abertura</h3>
        <div className="opening-bar">
          <button type="button" className="primary opening-main">Próximo baú · 2 de 5</button>
          <button type="button" className="ghost opening-side">Abrir todos</button>
        </div>
      </section>
    </div>
  );
}

// Arte própria (PLAN-DOTA86-022 A2): abertura do baú ao vivo e as variantes aprovadas para teste, lado a lado (Q2).
function OwnArt() {
  const [rarity, setRarity] = useState("common");
  const [key, setKey] = useState(0);
  const pairs = [["Pacote", OWN.pack, 120], ["Moeda", OWN.coin, 96], ["Cristal", OWN.crystal, 96], ["Canto de moldura", OWN.corner, 96]];
  return (
    <section className="panel grid">
      <h3>Arte própria · abertura do baú (estilo v1)</h3>
      <p className="small muted" style={{ margin: 0 }}>
        O baú treme fechado, entreabre e recebe a luz a 25 quadros por segundo. Ele termina de abrir aos cinco segundos.
        A amostra permite testar a cor da luz por raridade. Com movimento reduzido, o baú aparece aberto.
      </p>
      <div className="row">
        <label className="small" htmlFor="own-rarity">Maior raridade</label>
        <select id="own-rarity" value={rarity} onChange={(e) => { setRarity(e.target.value); setKey((k) => k + 1); }}>
          {RARITIES.map((r) => <option key={r} value={r}>{RARITY_LABEL[r]}</option>)}
        </select>
        <button type="button" onClick={() => setKey((k) => k + 1)}>Tocar a abertura</button>
      </div>
      <ChestOpening rarity={rarity} replayKey={key} size={240} />
      <div className="row" style={{ alignItems: "flex-end", gap: 24 }}>
        {pairs.map(([label, set, size]) => Object.entries(set).map(([id, name]) => (
          <figure key={`${label}-${id}`} style={{ margin: 0 }}>
            <img className="own-img" style={{ "--own-size": `${size}px` }} {...ownSet(name)} alt={`${label}: variante ${id}`} />
            <figcaption className="small muted">{label} · {id}</figcaption>
          </figure>
        )))}
      </div>
      <div className="grid cols-2">
        {Object.entries(OWN.scene).map(([id, name]) => (
          <figure key={id} style={{ margin: 0 }}>
            <div className="own-scene" role="img" aria-label={`Cenário ${id}`} style={{ backgroundImage: `url(${ownUrl(name)})` }} />
            <figcaption className="small muted">Cenário · {id}</figcaption>
          </figure>
        ))}
      </div>
    </section>
  );
}

export default function Bible({ ctx }) {
  const { cat } = ctx;
  const ex = samples(cat);
  const defOf = { hero: ex.hero, pro: ex.pro, item: ex.item, team: ex.team };
  return (
    <div className="grid">
      <h1>Bíblia visual · guia vivo</h1>
      <p className="muted small">
        Rota interna. Mostra os tokens, os componentes padrão (§7) e a carta em todos os tipos, raridades e
        tamanhos, com números reais do catálogo (VISUAL-DOTA86-001, SPEC-DOTA86-009 fase 1 e SPEC-DOTA86-010). Os estados de exemplo (nível, durabilidade, selos) são fictícios.
      </p>

      <Foundation ctx={ctx} />
      <OwnArt />
      <ShopParts />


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
