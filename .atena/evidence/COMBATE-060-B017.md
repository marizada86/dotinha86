# B-017 · Chance de vitória e inventário inimigo

Implementação local do PLAN-DOTA86-060 r6 (S-017). Aprovação do lote: "Aprovado, segue B-017" (2026-12-06). Sem commit e sem publicação.

## O que muda

- **Chance estimada de vitória na barra da batalha.** A barra, que mostrava a vantagem em dano de estruturas, passa a mostrar "Você N% · Chance estimada de vitória · N% Adversário". As duas percentagens são inteiros que somam sempre 100.
- **Atualiza a cada evento.** Há um valor por loja e por confronto. A navegação no tempo (pausar, voltar, pular) mostra o valor do instante, como o resto do replay. Só o encerramento mostra o resultado definitivo (100/0, rótulo "Resultado"); antes disso a estimativa fica entre 1% e 99%.
- **Replay antigo.** Sem o campo `win`, a barra volta à vantagem em dano de estruturas e avisa "chance de vitória indisponível neste replay".
- **Inventário inimigo.** Os cinco heróis do adversário aparecem com seis espaços fixos durante todo o replay, mesmo fora da luta, mortos ou sem itens (texto acessível "Sem itens", com o herói identificado). O histórico de compras acompanha o ponto da reprodução e regride ao voltar.
- **Manual.** Seção "Chance estimada de vitória" na parte de lutas.

## Modelo

- `engine/dota86/winchance.py`: regressão logística por fase (early, mid, late), sem termo fixo, com variáveis A − B: torres, trono, abates, heróis vivos, ouro gasto em itens e força acumulada dos heróis nas lutas já jogadas (`power`).
- Sem termo fixo e com dados espelhados no treino: trocar os lados troca as percentagens, nenhum lado nasce favorito. Começa em 50,0.
- Pesos não negativos (eliminação iterativa): uma vantagem nunca derruba a chance.
- O motor grava o valor no replay (`events[k].win`, `win.start`, `win.shops`). A tela não recalcula nada. Uma conta idêntica sobre o replay sozinho reproduz o valor gravado (1500 partidas conferidas), o que prova que só o passado entra.
- Coeficientes em `engine/dota86/winchance_data.py`, gerados por `python -B tools/win_chance_fit.py --write` (6000 partidas de treino, metade times de bot, metade decks mistos com bots da Carreira). Pesos finais: early ouro 0,722; mid trono 1,297, vivos 0,048, ouro 0,918; late trono 1,520, vivos 1,000, ouro 0,331, força 6,888. Os demais ficaram em zero.

## Calibração (3000 partidas de validação, seeds separadas)

- Brier geral 0,2193 contra 0,25 de um 50% fixo. Na fase late, 0,1574.
- Previsto × realizado por faixa de 10 pontos: maior diferença 2,9% nas faixas com 200 instantes ou mais. As duas populações passam.
- Um teste do motor repete uma amostra de 300 partidas da faixa de validação como alarme se o motor mudar e os pesos envelhecerem.

## Limitação a conhecer

No early e no mid a chance fica perto de 50%. O motor decide a partida tarde: quase nada visível no começo separa quem vence, e a força acumulada anticorrelaciona nessas fases. O ganho real está na fase late. Deixei os pesos monótonos (vantagem nunca reduz a chance) em vez de aceitar um modelo que acerta um pouco mais e às vezes mostra uma vantagem baixando a chance. O Manual diz isso ao jogador.

## Decisões que valem confirmar

1. Early e mid perto de 50% por desenho (acima). Alternativa: aceitar pesos negativos, com ganho de Brier pequeno e comportamento difícil de explicar.
2. O valor de uma loja usa o estado do último confronto antes dela mais o ouro gasto; entre a loja e o primeiro confronto da fase seguinte a barra não retrocede.
3. Replay antigo cai na vantagem em dano de estruturas, sem recalcular uma estimativa na tela.

## Conferências

- Motor: 228 testes (`pytest tests`), incluindo `tests/test_winchance.py` (gravado = recalculado, corte do replay, vencedor e barra final não entram, início em 50, 1..99, simetria, monotonicidade, ordem das variáveis, calibração em amostra separada).
- Web: `test:battle` (presença, faixa, soma 100, fim = resultado, início 50, continuidade entre loja e confronto, replay antigo → sem estimativa, arredondamento, cinco inventários por lado em vários instantes), `test:manual`, `test:guide`, `test:cards`, `test:sandbox`, `test:trace`, `test:report`, `test:weekly`, `test:account`, `test:achievements`, `test:workshop`, `test:collection`, `test:opening`, `test:wheel`. Todos passam.
- Navegador com API real (ambiente isolado, porta 5191, conta `qa-b017-ana`):
  - Partida da Carreira em tempo real: 54% → 80% → 99% → "Resultado: Você 100%, Adversário 0%", sem oscilação entre a loja do late e o primeiro confronto.
  - Cinco inventários por lado com seis espaços já na loja inicial, inclusive os do adversário vazios.
  - 390 px: barra, mapa, retratos e itens cabem sem corte.
  - Replay antigo (campo `win` removido da partida salva): barra de estruturas e o aviso "chance de vitória indisponível neste replay".
- API: 548 de 549 (ver "Suíte da API" abaixo; o erro é anterior ao lote).
- Não exercitados na tela: teclado e movimento reduzido.

## Suíte da API

Suíte completa do app `game` em PostgreSQL (`DOTA86_FOUNDER_ON= docker compose run --rm api python manage.py test game`): 549 testes, 548 passam e 1 erro, `game.test_achievements.PveGateTests.test_pve_needs_first_deck_and_locks_show_steps`. O erro **não vem do B-017**: o teste espera `locks["pve"]` trancado, mas `achievements.locks()` devolve `"pve": None` (PvE sempre aberto), e nem `achievements.py` nem o teste foram tocados neste lote. O B-017 não muda a API (o `win` viaja dentro do replay já salvo). Fica registrado como pendência anterior, a decidir se o teste ou a regra deve mudar.

## Playtest

1. `& 'D:\dev\marizverso\games\dota86\.atena\generated\b016-chest-qa.ps1'` (ambiente em [127.0.0.1:5191](http://127.0.0.1:5191)). Entrar sem senha.
2. `qa-b017-ana`: Carreira → jogar uma etapa. Acompanhar a barra: começa perto de 50%, se afasta nas fases finais e fecha em "Resultado".
3. Voltar e avançar no tempo (pausar, 1×, 2×, "Ir para o resultado"): conferir que o valor e as compras mudam junto.
4. Olhar os cinco heróis do adversário com e sem itens, e em tela estreita.
5. Abrir uma partida antiga: o aviso de replay sem estimativa.
