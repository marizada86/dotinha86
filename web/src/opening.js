// A fila apresenta cartas que a compra já entregou. Nenhuma transição chama a API.
export function initialOpening(instant, all = false) {
  return { index: 0, stage: all ? "all" : instant ? "cards" : "opening", revealed: new Set() };
}

export function openingTransition(state, action, batches) {
  const { index, stage, revealed } = state;
  const batch = batches[index];
  switch (action.type) {
    case "opened":
      return stage === "opening" && action.index === index ? { ...state, stage: "cards" } : state;
    case "all":
      return stage === "opening" || stage === "cards" ? { ...state, stage: "all" } : state;
    case "reveal": {
      if (action.index !== index || !["cards", "all"].includes(stage) || revealed.has(action.id)) return state;
      const active = stage === "all" ? batches.flatMap((b) => b.cards) : batch.cards;
      if (!active.some((card) => card.id === action.id)) return state;
      return { ...state, revealed: new Set([...revealed, action.id]) };
    }
    case "flip": {
      // Virar todas (Melhoria do Baú): só as cartas que a tela mostra agora, sem chamar a API nem trocar de baú.
      if (action.index !== index || !["cards", "all"].includes(stage)) return state;
      const shown = stage === "all" ? batches.flatMap((b) => b.cards) : batch.cards;
      if (shown.every((card) => revealed.has(card.id))) return state;
      return { ...state, revealed: new Set([...revealed, ...shown.map((card) => card.id)]) };
    }
    case "continue":
      if (stage !== "cards" || action.index !== index || !batch.cards.every((card) => revealed.has(card.id))) return state;
      if (index === batches.length - 1) return { ...state, stage: "summary" };
      return { ...state, index: index + 1, stage: action.instant ? "cards" : "opening" };
    default:
      return state;
  }
}
