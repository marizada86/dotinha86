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
      const k = Math.max(0, Math.min(1, (now - start) / ms));
      setShown(Math.round(base + (target - base) * k));
      if (k < 1) id = requestAnimationFrame(tick);
    };
    id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }, [target]);   // eslint-disable-line react-hooks/exhaustive-deps
  return shown;
}

const gold = (n) => (n >= 1000 ? `${(n / 1000).toFixed(1).replace(".", ",")}k` : String(n));

const DELTA_TITLE = { kill: "abate", assist: "assistência", death: "ouro perdido ao morrer", farm: "farm", buy: "compra" };

/** Last hits, ouro e nível de um herói. `cash` é o ouro no bolso; `worth`, o patrimônio (na dica). `deltas` são as variações da batida:
 *  abate, assistência, farm, morte e compra, que sobem ao lado do ouro. */
export default function FarmCell({ lh, worth, cash, level, farming, deltas }) {
  const shownLh = useTween(lh);
  const shownGold = useTween(cash ?? worth, 800);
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
    <span className={`bt-farm${farming ? " on" : ""}`} title={`${shownLh} last hits · ouro ${cash ?? worth} · patrimônio ${worth}${level ? ` · nível ${level}` : ""}`}>
      {gain > 0 && !deltas?.length && <i className="bt-farm-gain">+{gain}</i>}
      {(deltas ?? []).map((d, i) => (
        <i key={d.kind} className={`bt-delta ${d.kind}${d.amount < 0 ? " neg" : ""}`} style={{ right: `${i * 46}px` }} title={DELTA_TITLE[d.kind]}>
          {d.amount > 0 ? "+" : "−"}{Math.abs(d.amount)}<span className="sr-only"> ({DELTA_TITLE[d.kind]})</span>
        </i>
      ))}
      <b>{shownLh}</b> LH · <span className="bt-cash">{gold(shownGold)}</span>{level ? <span className="sr-only"> · nível {level}</span> : null}
    </span>
  );
}
