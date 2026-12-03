import { Glyph } from "../../Icons.jsx";

// Motivo de um botão travado por Melhoria (SPEC-DOTA86-027), com o caminho para a Bancada. A trava de verdade é da API.
export default function PerkLock({ names }) {
  if (!names.length) return null;
  return (
    <p className="small muted perk-lock">
      <Glyph id="lock" size={14} /> {names.length === 1 ? "Pede a Melhoria" : "Pedem as Melhorias"} <b>{names.join(", ")}</b>.{" "}
      <a href="#/combate?bancada">Ver na Bancada</a>
    </p>
  );
}
