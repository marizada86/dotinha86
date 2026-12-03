import { useEffect, useMemo, useRef, useState } from "react";
import { api, cardInfo, levelCap } from "../api.js";
import { fusionGroups } from "../album.js";
import { Glyph } from "../Icons.jsx";
import { Skeleton, Tabs } from "../ui.jsx";
import HelpLink from "../guide/HelpLink.jsx";
import { OWN, ownSet } from "../ownArt.js";
import Bench from "./workshop/Bench.jsx";
import Forge from "./workshop/Forge.jsx";
import Fusion, { next } from "./workshop/Fusion.jsx";
import Repair from "./workshop/Repair.jsx";
import Training from "./workshop/Training.jsx";
import { deckPlaces, isWorn, summary } from "./workshop/plan.js";
import "./workshop/workshop.css";

// Oficina (Fragmentos), antiga Loja de combate (PLAN-DOTA86-008 §2.5, SPEC-DOTA86-009 fase 5): abas Forja · Fusão ·
// Reparo · Treino · Bancada, cada uma em pages/workshop/. PLAN-DOTA86-031 B-002: sem aba no endereço, abre na primeira
// com algo a fazer; os contadores contam só o que pede ação; carta de deck vem primeiro.
const TABS = ["forja", "fusao", "reparo", "treino", "bancada"];
const LABEL = { forja: "Forja", fusao: "Fusão", reparo: "Reparo", treino: "Treino", bancada: "Bancada" };
// Trava contra clique repetido (PLAN-DOTA86-031 X1): tempo mínimo entre duas ações, mesmo com a API rápida.
const ACTION_GAP_MS = 600;
// aba pedida no endereço ("#/combate?reparo"), ou null
const tabInHash = () => {
  const [route, tab] = window.location.hash.replace(/^#\/?/, "").split("?");
  return route === "combate" && TABS.includes(tab) ? tab : null;
};

export default function CombatShop({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const [tab, setTab] = useState(tabInHash);
  const busy = useRef(false);
  const [working, setWorking] = useState(false);          // à vista: há um pedido no ar
  const [data, setData] = useState(null);                  // { cards, forge, decks }
  const [error, setError] = useState("");

  const stateOf = ({ cards, forge }) => summary({
    cards, forge, pairs: fusionGroups(cards), fragments: me.fragments,
    fuseCost: (c) => me.prices.fusion[next(c.rarity)],
    capOf: (c) => levelCap(c.rarity, cardInfo(cat, c).required, cat.rules),
    daily: me.prices.daily_training_xp, perFragment: me.prices.training_xp_per_fragment,
  });
  const load = async () => {
    const [cards, forge, decks] = await Promise.all([api("collection"), api("combat/forge"), api("decks")]);
    const fresh = { cards, forge, decks };
    setData(fresh);
    return fresh;
  };
  useEffect(() => {
    // a abertura é escolhida uma vez: depois de uma ação a tela não troca de aba sozinha
    load().then((d) => setTab((t) => t ?? stateOf(d).tab), (e) => setError(e.message));
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  // um link para outra aba com a Oficina já aberta (X3)
  useEffect(() => {
    const on = () => { const t = tabInHash(); if (t) setTab(t); };
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  // Toda ação que gasta passa por aqui: enquanto uma está no ar, o segundo clique é ignorado (X1).
  const run = async (fn, msg) => {
    if (busy.current) return;
    busy.current = true;
    setWorking(true);
    const gap = new Promise((done) => setTimeout(done, ACTION_GAP_MS));
    setError("");
    try { await fn(); notify(msg); await load(); await refresh(); } catch (e) { setError(e.message); }
    await gap;
    busy.current = false;
    setWorking(false);
  };

  const cards = data?.cards;
  // grupos fundíveis: mesma carta e raridade, fora de deck, não forjada, não travada, não Lendária (album.fusionGroups)
  const pairs = useMemo(() => fusionGroups(cards), [cards]);
  const places = useMemo(() => deckPlaces(data?.decks, cards), [data]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!data || !tab) return <div className="grid"><h1>Oficina</h1>{error ? <div className="error">{error}</div> : <Skeleton lines={6} />}</div>;

  const { forge } = data;
  const worn = cards.filter(isWorn);
  const pros = cards.filter((c) => c.kind === "pro");
  const now = stateOf(data);
  const counts = { forja: now.forges, fusao: now.pairs, reparo: now.deckWorn, treino: now.trainable };
  const shared = { ctx, run, places };

  return (
    <div className="grid">
      <div className="wk-head">
        <div className="row page-head"><img className="own-img head-art" {...ownSet(OWN.crystal.prism)} alt="" aria-hidden="true" draggable={false} /><h1 style={{ margin: 0 }}>Oficina</h1><HelpLink ctx={ctx} place="combate" /></div>
        <button type="button" className="ghost" onClick={() => ctx.openManual("moedas")}>Como se ganham Fragmentos →</button>
      </div>
      {error && <div className="error work-error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      <div className="wk-tabs">
        <Tabs label="Oficina" guide="combate.tabs" value={tab} onChange={(v) => { setTab(v); window.history.replaceState(null, "", `#/combate?${v}`); }}
          tabs={TABS.map((id) => ({ id, label: LABEL[id], count: counts[id] || undefined }))} />
      </div>
      <div className={`grid ${working ? "wk-busy" : ""}`} aria-busy={working || undefined}>
        {tab === "forja" && <Forge {...shared} cards={cards} forge={forge} left={forge.cap - forge.today} />}
        {tab === "fusao" && <Fusion {...shared} pairs={pairs} />}
        {tab === "reparo" && <Repair {...shared} cards={cards} worn={worn} forge={forge} />}
        {tab === "treino" && <Training {...shared} pros={pros} decks={data.decks} />}
        {tab === "bancada" && <Bench ctx={ctx} run={run} />}
      </div>
    </div>
  );
}
