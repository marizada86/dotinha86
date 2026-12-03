// Fim de partida: resultado e recompensas. Usado pelo replay (Replay.jsx) e pela janela da batalha (battle/).
const REASON = { throne: "por trono", bar: "por pontos, no tempo", pw: "no poder acumulado", tie_default: "no desempate" };
const PHASE_NAME = { early: "Early", mid: "Mid", late: "Late" };

export default function MatchOutcome({ match, actions }) {
  const r = match.rewards;
  if (r.casual) {   // partida de teste (PLAN-DOTA86-011): nada foi creditado; mostra o que uma conta normal ganharia
    const w = r.would_get;
    return (
      <div className={`panel ${match.won ? "ok" : "bad"}`}>
        <h2>{match.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""} <span className="tag warn">Teste</span></h2>
        <span className="muted">
          Partida de teste: nada foi creditado nem gasto.
          {match.mode === "pvp" && " Não conta no ranking, e o defensor não ganha nem perde nada."}
        </span>
        {w && <p className="small">Numa conta normal teria rendido +{w.points} Pontos · +{w.fragments} Fragmentos · +{w.pro_xp} XP por pro-player
          {w.first_clear && ` · 1ª vitória: +${w.first_clear.points} Pontos`}.</p>}
        {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
      </div>
    );
  }
  return (
    <div className={`panel ${match.won ? "ok" : "bad"}`}>
      <h2>{match.won ? "Vitória" : "Derrota"} {REASON[match.reason] ?? ""} <span className="muted">({PHASE_NAME[match.ended_phase] ?? match.ended_phase})</span></h2>
      {match.mode === "pvp" && (
        <p className="small" style={{ margin: 0 }}>
          {r.rating
            ? <>Ranking: {Math.round(r.rating.before)} → <b>{Math.round(r.rating.after)}</b> ({r.rating.after >= r.rating.before ? "+" : "−"}{Math.abs(Math.round(r.rating.after - r.rating.before))}) · {r.rating.rank}</>
            : "Sem efeito no ranking (bot, fora da faixa ou já 3 vezes hoje contra este jogador)."}
        </p>
      )}
      <span className="muted">
        +{match.rewards.points} Pontos · +{match.rewards.fragments} Fragmentos · +{match.rewards.pro_xp ?? 0} XP por pro-player
        {!match.rewards.full_reward && " · recompensa reduzida (limite diário)"} · {match.rewards.worn_cards.length} itens desgastados
        {match.rewards.auto_repair > 0 && ` · reparo automático antes da partida: −${match.rewards.auto_repair} Fragmentos`}
      </span>
      {match.rewards.vip_would_get && (
        <p className="small">Com Dotinha+ esta partida rendia <b>+{match.rewards.vip_would_get.points} Pontos</b> e <b>+{match.rewards.vip_would_get.fragments} Fragmentos</b>. <a href="#/marizetes">Assine o Dotinha+</a></p>
      )}
      {match.rewards.vip_trial_days && (
        <p><b>Presente: {match.rewards.vip_trial_days} dias de Dotinha+ de cortesia!</b> Recompensa +50% e limites maiores.</p>
      )}
      {match.rewards.first_clear && (
        <p><b>1ª vitória na etapa!</b> +{match.rewards.first_clear.points} Pontos · +{match.rewards.first_clear.fragments} Fragmentos · próxima etapa liberada</p>
      )}
      {match.rewards.circuit_clear && (
        <p><b>{match.rewards.circuit_clear.circuit} concluído!</b> {match.rewards.circuit_clear.chests} baú(s) abertos · +{match.rewards.circuit_clear.fragments} Fragmentos</p>
      )}
      {actions && <div className="row" style={{ marginTop: 8 }}>{actions}</div>}
    </div>
  );
}
