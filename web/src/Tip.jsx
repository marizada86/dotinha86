// Explicação de um termo (PLAN-DOTA86-074 A8): aparece só de passar o mouse (ou ao chegar pelo teclado), sem clique.
// O clique passa para quem envolve o termo (a carta continua abrindo normalmente).
export default function Tip({ text, children }) {
  return (
    <span className="tip" tabIndex={0}>
      {children}
      <span className="tip-text" role="tooltip">{text}</span>
    </span>
  );
}
