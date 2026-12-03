---
id: NOTA-DOTA86-002
title: Texto final proposto da nota de patch (substitui a 2026-12-02.4, não publicada)
status: APLICADA em data/patch_notes.json (2026-12-03, "sim, aplique")
base: LUTAS-r3 a r5, BATALHA-r3, PVE-r10, MIGRACAO-0029-r1, RANK-INDICE-r1
---

# Texto final

**Versão:** 2026-12-03.1 · **Data:** 2026-12-03 (trocar pelo dia do pacote, se for outro)
**Título:** Lutas, janela da batalha e escada de 25 etapas

| Tipo | Texto |
|---|---|
| novidade | A partida agora é disputada em lutas nas três trilhas, com torres e trono: vence quem derrubar o trono do adversário. |
| novidade | A batalha abre numa janela com o mapa, o resultado de cada combate e, para os dois times, os itens e os abates e mortes de cada herói. |
| novidade | O Modo Carreira passou de 20 para 25 etapas: Amador, Qualificatória Aberta, Qualificatória Regional, Tier 1 e The International. |
| novidade | Chegaram 10 times sul-americanos e seus pro-players. |
| novidade | Pacote Fundador: os playtesters podem ajudar o lançamento do Dotinha86 por Pix (R$ 29,90) e informar o pagamento pela própria janela. Contas de playtester não recebem o pacote. |
| ajuste | Da 8ª etapa em diante, o adversário é um time de verdade. Quem já tinha passado do Amador não perde o avanço: as etapas novas contam como vencidas. |
| ajuste | A dificuldade das etapas foi recalibrada para a partida nova. |
| ajuste | O índice de força da Ranked mudou de escala e agora vai de 0 a 25. A chance de vitória mostrada ficou mais realista, e vencer sendo favorito rende mais pontos que antes. |
| ajuste | As defesas foram recalculadas e a lista de oponentes é refeita. Os seus pontos continuam os mesmos. |
| ajuste | O Manual e o Guia explicam a partida nova. Partidas antigas continuam no histórico. |
| correcao | Conta nova que ainda não completa as 5 posições agora recebe a dica de esperar o próximo pacote, e não a de jogar. |

## Notas internas (não vão para o jogo)
- Fundador incluído a pedido do dono ("pode colocar o fundador"). A frase **só vale se o anúncio for ligado** no mesmo
  pacote (`DOTA86_FOUNDER_ON=1` e `DOTA86_FOUNDER_UNTIL`); hoje está desligado.
- "Quem passou do Amador": a `0029` soma 5 a quem tinha 6 ou mais; quem tinha exatamente 5 segue para a etapa 6.
