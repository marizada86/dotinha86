# Execução local do plano de conclusão do Dotinha86

03/12/2026 · [PLAN-DOTA86-036 r3](../specs/SPEC-DOTA86-046/plan.md) · Aprovação única para o escopo planejado.

| Lote | Resultado | Condição para concluir |
| --- | --- | --- |
| B-001 | Login e sessão no ambiente isolado confirmados. Dotinha86 aparece na aba, no menu e na Loja. Dotinha+ aparece no menu e na página de assinatura, sem estouro horizontal a 360, 390 e 1440 px. O menu móvel abriu pelo teclado e devolveu o foco ao fechar com Esc. [Evidência](MARCA-r1.md). | Aceite local registrado. |
| B-002 | Migração 0033 aprovada em PostgreSQL isolado. A verificação direta confirmou o bloqueio, o progresso de zero para um, o replay livre e a versão curta. O usuário confirmou os controles com a Melhoria liberada em Carreira e Ranked e o registro no Histórico da Ranked. | Aceite local registrado. A suíte completa da API e o build com o lockfile ficam para a validação da versão candidata. |
| B-003 | Bônus de 10% implementado. Os 18 testes Django passaram. A Loja mostrou a chance em 390 e 1440 px. A abertura exibiu a oitava carta marcada em teste controlado, inclusive no resumo de vários baús. | Aceite local registrado. |
| B-004 | [Passagem consolidada para o Marizverso](../specs/SPEC-DOTA86-046/marizverso.md), com responsáveis e critérios de aceite. | Confirmação e execução ponta a ponta com a Central e o Discord. |
| B-005 | Mantida a condição aprovada para começar o MMR. A última coleta documentada tem duas defesas ativas. | Pelo menos cinco defesas ativas sem playtesters em 14 dias. [DEV-r13](DEV-r13.md). |
| B-006 | [Roteiro de aceite da versão candidata](../specs/SPEC-DOTA86-046/versao-candidata.md) preparado. | Versão utilizável no dev e participação de três a cinco pessoas. |
| B-007 | Condições para a abertura reunidas no roteiro de aceite. | Decisão depois da validação do dev, playtest e revisão da apresentação do jogo e do Fundador. |

**Validação executada.** 204 testes do motor, 12 checagens web e 3 testes Django de replay em PostgreSQL passaram. O build de conferência compilou 113 módulos com Vite 8.0.13 disponível localmente. O projeto usa Vite 7.3.8 no lockfile, cuja instalação foi impedida pelo acesso ao registro npm. A declaração da migração foi conferida com o modelo e o JSON das notas foi validado.

**Padrões adotados para Batalha rápida.** Mantidos os 20 registros de exibição completa e 300 Fragmentos que já estavam no código. Partidas antigas começam sem registro de exibição. Repetir uma etapa vencida da Carreira aciona a versão curta na primeira exibição, até 15 s. O servidor recebe o sinal da interface e confere elegibilidade e titularidade. O registro é idempotente. O aceite dos controles na interface segue pendente.

## Simulação do bônus

Comparação com a economia atual, 180 dias, semente 86, dois períodos de compra avulsa por dia e uma etapa da Carreira vencida a cada três dias. Para o E5, pares com e sem Forja em 12 sementes de 86 a 97. O bônus foi incluído nos baús comuns gratuitos e comprados. O pacote inicial, os temáticos, as regras de sorte acumulada e os Fragmentos seguem os mesmos. A raridade do bônus usa as chances atuais, normalizadas entre Rara, Épica e Lendária.

Para reproduzir, use `python -B tools/economy_sim.py --players 100 --days 180 --seed 86 --stage-days 3 --singles-windows 2 --e5-seeds 12 --chest-bonus-rate 0.10`. Taxas comparadas: 0,00, 0,08, 0,10 e 0,12. Os critérios E7 de onboarding e E8b de garantia na primeira carta são verificados por outros fluxos. A suíte do motor inclui a verificação de E8b.

A rodada inicial, com **30 jogadores por perfil**, passou nos critérios medidos para as quatro taxas. O primeiro deck-alvo completo do gratuito ativo levou 58 dias no controle, 58 em 8%, 58 em 10% e 60 em 12%. O maior peso das recompensas de conjuntos no dia 90 foi 4,1%, 4,3%, 4,2% e 4,4%, respectivamente.

Na rodada principal, com **100 jogadores por perfil**, todos os cenários passaram em E2–E6, E8a, E8c, E9a e E9b.

