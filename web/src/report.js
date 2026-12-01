// Pacote de reprodução do modo playtester (PLAN-DOTA86-011 §3, SPEC-DOTA86-012 PT4): "Copiar para relatório" monta
// um JSON com os dois decks, a seed, as versões do motor e do catálogo e o evento escolhido no console. Colado em
// `.atena/evidence/`, ele basta para refazer a partida: mesmos decks, mesma seed e mesmas versões → mesmo log.

export const REPORT_KIND = "dota86-playtest-report";

/** Pacote de uma partida (de teste, de lote ou casual do PvE). `event` é o evento do trace escolhido, se houver. */
export function reportPackage(match, event = null, fallbackVersions = null) {
  const pt = match.replay?.playtest ?? null;
  return {
    kind: REPORT_KIND,
    v: 1,
    match: match.id,
    mode: match.mode,
    seed: pt?.no_variance ? null : match.seed,
    no_variance: !!pt?.no_variance,
    stage: pt?.stage ?? match.stage ?? null,
    batch: pt?.batch ?? null,
    versions: pt?.versions ?? fallbackVersions ?? null,
    a: pt ? { name: pt.a_name, deck: pt.a } : null,
    b: pt ? { name: pt.b_name, deck: pt.b } : { name: match.opponent, deck: null },
    result: { won: match.won, reason: match.reason, ended_phase: match.ended_phase },
    would_get: match.rewards?.would_get ?? null,
    event: event ? { seq: event.seq, type: event.type, phase: event.phase, summary: event.summary, detail: event.detail } : null,
  };
}

/** Texto do pacote: JSON identado (cabe num bloco de código da evidência). */
export const reportText = (pkg) => JSON.stringify(pkg, null, 2);

/** Pacote do lote: agregado, faixa de seeds e os dois decks (abrir qualquer seed refaz a partida). */
export function batchPackage(batch) {
  const { matches, ...summary } = batch.summary ?? {};
  return {
    kind: REPORT_KIND,
    v: 1,
    batch: batch.id,
    seeds: [batch.seed0, batch.seed0 + batch.n - 1],
    stage: batch.stage,
    versions: batch.versions,
    a: { name: batch.a_name, deck: batch.a ?? null },
    b: { name: batch.b_name, deck: batch.b ?? null },
    summary,
  };
}
