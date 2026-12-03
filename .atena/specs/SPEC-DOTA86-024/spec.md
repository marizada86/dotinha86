---
id: SPEC-DOTA86-024
title: Loja, lote B-002 (comprar de 1 a 8 e loja em três vitrines)
status: IMPLEMENTADA (2026-12-02, liberada pelo dono: "Libero o B-002"). Evidência em .atena/evidence/LOJA-B002.md; falta o dono ver (L7).
origem: .atena/vault/canon/PLAN-DOTA86-028-loja-vitrines-e-abertura.md §2, §3, §6 e §7 (L1, L5, L6)
---

# SPEC-DOTA86-024 — B-002: quantidade e vitrines

## 1. Escopo
**Dentro:** `count` em `POST /api/shop/chest`; redesenho da tela Loja; ordem e filtro do seletor do pacote avulso; textos
do Guia e do Manual; proposta de revisão da bíblia visual (rascunho).

**Fora:** Melhorias e "Abrir todos" (B-003). **Sem mudança de preço, limite, chance, banco, motor ou dependência.** Sem
arte nova.

## 2. API
- `POST /api/shop/chest` aceita `count`: inteiro de 1 a 8 (o limite DOTA86+ de baús do dia).
- Com `count`: resposta é **uma lista por baú** (`[[carta…], …]`). Sem `count`: resposta de hoje (`[carta…]`).
- **Tudo ou nada:** uma transação; se faltar saldo, limite ou baú do pacote inicial, nada é cobrado nem criado (400 com o
  motivo).
- Um lançamento por baú; sorte acumulada, métricas e conquistas contam como hoje.
- Vale para todas as origens (`paid`, `themed`, `free`, `starter`).

## 3. Tela
Ordem: pacote inicial (conta nova) → faixa do baú grátis → **Baú Dota86** → **Baús temáticos** → **Pacote avulso**.
No celular (≤ 640 px) há atalhos Baús · Temáticos · Avulso no topo.

- **Grátis:** um botão; aberto, o próprio botão diz quando volta.
- **Baú Dota86:** arte de 180 px; chances em fichas com a gema da raridade, sempre visíveis; sorte acumulada (garantia
  pronta em ouro) junto da compra; seletor 1…8 (4 por linha no celular, alvo ≥ 40 px); um botão "Comprar N baús · P
  Pontos"; contador "Comprados hoje".
- **Travas do seletor, com o motivo em texto:** acima do limite do plano ("DOTA86+"), acima do que resta hoje ("restam N
  hoje"), acima do saldo ("faltam N Pontos"). Sem nenhuma quantidade possível, um aviso diz o motivo e quando volta.
- **Temáticos:** quatro blocos selecionáveis; Posição mostra as 5 lanes (mini mapa); "Quantos? − 1 +"; um botão de compra.
- **Avulso:** quatro categorias com ícone; contador da janela e hora da renovação; "Falta no seu deck" com atalhos dos
  buracos calculados pelo motor (`GET /api/guide` → `deck.gaps`), que abrem o seletor já filtrado.
- **Seletor do avulso:** disponíveis primeiro, bloqueados no fim; filtro "Só as que não tenho"; sem filtro de raridade
  (o pacote só vende Comum).
- **Confirmação:** 2 ou mais baús comuns, qualquer temático e o avulso. 1 baú comum e o grátis: não.
- **Duplo envio:** os botões de compra travam enquanto o pedido está em curso.

Âncoras mantidas: `loja.starter`, `loja.starter-open`, `loja.chests`, `loja.free-chest`, `loja.themed`.

## 4. Arquivos
`api/game/services.py`, `api/game/views.py`, `api/game/test_shop_count.py` (novo), `web/src/pages/Shop.jsx`,
`web/src/shop.css` (novo), `web/src/ui.jsx` (`CardPicker`), `web/src/guide/{manual,tasks,anchors}.js`,
`.atena/vault/drafts/` (bíblia).

Não editar `ChestOpening.jsx`, `own-art.css` nem `ownArt.js` (outra sessão).

## 5. Verificação
- Testes de `count`: limite, saldo, tudo ou nada, resposta sem `count`, valores inválidos.
- Navegador a 1440 e 390 px: estados normal, sem saldo, limite atingido, DOTA86+; sem rolagem lateral; contraste ≥ 4,5:1;
  alvos ≥ 40 px; teclado.
- `npm run test:*`, build, `tools/ui_checks.py` e `tools/guide_shots.py` (Edge, sem baixar navegador).
- Evidência em `.atena/evidence/LOJA-B002.md`. Commit só com autorização.