| Chance | Dias até completar o deck (gratuito ativo, mediana) | Ritmo da assinatura (E3) | Ganho da Forja (E5) | Maior fatia em Pontos de conjuntos (E9a) | Cartas bônus por gratuito ativo (média em 180 dias) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Controle | 58 | 1,450× | +5,6 p.p. | 4,1% | 0 |
| 8% | 59 | 1,475× | +5,7 p.p. | 4,2% | 60,8 |
| 10% | 58 | 1,450× | +6,1 p.p. | 4,3% | 76,0 |
| 12% | 58 | 1,487× | +5,4 p.p. | 4,3% | 90,9 |

**Recomendação da simulação:** 10% é o ponto de partida para ampliar a coleção. Manteve o ritmo do controle na rodada principal e do grupo gratuito ativo na rodada inicial, com menos cartas extras do que 12%. As rodadas não demonstram melhora consistente no tempo até o primeiro deck.

### E7′ · Formação do primeiro deck no dia 1

Simulei 1.000 contas por cenário, com sementes de 0 a 999. Cada par usou a mesma abertura inicial e as mesmas sete cartas do baú grátis. A carta extra do baú grátis foi sorteada com um gerador separado, sem alterar o pacote inicial. Depois, as contas seguiram as dicas do Guia usando `collector.follow_tips`, o kit inicial e o limite de uma ou duas janelas de avulsos. O controle foi comparado por semente com `collector.new_player_day_one`, e os resultados coincidiram. Dados da rodada em `.atena/generated/chest-bonus/onboarding.json`.

| Chance | Uma janela | Duas janelas |
| --- | ---: | ---: |
| Controle | 922/1.000 | 1.000/1.000 |
| 8% | 926/1.000 | 1.000/1.000 |
| 10% | 926/1.000 | 1.000/1.000 |
| 12% | 927/1.000 | 1.000/1.000 |

Com 10%, quatro contas a mais completaram o deck na primeira janela. Nenhuma conta que completou no controle passou a falhar nos cenários de bônus. A marca de 100% foi atingida com duas janelas, inclusive no controle, em linha com o risco registrado em [ECON-r16](ECON-r16.md). O bônus pode ampliar a coleção, mas este efeito é insuficiente para resolver o onboarding em uma janela.

**Validação da versão candidata.** Os dois contextos locais do Docker devolveram acesso negado ao daemon. O aceite de banco e a validação de sessão no navegador seguem pendentes. O cursor permanece no primeiro aceite pendente.

**Teste de atualização 0032 → 0033.** Adicionado a `api/game/test_replay.py`. Exercita uma partida criada antes da migração e outra gravada após a migração pelo modelo antigo. As duas precisam ser preservadas com `watched=false`. A sintaxe e a configuração do Compose passaram. A execução com `docker compose -p dotinha86-0033-check run --build --rm api python manage.py test game.test_replay` foi bloqueada pelo acesso negado ao daemon. O nome de projeto separado isola os contêineres e o volume de banco de teste.

**Resultado no Docker Desktop do usuário.** O mesmo comando concluiu com `Ran 3 tests in 1.537s` e `OK`, conforme a saída enviada na conversa. O PostgreSQL 17 isolado ficou saudável, e o Django criou e removeu o banco de testes. A execução cobriu a migração e os testes da API de replay. Próximo aceite: subir API e web no mesmo projeto isolado e conferir login, marcas e Batalha rápida.

**Resultado no navegador.** O ambiente isolado abriu em `http://127.0.0.1:5174/` após a troca da porta pública. O usuário confirmou o login e a sessão foi reconhecida em outra aba. A verificação direta cobriu a montagem do deck, a primeira vitória no Amador e a repetição da etapa. Depois de receber o roteiro de teste da Melhoria já liberada, o usuário informou “tudo funcionando” para Carreira e Ranked.

## Implementação do bônus do baú

Aprovada na conversa após a simulação. Cada baú comum grátis ou comprado pode conceder uma oitava carta Rara, Épica ou Lendária, com 10% de chance. O sorteio no servidor usa a mesma função do simulador. Registra tipo, ID de catálogo e raridade em `bonus_card` no lançamento do próprio baú. O pacote inicial, o temático, os baús de recompensa da Carreira e a contagem de sorte acumulada mantêm as regras anteriores. O formato do endpoint e o esquema do banco foram preservados. A Loja e o Manual divulgam a chance, e a abertura destaca a carta bônus, inclusive no resumo de vários baús.

**Validação desta alteração.** 205 testes do motor e 12 checagens web passaram. A execução da suíte Django foi bloqueada pelo acesso ao daemon Docker nesta sessão. No navegador, a Loja carregou as mudanças do frontend, mas a sessão ainda não exibiu a chance vinda da API. Falta validar a abertura com a API atualizada em 390 e 1440 px.

