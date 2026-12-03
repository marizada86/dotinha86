---
id: NOTA-DOTA86-002
title: Rascunho da nota de patch (substitui a 2026-12-02.4, ainda não publicada)
status: DRAFT (aguarda o dono; data/patch_notes.json não mudou)
base: LUTAS-r3 a r5, BATALHA-r3, BATALHA-tutorial-r1, PVE-r8
---

# Texto proposto

**Versão:** 2026-12-03.1 · **Data:** 2026-12-03 (ajustar para o dia do pacote)
**Título:** Lutas, janela da batalha e escada de 25 etapas

| Tipo | Texto |
|---|---|
| novidade | A partida agora é disputada em lutas nas três trilhas, com torres e trono: vence quem derrubar o trono do adversário. |
| novidade | A batalha abre numa janela com o mapa, o resultado de cada combate e os inventários e abates e mortes dos heróis dos dois times. |
| novidade | O Modo Carreira passou de 20 para 25 etapas: Amador, Qualificatória Aberta, Qualificatória Regional, Tier 1 e The International. |
| novidade | Chegaram 10 times sul-americanos e seus pro-players. |
| ajuste | Da 6ª etapa em diante, cada adversário é um time fixo. Quem já tinha passado do Amador não perde o avanço. |
| ajuste | A dificuldade das etapas foi recalibrada para a partida nova. |
| ajuste | O índice de força da Ranked mudou de escala. As defesas foram recalculadas e a lista de oponentes é refeita. |
| ajuste | O Manual e o Guia explicam a partida nova. Partidas antigas continuam no histórico. |
| correcao | Conta nova sem as 5 posições agora recebe a dica de esperar o próximo pacote, e não a de jogar. |

## Antes de aplicar
- "A dificuldade foi recalibrada" só vale se o B-008c2 fechar (em andamento).
- "O índice de força mudou de escala... defesas recalculadas" depende do ajuste de escala e do reindex, ainda não feitos
  para a escala de 25 etapas.
- "Quem já tinha passado do Amador não perde o avanço": a migração `0029` não tem teste próprio nem foi conferida em
  banco com progresso. Conferir antes de publicar.
- O Pacote Fundador fica de fora (desligado).
