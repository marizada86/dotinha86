// Confere as contas e os textos do Relógio do jogo (web/src/clock.js; PLAN-DOTA86-065).
// Uso: npm run test:clock
import { barMarks, dayFraction, hoursOf, laterNames, laterText, nextBoundary, serverNow, timeText, upcoming, waitText } from "../src/clock.js";

const fails = [];
const eq = (where, got, want) => {
  if (JSON.stringify(got) !== JSON.stringify(want)) fails.push(`${where}: veio ${JSON.stringify(got)}, esperado ${JSON.stringify(want)}`);
};

const iso = (day, hour, min = "00") => `2026-12-${day}T${hour}:${min}:00-03:00`;
const at = (...a) => Date.parse(iso(...a));
const all = ["daily", "singles", "wheel", "sponsorship"];
const clock = {
  now: iso("07", "13", "12"), day_start: iso("07", "00"), day_end: iso("08", "00"),
  marks: [
    { at: iso("07", "00"), items: all }, { at: iso("07", "08"), items: ["singles", "wheel", "sponsorship"] },
    { at: iso("07", "14"), items: ["sponsorship"] }, { at: iso("07", "16"), items: ["singles", "wheel"] },
    { at: iso("07", "20"), items: ["sponsorship"] }, { at: iso("08", "00"), items: all },
  ],
  later: [{ at: iso("14", "00"), items: ["wheel_pool", "mission_week"] }],
};
const now = at("07", "13", "12");

// o aparelho 2 h adiantado não muda a hora da barra, nem com o tempo passando
const device = now + 7200000;
eq("hora do servidor", serverNow(clock, device), now);
eq("5 minutos depois", serverNow(clock, device + 300000), now + 300000);

eq("hora de Brasília", timeText(now), "13:12");
eq("preenchimento", Math.round(dayFraction(clock, now) * 1000), 550);
eq("antes do dia", dayFraction(clock, at("06", "23")), 0);
eq("depois do dia", dayFraction(clock, at("08", "01")), 1);

const marks = barMarks(clock, now);
eq("rótulos", marks.map((m) => m.label), ["00h", "08h", "14h", "16h", "20h", "24h"]);
eq("já passaram", marks.map((m) => m.passed), [true, true, false, false, false, false]);
eq("a próxima", marks.filter((m) => m.next).map((m) => m.label), ["14h"]);

eq("próximos", upcoming(clock, now).map((r) => [r.at, r.items]),
  [[at("07", "14"), ["sponsorship"]], [at("07", "16"), ["singles", "wheel"]], [at("08", "00"), ["daily"]]]);
eq("no horário exato, vale o seguinte", upcoming(clock, at("07", "14"))[0].at, at("07", "16"));
eq("virada dos dados", nextBoundary(clock), at("07", "14"));
eq("virada depois do último horário", nextBoundary({ ...clock, now: iso("07", "20") }), at("08", "00"));

eq("minutos", waitText(at("07", "14"), now), "em 48 min");
eq("horas e minutos", waitText(at("07", "16"), now), "em 2 h 48 min");
eq("hora cheia", waitText(at("07", "16"), at("07", "14")), "em 2 h");
eq("quase lá", waitText(now + 1000, now), "em 1 min");

eq("semana que vem", laterText(clock, iso("14", "00")), "segunda, 14/12 · em 7 dias");
eq("amanhã", laterText(clock, iso("08", "00")), "terça, 08/12 · amanhã");
eq("nomes juntos", laterNames(clock.later[0].items), "Pool da Roleta e semana das missões");
eq("horas do ritmo", hoursOf(clock, "singles"), "00h, 08h e 16h");
eq("uma hora só", hoursOf(clock, "daily"), "00h");

if (fails.length) { console.error(`✗ ${fails.length} falha(s):\n - ` + fails.join("\n - ")); process.exit(1); }
console.log("✓ relógio do jogo: barra, próximos horários e textos conferem");
