// Caminho da Carreira (PLAN-DOTA86-070): a API já devolve só as fases da região ativa, em ordem.
export const REGION_NAMES = {
  WEU: "Europa Ocidental", EEU: "Europa Oriental", CN: "China",
  SEA: "Sudeste Asiático", SA: "América do Sul", NA: "América do Norte",
};

/** Fases do caminho: sem região, nenhuma (o jogador escolhe antes). */
export const visibleCircuits = (data) => (data?.region ? data.circuits : []);

export const visibleStages = (data) => visibleCircuits(data).flatMap((c) => c.stages);

export const nextStageOf = (data) => visibleStages(data).find((s) => s.status === "next") ?? null;
