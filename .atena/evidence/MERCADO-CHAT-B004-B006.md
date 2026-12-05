# B-004 a B-006 · Mercado e canais do Chat

Implementação local em 04/12/2026 com a aprovação única registrada no PLAN-DOTA86-054 r3. O relato do playtest M1.4, o aceite da economia no plano de conclusão e os cenários do B-001 sustentaram a implementação local. O piloto mantém a verificação PostgreSQL e a liberação do ambiente como condições de abertura.

| Lote | Entrega local | Checagem |
| --- | --- | --- |
| B-004 · Trocas | Recebidas, Enviadas e Histórico com filtros. Propostas, contrapropostas, revisão de 3 s, origens elegíveis, vitrine opt-in, transferência atômica e registros de auditoria. | Terceiro não lê proposta. Repetição devolve o resultado e uma proposta conflitante fica inválida após a transferência. Nível e XP do pro reiniciam. Durabilidade do item é preservada. |
| B-005 · Leilão | Vitrine com busca, filtros e cotas. Reserva de carta e Pontos, cobertura, extensão, taxa e fechamento pelo comando `market_settle`. | Lance coberto devolve a reserva. Fechamento repetido não duplica a venda. Vencimento sem lance libera a carta. O cenário de 41 Pontos encerra com taxa de 3 e líquido de 38. |
| B-006 · Chat | Abas Trocas e Leilões com prévias do Mercado, prazo e acesso à operação. Envio por referência validada no servidor. | Carta alheia é recusada. A prévia de uma vitrine que ficou privada passa a indisponível. Após o encerramento, o anúncio aparece como encerrado. |

## Validação e liberação

- Motor: 219 testes e dois subtestes passaram. API em SQLite: 31 testes passaram e o teste concorrente que exige bloqueio real no banco foi pulado. Build Vite e checagens do Django passaram. No Edge, a 390 e 1440 px com API simulada, foram conferidos a revisão de proposta, o detalhe do anúncio e o envio da prévia para o canal Leilões.
- As migrações 0039, 0040 e 0041 foram aplicadas no banco SQLite de teste. O teste concorrente está em `game.test_market.MarketConcurrencyTests`. Docker respondeu com acesso negado neste executor, e WSL também ficou indisponível.
- O Mercado inicia desligado. Antes de liberar o piloto, testar migrações e concorrência em PostgreSQL, conferir as cartas elegíveis dos convidados, iniciar a liquidação supervisionada e configurar a lista de contas autorizadas conforme a [operação do piloto](../specs/SPEC-DOTA86-054/spec.md#operação-do-piloto-do-mercado).
