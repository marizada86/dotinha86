# PLAN-DOTA86-070 r4, lote 1 e 2: estrutura do caminho até o TI e telas

Data: 2026-12-07. Commits locais autorizados pelo dono; sem push nem publicação.

## O que mudou

- Caminho por região: Pro Net (40) → Campeonato Regional (5) → Eliminatórias Abertas → Fechadas → Road to TI (8) → The International (8, termina em Team Spirit). WEU e EEU dividem as eliminatórias europeias.
- Circuito Amador e EWC saíram da Carreira. `data/seed/career_manifest.json` versão 2, com 18 rotas.
- Nível e itens: escada no Pro Net e no Regional; das Abertas em diante nível 20 com itens crescentes.
- Campeonato Regional não gasta durabilidade (antes o Amador gastava, contra o que a tela e o Manual diziam). Baú e cortesia uma vez por conta.
- Removidos `data/seed/career_balance.json` e `tools/calibrate_career_routes.py`.
- `tools/import_career_phases.py` está desatualizado: ainda escreve as chaves antigas `tracks`/`finals`. Não rodar.

## Verificação

- `tools/validate_career_manifest.py`: passa (121 bots de rota).
- Motor: 262 testes OK.
- Web: todos os `test:*` passam; build OK.
- API, suíte completa: 690 testes OK, 1 pulado (2026-12-07). Depois dela, os nomes de time perderam o sufixo da edição ("Atual 2026"); repetidos os 66 testes de Carreira, missões, partida única, abandono e defesa: OK.
- API, Carreira: 24 testes de `game.test_career` (reescritos para a estrutura nova; cobrem cadeia de desbloqueio, prêmio do Regional uma vez por conta, Regional sem desgaste, cursores por região, contas antigas).
- Navegador (conta DefesaAna, região SA): mapa das seis fases, mensagens de bloqueio, escolha de região com todos os times; largura 1280 e 375 sem rolagem horizontal.

## Não verificado no navegador

Fases desbloqueadas depois do Pro Net e a tela de prêmio do Campeonato Regional (cobertas só por teste de API).

## Dificuldade medida (antes da calibração, lote 3)

Jogador novo gratuito, `tools/career_player_sim.py`, 40 jogadores, até 200 partidas, sem fusão, conserto, Forja nem missões.

| | SA | WEU |
|---|---|---|
| Fecharam o Campeonato Regional | 26/40 | 40/40 |
| Partidas / dia ao fechar (mediana) | 113 / 12 | 69 / 7 |
| Derrotas (mediana) | 68 | 24 |
| Vitória contra a 1ª / última das Abertas | 97% / 1% | 88% / 6% |
| Vitória contra a 1ª / última das Fechadas | 15% / 2% | 16% / 2% |

As taxas das Abertas e Fechadas usam o deck do fim do Regional, sem evolução depois. A curva-alvo do plano ainda não é atendida: é o lote 3.

## Conta de teste do playtest

DefesaAna (`qa-067-ana`, só no banco local de QA). Antes: SA, Pro Net 1/40, `pro_net_cleared` 1, sem avanço em fases, `competition_clears` vazio. Agora: Pro Net 40/40, Campeonato Regional 4/5.

## Aceite

Playtest do dono aprovado em 2026-12-07 ("playtests validados, tudo aprovado").

## Combinação commitada

Sem o Mural (PLAN-071): motor 262 OK, API 675 OK (1 pulado), todos os `test:*` do front e build OK.
