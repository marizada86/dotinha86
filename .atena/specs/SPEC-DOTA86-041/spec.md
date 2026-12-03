---
id: SPEC-DOTA86-041
title: Fundador, botão "Informar pagamento" e rota de avisos para o painel do site
status: APROVADA em 2026-12-03 pelo dono ("Sim, opção A"); aprovação por plano
origem: PLAN-DOTA86-033 (revisa a P4 só para o aviso; a liberação continua pelo comando)
---

# SPEC-DOTA86-041

## Escopo
- Botão **Informar pagamento** na modal do Pix. Registra `Player.founder_reported` (migração `0030`) e um `Ledger`
  `founder_report`. Um aviso por conta; repetir mantém a primeira data. Não libera nada nem prova pagamento.
- `POST /api/founder/report`: só quem vê a oferta (`founder.sees`) e ainda não é Fundador.
- `GET /api/internal/founder/v1`: avisos pendentes (id do jogador, nick, data, playtester), somente leitura, token
  próprio `DOTA86_FOUNDER_TOKEN` (≥ 32 bytes); sem token, 503. Token separado do das métricas porque aqui sai nick.
- `grant_founder <nick> --dismiss`: tira o aviso da lista sem liberar (playtester, aviso por engano).
- Pedido escrito para a conversa do site (a tela do painel é de lá).

## Aceite
Testes da API passam; botão e estado "aviso enviado" conferidos na tela local; sem token a rota fica desligada;
liberar tira o aviso da lista.

## Fora
Liberar pelo painel, e-mail ou Discord automáticos, ligar o anúncio, commit, publicação, repositório do site.
