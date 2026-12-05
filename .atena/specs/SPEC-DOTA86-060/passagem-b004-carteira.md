# B-004 · Preço do Dotinha+ e crédito das missões na Central

O Dotinha86 calcula elegibilidade para 3 Marizetes em um mês civil completo de missões. O resgate local cria um registro `mission_monthly_pending` com período, valor e chave de operação. A interface mostra o crédito como pendente. O transporte de carteira presente nesta árvore permite registrar intenções de compra, confirmar e receber eventos de entrega. A integração de créditos novos depende do contrato da Central.

## Preços acordados no jogo

| Produto | Preço em Marizetes | Benefício |
| --- | ---: | ---: |
| `dota86_vip` | 3 | 30 dias |
| `dota86_vip_3m` | 9 | 90 dias |
| `dota86_vip_6m` | 18 | 180 dias |

Atualizar a tabela de preços da Central e conferir a cotação para os três produtos. A compra iniciada deve manter a cotação registrada, inclusive se houver mudança na configuração durante a validade da intenção. O jogo recusa uma nova confirmação cujo preço registrado diverge do catálogo local. Entregas já iniciadas seguem o fluxo de reconciliação.

## Convênio de crédito mensal a confirmar

- A Central aplica exatamente 3 Marizetes para o identificador federado da conta e o início do mês civil. A origem é o resgate confirmado pelo Dotinha86.
- Idempotência e deduplicação por conta, mês e origem do prêmio. Uma nova tentativa após resposta perdida devolve o recibo anterior. A mesma chave com valor ou destino divergente gera conflito.
- A operação precisa ser recuperável enquanto existir pendência local. A transação do jogo grava a origem, a chave e o período. A Central credita e devolve um recibo verificável. O jogo só então pode marcar o prêmio como entregue.
- Confirmar como o crédito se comporta na renovação semanal da carteira de teste. Validar a cobrança do Plus e o resgate em uma carteira de teste, incluindo o período imediatamente antes e depois do reset.

## Aceite de ponta a ponta

Simular dois pedidos do mesmo prêmio e uma interrupção após o crédito central. Comprovar uma única entrada de 3 Marizetes lembrada em auditoria e um recibo consistente. Depois comprar 30 dias com esses 3 Marizetes e verificar a entrega da assinatura uma única vez.
