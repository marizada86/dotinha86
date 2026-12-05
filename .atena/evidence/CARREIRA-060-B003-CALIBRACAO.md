# Carreira · PLAN-DOTA86-060 r3 · Curva e virada de temporada

Autorização registrada em 05/12/2026. Calibração inicial implementada localmente sobre as escalações já registradas no manifesto.

| Trilha ou torneio | Confrontos | Poder do Deck no primeiro e no último confronto |
| --- | ---: | ---: |
| NA | 4 | 736 → 865 |
| SA | 12 | 735 → 939 |
| SEA | 10 | 758 → 961 |
| CN | 9 | 797 → 1.020 |
| EEU | 3 | 824 → 1.070 |
| WEU | 3 | 825 → 1.071 |
| Classificatória europeia | 16 | 890 → 1.130 |
| Esports World Cup | 24 | 935 → 1.190 |
| The International | 16 | 981 → 1.261 |

O validador confirmou aumento de poder dentro das nove sequências. WEU e EEU terminaram acima das demais trilhas regionais. Os confrontos calibrados usam as mesmas cartas de time e jogadores do evento. A variação vem do nível, do potencial de raridade e das filas de itens dos bots. O Pro Net, o Circuito Amador e as regras de recompensa não foram recalibrados neste lote.

## Ensaio anual

Cada rota tem temporada, identificador e grupo numérico estável. O importador aceita um arquivo de pesquisa separado por temporada. Ao incluir uma edição, usar IDs novos para fase e rota, atribuir a lista de requisitos da rota e indicar sua faixa de poder quando ela precisar de calibração. Os grupos existentes ficam reservados às rotas antigas.

Importei uma temporada fictícia de 2027 duas vezes em cópia isolada. A primeira importação acrescentou um grupo, um time e cinco pros. A segunda gerou os mesmos arquivos. O catálogo, as escalações, a configuração de dificuldade e os números de desafios de 2026 permaneceram idênticos nessa cópia. Uma tentativa de reutilizar a rota NA de 2026 falhou e preservou os arquivos.

Na API, um teste alternou SA → WEU → SA, inverteu a ordem textual das rotas no manifesto e incluiu a temporada de ensaio. O número do desafio antigo continuou apontando para a mesma escalação. A conta manteve o deck, as cartas e os cursores. Repetir o novo desafio concedeu o prêmio de primeira vitória uma única vez.

## Verificação e aceite

- 19 testes Django focados passaram em SQLite isolado, incluindo a rota NA até o TI, a troca de trilhas e o ensaio anual.
- O validador montou 142 bots e confirmou as 88 participações oficiais do recorte. A curva cobre 97 adversários regionais e internacionais.
- As simulações usam decks sorteados sem itens, decks gratuitos em evolução, decks com coleção maior e mais treino para representar Plus, decks de retorno e builds avançadas. O Plus é apenas uma hipótese de acúmulo de cartas e XP nesta medição.
- Foram 48 partidas por perfil e etapa amostrada, com início, meio e fim de cada sequência. O mesmo perfil gratuito venceu 43/48 partidas na abertura de NA, 40/48 na abertura de SA e 6/48 no final de cada uma das duas trilhas europeias. O perfil avançado venceu 38/48 contra o último adversário do TI.
- O playtest humano de dificuldade e duração continua pendente. A comparação numérica do poder usa a build potencial e os resultados simulados variam com o ouro, a composição e as lutas.

Para o playtest, avançar SA até uma luta que exija melhoria, alternar para NA ou SEA com o mesmo deck e retornar à etapa onde parou. Registrar vitórias, desgaste, tempo gasto e se as novas recompensas ajudaram a passar o primeiro ponto de dificuldade.
