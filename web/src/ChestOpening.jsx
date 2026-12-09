import { useEffect, useRef, useState } from "react";
import { CHEST_TIMELINE, LIGHT_ATLAS, OWN, atlasPosition, ownSet, ownUrl, reducedMotion } from "./ownArt.js";
import "./own-art.css";

// Sequência em cinco segundos, com os quadros da arte própria. A tela pode mostrar o baú
// já aberto com `still`. O movimento reduzido também omite a sequência.
const RARITY_FX = {
  common: { rays: false, sparks: "sparksCommon" },
  rare: { rays: true, sparks: "sparksCommon" },
  epic: { rays: true, sparks: "sparksBig" },
  legendary: { rays: true, sparks: "sparksBig" },
};

/** Camada de efeito: imagem cinza sobre preto + tinta do token, misturadas em "screen" sobre o baú. */
export function Fx({ name, className = "" }) {
  return (
    <span className={`own-fx ${className}`} aria-hidden="true">
      {/* se falhar, o navegador desenharia o ícone e a borda de imagem quebrada, tingidos */}
      <img {...ownSet(name)} alt="" draggable={false} decoding="async" onError={(e) => { e.currentTarget.style.visibility = "hidden"; }} />
      <i className="tint" />
    </span>
  );
}

function LightAtlas({ frame }) {
  const style = {
    "--atlas-1x": `url(${ownUrl(OWN.fx.light, 1)})`, "--atlas-2x": `url(${ownUrl(OWN.fx.light, 2)})`,
    backgroundSize: `${LIGHT_ATLAS.cols * 100}% ${LIGHT_ATLAS.rows * 100}%`, backgroundPosition: atlasPosition(frame),
  };
  return <span className="own-fx" aria-hidden="true"><span className="atlas" style={style} /><i className="tint" /></span>;
}

function ChestSprite({ pose, theme, active, shake = false }) {
  const badge = Object.hasOwn(OWN.chestThemes, theme) ? OWN.chestThemes[theme] : null;
  return (
    <span className={`spr ${pose}${active ? " on" : ""}${shake ? " shake" : ""}`} data-chest-theme={badge ? theme : undefined} aria-hidden="true">
      <img className="chest-sprite-base" {...ownSet(OWN.chest[pose])} alt="" draggable={false} />
      {badge && <img className="chest-theme-badge" {...ownSet(badge)} alt="" draggable={false} />}
    </span>
  );
}

export function ChestPreview({ theme, size = 84 }) {
  return (
    <span className="own-chest chest-preview" style={{ "--own-size": `${size}px` }} aria-hidden="true">
      <ChestSprite pose="closed" theme={theme} active />
    </span>
  );
}

export default function ChestOpening({ rarity = "common", theme, size = 200, replayKey = 0, still = false, onOpen }) {
  const [step, setStep] = useState(() => still ? "open" : "closed");
  const [frame, setFrame] = useState(-1);          // -1 = luz apagada
  const cb = useRef(onOpen);
  cb.current = onOpen;
  const fx = RARITY_FX[rarity] ?? RARITY_FX.common;

  useEffect(() => {
    if (still || reducedMotion()) {                 // `still`: quem pulou a sequência quer o baú já aberto, sem avisos
      setStep("open"); setFrame(-1);
      if (!still) cb.current?.();
      return undefined;
    }
    setStep("closed"); setFrame(-1);
    const T = CHEST_TIMELINE;
    const timers = [];
    let tick = null;
    timers.push(setTimeout(() => setStep("ajar"), T.ajar));
    timers.push(setTimeout(() => {
      let i = 0;
      setFrame(0);
      tick = setInterval(() => { i += 1; if (i >= LIGHT_ATLAS.frames) { clearInterval(tick); setFrame(-1); } else setFrame(i); }, 1000 / LIGHT_ATLAS.fps);
    }, T.lightStart));
    timers.push(setTimeout(() => { setStep("open"); cb.current?.(); }, T.open));
    return () => { timers.forEach(clearTimeout); if (tick) clearInterval(tick); };
  }, [replayKey, still]);

  const label = step === "open" ? "Baú aberto" : "Baú abrindo";
  return (
    <div className={`own-chest ${rarity} step-${step}`} data-chest-light={theme}
      style={{ "--own-size": `${size}px`, "--chest-ajar": `${CHEST_TIMELINE.ajar}ms` }} role="img" aria-label={label}>
      {step === "closed" && <Fx name={OWN.fx.dust} className="dust chest-soft-fx" />}
      <ChestSprite pose="closed" theme={theme} active={step === "closed"} shake={step === "closed"} />
      <ChestSprite pose="ajar" theme={theme} active={step === "ajar"} />
      <ChestSprite pose="open" theme={theme} active={step === "open"} />
      {frame >= 0 && <LightAtlas frame={frame} />}
      {!still && step === "open" && fx.rays && <Fx name={OWN.fx.rays} className="rays" />}
      {!still && step === "open" && <Fx name={OWN.fx[fx.sparks]} className="sparks" />}
    </div>
  );
}
