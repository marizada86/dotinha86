# PLAN-DOTA86-069 Lote A: Pro Net regional (motor e servidor)

2026-12-07. Aprovado pelo dono ("Aprovo, faça o Lote A"). Local, sem commit nem publicação.

## Feito

- `data/seed/career_manifest.json`: `pro_net.regions` com os times de cada região (WEU 6, EEU 10, CN 9, SEA 10, SA 12, NA 4).
- `engine/dota86/pve.py`: adversário do Pro Net sorteado só entre os times da região, sem repetir a mesma pessoa.
- `api/game/services.py`, `views.py`, `urls.py`: `POST /api/pve/region`; região obrigatória no Pro Net; avanço por região; cartas emprestadas por região; prêmio de cada desafio, carta de fim de fase e time de formatura uma vez por conta; trilha regional pede o Pro Net da própria região; Amador comum; conta antiga dispensada em todas.
- `GET /api/pve/circuits` ganhou `region` e `regions`. Sem região escolhida, o Pro Net vem sem desafios.
- `tools/validate_career_manifest.py`: confere os 40 desafios das 6 regiões.

## Conferido

- `game.test_career`, `test_missions`, `test_abandon_paths`: 37 testes, OK (PostgreSQL 17 descartável), com 7 novos em `RegionalProNetTests`.
- Motor: 262 testes, OK.
- `validate_career_manifest.py`: passa.
- Suíte completa da API: 673 testes, 2 falharam (jogavam o Pro Net sem região: `test_match_once`, `test_defense_reserved`). Ajustados; os dois arquivos passam (27 testes). A suíte inteira não foi repetida depois do ajuste, que só mexeu em testes.

## Diferenças em relação ao plano

- **1win:** mudou para EEU nos adversários do Pro Net. Na **trilha** continua em WEU: sem ele a trilha WEU ficaria com 2 times e terminaria em força 946, abaixo de CN (1020), contrariando a regra do conferidor de que a Europa termina no topo. Aguarda decisão do dono.
- Região é exigida pelo servidor só no Pro Net; a escolha na primeira entrada, para todos, é da tela (Lote B).

## Efeitos colaterais

- Os adversários do Pro Net mudaram (semente por região).
- Pros de times regionais e abertos agora aparecem no Pro Net, então a compra avulsa deles passa a pedir uma vitória contra eles. Conta antiga fica liberada.
- Até o Lote B, a tela da Carreira não permite escolher região: conta nova local não consegue jogar o Pro Net.

## Não conferido

Tela, navegador, dificuldade por região (sem calibração).
