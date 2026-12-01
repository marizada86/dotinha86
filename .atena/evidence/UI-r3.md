---
id: UI-r3
spec: SPEC-DOTA86-009 (fase 3, parte 1: replay e confronto)
date: 2026-11-30
tool: tools/ui_shots.py e roteiro de partida (Playwright + Edge), conta de teste e2e159567
images: .atena/generated/ui-r3 (fora do git)
---

# UI-r3: placar de trunfo e confronto do PvE

## O que mudou

| Peça | Antes | Agora |
|---|---|---|
| Dados da partida | só linhas de texto (`Match.log`) | `MatchResult.replay()` no motor: fases, duelos (lane, posições, heróis, poder de cada lado, vencedor, empurrão, ouro, barra) e compras de cada loja. Guardado em `Match.replay` (migração `0007`), servido em `GET /api/matches/<id>` e fora da lista |
| Replay | log a 140 ms por linha | **placar de trunfo** (`ReplayBoard.jsx`): mapa de push da sua base ao trono do adversário com faixas de high ground; um duelo por vez com o número grande de cada lado e o vencedor em verde (você) ou vermelho (adversário), com ícone e texto; suas lojas entre as fases (abrem ao clicar); 1× / 2× / Pular / Ver de novo. O log vira "Detalhes da partida" |
| Resultado | "Vitória pela barra (late)" | "Vitória por pontos, no tempo (Late)"; trono, poder acumulado e desempate com nomes claros |
| Partidas antigas | — | sem `replay`: continuam no replay de texto |
| Confronto do PvE | seletor + frase longa + botão | painel Você × bot: deck e poder à esquerda, time, tática, heróis e poder do bot à direita, barra de comparação e **Desafiar** no centro |
| Escada | "Poder 565 (+50 seu)" | "Bot 566 · você 616" e a recompensa da 1ª vitória em cada etapa não vencida |
| Regras do circuito | parágrafo | lista curta com ícones e moedas |
| Carregamento do PvE | página vazia; poderes dos decks pedidos um a um | esqueleto; pedidos em paralelo |

Correção do plano: o motor não tem 5 duelos por fase. São 3 lanes no early (Safe × Off, Mid × Mid, Off × Safe),
as mesmas 3 lanes e uma luta 3v3 no mid e um teamfight 5v5 no late. O placar segue o motor.

## Verificação

- Motor: 76 testes ok (3 novos em `tests/test_replay.py`: replay bate com os duelos, lojas estruturadas, log intacto).
- API: 74 testes ok (1 novo em `api/game/test_replay.py`: a batalha grava o replay, a API serve, a lista não leva).
- Migração aplicada no banco local.
- Partidas jogadas no navegador (computador e celular): sem erro de console além do 401 antes do login.
- Celular: nomes de heróis do lado direito eram cortados no começo ("hadow Shaman"); corrigido com heróis
  acima dos números.

## Parte 2: fim de partida e trilha

| Peça | Agora |
|---|---|
| Início da partida | a página rola até o replay |
| Baús do circuito | só se revelam **depois** do replay (antes entregavam o resultado) |
| Fim de partida | no painel do resultado: "Desafiar a próxima etapa (n/5)" após a 1ª vitória, "Jogar de novo" ou "Tentar de novo"; em derrota, atalho "Ajustar o deck"; "Ver o circuito" |
| Trilha | etapas ligadas por caminho (verde até onde você venceu); final com trono e borda dourada |

Verificado no navegador: rolagem até o replay, zero baús antes do fim, ações certas após a 1ª vitória
(captura `desktop-fim-partida.png` e `desktop-trilha.png`), sem erro de console.

## Fica para outras fases

- Revelação dos baús com a encenação da Loja (fase 5).
