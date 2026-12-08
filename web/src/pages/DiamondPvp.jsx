import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import BattleOverlay from "../battle/BattleOverlay.jsx";
import { diamonds } from "./VipShop.jsx";
import { attackDecks } from "../defense.js";

const STATE = {
  invited: "Aguardando aceite", ready: "Ambos aceitaram", running: "Concluindo",
  settled: "Liquidado", returned: "Encerrado",
};
const REASON = {
  expired: "Prazo encerrado", no_result: "Falha técnica: reservas devolvidas", restricted: "Convite indisponível",
  account_removed: "Participante indisponível", draw: "Empate", invalid: "Resultado inválido",
  forfeit: "Desistência", cancel: "Cancelado", decline: "Recusado",
};
const when = (iso) => new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });

function Terms({ stake, total, fee, prize, minutes }) {
  return <div className="grid">
    <p><b>{diamonds(stake)}</b> por jogador · {diamonds(total)} no total. Prêmio de <b>{diamonds(prize)}</b> e taxa de {diamonds(fee)}.</p>
    {minutes && <p>Convite válido por {minutes} minutos.</p>}
    <p>Antes do início, cancelar libera as duas reservas. Ao iniciar, o resultado é decidido na hora, no servidor, e não há como desfazê-lo: fechar a tela ou recarregar não devolve a participação. Só empate ou falha técnica do servidor devolve o saldo.</p>
  </div>;
}

function DeckPicker({ decks, value, change, disabled }) {
  return <label className="field"><span>Deck salvo</span>
    <select disabled={disabled} value={value} onChange={(event) => change(event.target.value)}>
      <option value="">Escolha o deck</option>
      {attackDecks(decks).map((deck) => <option key={deck.id} value={deck.id}>{deck.name}</option>)}
    </select>
  </label>;
}

