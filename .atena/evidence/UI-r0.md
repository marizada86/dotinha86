---
id: UI-r0
spec: SPEC-DOTA86-009 (fase 0)
date: 2026-11-30
tool: tools/ui_shots.py (Playwright + Microsoft Edge), conta de teste e2e159567 (1 deck, 12 partidas, itens quebrados) e conta nova ui_novo_r0
images: .atena/generated/ui-r0 (antes), .atena/generated/ui-r0-novo (antes, conta nova), .atena/generated/ui-r0b (depois). Fora do git; regenerar com a ferramenta.
---

# UI-r0: primeira vez do site no navegador e correções da fase 0

## Achados que só apareceram no navegador

| # | Achado | Causa | Estado |
|---|---|---|---|
| N1 | **O site no Docker servia CSS e JS antigos**: mudanças em `web/src` não chegavam ao navegador | No Windows, a pasta montada não avisa mudanças ao Vite | Corrigido: `DOTA86_WEB_POLL=1` no `docker-compose.yml` liga a verificação por intervalo (`vite.config.js`) |
| N2 | Celular (390 px): página com 601 px de largura; topo espremido em pílulas de 3 linhas | coluna `1fr` da grade crescia com o conteúdo; topo sem quebra | Corrigido: `minmax(0, 1fr)`, topo com `flex-wrap`, tabelas roláveis. Medido: 390 px |
| N3 | "recompensa cheia 12/10" no topo e no Início | contador passa do limite | Corrigido: "esgotada hoje" no topo; Início mostra 10/10 e "as próximas rendem 25%" (valor da API) |
| N4 | Coleção quase toda em vermelho: todo pro Comum mostrava "teto 10" como alarme | regra `cap < 20 → bad` | Corrigido: teto do pro é informação (cinza); potencial de herói < 100% continua em vermelho (perda real) |
| N5 | Item com durabilidade 0 mostrava só "0/3" e barra vazia | sem estado "quebrado" | Corrigido: "quebrado: repare na Loja de combate" em vermelho |
| N6 | 404 no console | falta favicon | Fica para a fase 1 (ícones) |

## Correções do escopo da fase 0

| Item | Estado |
|---|---|
| "5 cartas por baú" → lê `chest_cards` e `chest_odds` da API (motor dá 7) | feito |
| Códigos da API → mensagens (mapa único `ERROR_TEXT` em `api.js`; rede, 5xx e 403 sem corpo com texto próprio) | feito |
| `:focus-visible` global; carta clicável com `tabIndex`, `aria-pressed`, Enter/Espaço | feito |
| Toast em zona `role="status"` / `aria-live="polite"` | feito |
| Coleção não mostra "nenhuma carta" enquanto carrega | feito |
| `prefers-reduced-motion` zera transições e animações | feito |
| Aviso de fan game na entrada e na barra lateral (escondido na faixa do celular) | feito |

## Verificação

- Build do front (`vite build` no container `web`): ok.
- Testes da API: 66 ok. Testes do motor: 68 ok.
- Console: só 401 antes do login (esperado) e o 404 do favicon (N6).

## Critérios do PLAN-008

U1 parcial (foco e cartas; selects e botões nativos já tinham teclado) · U4 ok · U5 parcial (sem estouro em
390 px; a faixa de navegação rola de lado até a fase 1) · U7 ok para as animações atuais. U2, U3 e U6 ficam para
as fases 1, 2 e 7.

## O que as capturas confirmam para as próximas fases

- O Deck é um muro de `<select>` (computador e celular): fase 2 continua sendo a prioridade.
- No PvE, etapas bloqueadas mostram "(−271 seu)" esmaecido em vermelho: trocar por "Você 616 · Bot 887" (fase 3).
- Botão primário desabilitado ("Abrir grátis (0)") fica marrom e parece clicável: tratar no componente Botão (fase 1).
