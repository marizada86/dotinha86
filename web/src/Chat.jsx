import { useCallback, useEffect, useRef, useState } from "react";
import { api, gold } from "./api.js";
import { MarketCard } from "./pages/Trades.jsx";
import "./chat.css";

const POLL = 15000;
const MAX_LOADED = 90;
const REPORT_REASONS = [["harassment", "Assédio ou ofensa"], ["spam", "Spam"], ["other", "Outro"]];
const clock = new Intl.DateTimeFormat("pt-BR", { hour: "2-digit", minute: "2-digit" });
const CHANNELS = [["general", "Geral"], ["trades", "Trocas"], ["auctions", "Leilões"]];
const isActivity = (tab) => tab === "mentions" || tab === "replies";

export default function Chat({ hidden, cat, marketEnabled }) {
  const [available, setAvailable] = useState(false);
  const [unread, setUnread] = useState(0);
  const [open, setOpen] = useState(false);
  const [share, setShare] = useState(null);
  const launcher = useRef(null);
  const restoreFocus = useRef(false);
  const status = useCallback(async () => {
    try {
      const value = await api("chat/status");
      setAvailable(value.available);
      setUnread(value.unread);
      if (!value.available) setOpen(false);
    } catch { /* a disponibilidade do chat não afeta o restante do jogo */ }
  }, []);

  useEffect(() => { status(); }, [status]);
  useEffect(() => {
    if (!available || !marketEnabled) return;
    const openShare = (event) => {
      const value = event.detail;
      if (!value || !["trades", "auctions"].includes(value.channel)) return;
      setShare(value);
      setOpen(true);
    };
    window.addEventListener("market-chat-share", openShare);
    return () => window.removeEventListener("market-chat-share", openShare);
  }, [available, marketEnabled]);
  useEffect(() => {
    if (open || hidden || !restoreFocus.current) return;
    restoreFocus.current = false;
    launcher.current?.focus();
  }, [open, hidden]);
  useEffect(() => {
    if (!available || open || hidden) return;
    const timer = setInterval(() => { if (!document.hidden) status(); }, 60000);
    return () => clearInterval(timer);
  }, [available, open, hidden, status]);

  function close() {
    restoreFocus.current = true;
    setOpen(false);
  }

  if (!available) return null;
  return <div className="chat-widget" hidden={hidden}>
    <button ref={launcher} type="button" className="chat-launcher" aria-expanded={open} aria-controls="chat-panel"
      hidden={open} onClick={() => setOpen(true)}>
      Chat {unread > 0 && <span className="tag" aria-label={`${unread} avisos não lidos`}>{unread}</span>}
    </button>
    <ChatPanel active={open && !hidden} onClose={close} onUnread={setUnread} onDenied={status}
      cat={cat} marketEnabled={marketEnabled} share={share} clearShare={setShare} />
  </div>;
}

