import { HELP_PLACES, sectionTitle } from "./manual.js";
import "./manual.css";

// Ícone "?" ao lado do título da tela (PLAN-DOTA86-016 MAN2): abre o Manual do Guia na seção da tela.
// `place` é uma chave de HELP_PLACES (o test:manual confere que toda chave aponta para uma seção que existe).
export default function HelpLink({ ctx, place }) {
  const section = HELP_PLACES[place];
  if (!section || !ctx?.openManual) return null;
  const title = sectionTitle(section);
  return (
    <button type="button" className="help-q" data-help={place} onClick={() => ctx.openManual(section)}
      aria-label={`Como funciona: ${title} (abre o Manual)`} title={`Como funciona: ${title}`}>?</button>
  );
}
