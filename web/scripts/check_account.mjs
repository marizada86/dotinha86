// Confere a situação do plano DOTA86+ no menu (PLAN-DOTA86-022 N3): gratuito, ativo, vencendo, vencido e sem vencimento.
import assert from "node:assert/strict";
import { DAY, planOf } from "../src/account.js";

const now = new Date("2026-12-02T12:00:00Z");
const at = (d) => new Date(now.getTime() + d * DAY).toISOString();
const is = (me, want) => { const p = planOf(me, now); for (const [k, v] of Object.entries(want)) assert.deepEqual(p[k], v, `${JSON.stringify(me)} → ${k}`); return p; };

is({ vip: false, subscriber_until: null }, { kind: "free", expired: null });
is({ vip: false, subscriber_until: at(-5) }, { kind: "free" });
assert.ok(planOf({ vip: false, subscriber_until: at(-5) }, now).expired instanceof Date);
is({ vip: true, subscriber_until: at(41.2) }, { kind: "active", days: 42, forever: false });
is({ vip: true, subscriber_until: at(4) }, { kind: "active", days: 4 });
is({ vip: true, subscriber_until: at(3) }, { kind: "expiring", days: 3 });          // 3 dias ou menos já avisa
is({ vip: true, subscriber_until: at(0.2) }, { kind: "expiring", days: 1 });
is({ vip: true, subscriber_until: null }, { kind: "active", forever: true });        // concedida sem data (admin)
is({ vip: true, subscriber_until: at(-1) }, { kind: "active", forever: true });      // flag fixa vale mais que a data velha
console.log("ok: plano do menu (gratuito, ativo, vencendo, vencido, sem vencimento)");
