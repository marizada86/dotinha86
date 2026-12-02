// Confere o texto e a data do aviso da renovação semanal (web/src/weekly.js; SPEC-DOTA86-018, contrato B-D0 §6).
// Uso: npm run test:weekly
import { nextResetLabel, weeklyMessage } from "../src/weekly.js";

const fails = [];
const eq = (where, got, want) => { if (got !== want) fails.push(`${where}: veio ${JSON.stringify(got)}, esperado ${JSON.stringify(want)}`); };

// A semana vira quinta 00:00 em Brasília (03:00Z). Fuso fixo, sem horário de verão desde 2019.
eq("quinta 10/12", nextResetLabel("2026-12-10T03:00:00.000Z"), "qui, 10/12");
eq("quinta 03/12", nextResetLabel("2026-12-03T03:00:00Z"), "qui, 03/12");
eq("fim de ano", nextResetLabel("2026-12-31T03:00:00.000Z"), "qui, 31/12");
eq("virada de ano", nextResetLabel("2027-01-07T03:00:00.000Z"), "qui, 07/01");
// 02:59Z ainda é quarta à noite em Brasília: o rótulo segue o relógio de Brasília, não o UTC
eq("fuso de Brasília", nextResetLabel("2026-12-10T02:59:00Z"), "qua, 09/12");
eq("data inválida", nextResetLabel("quinta"), "");
eq("sem data", nextResetLabel(undefined), "");

const base = { pending: true, week: "2026-12-10", next_reset_at: "2026-12-10T03:00:00.000Z", amount: 100, balance: 100, first_time: false };
const m = weeklyMessage(base);
eq("título", m.headline, "Seu saldo foi renovado: você tem 100 Marizetes.");
eq("corpo", m.rest, "Enquanto o Marizverso estiver em testes, os saldos voltam para 100 toda quinta-feira. "
  + "O que você já comprou continua na sua conta. Próxima renovação: qui, 10/12.");
eq("saldo diferente do valor", weeklyMessage({ ...base, balance: 37, amount: 120 }).headline, "Seu saldo foi renovado: você tem 37 Marizetes.");
eq("valor da renovação", weeklyMessage({ ...base, amount: 120 }).rest.includes("voltam para 120 toda quinta-feira."), true);
eq("primeira vez", weeklyMessage({ ...base, first_time: true }).headline, "Você começa com 100 Marizetes para testar.");
eq("sem data não deixa a frase quebrada", weeklyMessage({ ...base, next_reset_at: "x" }).rest.endsWith("continua na sua conta."), true);
eq("nunca mostra marcador solto", /[{}]|undefined|NaN/.test(m.headline + m.rest), false);

if (fails.length) { console.error(`✗ ${fails.length} falha(s):\n - ` + fails.join("\n - ")); process.exit(1); }
console.log("✓ aviso semanal: texto e data (Brasília) conferem");