**Resultado no Docker Desktop do usuário.** Os 18 testes Django de `game.test_shop_count`, `game.test_item_rarity` e `game.tests.PityTests` passaram em 4,282 s no PostgreSQL isolado, conforme a saída enviada na conversa. A resposta de `/api/me` do processo que serve a Loja ainda não trouxe `chest_bonus_rate`. A próxima conferência depende de reiniciar esse serviço no projeto isolado.

**Aceite no navegador após reiniciar a API.** A Loja exibiu 10% no ambiente isolado em 390 e 1440 px, com a largura do conteúdo dentro da área visível. Na conta de teste, dois baús grátis foram abertos normalmente e retornaram 14 cartas sem bônus. Na verificação controlada do componente, a abertura mostrou oito cartas e o selo **Carta bônus**, sem estouro horizontal nas duas larguras. O resumo de dois baús mostrou 15 cartas e um único selo. O cenário controlado injetou os dados de abertura no componente. O sorteio e o lançamento no Ledger foram exercitados nos testes Django.

## Revisão do baú: seis cartas e 20% de chance da sétima

Conferência de 03/12/2026 sobre o código já alterado para a revisão do dono na [SPEC-042](../specs/SPEC-DOTA86-042/spec.md). As seções anteriores sobre 10% e oitava carta são histórico.

**Estado: B-003 aceito localmente pela decisão do dono abaixo.** Nada foi commitado, empacotado ou publicado. As tabelas desta seção foram medidas com a meta anterior do E2 (30 a 60 dias).

### Economia

`tools/economy_sim.py --players 100 --days 180 --stage-days 3 --singles-windows 2`, com `--shop-chest-cards` e `--chest-bonus-rate`. E5 com 12 sementes só no par principal (semente 86); as demais rodadas usaram uma semente no E5. O preço de 55 foi testado mudando `CHEST_PRICE` apenas na simulação. Saídas em `.atena/generated/chest-6-20/`.

E2: mediana de dias até o primeiro deck do gratuito ativo (alvo 30 a 60), sementes 86 / 87 / 88.

| Baú | E2 | Resultado |
| --- | --- | --- |
| 7 cartas, 60 Pontos (no ar) | 58 / 57 / 58 | passa |
| 6 + 20%, 60 Pontos (no código) | 63 / 63,5 / 62,5 | reprova nas três |
| 6 + 20%, 55 Pontos | 60 / 59,5 / 61 | no limite: reprova E2 na 88 e E3 na 86 (1,304) |
| 6 + 50%, 60 Pontos | 61 / 60,5 / 61 | reprova nas três; E3 também na 88 |

Na rodada principal, a falha de E2 derruba E8c e E9b; E3, E4, E5, E6, E8a e E9a passam. O gratuito casual passa de 97 para 105 dias. A opção de 7 cartas com 10% de chance da oitava passou em E2 na rodada anterior (58 dias, semente 86).

**E7′:** 1.000/1.000 contas completam o deck com duas janelas, igual a antes. Com uma janela, 908/1.000 contra 916/1.000.

### Validação funcional

- Motor: 205 testes passaram. Web: 12 checagens e o build com o lockfile (Vite 7.3.8) no contêiner passaram.
- API: suíte completa com 412 testes, 1 pulado, sem falhas, em PostgreSQL isolado, com `DOTA86_FOUNDER_ON` e `DOTA86_FOUNDER_UNTIL` vazios. Com o Fundador ligado no contêiner, dois testes de `game.test_founder` falham por causa do ambiente.
- Dois testes ajustados: `test_perks.test_progress_counts_past_use` não incluía `battles_watched`; `test_pve.test_new_deck_beats_first_stage_mostly` quebrava quando uma conta não montava o deck numa janela de avulsos. Essa taxa é de 71 em 5.000 antes e depois da mudança do baú; a conta agora conta como não-vitória e a exigência segue em 32 de 40.
- Navegador, ambiente isolado: a API entregou 7 cartas no pacote inicial, 6 no baú grátis e 6 ou 7 nos comprados. A 375 px, o selo "Carta bônus" e o resumo apareceram sem estouro horizontal, com a carta extra injetada na resposta.

### Decisão do dono e aceite

03/12/2026: o dono decidiu manter 6 cartas + 20% e mudar a meta. Nas palavras dele, ainda há muito a construir que vai pedir balanceamento e agora o importante é povoar o jogo. A meta do E2 em `tools/economy_sim.py` passou de 30–60 para **30–65 dias** (número escolhido na execução para cobrir os 62,5 a 63,5 medidos). Os demais critérios seguem iguais e o novo limite não foi rodado de novo: E8c e E9b falhavam apenas por causa do E2.

A nota do patch 2026-12-03.4 continua sem informar que o baú tinha 7 cartas.
