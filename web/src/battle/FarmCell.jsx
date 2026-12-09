import { useEffect, useRef, useState } from "react";

// E3-b: número que sobe animado (último golpe, ouro) em vez de pular. O valor vem do replay; aqui só se anima a exibição.
export function useTween(target, ms = 600) {
  const [shown, setShown] = useState(target);
  const from = useRef(target);
  useEffect(() => {
    if (shown === target) return undefined;
    const start = performance.now();
    const base = from.current = shown;
    const reduce = typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || ms <= 0) { setShown(target); return undefined; }
    let id = 0;
    const tick = (now) => {
      const k = Math.min(1, (now - start) / ms);
      setShown(Math.round(base + (target - base) * k));
      if (k < 1) id = requestAnimationFrame(tick);
    };
    id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }, [target]);   // eslint-disable-line react-hooks/exhaustive-deps
  return shown;
}

const gold = (n) => (n >= 1000 ? `${(n / 1000).toFixed(1).replace(".", ",")}k` : String(n));

/** Last hits, ouro e nível de um herói. `+N` aparece um instante quando o last hit sobe. */
export default function FarmCell({ lh, worth, level, farming }) {
  const shownLh = useTween(lh);
  const shownGold = useTween(worth, 800);
  const [gain, setGain] = useState(0);
  const prev = useRef(lh);
  useEffect(() => {
    const diff = lh - prev.current;
    prev.current = lh;
    if (diff <= 0) return undefined;
    setGain(diff);
    const id = setTimeout(() => setGain(0), 1400);
    return () => clearTimeout(id);
  }, [lh]);
  return (
    <span className={`bt-farm${farming ? " on" : ""}`} title={`${shownLh} last hits · patrimônio ${shownGold}${level ? ` · nível ${level}` : ""}`}>
      {gain > 0 && <i className="bt-farm-gain">+{gain}</i>}
      <b>{shownLh}</b> LH · {gold(shownGold)}{level ? ` · ${level}` : ""}
    </span>
  );
}
