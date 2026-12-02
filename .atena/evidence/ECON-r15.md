# ECON-r15: pacote avulso com trava da Carreira e reset de 8 em 8 horas

Data: 2026-12-02. 100 jogadores, 180 dias, semente 86 (`tools/economy_sim.py`). `ECON-r15.json` é o cenário "trava + reset".

## Regras avaliadas
- Pro-player que é adversário no Modo Carreira só é vendido no pacote avulso depois de vencida a primeira etapa em que aparece.
- Limite de pacotes avulsos por janela de 8 h (00h, 08h, 16h de Brasília): 4 gratuito, 5 DOTA86+. Preço inalterado.

## Resultados

| Cenário | Opções | E2–E9 | 1º deck 100% (gratuito ativo, mediana, dias) | E3 (VIP, alvo 1,4–1,6) |
|---|---|---|---|---|
| Base | (nenhuma) | passam | 54,5 | 1,434 |
| Trava, 1 etapa por dia | `--stage-days 1` | passam | 54,5 | 1,434 |
| Trava, 1 etapa a cada 3 dias | `--stage-days 3` | passam | 55,0 | 1,41 |
| Só o reset, 3 janelas | `--singles-windows 3` | passam | 51,0 | 1,594 |
| Trava + reset | `--stage-days 3 --singles-windows 3` | passam | 51,0 | 1,545 |
| Pior caso: 54% dos pros nunca liberados | `--pro-lock 0.54` | E2, E3, E6 falham | sem mediana (97% completam) | sem valor |
| Pior caso + 2 janelas | `+ --singles-windows 2` | E2, E3, E6 falham | sem mediana (94%) | sem valor |
| Pior caso + 3 janelas | `+ --singles-windows 3` | E2, E3, E6 falham | sem mediana (97%) | sem valor |

## Leitura e limites
- `--stage-days N` é hipótese, não dado medido: o simulador não joga a Carreira. Com progresso muito lento ou parado, o deck-alvo demora bem mais.
- `--singles-windows 3` supõe que o jogador compra nas três janelas todos os dias (teto superior).
- Com o reset, E3 fica em 1,594, quase no teto de 1,6: aumentar o limite por janela exige nova simulação.
- Rever com dados reais de etapa vencida por dia depois da publicação.
