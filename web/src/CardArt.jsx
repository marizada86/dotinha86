import { useId, useState } from "react";
import { artFor, rng } from "./art.js";

// Arte procedural da carta em SVG (bíblia §6.6): gradiente na cor do atributo, pedra entalhada determinística
// pelo id e monograma em Cinzel. Pro: silhueta genérica (nunca foto). Time: brasão geométrico (nunca o logo).
// O viewBox segue a proporção real de cada tamanho (M ≈ 160 × 72, L ≈ 320 × 150), para o monograma e o brasão
// não crescerem junto com a largura.
export default function CardArt({ cat, card, height = 72, width = 160 }) {
  const W = width;
  const art = artFor(cat, card);
  const [failed, setFailed] = useState(null);         // src que falhou: volta para a procedural (K3)
  const img = art.image && art.image.src !== failed ? art.image : null;
  const uid = useId().replace(/:/g, "");
  const H = height;
  const r = rng(art.seed);

  // Pedra entalhada: facetas e sulcos de cinzel, sempre os mesmos para o mesmo id.
  const facets = Array.from({ length: Math.round(5 * W / 160) }, () => {
    const x = r() * W, y = r() * H, s = 14 + r() * 30;
    return `M${x} ${y}l${s} ${s * 0.35}l${-s * 0.2} ${s * 0.6}l${-s * 0.75} ${-s * 0.2}z`;
  });
  const cuts = Array.from({ length: Math.round(4 * W / 160) }, () => {
    const x = r() * W, y = r() * H;
    return `M${x} ${y}l${(r() - 0.5) * 40} ${(r() - 0.5) * 24}l${(r() - 0.5) * 30} ${(r() - 0.5) * 18}`;
  });
  const fontSize = Math.round(H * 0.42);

  return (
    <div className={`art ${img ? `has-img ${img.fit}` : ""}`} style={{ height: H, "--tone": art.tone }}>
      <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs>
          <linearGradient id={`g${uid}`} x1="0" y1="0" x2="0.4" y2="1">
            <stop offset="0" style={{ stopColor: art.tone, stopOpacity: 0.55 }} />
            <stop offset="1" style={{ stopColor: "var(--pedra-900)", stopOpacity: 1 }} />
          </linearGradient>
        </defs>
        <rect width={W} height={H} fill={`url(#g${uid})`} />
        {facets.map((d, i) => <path key={i} d={d} style={{ fill: "var(--texto)", opacity: 0.05 }} />)}
        {cuts.map((d, i) => (
          <path key={i} d={d} fill="none" style={{ stroke: "var(--pedra-950)", opacity: 0.55 }} strokeWidth="1.25" />
        ))}
        {art.motif === "silhouette" && <Silhouette W={W} H={H} />}
        {art.motif === "crest" && <Crest W={W} H={H} r={rng(art.seed ^ 0x9e3779b9)} clip={`c${uid}`} />}
        {!img && <text
          x={W / 2} y={art.motif === "stone" ? H / 2 : H * 0.62} textAnchor="middle" dominantBaseline="central"
          className="mono" style={{ fontSize: art.motif === "stone" ? fontSize : Math.round(fontSize * 0.62) }}
        >
          {art.monogram}
        </text>}
      </svg>
      {img && (
        <img src={img.src} alt="" aria-hidden="true" loading="lazy" decoding="async" draggable="false"
          onError={() => setFailed(img.src)} />
      )}
      {img && <i className="vignette" aria-hidden="true" />}
      {art.edition && <span className="edition">{art.edition}</span>}
    </div>
  );
}

function Silhouette({ W, H }) {
  const cx = W / 2, head = H * 0.17, top = H * 0.16;
  return (
    <g style={{ fill: "var(--pedra-600)", opacity: 0.9 }}>
      <circle cx={cx} cy={top + head} r={head} />
      <path d={`M${cx - H * 0.5} ${H}C${cx - H * 0.48} ${H * 0.62} ${cx - H * 0.2} ${top + head * 2.3} ${cx} ${top + head * 2.3}
        C${cx + H * 0.2} ${top + head * 2.3} ${cx + H * 0.48} ${H * 0.62} ${cx + H * 0.5} ${H}z`} />
    </g>
  );
}

// Brasão: escudo com uma partição heráldica escolhida pelo id.
function Crest({ W, H, r, clip }) {
  const cx = W / 2, w = H * 0.62, top = H * 0.1, bot = H * 0.92;
  const shield = `M${cx - w / 2} ${top}h${w}v${(bot - top) * 0.5}C${cx + w / 2} ${bot - H * 0.12} ${cx + H * 0.08} ${bot - H * 0.04} ${cx} ${bot}
    C${cx - H * 0.08} ${bot - H * 0.04} ${cx - w / 2} ${bot - H * 0.12} ${cx - w / 2} ${top + (bot - top) * 0.5}z`;
  const parts = [
    `M${cx} ${top}V${bot}H${cx + w}V${top}z`,                                  // partido
    `M${cx - w} ${top + (bot - top) * 0.45}H${cx + w}V${bot}H${cx - w}z`,      // cortado
    `M${cx - w / 2} ${top}L${cx + w / 2} ${bot}H${cx + w}V${top}z`,            // em banda
    `M${cx - w} ${bot}L${cx} ${top + (bot - top) * 0.35}L${cx + w} ${bot}z`,   // chaveirão
  ];
  return (
    <g>
      <clipPath id={clip}><path d={shield} /></clipPath>
      <path d={shield} style={{ fill: "var(--pedra-700)" }} />
      <path d={parts[Math.floor(r() * parts.length)]} clipPath={`url(#${clip})`} style={{ fill: "var(--pedra-500)" }} />
      <path d={shield} fill="none" style={{ stroke: "var(--texto-2)" }} strokeWidth="1.5" />
    </g>
  );
}
