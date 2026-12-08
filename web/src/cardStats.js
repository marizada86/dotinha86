// Números de jogo de uma carta, já efetivos para a cópia (raridade, nível). SPEC-DOTA86-010 C1.
// Função pura: o Card só desenha o que sai daqui. Paridade com o motor conferida por
// web/scripts/check_card_stats.mjs contra tests/fixtures/card_stats.json (gerado pelo motor).
import { DEFAULT_RULES, levelCap, potential } from "./api.js";

export const PHASES = ["early", "mid", "late"];
export const PHASE_LABEL = { early: "Early", mid: "Mid", late: "Late" };
export const ATTR_LABEL = { str: "Força", agi: "Agilidade", int: "Inteligência", uni: "Universal" };
export const ATTR_SHORT = { str: "FOR", agi: "AGI", int: "INT", uni: "UNI" };

const r1 = (x) => Math.round(x * 10) / 10;
// Exibição em pt-BR (vírgula decimal).
const num = (x) => r1(x).toLocaleString("pt-BR");
const pct = (x) => `${num(x * 100)}%`;

function passiveText(p, value) {
  if (!p) return null;
  const v = p.type === "phase_flat" ? `+${num(value)}` : `+${pct(value)}`;
  return `${v} no ${PHASE_LABEL[p.phase]}`;
}

export function cardStats(cat, card) {
  const rules = cat.rules ?? DEFAULT_RULES;
  const def = cat[card.kind]?.[card.card_id];
  const required = def?.required_rarity ?? "common";
  const pot = potential(card.rarity, required, rules);
  // Pro: raridade abaixo do requisito só baixa o teto de nível (não reduz poder), então não é alarme.
  const out = { kind: card.kind, potential: pot, required, below: pot < 1 && card.kind !== "pro" };
  if (!def) return out;

  if (card.kind === "hero") {
    const phases = Object.fromEntries(PHASES.map((ph) => [ph, def.base[ph] * pot]));
    // Perfil "push" não tem fase forte: o destaque vai para o push.
    const strong = def.profile in phases ? def.profile : null;
    return {
      ...out, phases, strong, profile: def.profile, attr: def.attr, positions: def.positions, push: def.push,
      farm: def.farm,
      headline: strong
        ? { label: PHASE_LABEL[strong], value: String(Math.round(phases[strong])) }
        : { label: "push", value: num(def.push) },
    };
  }

  if (card.kind === "item") {
    const attrs = Object.entries(def.attrs)
      .filter(([, v]) => v)
      .map(([attr, v]) => ({ attr, value: v * pot }))
      .sort((a, b) => b.value - a.value);
    const passive = def.passive ? { ...def.passive, value: def.passive.value * pot } : null;
    const main = attrs[0];
    return {
      ...out, attrs, push: def.push * pot, passive, passiveText: passive && passiveText(passive, passive.value),
      cost: def.cost, sell: def.sell ?? null, tier: def.tier, category: def.category === "universal" ? "uni" : def.category,
      headline: main
        ? { label: ATTR_SHORT[main.attr] ?? main.attr, value: `+${Math.round(main.value)}` }
        : { label: "ouro", value: String(def.cost) },
    };
  }

  if (card.kind === "pro") {
    const cap = levelCap(card.rarity, required, rules);
    const level = card.level ?? 1;
    const levelBonus = Math.min(level, cap) * rules.pro_level_bonus;
    return {
      ...out, level, cap, maxLevel: rules.max_level, xp: card.xp ?? 0, nextLevelXp: card.next_level_xp ?? null,
      levelBonus, signatureBonus: rules.syn_signature - 1,
      position: def.position, team: cat.team?.[def.team]?.name ?? def.team, edition: def.edition,
      signatures: def.signature_pool.map((id) => ({ id, name: cat.hero?.[id]?.name ?? id })),
      headline: { label: "nv", value: `${Math.min(level, cap)}/${cap}` },
    };
  }

  if (card.kind === "team") {
    const favored = rules.tactic_favored[def.signature_tactic];
    const sig = favored ? rules.team_signature_tactic_bonus : rules.team_signature_balanced_bonus;
    const bonusByCount = Object.fromEntries(
      [2, 3, 4, 5].map((n) => [n, rules.team_bonus[String(n)] * pot]));
    return {
      ...out, tactic: def.signature_tactic, tacticLabel: cat.tactics?.[def.signature_tactic] ?? def.signature_tactic,
      favored, signatureBonus: sig * pot, bonusByCount, edition: def.edition,
      headline: { label: "5 pro-players", value: `+${pct(bonusByCount[5])}` },
    };
  }
  return out;
}

export const fmtPct = pct;
export const fmt1 = num;
