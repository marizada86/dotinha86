// Componentes padrão da bíblia visual (§7), SPEC-DOTA86-009 fase 1.
// Botão, Tag e Painel são só CSS (button.primary/.danger/.ghost, .tag, .panel + h3); aqui ficam os que têm
// comportamento: Moeda, Contador do dia, Abas, Modal de confirmação, Toast, Estado vazio, Esqueleto e Seletor
// de carta.
import { tint } from "./tint.jsx";
import { createContext, useCallback, useContext, useEffect, useId, useMemo, useRef, useState } from "react";
import Card from "./Card.jsx";
import { RARITIES, RARITY_LABEL, cardInfo } from "./api.js";
import { Glyph } from "./Icons.jsx";
import { ATTR_LABEL } from "./cardStats.js";
import { ownSet } from "./ownArt.js";

const n = (v) => Number(v ?? 0).toLocaleString("pt-BR");

// ---------------------------------------------------------------- Moeda
export const COIN = {
  points: { icon: "coin", label: "Pontos", hint: "Pontos: vêm das partidas. Compram baús e cartas na Loja." },
  fragments: { icon: "crystal", label: "Fragmentos", hint: "Fragmentos: vêm de desmontar cartas e das vitórias. Gastos na Oficina (Forja, fusão, reparo, treino)." },
};
export function Coin({ kind, value, compact = false, hint }) {
  const c = COIN[kind];
  return (
    <span className={`coin ${kind}`} title={hint ?? c.hint} aria-label={`${n(value)} ${c.label}`}>
      <Glyph id={c.icon} size={18} />
      <b>{n(value)}</b>
      {!compact && <span className="coin-label">{c.label}</span>}
    </span>
  );
}

// ---------------------------------------------------------------- Contador do dia (anel de progresso)
export function DayCounter({ label, value, cap, hint, onClick, doneText }) {
  const pct = cap ? Math.min(1, value / cap) : 0;
  const done = cap && value >= cap;
  const R = 7, C = 2 * Math.PI * R;
  const body = (
    <>
      <svg className="ring" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
        <circle cx="10" cy="10" r={R} className="track" />
        <circle cx="10" cy="10" r={R} className="fill" strokeDasharray={`${C * pct} ${C}`} transform="rotate(-90 10 10)" />
      </svg>
      <span>{label}</span>
      <b>{done && doneText ? doneText : `${value}/${cap}`}</b>
    </>
  );
  const cls = `day ${done ? "done" : ""}`;
  return onClick
    ? <button type="button" className={cls} title={hint} onClick={onClick} disabled={done}>{body}</button>
    : <span className={cls} title={hint}>{body}</span>;
}

