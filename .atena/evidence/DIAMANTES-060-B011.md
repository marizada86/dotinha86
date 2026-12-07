# B-011 · Carteira de Diamantes

Implementação local e QA em PostgreSQL concluídos com provedor simulado.

- A carteira usa a identidade estável do jogador local e tem saldos separados para uso real e sintético. O histórico registra a origem, a referência, o valor e os saldos após cada operação. A migração `0048_diamond_wallet` adiciona as tabelas.
- O ensaio exercita a conversão de quantidades inteiras positivas a 1 Marizete por Diamante. A cotação vincula quantidade, valor, conta e validade. O recibo e a projeção identificam a mesma compra, inclusive quando a confirmação expira após o débito ou quando a entrega precisa ser retomada. Um estorno técnico gera registro próprio.
- A suíte local encontrou 75 testes. Passaram 71 e quatro exigem PostgreSQL. A regressão incluiu Trocas e Leilão, com verificação de que o saldo de Diamantes fica intacto. O Django confirmou que os modelos batem com as migrações.
- Em 6 de dezembro de 2026, a execução de `b011-diamonds-qa.ps1` no PowerShell do usuário iniciou um PostgreSQL isolado. Os 75 testes passaram em 21,315 s, incluindo os quatro que exigem PostgreSQL. A execução terminou com `PASS_B011_DIAMONDS_POSTGRES_QA`. O log `Service Unavailable: /api/wallet/intents` corresponde ao teste do bloqueio da conversão real.

## Ativação com a Central

O pacote de QA da Central inspecionado só cota uma unidade por produto. O recibo e o evento de projeção disponíveis tampouco discriminam a origem dos Marizetes debitados. A conversão real permanece desabilitada. Para ativá-la, a Central precisa fornecer cotação por quantidade, atestar a origem de cada parte do débito e demonstrar seu tratamento antes e depois do reset semanal, incluindo contas com origens de saldo misturadas. O ensaio atual cobre somente o comportamento esperado com provedor simulado.

O futuro vínculo deve associar o identificador imutável do provedor ao `Player.pk`. Uma exportação para reconciliação deve levar a modalidade da conta, o saldo disponível e reservado, a origem, a referência, o identificador e o horário de cada operação, os IDs de intenção e recibo e a posição da última projeção processada. A exportação deve excluir credenciais e minimizar dados pessoais. O provedor deve permitir recuperar o mesmo recibo após timeout pela chave da intenção original, reprocessar projeções por identificador sem repetir créditos e conciliar estornos com o recibo que originou o débito.
