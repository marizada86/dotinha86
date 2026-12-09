import { api } from "../api.js";
import { useEffect, useMemo, useRef, useState } from "react";
import { artFor } from "../art.js";
import { Glyph, PosGlyph } from "../Icons.jsx";
import MatchOutcome, { outcomeTone } from "../MatchOutcome.jsx";
import { useGuide } from "../guide/Guide.jsx";
import BattleMap, { CreepLegend } from "./BattleMap.jsx";
import FarmCell from "./FarmCell.jsx";
import MatchStats from "./MatchStats.jsx";
import { fightFeed, goldDeltas, slotVar, streaks } from "./heroState.js";
import { IN_LANE, LANE_NAME, PHASE_NAME, buildBeats, farmFor, fmt, frame, heroName, highlights, inventory, levels, outcome, pastEntries, reviewBeat, score, verdict, shortBeats, winChance } from "./timeline.js";
import "./battle.css";

// Batalha ao vivo (SPEC-DOTA86-023): toca o replay versão 2 no minimapa e, no fim, mostra o resultado e a lista
// de confrontos. Usada dentro da janela (BattleOverlay) e, solta na página, para rever pelo histórico.
const TICK_MS = 60;
const SHOP_TITLE = { inicial: "Loja inicial", "fim do early": "Fim do early: farm e loja", late: "Fim do mid: chegam os itens completos" };
const other = (s) => (s === "A" ? "B" : "A");

// Chance estimada de vitória (B-017): vem pronta do motor em cada confronto e loja. Sem ela (replay antigo), a barra
// volta a mostrar só a vantagem em dano de estruturas, com o aviso.
function Advantage({ view }) {
  const chance = winChance(view.win);
  if (!chance) {
    const bar = view.bar;
    const w = Math.abs(bar) / 2;
    const text = bar === 0 ? "equilibrado" : `${bar > 0 ? "Você" : "Adversário"} na frente: ${fmt(Math.abs(bar), 0)} de 100`;
    return (
      <div className="bt-adv">
        <div className="bt-adv-track" role="img" aria-label={`Vantagem em dano de estruturas: ${text}`}>
          <i className={bar >= 0 ? "you" : "them"} style={{ left: bar >= 0 ? "50%" : `${50 - w}%`, width: `${w}%` }} />
          <b />
        </div>
        <span className="small muted">Vantagem em dano de estruturas: {text} · chance de vitória indisponível neste replay</span>
      </div>
    );
  }
  const title = view.final ? "Resultado" : "Chance estimada de vitória";
  const text = `${title}: Você ${chance.you}%, Adversário ${chance.them}%`;
  return (
    <div className="bt-adv bt-win" data-final={view.final || undefined}>
      <div className="bt-adv-track" role="img" aria-label={text}>
        <i className="you" style={{ left: 0, width: `${chance.you}%` }} />
        <i className="them" style={{ left: `${chance.you}%`, width: `${chance.them}%` }} />
        <b />
      </div>
      <span className="bt-win-text small" aria-hidden="true">
        <b className="ok">Você {chance.you}%</b>
        <span className="muted">{title}</span>
        <b className="bad">{chance.them}% Adversário</b>
      </span>
    </div>
  );
}

function Flame({ n }) {
  return n >= 3 ? <span className="bt-flame" title={`${n} abates seguidos`}><Glyph id="swords" size={11} />{n}<span className="sr-only"> abates seguidos</span></span> : null;
}

