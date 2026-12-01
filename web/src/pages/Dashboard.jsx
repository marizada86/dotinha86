import { useEffect, useState } from "react";
import { api, vipCap } from "../api.js";

export default function Dashboard({ ctx }) {
  const { me, go, refresh, notify } = ctx;
  const [decks, setDecks] = useState([]);
  const [previews, setPreviews] = useState({});
  const [matches, setMatches] = useState([]);
  const [error, setError] = useState("");

  const load = async () => {
    const ds = await api("decks");
    setDecks(ds);
    setMatches(await api("matches"));
    const pv = {};
    for (const d of ds.slice(0, 3)) pv[d.id] = await api(`decks/${d.id}/preview`).catch(() => null);
    setPreviews(pv);
  };
  useEffect(() => { load().catch((e) => setError(e.message)); }, []);

  const autoRepair = async (deck) => {
    try {
      const cost = previews[deck.id].reparo.cost;
      const ok = await ctx.confirm({
        title: "Reparar o deck", confirmLabel: `Reparar por ${cost} Fragmentos`,
        body: <p>Todos os itens do deck <b>{deck.name}</b> voltam à durabilidade máxima por <b>{cost} Fragmentos</b>.</p>,
      });
      if (!ok) return;
      await api(`decks/${deck.id}/auto-repair`, { expected_cost: cost });
      notify("Deck reparado");
      await refresh();
      await load();
    } catch (e) { setError(e.message); }
  };

  const t = me.today;
  const wins = matches.filter((m) => m.won).length;
  return (
    <div className="grid">
      <h1>Olá, {me.username}</h1>
      {error && <div className="error">{error}</div>}
      <div className="grid cols-3">
        <div className="panel">
          <h3>Carteira</h3>
          <div className="stat">{me.points} <span className="small muted">Pontos</span></div>
          <div className="stat">{me.fragments} <span className="small muted">Fragmentos</span></div>
          <p className="small muted">Pontos vêm do combate e compram baús e cartas. Fragmentos vêm de desmontar cartas e de vitórias, e pagam fusão, reparo e treino.</p>
        </div>
        <div className="panel">
          <h3>Hoje</h3>
          <p>Partidas com recompensa cheia: <b>{Math.min(t.full_reward_matches, t.full_reward_cap)}/{t.full_reward_cap}</b>
            {t.full_reward_matches >= t.full_reward_cap && <span className="small muted"> · as próximas rendem {Math.round(me.prices.after_cap_mult * 100)}%</span>}</p>
          <p>Baús grátis: <b>{t.free_chests_claimed}/{t.free_chests_cap}</b>{vipCap(me, "free_chests")} · comprados: <b>{t.chests_bought}/{t.chests_cap}</b>{vipCap(me, "chests")}</p>
          <p>Cartas avulsas: <b>{t.singles_bought}/{t.singles_cap}</b>{vipCap(me, "singles")} · Forja: <b>{t.forges}/{t.forges_cap}</b>{vipCap(me, "forges")}</p>
          {!me.vip && <p className="small"><a href="#/marizetes">Com DOTA86+: +50% de recompensa e limites maiores →</a></p>}
          <p>Circuito PvE: <b>{me.pve.cleared}/{me.pve.total}</b> etapas vencidas</p>
          <div className="row">
            <button onClick={() => go("loja")}>Abrir baús</button>
            <button className="primary" onClick={() => go("pve")}>Jogar PvE</button>
          </div>
        </div>
        <div className="panel">
          <h3>Últimas partidas</h3>
          {matches.length === 0 ? <p className="muted">Nenhuma ainda.</p> : (
            <>
              <p>{wins} vitórias em {matches.length}</p>
              {matches.slice(0, 4).map((m) => (
                <p key={m.id} className="small">
                  <span className={m.won ? "ok" : "bad"}>{m.won ? "Vitória" : "Derrota"}</span> · {m.opponent} ·{" "}
                  <a href={`#/partidas?${m.id}`}>replay</a>
                </p>
              ))}
            </>
          )}
        </div>
      </div>
      <div className="panel">
        <h3>Seus decks</h3>
        {decks.length === 0 ? (
          <p>Você ainda não tem deck. <a href="#/decks">Monte o primeiro</a> com as cartas dos baús iniciais.</p>
        ) : (
          <table>
            <thead><tr><th>Deck</th><th>Poder efetivo</th><th>Reparo</th><th /></tr></thead>
            <tbody>
              {decks.map((d) => {
                const pv = previews[d.id];
                return (
                  <tr key={d.id}>
                    <td>{d.name}</td>
                    <td>{pv ? pv.potenciais.poder_efetivo : "—"}</td>
                    <td>{pv ? (pv.reparo.cost ? `${pv.reparo.cards.length} itens · ${pv.reparo.cost} Fragmentos` : "em dia") : "—"}</td>
                    <td className="row">
                      {pv && pv.reparo.cost > 0 && (
                        <button onClick={() => autoRepair(d)} disabled={me.fragments < pv.reparo.cost}>Reparar tudo</button>
                      )}
                      <button onClick={() => go(`decks?${d.id}`)}>Editar</button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
