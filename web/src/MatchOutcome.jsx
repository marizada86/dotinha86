// Fim de partida: resultado e recompensas. Usado pelo replay (Replay.jsx) e pela janela da batalha (battle/).
import { Glyph } from "./Icons.jsx";
import { OWN, ownSet } from "./ownArt.js";
const REASON = { throne: "por trono", bar: "por pontos, no tempo", pw: "no poder acumulado", tie_default: "no desempate" };
const PHASE_NAME = { early: "Early", mid: "Mid", late: "Late", superlate: "Super-late" };

/** Cor do resultado: "ok", "bad" ou "" (duelo empatado). A janela da batalha pinta a caixa inteira com ela. */
export function outcomeTone(match) {
  const d = match.rewards.duel;
  if (d) return d.won ? "ok" : d.settled ? "bad" : "";
  return match.won ? "ok" : "bad";
}

function OutcomeHeading({ art, children }) {
  if (!art) return <h2>{children}</h2>;
  return (
    <h2 className="battle-art-heading">
      <img className="battle-heading-art" {...ownSet(art)} width="60" height="60" alt="" />
      <span>{children}</span>
    </h2>
  );
}

export default function MatchOutcome({ match, actions, illustrated = false }) {
  const r = match.rewards;
  const won = r.duel ? r.duel.won : match.won;
  const art = illustrated && (!r.duel || r.duel.settled) ? (won ? OWN.battle.victory : OWN.battle.defeat) : null;
  if (r.duel) {   // duelo com Diamantes de teste (PLAN-062 Lote C): o resultado já foi liquidado no início
    const d = r.duel;
    return (
      <div className={`panel ${d.won ? "ok" : d.settled ? "bad" : ""}`}>
        <OutcomeHeading art={art}>{!d.settled ? "Empate" : d.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""}</OutcomeHeading>
        <span className="muted" data-duel-result>
          {!d.settled ? "Participação devolvida: nenhum Diamante de teste mudou."
            : d.won ? `+${d.prize - d.stake} Diamantes de teste (prêmio de ${d.prize}, com a participação de ${d.stake} de volta).`
            : `−${d.stake} Diamantes de teste (a participação foi para o adversário).`}
        </span>
        <p className="small muted">Desafio apostado de teste, sem Pontos, Fragmentos ou ranking. O resultado já valia desde o início.</p>
        {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
      </div>
    );
  }
  if (r.casual) {   // partida de teste (PLAN-DOTA86-011): nada foi creditado; mostra o que uma conta normal ganharia
    const w = r.would_get;
    return (
      <div className={`panel ${match.won ? "ok" : "bad"}`}>
        <OutcomeHeading art={art}>{match.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""} <span className="tag warn">Teste</span></OutcomeHeading>
        <span className="muted">
          Partida de teste: nada foi creditado nem gasto.
          {match.mode === "pvp" && " Não conta no ranking, e o defensor não ganha nem perde nada."}
        </span>
        {w && <p className="small">Numa conta normal teria rendido +{w.points} Pontos · +{w.fragments} Fragmentos · +{w.pro_xp} XP por pro-player Rara ou melhor
          {w.first_clear && ` · 1ª vitória: +${w.first_clear.points} Pontos`}.</p>}
        {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
      </div>
    );
  }
  return (
    <div className={`panel ${match.won ? "ok" : "bad"}`}>
      <OutcomeHeading art={art}>{match.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""} <span className="muted">({PHASE_NAME[match.ended_phase] ?? match.ended_phase})</span></OutcomeHeading>
      {match.mode === "pvp" && (
        <p className="small" style={{ margin: 0 }}>
          {r.rating
            ? <>Ranking: {Math.round(r.rating.before)} → <b>{Math.round(r.rating.after)}</b> ({r.rating.after >= r.rating.before ? "+" : "−"}{Math.abs(Math.round(r.rating.after - r.rating.before))}) · {r.rating.rank}</>
            : "Sem efeito no ranking (bot, fora da faixa ou já 3 vezes hoje contra este jogador)."}
        </p>
      )}
      <span className="muted">
        <span className="ok">+{match.rewards.points} Pontos · +{match.rewards.fragments} Fragmentos · +{match.rewards.pro_xp ?? 0} XP por pro-player Rara ou melhor</span>
        {!match.rewards.full_reward && <> · <span className="bad">recompensa reduzida (limite diário)</span></>}
        {" · "}<span className={(match.rewards.worn_cards?.length ?? 0) ? "bad" : ""}>{(match.rewards.worn_cards?.length ?? 0)} itens desgastados</span>
        {match.rewards.auto_repair > 0 && <> · <span className="bad">reparo automático antes da partida: −{match.rewards.auto_repair} Fragmentos</span></>}
      </span>
      {match.rewards.broken?.length > 0 && (
        <p className="small bad" role="status" data-broken-notice>
          <Glyph id="gear-broken" size={14} /> {match.rewards.broken.length === 1 ? "Quebrou" : "Quebraram"}:{" "}
          {match.rewards.broken.map((b) => b.name ?? b.card_id).join(", ")}. {match.rewards.broken.length === 1 ? "O item saiu" : "Os itens saíram"} do deck e {match.rewards.broken.length === 1 ? "tem" : "têm"} 24 h para ser consertado na Oficina; depois disso {match.rewards.broken.length === 1 ? "desaparece" : "desaparecem"}.
        </p>
      )}
      {match.rewards.vip_would_get && (
        <p className="small">Com Dotinha+ esta partida rendia <b>+{match.rewards.vip_would_get.points} Pontos</b> e <b>+{match.rewards.vip_would_get.fragments} Fragmentos</b>. <a href="#/marizetes">Assine o Dotinha+</a></p>
      )}
      {match.rewards.vip_trial_days && (
        <p><b>Presente: {match.rewards.vip_trial_days} dias de Dotinha+ de cortesia!</b> Recompensa +50% e limites maiores.</p>
      )}
      {match.rewards.first_clear && (
        <p><b>1ª vitória na etapa!</b> <span className="ok">+{match.rewards.first_clear.points} Pontos · +{match.rewards.first_clear.fragments} Fragmentos · próxima etapa liberada</span></p>
      )}
      {match.rewards.circuit_clear && (
        <p><b>{match.rewards.circuit_clear.circuit} concluído!</b> {match.rewards.circuit_clear.chests} baú(s) abertos · +{match.rewards.circuit_clear.fragments} Fragmentos</p>
      )}
      {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
    </div>
  );
}
