# B-009 · Refinamento da Roleta

No ensaio local, o usuário revisou as chances dos prêmios de 10, 25 e 50 Fragmentos para 25%, 20% e 15% e pediu que o restante ficasse mais equilibrado.

| Prêmio | Chance aprovada |
| --- | ---: |
| 10 Fragmentos | 25,00% |
| 25 Fragmentos | 20,00% |
| 50 Fragmentos | 15,00% |
| Pacote de Pros, Heróis, Itens ou Posição | 5,00% cada |
| Carta da Semana | 5,00% |
| 1 baú | 5,00% |
| 2 baús | 5,00% |
| 30 dias de Dotinha+ | 5,00% |

A configuração soma 100%. Quando o Dotinha+ está indisponível, seus 5 pontos percentuais são repartidos entre os outros sete prêmios especiais. Eles ficam com 5,71% ou 5,72% cada, e as chances de Fragmentos permanecem fixas. A Roleta lê as chances da API. A roda desacelera até o centro da fatia correspondente ao prêmio gravado. A parada continua visível após atualizar a tabela de chances para o próximo giro.

A sessão da aba guarda a chave por conta antes do pedido. Retomar giro reapresenta um prêmio já registrado com a mesma chave, inclusive após recarregar. A API mantém o lançamento da recompensa e o consumo de giro em uma transação.

## Estimativa econômica

Valores esperados em 30 dias de atividade, com as regras atuais de tamanho dos pacotes e baús. Os Fragmentos são os ganhos diretos por dia de uma conta elegível para Dotinha+. As cartas não incluem compras com outros ganhos nem cópias da Forja.

| Cenário | Fragmentos/dia | Baús comuns | Pacotes temáticos | Cartas da Roleta | Cartas com avulsas dos resgates semanais |
| --- | ---: | ---: | ---: | ---: | ---: |
| Anterior, 5 giros/dia | 12,07 | 0,66 | 1,80 | 14,59 | 22,59 |
| Revisada, 5 giros/dia | 75,00 | 22,50 | 30,00 | 297,00 | 305,00 |
| Anterior, 15 giros/dia | 36,21 | 1,98 | 5,40 | 43,78 | 51,78 |
| Revisada, 15 giros/dia | 225,00 | 67,50 | 90,00 | 891,00 | 899,00 |

Cada linha usa a tabela de uma conta elegível em todos os giros como cenário de referência. Com o Dotinha+ indisponível, a tabela revisada mantém o valor esperado de Fragmentos e entrega aproximadamente 339,40 ou 1.018,20 cartas em 30 dias, para 5 ou 15 giros diários. O cenário combinado assume quatro recompensas semanais de 60 Pontos no B-004, usadas para duas avulsas distintas de 30 Pontos por resgate no B-006. A estimativa exclui uso da Forja e saldo líquido da Oficina.

## Verificação

- Passaram 12 testes de Roleta no motor, três testes de Manual e 39 testes de API em SQLite. A repetição do pedido HTTP após recarregar devolveu os mesmos IDs de cartas, com um lançamento e um giro consumido.
- Passaram os checks web de fatias, ângulos de parada, recuperação da chave, abertura, Guia e Manual.
- O usuário aprovou a tabela revisada após a entrega local. Após o ajuste, passaram 23 testes focados da API, 12 do motor da Roleta, os checks web da Roleta e do Manual e o build web. A aprovação registra o aceite do usuário. O giro e a retomada no navegador ficam sem verificação independente.
- Ativação publicada depende do checkpoint do SPEC-DOTA86-047. O acesso ao Docker foi recusado neste ambiente de trabalho.
