# ELENCO-066-B005 — Comum não sobe de nível; fusão guarda o maior XP

PLAN-DOTA86-066 §8, aprovado pelo dono em 2026-12-07. **Local, sem commit, sem publicação.**
Contexto do dono: todas as contas serão resetadas depois do próximo patch; por isso não há migração nem compensação. O reset não foi feito.

## Entrega

- Motor: `economy.pro_levels_up(rarity)` (falso para Comum).
- API (`services.py`): treino recusa Comum; treino em grupo pula Comum; partida só dá XP a Rara ou melhor; fusão (um par, lote e Quick) leva o maior XP e o treino já usado no dia (`_carry_training`).
- Telas: Elenco lista primeiro quem treina; Comum aparece com "funda duas cópias iguais para uma Rara"; o aviso de fusão só abre quando as duas cópias têm XP ("fica com X; perde Y"); fim de partida diz "XP por pro-player Rara ou melhor".
- Guia (tarefa de treino), Manual e nota de patch `2026-12-07.3` atualizados.

## Verificação

- Motor: 268 testes OK.
- API completa com `DOTA86_FOUNDER_ON=` vazio: 639 testes, 2 falhas por causa da regra nova (treinavam Comum); corrigidos, e `test_career test_perks test_roster` = 34 OK. Não rodei a suíte completa de novo depois do ajuste, que só mudou esses dois testes.
- Testes novos: `api/game/test_roster.py` (7).
- Front: `test:workshop`, `test:guide`, `test:manual`, `test:collection`, `test:report`, `test:battle` OK; `vite build` compila.
- Navegador, `atena_patro`: 12 linhas, Raras primeiro com botões, 5 Comuns com o texto novo.
- **Não visto no navegador:** a janela de fusão com o texto novo, o fim de partida e o "Mostrar como" do treino.

## Observações

- Conta sem pro Rara ou melhor não conclui a tarefa de treino até conseguir um.
- A Melhoria "Treino em grupo" passa a pular as Comuns do deck.
