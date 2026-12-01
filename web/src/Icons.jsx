import sprite from "./icons.svg?raw";
import { ATTR_LABEL } from "./cardStats.js";

// Sprite único de ícones próprios (bíblia §5), injetado uma vez no documento: `<use href="#g-…">` funciona
// igual em desenvolvimento e no build (sem depender de URL de asset).
export function IconSprite() {
  return <div hidden dangerouslySetInnerHTML={{ __html: sprite }} />;
}

// Ícone sempre com texto ao lado ou rótulo acessível.
export function Glyph({ id, label, className = "", size = 16 }) {
  return (
    <svg className={`ico ${className}`} width={size} height={size} viewBox="0 0 20 20"
      role={label ? "img" : undefined} aria-label={label} aria-hidden={label ? undefined : true}>
      {label && <title>{label}</title>}
      <use href={`#g-${id}`} />
    </svg>
  );
}

export function AttrGlyph({ attr, size }) {
  if (!ATTR_LABEL[attr]) return null;
  return <Glyph id={`attr-${attr}`} label={ATTR_LABEL[attr]} className={`attr ${attr}`} size={size} />;
}

// Mini mapa de lanes com 1 a 5 pontos (Pos 1 a Pos 5).
const DOTS = [[6.5, 13.5], [10, 10], [13.5, 6.5], [6.5, 6.5], [13.5, 13.5]];
export function PosGlyph({ pos, size = 16 }) {
  return (
    <svg className="ico pos" width={size} height={size} viewBox="0 0 20 20" role="img" aria-label={`Pos ${pos}`}>
      <title>{`Pos ${pos}`}</title>
      <use href="#g-pos" />
      {DOTS.slice(0, pos).map(([x, y], i) => <rect key={i} x={x - 1.4} y={y - 1.4} width="2.8" height="2.8" fill="currentColor" />)}
    </svg>
  );
}
