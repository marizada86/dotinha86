import { useEffect, useRef, useState } from "react";
import { CHEST_TIMELINE, LIGHT_ATLAS, OWN, atlasPosition, ownSet, ownUrl, reducedMotion } from "./ownArt.js";
import "./own-art.css";

// Baú com a sequência aprovada (PLAN-DOTA86-018 §5.1; tempos do MANIFEST da arte própria):
//   0 ms fechado e treme · 280 ms entreaberto · 320 ms luz (atlas, 17 quadros a 25 fps) · 480 ms aberto · 1.000 ms luz sai.
// `rarity` é a MAIOR raridade que saiu: tinge a luz (token, não imagem) e decide os efeitos extras. Movimento reduzido:
// aparece o baú aberto, sem luz nem tremida. `still` mostra direto o baú aberto (pular). Recomeça quando `replayKey` muda. Texto e aria-live ficam com a tela.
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

export default function ChestOpening({ rarity = "common", size = 200, replayKey = 0, still = false, onOpen, onDone }) {
  const [step, setStep] = useState("closed");     // closed | ajar | open
  const [frame, setFrame] = useState(-1);          // -1 = luz apagada
  const cb = useRef({ onOpen, onDone });
  cb.current = { onOpen, onDone };
  const fx = RARITY_FX[rarity] ?? RARITY_FX.common;

  useEffect(() => {
    if (still || reducedMotion()) {                 // `still`: quem pulou a sequência quer o baú já aberto, sem avisos
      setStep("open"); setFrame(-1);
      if (!still) { cb.current.onOpen?.(); cb.current.onDone?.(); }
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
    timers.push(setTimeout(() => { setStep("open"); cb.current.onOpen?.(); }, T.open));
    timers.push(setTimeout(() => cb.current.onDone?.(), T.lightEnd));
    return () => { timers.forEach(clearTimeout); if (tick) clearInterval(tick); };
  }, [replayKey, still]);

  const label = step === "open" ? "Baú aberto" : "Baú abrindo";
  return (
    <div className={`own-chest ${rarity} step-${step}`} style={{ "--own-size": `${size}px` }} role="img" aria-label={label}>
      {step === "closed" && <Fx name={OWN.fx.dust} className="dust" />}
      <img className={`spr closed ${step === "closed" ? "on shake" : ""}`} {...ownSet(OWN.chest.closed)} alt="" draggable={false} />
      <img className={`spr ajar ${step === "ajar" ? "on" : ""}`} {...ownSet(OWN.chest.ajar)} alt="" draggable={false} />
      <img className={`spr open ${step === "open" ? "on" : ""}`} {...ownSet(OWN.chest.open)} alt="" draggable={false} />
      {frame >= 0 && <LightAtlas frame={frame} />}
      {step === "open" && fx.rays && <Fx name={OWN.fx.rays} className="rays" />}
      {step === "open" && <Fx name={OWN.fx[fx.sparks]} className="sparks" />}
    </div>
  );
}
