# BATALHA-r2 — quem mata quem e resumo da partida (PLAN-DOTA86-030), 2026-12-02

Liberação: "Aprovo e libero" (E1–E4, T1, T2, R1, três lotes). Sem commit, sem publicação, motor novo desligado.

- Motor: `killer` (sorteado com peso pelo poder; muda resultados do motor novo), `assists`, dano em heróis e torres,
  ouro, tudo em `stats` no replay 2. Constantes novas `FIGHT_HERO_*`, `FIGHT_KILLER_SHARE`, `FIGHT_CHIP_DAMAGE`.
- Tela: faixa assassino × vítima abaixo do mapa (no celular só os retratos, nomes na lista), linha no mapa, cada abate
  com 0,8 s ou mais; resumo logo abaixo do resultado, também no histórico (`MatchStats.jsx`).
- Testes: motor 198; API 360 (1 pulado); `test:battle`, guide, cards, sandbox, trace, report, weekly, account ok.
  `test:manual` já falhava por textos de outra conversa (BATALHA-r1) e não foi rodado de novo.
- Navegador (site isolado): faixa e linha no early, resumo na janela em 375 px sem rolagem lateral, resumo no histórico.
  Não vistos na tela: teamfight com a faixa, tutorial e Ranked depois desta mudança, partida sem `stats`.
- Dano é estatística de apresentação, não combate simulado. Nada balanceado.

## Ajuste pedido depois (2026-12-02)
"O histórico do confronto não deve ser replay": a partida aberta pelo histórico (replay 2) mostra direto o resultado e o
resumo; o mapa só aparece em "Ver a batalha" ou ao escolher um confronto. Conferido no site isolado. Partidas do motor
antigo seguem com a tela de antes.

Histórico (pedido seguinte): a partida abre embaixo da própria linha, sem mudar de página; o link `?partida=` abre a lista
com ela expandida. Respiro de 20 px entre o resultado e o resumo. Conferido no site isolado. `tools/ui_checks.py` não rodado.