// ---------------------------------------------------------------- Abas (setas do teclado trocam de aba)
export function Tabs({ tabs, value, onChange, label, guide }) {
  const refs = useRef({});
  const key = (e, i) => {
    const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    const next = tabs[(i + d + tabs.length) % tabs.length];
    onChange(next.id);
    refs.current[next.id]?.focus();
  };
  return (
    <div className="tabs" role="tablist" aria-label={label} data-guide={guide}>
      {tabs.map((t, i) => (
        <button key={t.id} ref={(el) => { refs.current[t.id] = el; }} type="button" role="tab" data-guide={guide && `${guide}.${t.id}`}
          aria-selected={value === t.id} tabIndex={value === t.id ? 0 : -1}
          className={value === t.id ? "on" : ""} onClick={() => onChange(t.id)} onKeyDown={(e) => key(e, i)}>
          {t.label}{t.count != null && <span className="count">{t.count}</span>}
        </button>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------- Fechar ao clicar fora (PLAN-DOTA86-022 U1)
// <dialog> modal: o clique no fundo (::backdrop) ou na margem interna chega com target = o próprio <dialog>.
// Só conta o clique do ponteiro fora do retângulo (Enter num botão interno chega com x = y = 0 e não fecha).
export function closeOnBackdrop(onClose) {
  return (e) => {
    if (e.target !== e.currentTarget) return;
    const r = e.currentTarget.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) onClose();
  };
}

// Painel que não é <dialog> (a lateral do Guia): fecha no clique do ponteiro fora dele. `ignore` são seletores de quem
// pode ser clicado sem fechar (o botão que abre o painel, balões e diálogos por cima). `active` falso desliga.
export function useDismissOutside(active, onClose, ref, ignore = "") {
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    if (!active) return undefined;
    const sel = ["dialog", "[data-keeps-panel]", ignore].filter(Boolean).join(",");
    const on = (e) => {
      const t = e.target;
      if (!(t instanceof Element) || !t.isConnected) return;
      if (ref.current?.contains(t) || t.closest(sel)) return;
      if (e.button != null && e.button !== 0) return;                 // só o botão principal
      close.current();
    };
    document.addEventListener("pointerdown", on, true);
    return () => document.removeEventListener("pointerdown", on, true);
  }, [active, ref, ignore]);
}

// ---------------------------------------------------------------- Modal de confirmação (substitui window.confirm)
const ConfirmCtx = createContext(null);
export const useConfirm = () => useContext(ConfirmCtx);

export function ConfirmProvider({ children }) {
  const [req, setReq] = useState(null);
  const ref = useRef(null);
  const confirm = useCallback((opts) => new Promise((resolve) => setReq({ ...opts, resolve })), []);
  useEffect(() => { if (req) ref.current?.showModal(); }, [req]);
  const close = (ok) => {
    ref.current?.close();
    req?.resolve(ok);
    setReq(null);
  };
  return (
    <ConfirmCtx.Provider value={confirm}>
      {children}
      {req && (
        <dialog ref={ref} className="modal" aria-labelledby="confirm-title" onCancel={(e) => { e.preventDefault(); close(false); }}
          onClick={closeOnBackdrop(() => close(false))}>
          <h2 id="confirm-title">{req.title}</h2>
          {req.body && <div className="modal-body">{req.body}</div>}
          {req.irreversible && <p className="small bad"><Glyph id="alert" size={14} /> Não dá para desfazer.</p>}
          <div className="modal-actions">
            <button type="button" className="ghost" onClick={() => close(false)} autoFocus>Cancelar</button>
            <button type="button" className={req.danger ? "danger" : "primary"} onClick={() => close(true)}>{req.confirmLabel ?? "Confirmar"}</button>
            {/* terceira saída: fechar guardando o que mudou; a promessa responde "save" */}
            {req.saveLabel && <button type="button" className="primary" onClick={() => close("save")}>{req.saveLabel}</button>}
          </div>
        </dialog>
      )}
    </ConfirmCtx.Provider>
  );
}

// ---------------------------------------------------------------- Toast (4 s, pausa com o mouse em cima)
export function useToasts() {
  const [items, setItems] = useState([]);
  const notify = useCallback((text, kind = "ok") => {
    setItems((l) => [...l.slice(-2), { id: Math.random().toString(36).slice(2), text, kind }]);
  }, []);
  const dismiss = useCallback((id) => setItems((l) => l.filter((t) => t.id !== id)), []);
  return { items, notify, dismiss };
}

function ToastItem({ t, dismiss }) {
  const [paused, setPaused] = useState(false);
  useEffect(() => {
    if (paused) return undefined;
    const h = setTimeout(() => dismiss(t.id), 4000);
    return () => clearTimeout(h);
  }, [paused, t.id, dismiss]);
  return (
    <div className={`toast ${t.kind}`} onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}>
      <Glyph id={t.kind === "error" ? "alert" : "shield-ok"} size={16} />
      <span>{t.text}</span>
    </div>
  );
}

export function ToastZone({ items, dismiss }) {
  return (
    <div className="toast-zone" role="status" aria-live="polite">
      {items.map((t) => <ToastItem key={t.id} t={t} dismiss={dismiss} />)}
    </div>
  );
}

// ---------------------------------------------------------------- Estado vazio e Esqueleto
export function EmptyState({ icon = "chest", text, action, art }) {
  return (
    <div className={art ? "empty empty-with-art" : "empty"}>
      {art ? <img {...ownSet(art)} width="64" height="64" loading="lazy" alt="" /> : <Glyph id={icon} size={28} />}
      <p>{text}</p>
      {action && <button type="button" className="primary" data-guide={action.guide} onClick={action.onClick}>{action.label}</button>}
    </div>
  );
}

export function Skeleton({ cards = 0, lines = 0 }) {
  return (
    <div className="skel" aria-busy="true" aria-label="Carregando">
      {cards > 0 && <div className="cards">{Array.from({ length: cards }, (_, i) => <div key={i} className="sk sk-card" />)}</div>}
      {Array.from({ length: lines }, (_, i) => <div key={i} className="sk sk-line" style={{ width: `${90 - (i % 3) * 18}%` }} />)}
    </div>
  );
}

// ---------------------------------------------------------------- Seletor de carta (gaveta; folha inferior no celular)
// cards: cartas candidatas; reason(card) → texto curto do porquê da sugestão; onPick(card).
// rarityFilter=false esconde as fichas de raridade (lista de uma raridade só); toolbar: filtros próprios de quem chama.
export function CardPicker({ open, onClose, cat, cards, onPick, title = "Escolher carta", reason, blocked, rarityFilter = true, attributeFilter = false, positionFilter = false, positionContext, toolbar }) {
  const ref = useRef(null);
  const sid = useId();
  const [q, setQ] = useState("");
  const [rar, setRar] = useState(null);
  const [attr, setAttr] = useState(null);
  const [positionOnly, setPositionOnly] = useState(false);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) {
      setQ("");
      setRar(null);
      setAttr(null);
      setPositionOnly(false);
      d.showModal();
    }
    if (!open && d.open) d.close();
  }, [open]);
  const shown = useMemo(() => {
    const t = q.trim().toLowerCase();
    return cards.filter((c) => {
      const category = c.kind === "item" ? cat.item[c.card_id]?.category : null;
      const cardAttr = category === "universal" ? "uni" : category;
      const heroFits = c.kind !== "hero" || cat.hero[c.card_id]?.positions?.includes(positionContext);
      const proFits = c.kind !== "pro" || cat.pro[c.card_id]?.position === positionContext;
      return (!rar || c.rarity === rar) && (!attr || cardAttr === attr)
        && (!positionOnly || (heroFits && proFits))
        && (!t || cardInfo(cat, c).name.toLowerCase().includes(t));
    });
  }, [cards, cat, q, rar, attr, positionOnly, positionContext]);
  return (
    <dialog ref={ref} className="drawer" aria-labelledby={`${sid}-t`} onCancel={(e) => { e.preventDefault(); onClose(); }}
      onClick={closeOnBackdrop(onClose)}>
      <header className="drawer-head">
        <h2 id={`${sid}-t`}>{title}</h2>
        <button type="button" className="ghost icon" onClick={onClose} aria-label="Fechar"><Glyph id="close" size={18} /></button>
      </header>
      <input type="search" placeholder="buscar pelo nome" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Buscar carta" />
      {rarityFilter && (
        <div className="chips" role="group" aria-label="Raridade">
          <button type="button" className={`chip ${!rar ? "on" : ""}`} aria-pressed={!rar} onClick={() => setRar(null)}>Todas</button>
          {RARITIES.map((r) => (
            <button key={r} type="button" className={`chip ${rar === r ? "on" : ""}`} aria-pressed={rar === r} onClick={() => setRar(r)}>
              {RARITY_LABEL[r]}
            </button>
          ))}
        </div>
      )}
      {attributeFilter && (
        <div className="chips" role="group" aria-label="Atributo do item">
          <button type="button" className={`chip ${!attr ? "on" : ""}`} aria-pressed={!attr} onClick={() => setAttr(null)}>Todos</button>
          {Object.entries(ATTR_LABEL).map(([key, label]) => (
            <button key={key} type="button" className={`chip ${attr === key ? "on" : ""}`} aria-pressed={attr === key} onClick={() => setAttr(key)}>
              {label}
            </button>
          ))}
        </div>
      )}
      {positionFilter && positionContext != null && (
        <div className="chips" role="group" aria-label="Posição do jogador">
          <button type="button" className={`chip ${!positionOnly ? "on" : ""}`} aria-pressed={!positionOnly} onClick={() => setPositionOnly(false)}>Todas</button>
          <button type="button" className={`chip ${positionOnly ? "on" : ""}`} aria-pressed={positionOnly} onClick={() => setPositionOnly(true)}>Aptos à Pos {positionContext}</button>
        </div>
      )}
      {toolbar}
      <div className="drawer-list">
        {shown.length === 0 && <EmptyState icon="chest" text="Nenhuma carta com esse filtro." />}
        {shown.map((c) => (
          <div key={c.id} className={`pick ${blocked?.(c) ? "blocked" : ""}`}>
            <Card size="s" cat={cat} card={c} onClick={blocked?.(c) ? undefined : () => { onPick(c); onClose(); }} />
            {blocked?.(c) ? <span className="small why bad"><Glyph id="alert" size={12} /> {blocked(c)}</span>
              : reason && <span className="small muted why">{tint(reason(c))}</span>}
          </div>
        ))}
      </div>
    </dialog>
  );
}
