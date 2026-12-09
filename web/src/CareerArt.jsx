import { Glyph } from "./Icons.jsx";
import { OWN_DIR, ownSet } from "./ownArt.js";
import "./career-art.css";

const arena = `${OWN_DIR}/carreira/arena-ao-entardecer`;
const emblems = ["amador", "aberta", "regional", "tier", "final"];
// Circuitos atuais da Carreira (fase da rota) → emblema; o número continua valendo para a escada antiga de 5 circuitos.
const PHASE_EMBLEM = { pro_net: "amador", regional: "regional", open: "aberta", closed: "tier", road: "tier", ti: "final" };

export function CareerArt() {
  return (
    <picture className="career-art" aria-hidden="true">
      <source media="(max-width: 700px)" srcSet={`${arena}-celular.webp`} />
      <img src={`${arena}-desktop.webp`} alt="" width={1520} height={720}
        onError={(event) => { event.currentTarget.hidden = true; }} />
    </picture>
  );
}

export function CircuitEmblem({ circuitId, size = 28 }) {
  const emblem = PHASE_EMBLEM[circuitId] ?? emblems[Number(circuitId) - 1];
  return <Glyph id={emblem ? `career-${emblem}` : "throne"} className="circuit-emblem" size={size} />;
}

export function FirstStepArt({ piece }) {
  return <img className="home-first-art" {...ownSet(`carreira/${piece}`)}
    alt="" width={192} height={192} onError={(event) => { event.currentTarget.hidden = true; }} />;
}
