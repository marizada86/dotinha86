// Confere a regra da tela de Conquistas (web/src/achievementsPlan.js, PLAN-DOTA86-031 B-003). Uso: npm run test:achievements
// A cobertura do catálogo do motor é de tests/test_achievements_web.py.
import { GO_LABEL, PLAN, isNew, progressText, upcoming } from "../src/achievementsPlan.js";

const fails = [];
const check = (where, cond, extra = "") => { if (!cond) fails.push(`${where} ${extra}`); };
const a = (id, value, target, extra = {}) => ({ id, unlocked_at: null, secret: false,
  progress: target ? { value, target } : null, ...extra });
const done = (id) => a(id, 0, 0, { unlocked_at: "2026-12-02T10:00:00+00:00" });
const ids = (list) => list.map((x) => x.id).join(",");

for (const [id, p] of Object.entries(PLAN)) {
  check(`${id}: destino com texto de botão`, p.to in GO_LABEL, p.to);
  check(`${id}: degrau anterior existe`, !p.after || p.after in PLAN, p.after);
  const seen = new Set();
  for (let k = id; k; k = PLAN[k]?.after) {
    if (seen.has(k)) { check(`${id}: cadeia sem volta`, false); break; }
    seen.add(k);
  }
}

// cadeia: só o próximo degrau, mesmo que o de cima tenha progresso
const chain = [done("primeiro-deck"), done("primeira-vitoria"), done("pronto-arena"),
  a("regional", 5, 10), a("profissional", 5, 15), a("mundial", 5, 20)];
check("só o próximo degrau do circuito", ids(upcoming(chain)) === "regional", ids(upcoming(chain)));
// um passo vai na frente do progresso maior; o resto vai do mais perto para o mais longe
const mixed = [a("album-25", 11, 25), a("completista", 1, 28), a("primeira-forja", 0, 1)];
check("um passo primeiro", ids(upcoming(mixed)) === "primeira-forja,album-25,completista", ids(upcoming(mixed)));
// secreta e desbloqueada ficam de fora
check("secreta e feita fora", upcoming([a("virada-no-late", 0, 1, { secret: true }), done("fiel")]).length === 0);

check("álbum em porcentagem", progressText(a("album-25", 11.7, 25)) === "11% de 25% das cartas", progressText(a("album-25", 11.7, 25)));
check("contagem com unidade", progressText(a("regional", 5, 10)) === "5 de 10 etapas");
check("nível", progressText(a("treinador", 3, 10)) === "nível 3 de 10");
check("um passo sem texto", progressText(a("primeira-forja", 0, 1)) === null);

const since = Date.parse("2026-12-02T09:00:00+00:00");
check("nova depois da última visita", isNew(done("fiel"), since));
check("antiga não é nova", !isNew(done("fiel"), since + 7200000));
check("bloqueada não é nova", !isNew(a("fiel", 1, 7), since));

if (fails.length) {
  console.error(`FALHA (${fails.length}):\n` + fails.join("\n"));
  process.exit(1);
}
console.log(`ok: conquistas (${Object.keys(PLAN).length} com destino, cadeias, "Próximas", progresso e "Nova")`);
