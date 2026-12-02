import { useEffect, useRef, useState } from "react";

// Envelope do pacote avulso (PLAN-DOTA86-025 M4): o pacote de figurinhas aparece fechado, rasga no topo e a carta sai.
// Desenho só em CSS (sem imagem nova). Abre sozinho ou ao tocar; "Pular" e movimento reduzido ficam na sobreposição.
const WAIT = 900;       // parado, antes de rasgar sozinho
const TEAR = 520;       // duração do rasgo (igual à animação em opening.css)

export default function PackOpening({ onOpen }) {
  const [tearing, setTearing] = useState(false);
  const done = useRef(onOpen);
  done.current = onOpen;
  useEffect(() => {
    const t = setTimeout(() => setTearing(true), tearing ? 0 : WAIT);
    return () => clearTimeout(t);
  }, [tearing]);
  useEffect(() => {
    if (!tearing) return undefined;
    const t = setTimeout(() => done.current(), TEAR);
    return () => clearTimeout(t);
  }, [tearing]);

  return (
    <button type="button" className={`pack-env ${tearing ? "tearing" : ""}`} onClick={() => setTearing(true)} aria-label="Rasgar o pacote">
      <span className="pack-top" aria-hidden="true" />
      <span className="pack-body" aria-hidden="true">
        <b>DOTA<i>86</i></b>
        <small>Pacote avulso · 1 carta</small>
      </span>
    </button>
  );
}
