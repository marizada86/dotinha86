# Dotinha86 · PLAN-DOTA86-060 r3 · B-004

Autorização registrada em 05/12/2026. O jogo implementa as missões, o resgate semanal, a fila local do prêmio mensal e a tabela nova de preços. O aceite financeiro de ponta a ponta continua pendente na Central.

## Regras implementadas

| Missão | Combatente | Colecionador |
| --- | --- | --- |
| Participe | Jogue uma partida de Carreira | Abra um baú |
| Prepare o deck | Jogue duas partidas de Carreira | Faça uma ação válida na Oficina |
| Evolua a formação | Jogue três partidas de Carreira | Salve uma mudança de formação ou tática |

As opções podem ser combinadas. Os contadores usam eventos confirmados do Ledger, agrupados pelo dia civil de Brasília. Partidas casuais e Ranked não entram na contagem. Renomear um deck mantém o registro das missões intacto. O domingo encerra a semana, e cinco dias com as três missões concluídas liberam **60 Pontos** para resgate. O painel também mostra o resgate pendente da semana anterior.

O prêmio de **3 Marizetes** exige todos os dias do mês civil completos. O mês inicial de implantação pode ser parcial e a data de início é configurável. O resgate exige uma conta Marizverso vinculada e grava uma operação por conta e mês, em estado pendente. Ele não altera o saldo da carteira. A implantação deve coordenar a tabela de **3/9/18 Marizetes** com a Central. Se o preço do orçamento recebido divergir, o jogo impede uma nova confirmação de compra.

Após a cota diária, o Combatente pode repetir etapas vencidas com 25% da recompensa e sem custo de desgaste ou reparo automático naquela partida. Etapas inéditas preservam suas regras. Numa amostra de 48 repetições com decks simulados, houve 42 vitórias, 348 Pontos e 43 Fragmentos. O reparo equivalente do desgaste simulado seria 3.176 Fragmentos. A regra nova deixa esse custo em zero para essas repetições, com as mesmas recompensas reduzidas.

## Verificação e pendências

- 88 testes Django passaram em SQLite isolado. Cobriram semana e mês civil, fevereiro bissexto, virada de data em Brasília, prêmio mensal pendente, resgate único, cotação divergente, 30/90/180 dias e regressões de Carreira e Ranked. Vite, Guia e Manual passaram.
- A lista de operações aceita pelo cliente atual da carteira cobre compras, orçamentos, reconciliação e entrega do produto. O contrato disponível não oferece operação de crédito por missão.
- [Passagem para a Central](../specs/SPEC-DOTA86-060/passagem-b004-carteira.md) com paridade de preços, idempotência, confirmação do comportamento no reset semanal e aceite do crédito real.
