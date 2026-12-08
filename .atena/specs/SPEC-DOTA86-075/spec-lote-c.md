---
id: SPEC-DOTA86-075-C
plan: PLAN-DOTA86-075 r4
status: APPROVED (dono, 2026-12-08: "Libera o lote C")
batch: lote C (economia)
---

# Lote C · Economia (sem migração; tudo atrás de `COMBAT_V2`)

Números da §4 e da §4A do plano. Sem calibração.

| # | Entrega | Aceite |
|---|---|---|
| E1 | Ouro passivo 90/min (confiável) e XP passiva 50/min, inclusive mortos | teste da conta |
| E2 | Creeps: valores, crescimento, catapulta; super e mega com os valores próprios (só entram em jogo com as barracas) | teste |
| E3 | Um farmador por trilha, pela prioridade; ritmo 6/7/8/8 last hits por minuto; farm do herói, tática e comeback no ouro | teste |
| E4 | Sem farm lutando (0,5 · 0,75 · 1,25 min) ou morto | teste |
| E5 | XP da trilha dividida; tabela 7.42; nível dá 2% de poder e 4% por grau de ultimate (6, 12, 18) | teste |
| E6 | Abate, sequência, primeiro abate, assistência, perda ao morrer, XP de abate, torre | teste |
| E7 | Compra na hora em que o ouro dá; cada lista abre na sua fase; a sobra da anterior vem primeiro | teste |
| E8 | Replay com compras (com o minuto), níveis e totais; a soma do ouro confere | teste |
| E9 | Batalha mostra itens na hora, nível, sequência derrubada e primeiro abate; resumo mostra nível e last hits | teste `web` e conferência na tela |
| E10 | Previsão do montador segue a economia nova | teste |
| E11 | Chave desligada não muda nada; replay antigo abre | comparação com o commit anterior |

Fora: venda, sequência de compra, limite de 6 espaços e consumíveis que acabam (lote D); barracas (E); vantagem entre
heróis (F); item de FARM (H); placar por fase, Manual e Guia (I); chance de vitória recalibrada e índice de força (J);
calibração; produção. Commit, push e publicação exigem autorização própria.

## Escolhas onde o plano não fixava

- O bônus de ouro da tática "Farmar para o late" vale nos last hits no early e no mid (como hoje); late sem bônus.
- Os extras de "Push cedo" (ouro por torre) e "Gank mid" (ouro a mais por abate no meio) continuam, somados.
- "Quem bate" na torre é o participante com mais push.
- Comeback: vale para quem está atrás na barra no instante.
- Patrimônio: ouro no bolso mais o preço de tabela dos itens no inventário.
- Gasto sai primeiro do ouro não confiável.
