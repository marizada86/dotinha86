---
id: SPEC-DOTA86-026
title: Menu novo, poder em verde e MMR em vermelho (PLAN-DOTA86-032 B-001)
status: IMPLEMENTADA (2026-12-02, "aprovado, faça o lote 1"). Evidência em .atena/evidence/MENU-r1.md; falta o dono ver (A5).
origem: .atena/vault/canon/PLAN-DOTA86-032-menu-pendencias-e-roteiro.md §3, §4 e §5
---

# SPEC-DOTA86-026 — menu

## 1. Escopo
**Dentro:** ordem e grupos do menu; cartão da conta compacto; números ao lado de Modo Carreira e Ranked; ponto de baú
grátis na Loja; rodapé com créditos recolhidos; menu no celular; poder do deck em verde na página do Modo Carreira;
`rating` em `GET /api/me`; textos do Guia que citam os grupos; linha na bíblia visual (r12).
**Fora:** MMR novo (B-009), Oficina (outra conversa), nota de patch, commit e publicação (B-002).

## 2. Menu
`Início` · **Jogar**: Modo Carreira, Ranked · **Meu time**: Decks, Coleção, Oficina · **Loja**: Loja, DOTA86+ ·
**Mais**: Conquistas, Pedir personagem, Log. Rotas e `data-guide="nav.*"` não mudam.

- Modo Carreira: `DP N` (Deck Power; pedido do dono durante o lote, no lugar de "poder") em `--luz`; Ranked: `MMR N` em `--sombra` (pontuação atual, 1.000 para quem nunca jogou).
  Página trancada continua escrevendo "trancada".
- Loja: ponto em `--ouro` quando há baú grátis ou baú inicial, com texto para leitor de tela.
- Sem ícones de moeda; fica a coroa do DOTA86+.
- Conta: nick e "Gratuito" numa linha; assinante mantém validade e aviso de vencimento.
- Rodapé: "Fan game sem afiliação com a Valve.", "Créditos" (recolhido) e "Sair".
- Celular (≤ 400 px): contadores do dia e saldo vão para depois da navegação, em linha.

## 3. Arquivos
`web/src/{main.jsx, AccountCard.jsx, account.css, deckPower.jsx, nav.css (novo), play.css}`, `web/src/guide/{tasks.js,
anchors.js}`, `api/game/views.py` (+ teste), bíblia visual. **Não tocar** em `styles.css`, `card-art.css`,
`CombatShop.jsx` e `pages/workshop/` (em edição por outra conversa).

## 4. Aceite
- A1 ordem e grupos do §2 em 1440 e 390 px.
- A2 poder verde e MMR vermelho, com rótulo; contraste ≥ 4,5:1.
- A3 menu sem rolagem em 1440×900 e 375×812; primeiro item até 130 px no celular; alvos ≥ 40 px no celular.
- A4 teclado e Esc como antes; `npm run test:*`, testes da API e `ui_checks` sem regressão.
- A5 (humano, pendente) o dono diz se o menu agradou.
