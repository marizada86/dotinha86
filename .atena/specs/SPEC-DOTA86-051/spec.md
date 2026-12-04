---
id: SPEC-DOTA86-051
title: "Melhorias por 1 Marizete"
status: B-001 a B-003 feitos; Central rc6j em produção (2026-12-04 01:26 UTC); B-004 em andamento, falta o jogo, a chave e a compra real
base: PLAN-DOTA86-038 (canon), SPEC-DOTA86-006 (carteira)
papéis consultados (sequencial, mesmo assistente): Atena (coordenação), Stanley (contrato)
---

# Melhorias por 1 Marizete · B-001 (motor e API)

## Regra
Dois caminhos: uso + Fragmentos (sem mudança) ou 1 Marizete, sem uso. Casos especiais: PLAN-038 §3.1 e §3.3.

## Contrato
- Produto `dota86_perk_<id>`, preço 1, quantidade 1, no mesmo fluxo `POST /api/wallet/intents` e confirmação.
- Chave `DOTA86_WALLET_PERKS_ENABLED`, desligada por padrão; exige a carteira ligada.
- `GET /api/perks` traz `marizetes: 1` quando a Melhoria pode ser comprada assim, senão `null`.
- Recusas na intenção e na confirmação: `perk_unavailable` (chave, id, Roleta desligada), `perk_owned`
  (já tem, 10 vagas, playtester), `purchase_pending`.
- Entrega pela fila; repetida na entrega pede `/purchases/<id>/void` e não aplica nada.
- Uma entrega de Melhoria é aplicada mesmo com a chave desligada depois da compra.
- Compra pendente bloqueia a mesma Melhoria por Fragmentos. Confirmação sem resposta bloqueia até a intenção vencer.
- Volta da renovação de sessão: destino `bancada`.
- Sem migração nem dependência.

Fora do B-001: tela, textos e nota de patch (B-002), Central (B-003), VPS (B-004).