export default function DiamondPvp({ ctx }) {
  const [data, setData] = useState(null);
  const [decks, setDecks] = useState([]);
  const [deck, setDeck] = useState("");
  const [nick, setNick] = useState("");
  const [stake, setStake] = useState(5);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [battle, setBattle] = useState(null);      // { match, live }: janela da batalha do duelo
  const pending = useRef(null);
  const actionLock = useRef(false);
  const load = async () => {
    const { closed } = await api("pvp-diamonds/reconcile", {});
    if (closed) await ctx.refresh();
    setData(await api("pvp-diamonds"));
  };
  useEffect(() => {
    load().catch((failure) => setError(failure.message));
    if (ctx.me.diamond_pvp) api("decks").then(setDecks, (failure) => setError(failure.message));
  }, []);

  const run = async (work) => {
    if (actionLock.current) return;
    actionLock.current = true;
    setBusy(true);
    setError("");
    try {
      await work();
      await load();
      await ctx.refresh();
    } catch (failure) {
      setError(failure.message);
    } finally {
      actionLock.current = false;
      setBusy(false);
    }
  };
  const invite = (event) => {
    event.preventDefault();
    return run(async () => {
      const terms = data.terms.options.find((option) => option.stake === stake);
      if (!await ctx.confirm({ title: `Convidar ${nick.trim()}`, confirmLabel: "Confirmar convite",
        body: <Terms {...terms} minutes={data.terms.invite_minutes} /> })) return;
      const key = `${nick.trim().toLowerCase()}:${deck}:${stake}`;
      if (pending.current?.key !== key) pending.current = { key, nonce: crypto.randomUUID() };
      await api("pvp-diamonds", { nick: nick.trim(), deck: Number(deck), stake, nonce: pending.current.nonce, confirmed: true });
      pending.current = null;
      setNick("");
    });
  };
  const respond = (row, action) => run(async () => {
    if (action === "accept" && !await ctx.confirm({ title: `Aceitar convite de ${row.sender}`,
      confirmLabel: `Reservar ${diamonds(row.stake)}`, body: <Terms {...row} /> })) return;
    if (action === "start" && !await ctx.confirm({ title: "Iniciar a partida?",
      confirmLabel: "Iniciar e decidir agora", body: <p>O resultado é decidido na hora e não pode ser desfeito: o vencedor recebe {diamonds(row.prize)}. Fechar a tela não devolve a participação.</p> })) return;
    const out = await api(`pvp-diamonds/${row.id}`, { action, ...(action === "accept" ? {
      deck: Number(deck), stake: row.stake, confirmed: true,
    } : {}) });
    // o resultado já foi decidido no início: a janela abre na hora e, se for fechada, a tela trava até o fim do combate
    if (action === "start" && out.battle) setBattle({ match: await api(`pvp-diamonds/${out.id}/battle`), live: true });
  });
  const watch = (row) => run(async () => setBattle({ match: await api(`pvp-diamonds/${row.id}/battle`), live: false }));

  return <div className="grid">
    {battle && <BattleOverlay match={battle.match} cat={ctx.cat} lock={battle.live} quick={!!ctx.me.perks?.includes("replay_fast")}
      onClose={() => setBattle(null)}
      actions={<button type="button" className="primary" onClick={() => setBattle(null)}>Continuar</button>} />}
    <h1>Desafio apostado</h1>
    <p className="muted" style={{ margin: 0 }}>Ensaio com Diamantes de teste: nada aqui vale Diamantes de verdade.</p>
    {error && <p className="error" role="alert">{error}</p>}
    {data && !data.enabled && <p>Ensaio indisponível neste ambiente.</p>}
    {data?.enabled && <>
      <div className="panel row">
        <strong>{diamonds(data.available)} de teste disponíveis</strong>
        <span>{diamonds(data.reserved)} em reserva</span>
        <button type="button" className="ghost" disabled={busy} onClick={() => run(async () => {})}>Atualizar</button>
      </div>
      {data.can_invite && <section className="panel grid">
        <h2>Convidar jogador</h2>
        <form className="row" onSubmit={invite}>
          <label className="field"><span>Nick do adversário</span>
            <input maxLength={16} value={nick} onChange={(event) => setNick(event.target.value)} required disabled={busy} />
          </label>
          <DeckPicker decks={decks} value={deck} change={setDeck} disabled={busy} />
          <label className="field"><span>Participação por jogador</span>
            <select value={stake} disabled={busy} onChange={(event) => setStake(Number(event.target.value))}>
              {data.terms.options.map(({ stake }) => <option key={stake} value={stake}>{diamonds(stake)}</option>)}
            </select>
          </label>
          <button type="submit" className="primary" disabled={busy || !deck || !nick.trim()}>Revisar convite</button>
        </form>
      </section>}
      <section className="grid">
        <h2>Duelos</h2>
        {!data.duels.length && <p className="muted">Nenhum duelo.</p>}
        {data.duels.map((row) => <article key={row.id} className="panel grid">
          <strong>{row.sender || "Conta indisponível"} × {row.recipient || "Conta indisponível"}</strong>
          <div className="row">
            <span>{STATE[row.status]}</span>
            <span>{diamonds(row.stake)} por jogador · prêmio de {diamonds(row.prize)} · taxa de {diamonds(row.fee)}</span>
            {row.power_gap !== null && <span>Diferença de poder {row.power_gap.toLocaleString("pt-BR")}</span>}
            {row.reason && <span>{REASON[row.reason] ?? "Resultado do servidor"}</span>}
            {row.winner && <strong>Vencedor: {row.winner === "A" ? row.sender : row.recipient}</strong>}
          </div>
          {["invited", "ready"].includes(row.status) && <span className="small muted">Válido até {when(row.expires)}</span>}
          {row.status === "invited" && !row.sent_by_you && <div className="row">
            <DeckPicker decks={decks} value={deck} change={setDeck} disabled={busy} />
            <button type="button" className="primary" disabled={busy || !deck} onClick={() => respond(row, "accept")}>Revisar aceite</button>
            <button type="button" disabled={busy} onClick={() => respond(row, "decline")}>Recusar</button>
          </div>}
          {(row.status === "ready" || row.status === "invited" && row.sent_by_you) && <div className="row">
            {row.status === "ready" && <button type="button" className="primary" disabled={busy} onClick={() => respond(row, "start")}>Iniciar partida</button>}
            <button type="button" disabled={busy} onClick={() => respond(row, "cancel")}>Cancelar duelo</button>
          </div>}
          {row.battle && <div className="row">
            <button type="button" data-duel-battle disabled={busy} onClick={() => watch(row)}>Ver batalha</button>
          </div>}
          {row.status === "running" && <div className="row">
            <button type="button" className="primary" disabled={busy} onClick={() => respond(row, "resolve")}>Ver resultado</button>
          </div>}
        </article>)}
      </section>
    </>}
  </div>;
}
