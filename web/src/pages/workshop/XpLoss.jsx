import { cardInfo } from "../../api.js";
import { trainedPairs, xpLine } from "./fusionXp.js";

// Corpo do aviso: quais cartas perdem o treino.
export function XpLoss({ cat, pairs }) {
  const lost = trainedPairs(pairs);
  if (!lost.length) return null;
  return (
    <div role="note">
      <p style={{ margin: "8px 0 4px" }}><b>Parte do XP se perde:</b> a carta nova fica só com o maior das duas.</p>
      <ul className="small" style={{ margin: 0, paddingLeft: 18 }}>
        {lost.map((p) => <li key={p[0].id}>{cardInfo(cat, p[0]).name}: {xpLine(p)}</li>)}
      </ul>
    </div>
  );
}

/** Fusão de um par com um clique: só abre a janela se houver XP a perder. Sem `sure`: "Sim, tenho certeza" não pula este aviso. */
export const confirmXpLoss = async ({ confirm, cat }, pair) => !trainedPairs([pair]).length
  || confirm({ title: "Fundir e perder o XP?", confirmLabel: "Fundir mesmo assim", irreversible: true, body: <XpLoss cat={cat} pairs={[pair]} /> });
