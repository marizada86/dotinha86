# ECON-r16: 2 pacotes avulsos por janela (3 no DOTA86+)

Data: 2026-12-02. 100 jogadores, 180 dias, semente 86, `--stage-days 3` (hipótese de 1 etapa da Carreira a cada 3 dias).
Substitui os limites da ECON-r15 (4 e 5 por janela). `ECON-r16.json` é o cenário de 2 janelas por dia.

| Janelas usadas por dia | Opção | Critérios | 1º deck 100% (gratuito ativo, mediana, dias; alvo 30–60) | E3 (alvo 1,4–1,6) |
|---|---|---|---|---|
| 1 | (padrão) | E2 falha; E9a falha (casual 5,5%, máx. 5%) | 66,0 | 1,467 |
| 2 | `--singles-windows 2` | passam | 55,0 | 1,571 |
| 3 | `--singles-windows 3` | passam | 50,5 | 1,53 |

## Conta nova (E7′)
Medido em 300 sementes, piso do pacote inicial 3 pros e 3 heróis:
- 2 pacotes (1ª janela): 269 completam o deck (31 não).
- 4 pacotes (2 janelas): 300 completam.
- Com 2 pacotes, piso de heróis 5, ou de pros e heróis 4, daria 300; o dono decidiu **manter 3 e 3** (2026-12-02).

## Riscos aceitos
- Cerca de 10% das contas novas só completam o deck depois da primeira janela.
- Quem usa uma janela por dia fica fora da meta de ritmo (E2) e o casual fica acima do teto de prêmios de coleção (E9a).
- Rever com dados reais: janelas usadas por dia e etapas vencidas por dia.
