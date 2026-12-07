import { createContext, useContext, useId, useState } from "react";
import { artFor, rng } from "./art.js";
import "./card-art.css";

// Arte procedural da carta em SVG (bíblia §6.6): gradiente na cor do atributo, pedra entalhada determinística
// pelo id e monograma em Cinzel. Pro: foto original com a chave (só em testes, decisão do dono 2026-12-01); sem
// ela, jogador genérico na camisa do time (PLAN-DOTA86-015), número da posição, logo do time no peito e o herói
// de assinatura ao fundo. Se a foto falhar, volta o jogador genérico. Time: logo original com a
// chave; sem ela, brasão gerado nas cores originais do time.
// O viewBox segue a proporção real de cada tamanho (M ≈ 160 × 72, L ≈ 320 × 150), para o monograma e o brasão
// não crescerem junto com a largura.
export const CardSkins = createContext(null);

export default function CardArt({ cat, card, height = 72, width = 160, as: Element = "div", skin }) {
  const W = width;
  const art = artFor(cat, card);
  const equipped = useContext(CardSkins);
  const ember = (skin ?? equipped?.[`${card.kind}:${card.card_id}`]) === "axe_ember";
  const [failed, setFailed] = useState(null);         // src que falhou: volta para a procedural (K3)
  const img = art.image && art.image.src !== failed ? art.image : null;
  const backdrop = art.backdrop && art.backdrop.src !== failed ? art.backdrop : null;
  const dark = art.colors ? darker(art.colors) : null;          // fundo do time: a mais escura das duas cores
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
    <Element className={`art ${img ? `has-img ${img.fit}` : ""} ${art.motif}${ember ? " skin-ember" : ""}`}
      style={{ height: H, "--tone": dark ?? art.tone }}>
      <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs>
          <linearGradient id={`g${uid}`} x1="0" y1="0" x2="0.4" y2="1">
            <stop offset="0" style={{ stopColor: dark ?? art.tone, stopOpacity: dark ? 0.9 : 0.55 }} />
            <stop offset="1" style={{ stopColor: "var(--pedra-900)", stopOpacity: 1 }} />
          </linearGradient>
        </defs>
        <rect width={W} height={H} fill={`url(#g${uid})`} />
        {facets.map((d, i) => <path key={i} d={d} style={{ fill: "var(--texto)", opacity: 0.05 }} />)}
        {cuts.map((d, i) => (
          <path key={i} d={d} fill="none" style={{ stroke: "var(--pedra-950)", opacity: 0.55 }} strokeWidth="1.25" />
        ))}
        {art.motif === "crest" && !img && <Crest W={W} H={H} r={rng(art.seed ^ 0x9e3779b9)} clip={`c${uid}`} colors={art.colors} />}
        {art.motif === "stone" && !img && <text
          x={W / 2} y={H / 2} textAnchor="middle" dominantBaseline="central" className="mono" style={{ fontSize }}
        >
          {art.monogram}
        </text>}
        {art.motif === "crest" && !img && <text
          x={W / 2} y={H * 0.56} textAnchor="middle" dominantBaseline="central" className="mono"
          style={{ fontSize: Math.round(fontSize * 0.62) }}
        >
          {art.monogram}
        </text>}
      </svg>
      {backdrop && (
        <img className="backdrop" src={backdrop.src} alt="" aria-hidden="true" loading="lazy" decoding="async"
          draggable="false" onError={() => setFailed(backdrop.src)} />
      )}
      {art.motif === "player" && !img && <Player W={W} H={H} art={art} uid={uid} />}
      {img && (
        <img src={img.src} alt="" aria-hidden="true" loading="lazy" decoding="async" draggable="false"
          onLoad={img.focus != null ? (e) => frameFace(e.currentTarget, img.focus) : undefined}
          onError={() => setFailed(img.src)} />
      )}
      {img && <i className="vignette" aria-hidden="true" />}
      {art.edition && <span className="edition">{art.edition}</span>}
    </Element>
  );
}

