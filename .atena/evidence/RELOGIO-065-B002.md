# PLAN-DOTA86-065, B-002 — barra do Relógio do jogo no Início (2026-12-07)

Aprovação: "Aprovo o B-002". Papéis: Atena, Miyazaki e Indiano, no mesmo assistente; sem revisão independente.

## Entregue

- Novos: `web/src/clock.js`, `GameClock.jsx`, `clock.css`, `web/scripts/check_clock.mjs`.
- Trechos em arquivos existentes: `main.jsx` (releitura na virada), `pages/Dashboard.jsx` (painel acima das Cotas do dia; saiu
  "Reinicia em…"), `package.json` (`test:clock`), `guide/manual.js` (um parágrafo), `data/patch_notes.json` (nota `2026-12-07.2`).
- `api/game/test_sponsorship.py`: o teste da nota do Patrocínio exigia que ela fosse a mais nova; agora exige que apareça.
- Releitura na virada: vale em qualquer tela, espera enquanto há batalha travada e, se a rede falhar, mantém a tela.

## Verificação

- Web: os 20 `test:*` OK (o `test:manual` falhou uma vez pela palavra "barra", reservada ao combate; texto corrigido) e `build` OK.
- API: `test_clock`, `test_sponsorship`, `test_patch_notes`, `test_wheel`: 66 testes OK.
- Navegador (dev local, conta `atena_patro`, Roleta desligada, Patrocínio ligado): barra, marcas, próximos horários e
  "Tudo o que reseta" conferidos no desktop (800 px) e em 360 px, sem sobreposição de rótulos nem rolagem lateral.
- Virada real das 08h: ver abaixo.

## Falta

Commit local `ca1797d` autorizado pelo dono ("Autorizo"); sem push e sem publicação. O conteúdo preparado, sem o trabalho do
Elenco, passou nos `test:*`, no `build` e em 66 testes da API. O texto da nota de patch precisa do aceite do dono.

## Mudança do dono no mesmo dia: relógio no topo (PLAN §9)

Substitui o painel do Início. Também mudaram `icons.svg` (ícone `g-clock`), o parágrafo do Manual e o texto da nota de patch.

- `test:manual`, `test:clock`, `test:guide`, `test:lock` e `build` OK.
- Navegador, desktop e 360 px, nas telas Decks e Coleção: abre pelo botão; fecha no botão, com Esc (o foco volta ao botão),
  ao clicar fora e ao trocar de tela; sem rolagem lateral.
- Virada das 08h real: **inconclusiva** (a página foi recarregada no intervalo). Depois dela, os horários mostrados estavam certos.
- Virada simulada (relógio do aparelho adiantado + volta para a aba): um pedido novo a `/api/me`. O disparo pelo temporizador,
  com a aba parada, não foi observado em tela.

## Aceite

2026-12-07, dono: "Aceito" (relógio no topo, depois do pedido de playtest).

## Visto de passagem, fora deste plano

No dev, `/api/matches/unseen` responde 500: `column game_match.nonce does not exist`. É a migração `0056_match_nonce`
(PLAN-062 D, commit `221ab38`) ainda não aplicada no banco local.
