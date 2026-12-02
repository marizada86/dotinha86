import { rankLayers } from "./art.js";

// Medalha oficial da patente (PLAN-DOTA86-029). Só com DOTA86_ART=official e as imagens extraídas por
// tools/rank_art.py; sem isso não desenha nada. É decorativa: quem usa mostra o nome da patente em texto.
export default function RankMedal({ cat, rank, stars = 0, size }) {
  const layers = rankLayers(cat, rank, stars);
  if (!layers) return null;
  return (
    <span className="rank-medal" aria-hidden="true">
      {layers.map((src) => <img key={src} src={src} alt="" width={size} height={size} />)}
    </span>
  );
}