function ChatPanel({ active, onClose, onUnread, onDenied, cat, marketEnabled, share, clearShare }) {
  const [expanded, setExpanded] = useState(false);
  const [tab, setTab] = useState("general");
  const [cursor, setCursor] = useState(null);
  const [history, setHistory] = useState([]);
  const [feed, setFeed] = useState(null);
  const [activity, setActivity] = useState(null);
  const [text, setText] = useState("");
  const [reply, setReply] = useState(null);
  const [reportId, setReportId] = useState(null);
  const [reportCategory, setReportCategory] = useState("harassment");
  const [suggestions, setSuggestions] = useState([]);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const [notice, setNotice] = useState("");
  const [connected, setConnected] = useState(false);
  const [highlight, setHighlight] = useState(null);
  const feedRef = useRef(null);
  const listing = useRef(null);
  const panel = useRef(null);
  const closeButton = useRef(null);
  const input = useRef(null);
  const retry = useRef(null);
  const revision = useRef(0);
  const mention = text.match(/(?:^|\s)@([A-Za-z0-9_-]{1,16})$/)?.[1];
  const channelView = !isActivity(tab);
  const selectedShare = marketEnabled && share?.channel === tab ? share : null;

  const refresh = useCallback(async (reset = false) => {
    const request = ++revision.current;
    try {
      if (isActivity(tab)) {
        const value = await api("chat/activity");
        if (request !== revision.current) return;
        setActivity(value);
        onUnread(value.unread);
      } else {
        const old = reset ? null : feedRef.current;
        const query = new URLSearchParams();
        if (tab !== "general") query.set("channel", tab);
        if (cursor) query.set("before", String(cursor));
        else if (old?.messages.length) {
          query.set("after", String(old.messages.at(-1).id));
          query.set("check", old.messages.map(({ id }) => id).join(","));
        }
        const value = await api(`chat/feed?${query}`);
        if (request !== revision.current) return;
        const stayAtEnd = cursor === null && (!listing.current ||
          listing.current.scrollHeight - listing.current.scrollTop - listing.current.clientHeight < 90);
        const merged = query.has("after") ? [...value.checked, ...value.messages] : value.messages;
        const next = { ...value, messages: merged.slice(-MAX_LOADED),
          has_older: value.has_older || Boolean(query.has("after") && old?.has_older) || merged.length > MAX_LOADED };
        feedRef.current = next;
        setFeed(next);
        onUnread(value.unread);
        if (stayAtEnd) requestAnimationFrame(() => { if (listing.current) listing.current.scrollTop = listing.current.scrollHeight; });
      }
      setConnected(true);
    } catch (error) {
      if (request !== revision.current) return;
      setConnected(false);
      if (error.status === 403) { feedRef.current = null; setFeed(null); setActivity(null); onDenied(); }
    }
  }, [cursor, tab, onUnread, onDenied]);

  useEffect(() => {
    if (!active) return;
    void refresh(true);
    const timer = setInterval(() => { if (!document.hidden) void refresh(); }, POLL);
    return () => { clearInterval(timer); revision.current += 1; };
  }, [active, refresh]);
  useEffect(() => { if (active) closeButton.current?.focus(); }, [active]);
  useEffect(() => {
    if (!active || !window.visualViewport) return;
    const viewport = window.visualViewport;
    const resize = () => panel.current?.style.setProperty("--chat-viewport-height", `${viewport.height}px`);
    resize();
    viewport.addEventListener("resize", resize);
    return () => viewport.removeEventListener("resize", resize);
  }, [active]);
  useEffect(() => {
    if (!active || !mention || isActivity(tab)) { setSuggestions([]); return; }
    let current = true;
    const timer = setTimeout(() => api(`chat/suggestions?q=${encodeURIComponent(mention)}`).then(({ nicks }) => {
      if (current) setSuggestions(nicks);
    }).catch(() => { if (current) setSuggestions([]); }), 150);
    return () => { current = false; clearTimeout(timer); };
  }, [active, mention, tab]);
  useEffect(() => {
    if (share && marketEnabled) {
      setTab(share.channel);
      setCursor(null);
      setHistory([]);
      setReply(null);
    }
  }, [share, marketEnabled]);
  useEffect(() => {
    if (highlight && active) listing.current?.querySelector(`[data-message="${highlight}"]`)?.scrollIntoView({ block: "center" });
  }, [highlight, feed, active]);

  function view(nextTab, nextCursor = null, previous = []) {
    setProblem("");
    if (nextTab !== tab) {
      setReply(null);
      if (!isActivity(nextTab)) { feedRef.current = null; setFeed(null); }
    }
    setTab(nextTab);
    setCursor(nextCursor);
    setHistory(previous);
  }

  async function run(path, payload, feedback, onSuccess) {
    setBusy(true);
    setProblem("");
    setNotice("");
    try {
      await api(`chat/${path}`, payload);
      onSuccess?.();
      setNotice(feedback);
      await refresh();
    } catch (error) {
      setProblem(error.message);
      if (error.status === 403) onDenied();
    } finally { setBusy(false); }
  }

  function send(event) {
    event.preventDefault();
    if (busy || (!text.trim() && !selectedShare) || feed?.paused || feed?.suspended) return;
    const payload = { message: text, reply_to: reply?.id ?? null, channel: tab, market_ref: selectedShare?.id ?? null };
    const key = JSON.stringify(payload);
    if (retry.current?.key !== key) retry.current = { key, nonce: crypto.randomUUID() };
    void run("send", { ...payload, nonce: retry.current.nonce }, "Mensagem enviada.", () => {
      retry.current = null;
      setText("");
      setReply(null);
      if (selectedShare) clearShare(null);
      if (cursor !== null) view(tab);
    });
  }

  const events = tab === "mentions" ? activity?.mentions : activity?.replies;
  const unread = (channelView ? feed?.unread : activity?.unread) ?? 0;
  const canSend = Boolean(feed && !feed.paused && !feed.suspended && !busy);

  return <section ref={panel} id="chat-panel" className={`chat-panel${expanded ? " chat-expanded" : ""}`} aria-label="Chat Geral" hidden={!active}
    onKeyDown={(event) => {
      if (event.key === "Escape") { event.stopPropagation(); onClose(); }
    }}>
    <header className="chat-header">
      <div><h2>Chat</h2><small className="muted">{connected ? "Conectado" : "Reconectando"}</small></div>
      <div className="chat-actions">
        <button type="button" disabled={!channelView || !feed || busy} aria-pressed={feed?.muted ?? false}
          onClick={() => run("silence", { muted: !feed.muted, channel: tab }, feed.muted ? "Avisos reativados." : "Canal silenciado.")}>{feed?.muted ? "Reativar avisos" : "Silenciar canal"}</button>
        <button type="button" className="chat-resize" aria-pressed={expanded} onClick={() => setExpanded(!expanded)}>{expanded ? "Reduzir" : "Expandir"}</button>
        <button type="button" ref={closeButton} onClick={onClose}>Recolher</button>
      </div>
    </header>
    <nav className="chat-tabs" aria-label="Seções do chat">
      {CHANNELS.slice(0, marketEnabled ? CHANNELS.length : 1).map(([key, title]) => <button type="button" key={key} disabled={busy}
        aria-pressed={tab === key} onClick={() => { setHighlight(null); view(key); }}>{title}</button>)}
      <button type="button" disabled={busy} aria-pressed={!channelView} onClick={() => view("mentions")}>Atividade{unread > 0 ? ` (${unread})` : ""}</button>
    </nav>
    {channelView ? <>
      {feed?.pinned && <p className="chat-pinned"><b>Fixado</b> {feed.pinned.body}</p>}
      <div className="chat-scroll" ref={listing} aria-label={`Mensagens · ${CHANNELS.find(([key]) => key === tab)?.[1]}`}>
        <div className="chat-actions">
          {feed?.has_older && feed.messages.length > 0 && <button type="button" disabled={busy} onClick={() => view(tab, feed.messages[0].id, [...history, cursor])}>Mais antigas</button>}
          {history.length > 0 && <button type="button" disabled={busy} onClick={() => view(tab, history.at(-1), history.slice(0, -1))}>Mais recentes</button>}
          {cursor !== null && <button type="button" disabled={busy} onClick={() => { setHighlight(null); view(tab); }}>Ir ao fim</button>}
        </div>
        {!feed && <p className="muted">Aguardando mensagens…</p>}
        {feed && !feed.messages.length && <p className="muted">Nenhuma mensagem nesta página.</p>}
        {feed?.messages.map((message) => <article key={message.id} data-message={message.id} className={`chat-message${highlight === message.id ? " chat-highlight" : ""}`}>
          <div className="chat-message-meta"><b>{message.author}{message.mine ? " · você" : ""}</b><time dateTime={message.created}>{clock.format(new Date(message.created))}</time></div>
          {message.reply && <blockquote><b>{message.reply.author}</b> {message.reply.body}</blockquote>}
          <p>{message.body}</p>
          {message.market && <MarketReference cat={cat} value={message.market} />}
          <details className="chat-message-actions">
            <summary>Ações</summary>
            <div className="chat-actions">
              <button type="button" onClick={() => { setReply(message); input.current?.focus(); }}>Responder</button>
              {!message.mine && <>
                <button type="button" onClick={() => { setReportCategory("harassment"); setReportId(message.id); }}>Denunciar</button>
                <button type="button" disabled={busy} onClick={() => {
                  const muted = !feed.muted_players.includes(message.author);
                  void run("silence", { message_id: message.id, muted }, muted ? "Avisos desse jogador silenciados." : "Avisos desse jogador reativados.");
                }}>{feed.muted_players.includes(message.author) ? "Reativar jogador" : "Silenciar jogador"}</button>
                <button type="button" disabled={busy} onClick={() => run("block", { message_id: message.id }, "Jogador bloqueado.")}>Bloquear</button>
              </>}
            </div>
          </details>
          {reportId === message.id && <form className="chat-actions" onSubmit={(event) => {
            event.preventDefault(); void run("report", { message_id: message.id, category: reportCategory }, "Denúncia enviada.", () => setReportId(null));
          }}>
            <select aria-label="Categoria da denúncia" value={reportCategory} onChange={(event) => setReportCategory(event.target.value)}>
              {REPORT_REASONS.map(([key, label]) => <option key={key} value={key}>{label}</option>)}
            </select>
            <button type="submit" disabled={busy}>Enviar denúncia</button>
            <button type="button" onClick={() => setReportId(null)}>Cancelar</button>
          </form>}
        </article>)}
      </div>
    </> : <div className="chat-scroll" aria-label="Atividade do chat">
      <div className="chat-actions">
        <button type="button" disabled={busy} aria-pressed={tab === "mentions"} onClick={() => view("mentions")}>Marcações</button>
        <button type="button" disabled={busy} aria-pressed={tab === "replies"} onClick={() => view("replies")}>Respostas</button>
        {activity?.unread > 0 && <button type="button" disabled={busy} onClick={() => {
          const through = Math.max(0, ...[...activity.mentions, ...activity.replies].map((message) => message.id));
          if (through) void run("seen", { through }, "Atividade lida.");
        }}>Marcar como lida</button>}
      </div>
      {!events && <p className="muted">Carregando atividade…</p>}
      {events?.length === 0 && <p className="muted">Nenhuma atividade nesta seção.</p>}
      {events?.map((message) => <button key={message.id} type="button" disabled={busy} className="chat-activity-item" onClick={() => {
        setHighlight(message.id); view(message.channel || "general", message.id + 1);
      }}><b>{message.author}</b> {message.body}</button>)}
    </div>}
    {problem && <p className="chat-feedback bad" role="alert">{problem}</p>}
    {notice && <p className="chat-feedback" role="status">{notice}</p>}
    {channelView && <form className="chat-compose" onSubmit={send}>
      {selectedShare && <div className="chat-actions"><span>Compartilhar {selectedShare.title}</span>
        <button type="button" onClick={() => clearShare(null)}>Remover prévia</button></div>}
      {(feed?.paused || feed?.suspended) && <p className="muted">{feed.paused ? "Canal pausado pela moderação." : "Seu envio de mensagens está suspenso."}</p>}
      {reply && <div className="chat-actions"><span>Respondendo a {reply.author}</span><button type="button" onClick={() => setReply(null)}>Cancelar resposta</button></div>}
      {suggestions.length > 0 && <div className="chat-actions" aria-label="Sugestões de menção">
        {suggestions.map((nick) => <button type="button" key={nick} onClick={() => {
          setText((previous) => previous.replace(/@[A-Za-z0-9_-]+$/, `@${nick} `).slice(0, 200));
          setSuggestions([]);
          input.current?.focus();
        }}>@{nick}</button>)}
      </div>}
      <label className="sr-only" htmlFor="chat-message">Mensagem</label>
      <div className="chat-actions"><input ref={input} id="chat-message" value={text} maxLength={200} disabled={!canSend}
        onChange={(event) => setText(event.target.value)} placeholder="Mensagem" /><button type="submit" disabled={!canSend || (!text.trim() && !selectedShare)}>Enviar</button></div>
    </form>}
  </section>;
}

function MarketReference({ cat, value }) {
  if (value.state === "unavailable") return <p className="muted">Referência indisponível.</p>;
  return <div className="market-tile">
    <MarketCard cat={cat} card={value.card} />
    {value.amount && <small>{gold(value.amount)} Pontos · {value.state === "active"
      ? `até ${new Date(value.ends).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" })}` : "Encerrado"}</small>}
    {value.id ? <p><a href={`#/leilao/${value.id}`}>Abrir anúncio</a></p>
      : <p><a href={`#/trocas/${encodeURIComponent(value.nick)}`}>Abrir vitrine</a></p>}
  </div>;
}