// Foto do pro: corte (object-fit: cover) que põe o rosto (focus = altura do rosto na foto, 0 a 1) a 42% da faixa,
// sem sair da foto. Conta com o tamanho real da foto e da faixa, que mudam por foto e por tamanho de carta.
function frameFace(el, focus) {
  const { naturalWidth: nw, naturalHeight: nh, clientWidth: bw, clientHeight: bh } = el;
  if (!nw || !nh || !bw || !bh) return;
  const rh = nh * Math.max(bw / nw, bh / nh);              // altura da foto já escalada
  const spare = rh - bh;
  if (spare <= 0.5) return;
  const top = Math.min(spare, Math.max(0, focus * rh - bh * 0.42));
  el.style.objectPosition = `center ${((top / spare) * 100).toFixed(1)}%`;
}

const lum = (hex) => {
  const n = parseInt(hex.slice(1), 16);
  return 0.2126 * (n >> 16) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255);
};
const darker = ([a, b]) => (lum(a) <= lum(b) ? a : b);
const lighter = ([a, b]) => (lum(a) > lum(b) ? a : b);

// Jogador genérico (PLAN-DOTA86-015): busto de frente, rosto sem feições, fone, camisa nas cores originais do time
// com o número da posição e o logo do time (ou o brasão gerado) no peito. Cabelo, fone, gola e um leve
// deslocamento variam pelo id, para dois pros do mesmo time não saírem iguais. Não é retrato de ninguém.
function Player({ W, H, art, uid }) {
  const r = rng(art.seed ^ 0x51ed27);
  const [jersey, trim] = art.colors ?? ["#5b6270", "#c9ced6"];
  const light = lighter([jersey, trim]);                    // brasão do peito sempre legível sobre o fundo escuro
  const cx = W / 2 + (r() - 0.5) * H * 0.35;
  const hr = H * 0.15, hy = H * 0.34;                         // cabeça
  const sh = H * 0.62, top = hy + hr * 1.35;                 // ombros
  const hair = Math.floor(r() * 4), phones = Math.floor(r() * 2), collar = Math.floor(r() * 2);
  const hairPath = [
    `M${cx - hr} ${hy}C${cx - hr} ${hy - hr * 1.25} ${cx + hr} ${hy - hr * 1.25} ${cx + hr} ${hy}C${cx + hr * 0.6} ${hy - hr * 0.55} ${cx - hr * 0.6} ${hy - hr * 0.55} ${cx - hr} ${hy}z`,
    `M${cx - hr * 1.05} ${hy + hr * 0.2}C${cx - hr * 1.2} ${hy - hr * 1.4} ${cx + hr * 1.2} ${hy - hr * 1.4} ${cx + hr * 1.05} ${hy + hr * 0.2}L${cx + hr * 0.7} ${hy - hr * 0.3}L${cx - hr * 0.7} ${hy - hr * 0.3}z`,
    `M${cx - hr * 0.95} ${hy - hr * 0.2}Q${cx - hr * 0.2} ${hy - hr * 1.6} ${cx + hr * 0.95} ${hy - hr * 0.35}Q${cx} ${hy - hr * 0.7} ${cx - hr * 0.95} ${hy - hr * 0.2}z`,
    `M${cx - hr * 0.9} ${hy - hr * 0.45}A${hr * 0.95} ${hr * 0.95} 0 0 1 ${cx + hr * 0.9} ${hy - hr * 0.45}z`,
  ][hair];
  const body = `M${cx - sh} ${H + 2}C${cx - sh} ${top + H * 0.1} ${cx - sh * 0.55} ${top} ${cx - hr * 0.7} ${top}
    H${cx + hr * 0.7}C${cx + sh * 0.55} ${top} ${cx + sh} ${top + H * 0.1} ${cx + sh} ${H + 2}z`;
  const neck = collar
    ? `M${cx - hr * 0.7} ${top}L${cx} ${top + hr * 0.9}L${cx + hr * 0.7} ${top}`
    : `M${cx - hr * 0.75} ${top}Q${cx} ${top + hr * 0.75} ${cx + hr * 0.75} ${top}`;
  const badgeX = cx - sh * 0.42, badgeY = top + H * 0.2, bs = H * 0.17;
  const numX = cx + sh * 0.36;
  return (
    <svg className="player" viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs>
        <clipPath id={`b${uid}`}><path d={body} /></clipPath>
      </defs>
      <path d={body} fill={jersey} stroke="var(--pedra-950)" strokeWidth="1.5" />
      <path d={`M${cx - sh} ${top + H * 0.3}h${sh * 0.35}M${cx + sh} ${top + H * 0.3}h${-sh * 0.35}`}
        clipPath={`url(#b${uid})`} stroke={trim} strokeWidth={H * 0.035} />
      <path d={neck} fill="none" stroke={trim} strokeWidth={H * 0.03} strokeLinecap="round" />
      <rect x={cx - hr * 0.45} y={hy + hr * 0.6} width={hr * 0.9} height={top - hy - hr * 0.4} fill="var(--pedra-800)" />
      <circle cx={cx} cy={hy} r={hr + 1.2} fill="none" stroke={trim} strokeOpacity="0.55" strokeWidth="1.2" />
      <circle cx={cx} cy={hy} r={hr} fill="var(--pedra-700)" stroke="var(--pedra-950)" strokeWidth="1.2" />
      <path d={hairPath} fill="var(--pedra-950)" />
      <path d={phones
        ? `M${cx - hr * 1.08} ${hy + hr * 0.1}A${hr * 1.1} ${hr * 1.15} 0 0 1 ${cx + hr * 1.08} ${hy + hr * 0.1}`
        : `M${cx - hr * 1.05} ${hy}Q${cx} ${hy - hr * 1.5} ${cx + hr * 1.05} ${hy}`}
        fill="none" stroke="var(--pedra-950)" strokeWidth={H * 0.04} strokeLinecap="round" />
      <rect x={cx - hr * 1.25} y={hy - hr * 0.15} width={hr * 0.42} height={hr * 0.75} rx={hr * 0.15} fill={trim} stroke="var(--pedra-950)" strokeWidth="1" />
      <rect x={cx + hr * 0.83} y={hy - hr * 0.15} width={hr * 0.42} height={hr * 0.75} rx={hr * 0.15} fill={trim} stroke="var(--pedra-950)" strokeWidth="1" />
      {phones === 1 && <path d={`M${cx - hr * 1.05} ${hy + hr * 0.5}Q${cx - hr * 0.8} ${hy + hr * 1.1} ${cx - hr * 0.2} ${hy + hr * 0.95}`}
        fill="none" stroke="var(--pedra-950)" strokeWidth={H * 0.018} />}
      {art.position && <text x={numX} y={badgeY + bs * 0.5} textAnchor="middle" dominantBaseline="central"
        className="jersey-num" style={{ fontSize: H * 0.2, fill: trim }}>{art.position}</text>}
      <circle cx={badgeX} cy={badgeY + bs / 2} r={bs * 0.62} fill="var(--pedra-950)" stroke={light} strokeWidth="1" />
      {art.badge
        ? <image href={art.badge.src} x={badgeX - bs / 2} y={badgeY} width={bs} height={bs} preserveAspectRatio="xMidYMid meet" />
        : <text x={badgeX} y={badgeY + bs / 2} textAnchor="middle" dominantBaseline="central" className="jersey-num"
            style={{ fontSize: bs * 0.55, fill: light }}>{art.teamMonogram}</text>}
    </svg>
  );
}

// Brasão: escudo com uma partição heráldica escolhida pelo id, nas cores originais do time quando houver.
function Crest({ W, H, r, clip, colors }) {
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
      <path d={shield} style={{ fill: colors ? darker(colors) : "var(--pedra-700)" }} />
      <path d={parts[Math.floor(r() * parts.length)]} clipPath={`url(#${clip})`}
        style={{ fill: colors ? lighter(colors) : "var(--pedra-500)", opacity: colors ? 0.85 : 1 }} />
      <path d={shield} fill="none" style={{ stroke: colors ? lighter(colors) : "var(--texto-2)" }} strokeWidth="1.5" />
    </g>
  );
}
