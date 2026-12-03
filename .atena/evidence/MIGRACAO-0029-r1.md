# Migração 0029 (escada de 25 etapas) em banco local descartável (2026-12-03)

Banco `mig_0029` (criado e apagado no teste), 21 contas com `pve_cleared` de 0 a 20, 0028 → 0029 → 0028 → 0029.
Feito pelo assistente; não é revisão independente. Nada mudou no código.

| Passo | Resultado |
|---|---|
| Aplicar | **correto**: 0–5 iguais; 6–20 somam 5 (6→11, 10→15, 15→20, 20→25). Ninguém perde avanço |
| Desfazer | **defeito**: quem tinha 6–10 antes da 0029 volta com **5** (deveria voltar com 6–10). 11–20 voltam certos |
| Reaplicar | quem perdeu no passo acima continua com 5 |

Causa: `backward` subtrai 5 de quem tem mais de 10 e só depois reduz a 5 quem está entre 6 e 10, apanhando também os
que acabaram de ser subtraídos. Correção: inverter a ordem das duas atualizações.

Não coberto: partidas antigas continuam com o número de etapa da escada de 20; prêmios das etapas novas não são pagos
retroativamente (decisão da SPEC-033).

## Correção (2026-12-03, "Sim, corrija"; sem commit)
Ordem das duas atualizações invertida em `backward`. Mesmo teste repetido: aplicar igual ao de cima; desfazer devolve
os valores originais nas 21 contas (0–20); reaplicar volta ao mesmo resultado.
