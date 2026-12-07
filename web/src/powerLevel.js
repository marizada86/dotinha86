// Leitura relativa do Power Deck do adversário contra o seu (não é chance de vitória). O tom decide a cor do nome do
// adversário (play.css): cinza muito mais fraco, verde no mesmo nível, amarelo um pouco mais forte, vermelho muito mais forte.
// O limite de 5% preserva a referência já usada no aviso de Oficina; 20% separa vantagem ampla.
export function relativeLevel(mine, enemy) {
  if (!mine || !enemy) return { tone: "unknown", label: "Comparação indisponível", icon: "?" };
  const ratio = enemy / mine;
  if (ratio <= 0.8) return { tone: "far-below", label: "Muito mais fraco que você", icon: "↓↓" };
  if (ratio <= 1.05) return { tone: "below", label: "Abaixo do seu poder", icon: "↓" };
  if (ratio <= 1.2) return { tone: "above", label: "Um pouco mais forte", icon: "↑" };
  return { tone: "far-above", label: "Muito mais forte que você", icon: "↑↑" };
}
