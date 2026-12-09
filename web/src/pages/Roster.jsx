import { useEffect, useMemo, useRef, useState } from "react";
import Card from "../Card.jsx";
import { api, cardInfo, levelCap } from "../api.js";
import { fusionGroups } from "../album.js";
import { Glyph } from "../Icons.jsx";
import { EmptyState, Skeleton } from "../ui.jsx";
import { OWN } from "../ownArt.js";
import SponsorshipPanel from "../SponsorshipPanel.jsx";
import { cardRate, pts } from "../sponsorship.js";
import EvolveDialog from "./EvolveDialog.jsx";
import { FILTERS, matchesFilter, partnerFor, rosterOrder } from "./roster.js";
import { FusionResult } from "./workshop/Fusion.jsx";
import GroupTraining from "./workshop/Training.jsx";
import useRun from "./workshop/useRun.js";
import { canTrain } from "./workshop/plan.js";
import "./workshop/workshop.css";
import "./roster.css";

// Elenco (PLAN-DOTA86-066): os pro-players como cartas; tocar na carta a abre, e Evoluir mostra treino e fusão (B-006).
// No topo o Patrocínio (some sozinho quando desligado). Nada aqui decide preço ou limite: isso vem da API.
export default function Roster({ ctx }) {
  const { me, cat, refresh, notify } = ctx;
  const [data, setData] = useState(null);                  // { cards, decks }
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("all");
  const [openId, setOpenId] = useState(null);
  const [made, setMade] = useState(null);                  // resultado da última fusão
  const trigger = useRef(null);
  const load = async () => {
    const [cards, decks] = await Promise.all([api("collection"), api("decks")]);
    setData({ cards, decks });
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const [run, working] = useRun({ notify, refresh, load, setError });

  const pros = useMemo(() => (data?.cards ?? []).filter((c) => c.kind === "pro"), [data]);
  const groups = useMemo(() => fusionGroups(pros), [pros]);
  const trainable = (c) => canTrain(c, levelCap(c.rarity, cardInfo(cat, c).required, cat.rules), me.prices.daily_training_xp, me.prices.training_xp_per_fragment);
  const info = { trainable, groups };
  const shown = rosterOrder(pros, trainable).filter((c) => matchesFilter(c, filter, info));
  const open = pros.find((c) => c.id === openId);
  const close = () => { setOpenId(null); setError(""); trigger.current?.focus(); };
  // depois da fusão a carta de origem não existe mais: o foco vai para a carta nova (ou o primeiro filtro)
  const closeMade = () => {
    const id = made[0].made.id;
    setMade(null);
    setTimeout(() => (document.querySelector(`[data-card="${id}"] .card`) ?? document.querySelector(".roster-bar button"))?.focus(), 0);
  };

  return (
    <div className="grid">
      <h1 style={{ margin: 0 }}>Elenco</h1>
      <SponsorshipPanel ctx={ctx} slim />
      {error && !open && <div className="error work-error" role="alert"><Glyph id="alert" size={16} /> {error}</div>}
      {!data ? !error && <Skeleton lines={6} /> : !pros.length ? (
        <section className="panel"><EmptyState art={OWN.collection.emptyRoster} text="Nenhum pro-player na coleção." /></section>
      ) : (
        <>
          <div className="roster-bar">
            <div className="chips" role="group" aria-label="Filtrar pro-players">
              {FILTERS.map(([id, label]) => (
                <button key={id} type="button" className={`chip ${filter === id ? "on" : ""}`} aria-pressed={filter === id} onClick={() => setFilter(id)}>
                  {label} {pros.filter((c) => matchesFilter(c, id, info)).length}
                </button>
              ))}
            </div>
            <GroupTraining ctx={ctx} run={run} decks={data.decks} pros={pros} />
          </div>
          <p className="small muted roster-hint">Toque numa carta para abrir.</p>
          {!shown.length && <p className="muted">Nenhum pro-player neste filtro.</p>}
          <ul className="cards roster-grid">
            {shown.map((c) => (
              <li key={c.id} data-card={c.id} data-guide="elenco.card">
                <Card cat={cat} card={c} onClick={(e) => { trigger.current = e.currentTarget; setError(""); setOpenId(c.id); }}>
                  {me.sponsorship && <span className="small card-sponsor">Patrocínio: +{pts(cardRate(me.sponsorship.rates, c.kind, c.rarity))}/dia</span>}
                </Card>
              </li>
            ))}
          </ul>
        </>
      )}
      {open && <EvolveDialog ctx={ctx} card={open} partner={partnerFor(open, groups)} run={run} working={working} error={error}
        onClose={close} onFused={(r) => { setOpenId(null); setMade([r]); }} />}
      {made && <FusionResult cat={cat} results={made} onClose={closeMade} />}
    </div>
  );
}
