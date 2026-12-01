// Confere o pacote de reprodução do modo playtester (web/src/report.js) contra partidas reais do motor
// (tests/fixtures/trace_sample.json). SPEC-DOTA86-012 PT4: o pacote traz decks, seed, versões e o evento escolhido,
// e o JSON vai e volta sem perda.
// Uso: npm run test:report
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { REPORT_KIND, batchPackage, reportPackage, reportText } from "../src/report.js";

const path = fileURLToPath(new URL("../../tests/fixtures/trace_sample.json", import.meta.url));
const fx = JSON.parse(readFileSync(path, "utf8"));
const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const versions = { engine: "abc123def456", catalog: "0123456789ab" };
const deck = { v: 1, name: "x", tactic: "balanced", slots: [] };

fx.matches.forEach((m, i) => {
  const tag = `partida ${i}`;
  const match = {
    id: 100 + i, mode: "playtest", seed: m.seed, won: m.trace.at(-1).detail.winner === "A", reason: m.reason,
    ended_phase: m.trace.at(-1).detail.ended_phase, rewards: { casual: true, would_get: { points: 5, fragments: 1, pro_xp: 3, full_reward: true } },
    replay: { playtest: { a: deck, b: deck, a_name: "A", b_name: "bot da etapa 4", no_variance: false, stage: 4, batch: null, versions } },
    trace: m.trace,
  };
  const duel = m.trace.find((e) => e.type === "duelo");
  const pkg = reportPackage(match, duel);
  check(`${tag} tipo`, pkg.kind === REPORT_KIND && pkg.v === 1);
  check(`${tag} seed`, pkg.seed === m.seed && pkg.no_variance === false);
  check(`${tag} decks`, pkg.a.deck === deck && pkg.b.deck === deck && pkg.b.name === "bot da etapa 4");
  check(`${tag} versões`, pkg.versions === versions);
  check(`${tag} etapa`, pkg.stage === 4);
  check(`${tag} evento`, pkg.event.seq === duel.seq && pkg.event.detail === duel.detail);
  check(`${tag} teria ganho`, pkg.would_get.points === 5);
  const back = JSON.parse(reportText(pkg));
  check(`${tag} ida e volta`, JSON.stringify(back) === JSON.stringify(pkg));
  // sem variação: seed nula; sem evento: event nulo
  const nv = reportPackage({ ...match, seed: 0, replay: { playtest: { ...match.replay.playtest, no_variance: true } } });
  check(`${tag} sem variação`, nv.seed === null && nv.no_variance === true && nv.event === null);
});

// partida casual do PvE (sem replay.playtest): oponente no lugar do deck B; versões de reserva
const pve = reportPackage({ id: 9, mode: "pve", stage: 3, seed: 42, opponent: "Bot", won: true, reason: "bar", ended_phase: "late", replay: {}, rewards: {} }, null, versions);
check("PvE casual", pve.a === null && pve.b.name === "Bot" && pve.stage === 3 && pve.versions === versions);

// lote: faixa de seeds e agregado sem a lista de partidas
const bp = batchPackage({ id: 7, seed0: 1000, n: 50, stage: 10, versions, a_name: "A", b_name: "B", a: deck, b: deck,
  summary: { n: 50, wins: 30, win_rate: 0.6, reasons: { bar: 50 }, ended_phase: { late: 50 }, bar_by_phase: {}, matches: [[1000, 1, "bar", "late"]] } });
check("lote seeds", bp.seeds[0] === 1000 && bp.seeds[1] === 1049);
check("lote sem lista", !("matches" in bp.summary) && bp.summary.wins === 30);
check("lote decks", bp.a.deck === deck && bp.b.deck === deck);

if (fails.length) {
  console.error(`FALHA (${fails.length}):\n` + fails.join("\n"));
  process.exit(1);
}
console.log(`ok: pacote de reprodução (${fx.matches.length} partidas, sem variação, PvE casual, lote)`);