function Team({ replay, side, name, fighting, dead, farm, ranks, frags, deltas, run }) {
  return (
    <div className={`bt-team ${side === "A" ? "you" : "them"}`}>
      <b><Glyph id={side === "A" ? "shield-ok" : "shield-broken"} size={14} /> {name}</b>
      <ul>
        {replay.heroes[side].map((h) => {
          const down = dead.has(h.pos);
          const inFight = fighting.has(h.pos);
          return (
            <li key={h.pos} className={`${inFight ? "in" : ""} ${down ? "down" : ""}`} style={{ "--slot": slotVar(h.pos) }}>
              <PosGlyph pos={h.pos} size={13} /> <span className="bt-hname">{h.hero}</span>
              {frags && <span className="bt-kda" title={`${h.hero}: abates, mortes e assistências`}>{frags[`${side}${h.pos}`].k}/{frags[`${side}${h.pos}`].d}/{frags[`${side}${h.pos}`].a}</span>}
              <Flame n={run?.[`${side}${h.pos}`] ?? 0} />
              {farm !== undefined && (
                <FarmCell lh={farm?.lh[side][h.pos - 1] ?? 0} worth={farm?.gold[side][h.pos - 1] ?? 0} cash={farm?.cash?.[side][h.pos - 1]}
                  deltas={deltas?.[`${side}${h.pos}`]}
                  level={ranks?.[`${side}${h.pos}`]} farming={!down && Object.values(farm?.lanes ?? {}).some((l) => l[side].farmer === h.pos)} />
              )}
              {down && <span className="sr-only"> (morto)</span>}
              {inFight && <span className="sr-only"> (nesta luta)</span>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

// retrato pequeno; o nome vai no texto alternativo e na dica do mouse
function Icon({ side, name, image, pos, rarity }) {
  return (
    <span className={`bt-icon ${side === "A" ? "you" : side === "B" ? "them" : ""}${rarity ? ` rar-frame rar-${rarity}` : ""}`} title={name}>
      {image ? <img src={image} alt={name} width="24" height="24" />
        : <>{pos ? <PosGlyph pos={pos} size={14} /> : <i aria-hidden="true">{name.slice(0, 2)}</i>}<span className="sr-only">{name}</span></>}
    </span>
  );
}

const heroIcon = (replay, side, pos, heroImage) =>
  <Icon key={`${side}${pos}`} side={side} pos={pos} name={heroName(replay, side, pos)} image={heroImage?.(side, pos)}
    rarity={side === "A" ? replay.heroes.A.find((h) => h.pos === pos)?.rarity : undefined} />;

const tone = (side) => (side === "A" ? "you" : side === "B" ? "them" : "");

// Inventário como no Dota: seis espaços, três em cima e três embaixo. Com mais de seis, ficam os últimos comprados.
const SLOTS = 6;

function Inventory({ hero, bag, itemImage, onItem, rarities }) {
  const hidden = Math.max(0, bag.items.length - SLOTS);
  const shown = bag.items.slice(-SLOTS);
  const firstNew = shown.length - bag.fresh;
  return (
    <span className="bt-bag" role="group" aria-label={`Itens de ${hero}`}>
      {bag.items.length === 0 && <span className="sr-only">Sem itens</span>}
      {Array.from({ length: SLOTS }, (_, i) => {
        const name = shown[i];
        if (!name) return <span key={i} className="bt-void" aria-hidden="true" />;
        const label = `${hero}: ${name}${i >= firstNew ? " (novo)" : ""}`;
        const show = () => onItem(`${hero}: ${name}`);
        return (
          <button key={i} type="button" className={`bt-itembtn ${i >= firstNew ? "new" : ""}${rarities?.[name] ? ` rar-frame rar-${rarities[name]}` : ""}`} title={name} aria-label={label}
            onClick={show} onFocus={show} onMouseEnter={show}>
            {itemImage?.(name) ? <img src={itemImage(name)} alt="" /> : <i aria-hidden="true">{name.slice(0, 2)}</i>}
          </button>
        );
      })}
      {hidden > 0 && <span className="sr-only">e mais {hidden}: {bag.items.slice(0, hidden).join(", ")}</span>}
    </span>
  );
}

// metade da direita: os dois times com itens e frags, cada herói sempre no mesmo lugar
function TeamItems({ replay, side, fighting, dead, bags, frags, ranks, heroImage, itemImage, onItem }) {
  return (
    <ul className={`bt-half ${tone(side)}`} aria-label={side === "A" ? "Seus heróis, frags e itens" : "Heróis, frags e itens do adversário"}>
      {replay.heroes[side].map((h) => {
        const inFight = fighting.has(h.pos);
        const down = dead.has(h.pos);
        const { k, d, a } = frags[`${side}${h.pos}`];
        return (
          <li key={h.pos} className={`bt-row5 ${fighting.size && !inFight ? "out" : ""}`} style={{ "--slot": slotVar(h.pos) }}>
            <span className="bt-who">
              <span className={`bt-hero ${inFight ? "in" : ""} ${down ? "down" : ""}`}>
                {heroIcon(replay, side, h.pos, heroImage)}
                {down && <span className="sr-only"> (morto)</span>}
                {inFight && <span className="sr-only"> (nesta luta)</span>}
              </span>
              <span className="bt-kd" title={`${h.hero}: ${k} abates, ${d} mortes, ${a} assistências`}>
                <b>{k}</b>/{d}/{a}<span className="sr-only"> (abates, mortes e assistências)</span>
              </span>
              {ranks && <span className="bt-lvl" title={`${h.hero}: nível ${ranks[`${side}${h.pos}`]}`}>nv {ranks[`${side}${h.pos}`]}</span>}
            </span>
            <Inventory hero={h.hero} bag={bags[`${side}${h.pos}`]} itemImage={itemImage} onItem={onItem} rarities={side === "A" ? h.items : undefined} />
          </li>
        );
      })}
    </ul>
  );
}

// metade da esquerda: o resultado de cada combate, o mais recente em cima
// Abates da luta, na ordem, com os anúncios de sequência logo abaixo do abate que os causou
function KillFeed({ replay, fight, shown }) {
  const rows = fightFeed(replay, fight, shown);
  if (!rows.length) return null;
  return (
    <ol className="bt-feed" aria-label="Abates da luta">
      {rows.map((r, i) => r.type === "kill" ? (
        <li key={i} className={`bt-kill ${tone(r.side)}`}>
          <b style={{ color: r.killerPos ? slotVar(r.killerPos) : undefined }}>{r.killerPos ? heroName(replay, r.side, r.killerPos) : "Torre"}</b>
          {" derruba "}
          <b style={{ color: slotVar(r.victimPos) }}>{heroName(replay, r.side === "A" ? "B" : "A", r.victimPos)}</b>
          {r.gold ? <span className="muted"> · +{r.gold} de ouro</span> : null}
        </li>
      ) : (
        <li key={i} className={`bt-say ${r.kind}`} style={{ "--slot": slotVar(r.pos) }}>
          <Glyph id="swords" size={11} /> <b>{heroName(replay, r.side, r.pos)}</b> {r.text}{r.n ? ` · ${r.n}` : ""}
        </li>
      ))}
    </ol>
  );
}

function FightCard({ replay, fight, live, heroImage, shown }) {
  const o = live ? null : outcome(fight);
  const hero = (side, pos) => heroIcon(replay, side, pos, heroImage);
  return (
    <li className={`bt-card ${tone(o?.side)} ${live ? "live" : ""}`}>
      <span className="bt-card-head">{Math.round(fight.t)} min · {LANE_NAME[fight.lane]}</span>
      <span className="bt-icons">{fight.a.map((p) => hero("A", p))}<Glyph id="swords" size={11} />{fight.b.map((p) => hero("B", p))}</span>
      <b>{live ? "Luta em andamento…" : o.side === "A" ? "Você venceu" : o.side === "B" ? "Adversário venceu" : "Ninguém venceu"}</b>
      {o && <span className="muted">{o.detail}</span>}
      <KillFeed replay={replay} fight={fight} shown={live ? shown : undefined} />
      {o && highlights(replay, fight).map((x) => <span key={x.text} className={`bt-note ${tone(x.side)}`}>{x.text}</span>)}
    </li>
  );
}

function Now({ replay, beat, view, past, bags, frags, heroImage, itemImage }) {
  const ranks = levels(replay, beat);
  const [tip, setTip] = useState("");
  let title = "O confronto";
  if (beat.kind === "shop") title = replay.buys ? "Compras na saída" : SHOP_TITLE[beat.shop] ?? "Loja";
  if (beat.kind === "end") title = "O trono caiu";
  if (beat.kind === "fight") {
    const f = view.fights[0];
    title = beat.early ? "Rota contra rota" : `Luta ${f.a.length}x${f.b.length} ${IN_LANE[f.lane]}`;
  }
  useEffect(() => setTip(""), [title]);
  const fighting = (key) => new Set(view.fights.flatMap((f) => f[key]));
  const done = past.filter((e) => e.kind === "fight");
  return (
    <section className="bt-now" data-guide="replay.log" aria-label="Log de combate">
      <h3 aria-live="polite">{tip || title}</h3>
      <div className="bt-field">
        <ol className="bt-results" tabIndex={0} aria-label="Resultados dos combates">
          {beat.kind === "end" && <li className="bt-verdict">{replay.winner === "A" ? "Você derrubou o trono do adversário." : "O seu trono caiu."}</li>}
          {view.fights.map((f) => <FightCard key={f.seq} replay={replay} fight={f} live={!view.applied} shown={view.kills} heroImage={heroImage} />)}
          {done.map((e) => <FightCard key={e.fight.seq} replay={replay} fight={e.fight} heroImage={heroImage} />)}
          {!view.fights.length && !done.length && <li className="muted">Os resultados aparecem depois do primeiro combate.</li>}
        </ol>
        <div className="bt-items">
          {[["A", "a"], ["B", "b"]].map(([side, key]) => (
            <TeamItems key={side} replay={replay} side={side} fighting={fighting(key)} dead={view.dead[side]} bags={bags}
              frags={frags} ranks={ranks} heroImage={heroImage} itemImage={itemImage} onItem={setTip} />
          ))}
        </div>
      </div>
    </section>
  );
}

const TABS = [["now", "Combate"], ["teams", "Times"]];

function BeatPanel({ replay, beat, view, past, bags, opponent, heroImage, itemImage }) {
  const [tab, setTab] = useState("now");          // só no celular; a aba nunca muda sozinha
  const fighting = (key) => new Set(view.fights.flatMap((f) => f[key]));
  const farm = farmFor(replay, beat, view);                   // undefined: replay sem farm; null: ainda sem confronto
  const ranks = levels(replay, beat);
  const frags = score(replay, beat, view);
  const deltas = goldDeltas(replay, beat, view);
  const { streak } = streaks(replay, beat, view);
  return (
    <div className="bt-side" data-tab={tab}>
      <div className="bt-tabs" role="group" aria-label="O que ver">
        {TABS.map(([id, label]) => (
          <button key={id} type="button" className={`small ${tab === id ? "on" : ""}`} aria-pressed={tab === id} onClick={() => setTab(id)}>{label}</button>
        ))}
      </div>
      <div className="bt-teams">
        <Team replay={replay} side="A" name="Você" fighting={fighting("a")} dead={view.dead.A} farm={farm} ranks={ranks} frags={frags} deltas={deltas} run={streak} />
        <Team replay={replay} side="B" name={opponent} fighting={fighting("b")} dead={view.dead.B} farm={farm} ranks={ranks} frags={frags} deltas={deltas} run={streak} />
      </div>
      <Now replay={replay} beat={beat} view={view} past={past} bags={bags} frags={frags}
        heroImage={heroImage} itemImage={itemImage} />
    </div>
  );
}

function FightList({ replay, current, onPick }) {
  return (
    <details className="bt-list">
      <summary>Todos os confrontos ({replay.events.length})</summary>
      <ol>
        {replay.events.map((f, i) => {
          const kills = (s) => f.kills.filter((k) => k.side === s).length;
          return (
            <li key={f.seq}>
              <button type="button" className={`bt-row ${current === i ? "on" : ""}`} aria-pressed={current === i} onClick={() => onPick(i)}>
                <span className="muted">{PHASE_NAME[f.phase]} · {Math.round(f.t)} min</span>
                <span>{f.a.length}x{f.b.length} {IN_LANE[f.lane]} · abates {kills("A")} × {kills("B")}</span>
                <span className={f.push ? (f.push.side === "A" ? "ok" : "bad") : "muted"}>{verdict(f)}</span>
              </button>
            </li>
          );
        })}
      </ol>
    </details>
  );
}

export default function BattlePlayer({ match, cat, onFinish, actions, extra, startAtEnd = false, summaryOnly = false, controlRef,
  locked = false, short = false, onWatched, modalResult = false, onCloseAll }) {
  const replay = match.replay;
  const fullBeats = useMemo(() => buildBeats(replay), [replay]);
  const cut = useMemo(() => shortBeats(replay), [replay]);
  const [full, setFull] = useState(!short || startAtEnd);       // a versão curta só vale na 1ª exibição
  const beats = full ? fullBeats : cut;
  const last = beats.length - 1;
  const fullEnd = { i: fullBeats.length - 1, ms: fullBeats[fullBeats.length - 1].ms };
  const [clock, setClock] = useState(() => (startAtEnd ? fullEnd : { i: 0, ms: 0 }));
  const [ask, setAsk] = useState(null);                          // explicação da Melhoria, ao tocar num botão trancado
  const [done, setDone] = useState(startAtEnd);
  const [paused, setPaused] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [look, setLook] = useState(null);          // confronto escolhido na lista, depois do fim
  const [replaying, setReplaying] = useState(false);
  const told = useRef(startAtEnd);
  const result = useRef(null);
  const mapBox = useRef(null);

  // Tutorial da Missão 1 (J2): para no fim da 1ª rodada do early até o balão terminar.
  const guide = useGuide();
  const firstRound = useMemo(() => beats.findIndex((b) => b.kind === "fight"), [beats]);
  const holding = guide?.active === "first-battle" && !startAtEnd;
  const running = (!done || replaying) && !paused;

  useEffect(() => {
    if (!running) return undefined;
    let before = performance.now();
    const timer = setInterval(() => {
      const now = performance.now();
      const delta = document.hidden ? 0 : Math.min(now - before, 250) * speed;      // aba escondida pausa
      before = now;
      if (!delta) return;
      setClock((c) => {
        const ms = c.ms + delta;
        if (ms < beats[c.i].ms) return { i: c.i, ms };
        if (c.i === last || (holding && c.i === firstRound)) return { i: c.i, ms: beats[c.i].ms };
        return { i: c.i + 1, ms: 0 };
      });
    }, TICK_MS);
    return () => clearInterval(timer);
  }, [running, speed, holding, beats, firstRound, last]);

  const [popup, setPopup] = useState(true);             // o resultado abre numa janela por cima da batalha
  const finish = () => {
    setDone(true);
    setPopup(true);
    setReplaying(false);
    setFull(true);
    setClock(fullEnd);
    if (!told.current) { told.current = true; onFinish?.(); }
  };
  useEffect(() => {
    if (clock.i === last && clock.ms >= beats[last].ms && (!done || replaying)) {
      if (!done) onWatched?.();                                   // tocou até o fim sozinha, na 1ª exibição
      finish();
    }
  }, [clock]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (done && !replaying && (modalResult || !startAtEnd)) result.current?.focus({ preventScroll: false }); }, [done, replaying]); // eslint-disable-line react-hooks/exhaustive-deps
  const blocked = locked && !done;                               // rever é sempre livre
  if (controlRef) controlRef.current = { done, skip: finish, blocked };
  const explain = () => {
    setAsk({});
    api("perks").then((list) => setAsk(list.find((x) => x.id === "replay_fast") ?? {})).catch(() => {});
  };

  const again = () => { setLook(null); setPaused(false); setReplaying(true); setClock({ i: 0, ms: 0 }); };
  const pick = (i) => {
    setLook(i);
    setReplaying(false);
    requestAnimationFrame(() => mapBox.current?.scrollIntoView({ block: "nearest" }));
  };

  const beat = look === null ? beats[clock.i] : reviewBeat(look);
  const view = frame(replay, beat, look === null ? clock.ms / beats[clock.i].ms : 1);
  const playing = !done || replaying;
  // revendo um confronto pela lista, a fila vai até ele
  const at = look === null ? clock.i : beats.findIndex((x) => x.fights?.includes(look));
  const past = pastEntries(replay, beats, at);
  const bags = inventory(replay, beats, at);
  const items = useMemo(() => new Map(Object.entries(cat?.item ?? {}).map(([id, def]) => [def.name, id])), [cat]);
  const itemImage = cat && ((name) => (items.has(name) ? artFor(cat, { kind: "item", card_id: items.get(name) }).image?.src : null));
  // pelo histórico (summaryOnly) a tela abre no resumo; o mapa só aparece se o jogador pedir
  const showMap = !summaryOnly || replaying || look !== null;
  const heroImage = cat && ((side, pos) => {
    const hero = replay.heroes[side].find((h) => h.pos === pos);
    return hero ? artFor(cat, { kind: "hero", card_id: hero.id }).image?.src : null;
  });

  return (
    <div className="bt" data-guide-engine="fights">
      <div className="bt-top" data-guide="replay.phase">
        <span className="bt-vs"><b className="ok">Você</b> × <b className="bad">{match.opponent}</b></span>
        <span className="bt-clock">{PHASE_NAME[view.phase]} · {Math.round(view.t)} min</span>
      </div>

      {done && !replaying && (
        <div ref={modalResult ? undefined : result} tabIndex={-1} className="bt-result">
          {!modalResult && <><MatchOutcome match={match} actions={actions} />{extra}</>}
          {modalResult && !popup && <button type="button" className="primary bt-reopen" onClick={() => setPopup(true)}>Ver o resultado</button>}
          <MatchStats replay={replay} opponent={match.opponent} heroImage={heroImage} />
        </div>
      )}

      {showMap && (<>
      <Advantage view={view} />
      <div className="bt-main" ref={mapBox}>
        <div className="bt-mapbox" data-guide="replay.map">
          <BattleMap structures={replay.structures} lanes={replay.lanes} view={view} heroImage={heroImage} farm={farmFor(replay, beat, view)} />
          <CreepLegend lanes={replay.lanes} farm={farmFor(replay, beat, view)} />
        </div>
        <BeatPanel replay={replay} beat={beat} view={view} past={past} bags={bags} opponent={match.opponent} heroImage={heroImage} itemImage={itemImage} />
      </div>
      </>)}

      <div className="bt-controls">
        {playing ? (
          <>
            <button type="button" className="small" onClick={() => setPaused((p) => !p)}>{paused ? "Continuar" : "Pausar"}</button>
            <div className="bt-speed" role="group" aria-label="Velocidade">
              {[1, 2].map((v) => (v === 2 && blocked
                ? <button key={v} type="button" className="small bt-locked" onClick={explain} aria-label="2×, bloqueado: Melhoria Batalha rápida"><Glyph id="lock" size={12} /> 2×</button>
                : <button key={v} type="button" className={`small ${speed === v ? "on" : ""}`} aria-pressed={speed === v} onClick={() => setSpeed(v)}>{v}×</button>
              ))}
            </div>
            <button type="button" className={`small bt-skip ${blocked ? "bt-locked" : ""}`} data-guide="replay.skip" onClick={blocked ? explain : finish}
              aria-label={blocked ? "Ir para o resultado, bloqueado: Melhoria Batalha rápida" : undefined}>
              {blocked && <Glyph id="lock" size={12} />} Ir para o resultado</button>
          </>
        ) : (
          <button type="button" className="small" onClick={again}>{summaryOnly ? "Ver a batalha" : "Ver a batalha de novo"}</button>
        )}
        {!full && <span className="small muted">versão curta</span>}
        <span className="small muted bt-seed">seed {match.seed}</span>
        {blocked && ask && (
          <p className="small bt-ask" role="status">
            <b>Batalha rápida</b>: {ask.need ? <>assista {ask.need.count} batalhas até o fim (você tem {ask.need.have}) e pague {ask.fragments} Fragmentos. </> : "carregando… "}
            <a href="#/combate?bancada">Ver na Bancada</a>
          </p>
        )}
      </div>

      {done && !replaying && <FightList replay={replay} current={look} onPick={pick} />}

      {modalResult && done && !replaying && popup && (
        <div className="bt-pop" role="dialog" aria-modal="true" aria-label="Resultado da partida">
          <div className={`bt-pop-box ${outcomeTone(match)}`} ref={result} tabIndex={-1}>
            {onCloseAll && <button type="button" className="ghost bt-pop-x" aria-label="Fechar a batalha" onClick={onCloseAll}><Glyph id="close" size={18} /></button>}
            <MatchOutcome illustrated match={match} actions={<>{actions}<button type="button" className="ghost small" onClick={() => setPopup(false)}>Ver o resumo</button></>} />
            {extra}
          </div>
        </div>
      )}
    </div>
  );
}
