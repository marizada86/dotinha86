---
id: NOTA-DOTA86-005
title: Rascunho da nota de patch do MMR (B-009)
status: DRAFT (o MMR não está construído; não aplicar)
base: SPEC-DOTA86-019 e revisao-r2
---

**Versão e data:** a definir no pacote.
**Título:** Ranked com MMR e patentes

| Tipo | Texto |
|---|---|
| novidade | A Ranked agora tem MMR. Todo mundo começa em 2.000 e passa por 10 partidas de calibração. As contra pessoas valem o dobro; as contra bot também contam, valendo 10. |
| novidade | Terminada a calibração, você ganha uma patente com estrelas, de Arauto a Imortal. Ela sobe e desce com o seu MMR. |
| novidade | Você não escolhe mais o adversário: escolha o deck e busque a partida. O jogo sorteia alguém de força e MMR parecidos. |
| ajuste | Sem ninguém do seu nível, você joga contra um bot: vitória vale +10 de MMR e derrota, −10. |
| ajuste | Os pontos antigos da Ranked saem. Quem já tinha jogado calibra de novo; suas vitórias e derrotas continuam. |
| ajuste | A sua defesa não faz você ganhar nem perder MMR. Ela continua contando vitórias e derrotas e pagando Pontos. |
| ajuste | A lista de três adversários e a espera de uma hora para trocá-la deixaram de existir. |
| ajuste | As conquistas de patente passam a usar os novos pisos. Quem já conquistou, mantém. |

## Antes de publicar
- Os números (2.000, 10 partidas, ±10) vêm da SPEC-019; conferir com o motor na hora de construir.
- A faixa de força do sorteio não aparece no texto (8,0, aprovada).
