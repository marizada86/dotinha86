# L0 · Trava de entrada da Carreira (PLAN-DOTA86-073 §9-B) · 2026-12-07

Autorização: "Pode fazer o L0". Commit do código autorizado ("Sim, autorizo"): `43ffdaf`. Sem push nem publicação.

## Entregue

- Servidor: `career_open`/`require_career` (`achievements.py`); recusa em `battle_pve`, `battle_career`,
  `pronet_preparation` e `pronet_preview`; passos da trava em `GET /api/me` (5 pro-players, 5 heróis, deck salvo).
- Pacote inicial: `STARTER_DISTINCT` 5 e 5; o último baú completa, e o penúltimo garante antes 3 e 3 (sem isso, 35 de
  50.000 pacotes ficavam sem carta para trocar).
- Web: botões da tela trancada, frase do Guia e do Manual; nota de patch `2026-12-07.7`.
- "Primeiro deck" ganhou "Destrava o Modo Carreira." na condição.
- C5, como implementado: continua aberta para quem tem deck salvo antes, progresso na Carreira ou partida de Carreira
  não casual; playtester sempre.

## Verificado

- 50.000 pacotes simulados: 0 sem 5 pro-players e 5 heróis diferentes. Trocas pelo novo mínimo (10.000 pacotes): 0,8
  carta por conta em média; 46,2% das contas têm alguma troca.
- Motor: 269 passaram. Web: 21 `npm run test:*` sem falhas e build OK.
- Tela local (`:5194`): conta nova vê a Carreira trancada; com o time salvo, abre.
- API: `makemigrations --check` sem mudanças. Suíte completa: 698 testes, 5 falharam (um grupo antigo,
  `RegionalProNetTests`, usava conta nova sem deck) e 1 pulado. Ajustada só a preparação desse grupo; `test_career`,
  `test_achievements`, `test_match_once`, `test_abandon_paths` e `test_missions` rodados de novo: 71, OK. A suíte
  inteira não foi repetida depois do ajuste.

## Playtest do dono

**Aprovado em 2026-12-07** ("playtest aprovado"), em `http://127.0.0.1:5194`. Sem observações.

## Atenção

Conta que abriu o pacote antes da publicação e ficou sem 5 e 5 precisa obter as cartas para abrir a Carreira.
