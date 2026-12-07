# PLAN-DOTA86-062 · Lote C: batalha do duelo

Pedido do dono no playtest do Lote B ("faltou só abrir o combate entre os dois, do mesmo jeito que se combate no modo carreira") e aprovação "Aprovo D1 a D4" (2026-12-07). Implementação local, sem commit e sem publicação. Sem mudança na regra de Diamantes.

## Decisões aprovadas

- **D1** reusar a trava de tela: ao iniciar, a janela abre; se for fechada, a tela trava com o contador até o fim do combate (o mesmo `BattleLockGate`).
- **D2** o convidado vê o replay com os lados trocados (servidor), sem rodar o motor de novo.
- **D3** "Ver batalha" na lista de duelos liquidados, para os dois jogadores, sem trava.
- **D4** o duelo continua sem `Match` (não entra em Ranked, missões nem histórico).

## O que muda

- **Servidor.** `DiamondDuel.replay` (migração `0055_duel_replay`): o replay do lado A é gravado quando o duelo é liquidado (`_play`). `GET /api/pvp-diamonds/<id>/battle` devolve a batalha no formato da janela, só para os dois participantes e só depois do resultado. Para o convidante é o replay original; para o convidado, `swap_sides` (novo `engine/dota86/replay_view.py`: vencedor, barra, heróis, confrontos, lojas, estatísticas e chance de vitória). O payload do duelo ganhou `battle` (há replay). Duelos liquidados antes deste lote não têm replay e não mostram o botão.
- **Resultado em Diamantes.** `rewards.duel` com participação, prêmio, `delta` e se foi empate; a janela mostra "Vitória +4 Diamantes de teste (prêmio de 9, com a participação de 5 de volta)", "Derrota −5 …" ou "Empate: participação devolvida". `MatchOutcome` ganhou esse ramo.
- **Telas.** Em Duelo de teste, **Iniciar partida** (depois da confirmação) abre a janela da batalha. A lista tem **Ver batalha** nos duelos com replay. A trava aceita o id `duel:<uuid>` e busca a batalha no endpoint do duelo (`matchPath`). `BattleOverlay` ganhou `lock = false` para rever sem trava e não chama `matches/<id>/watched` em duelo.
- **Manual:** parágrafo na seção "Fechar a batalha no meio" (sem a palavra "duelo", que a checagem do Manual proíbe).

## Conferências

- `tests/test_replay_view.py` (6): trocar duas vezes devolve o original, o original não é alterado, vencedor, barra e chance viram, heróis, estatísticas e lojas trocam de lado, cada confronto troca os dois times, replay vazio fica como está. Motor completo: 268 passam.
- `api/game/test_diamond_pvp.py` (5 testes novos de batalha): os dois recebem a batalha do próprio lado (convidante original, convidado trocado, `won` opostos, vencedor +4 e perdedor −5), fechada antes do resultado e para quem não participa, sem replay quando o motor falha ou é simulado, rota GET só dos participantes. Com `test_abandon_paths`: 24 passam. Suíte completa do app `game`: 600 testes, as mesmas 3 falhas de antes (`PveGateTests` e dois testes das faixas antigas de durabilidade), nenhuma nova.
- Web: `test:lock` ganhou o caminho do duelo e a trava por id de texto; passam também battle, manual, guide, shop, broken, workshop, opening, collection, cards, account, trace, report, weekly, achievements, wheel e o build.
- Navegador, ambiente do B-014 (porta 5190, API real, migrações 0054 e 0055):
  - Ana iniciou o duelo e confirmou: a janela abriu "Você × DueloBeto".
  - Ao fechar no meio, a tela travou em 0:21, com o convidado nomeado, e a trava ficou com id `duel:<uuid>`.
  - Depois do contador, **Resultado da Partida** abriu "Derrota por trono: −5 Diamantes de teste (a participação foi para o adversário)", e **Continuar** liberou a tela.
  - Beto entrou, **Ver batalha** abriu "Você × DueloAna", sem trava.
- Não exercitado no navegador: a vitória (+4) na tela do vencedor, o empate, a Melhoria Batalha rápida no duelo e 390 px.

## Playtest

Ambiente em [127.0.0.1:5190](http://127.0.0.1:5190) (já com o pacote novo; `qa-b014-ana` e `qa-b014-beto`, sem senha).

1. Convidar, aceitar e **Iniciar partida** com a Ana: a janela de batalha abre.
2. Fechar a janela no meio: a tela trava com o contador. Recarregar: a trava continua. Esperar e abrir **Resultado da Partida**: saldo e resultado conferem com a lista.
3. Como Beto: **Ver batalha** abre "Você × DueloAna", sem trava. O vencedor deve ser o mesmo nas duas contas (quem ganha numa vê "Vitória", na outra "Derrota").
4. Conferir que o resultado e o saldo não mudam ao recarregar ou fechar a aba durante a batalha.
5. Em 390 px, abrir a batalha e a lista.

## Aceite

Playtest aprovado pelo dono em 2026-12-07 ("playtest aprovado"), sem ressalvas. Lote C do PLAN-DOTA86-062 aceito. Seguem em aberto o Lote D (nonce e batalha nao vista) e o aviso ao fechar no Inicio e na Ranked.
