# PLAN-DOTA86-075 · Lote D (sequência de compra/venda) · evidência (2026-12-08)

Spec: `.atena/specs/SPEC-DOTA86-075/spec-lote-d.md`. Liberação: "Libera o lote D". Sem commit, push ou publicação.
Playtest do dono: **aprovado** em 2026-12-08 ("Playtest aprovado").

## O que mudou (só com `COMBAT_V2` ligada)

- Botão **Sequência de compra/venda** por herói, em Decks, em Preparar desafio e no Sandbox do playtester.
- Venda marcada antes de uma compra: metade do preço, só itens iniciais, junto da compra.
- Limite de 6 espaços na partida; sem venda marcada a compra trava e o ouro fica guardado.
- Tango e Healing Salve acabam aos 12 min.
- Venda salva no deck e no retrato da defesa; venda que deixa de valer sai com aviso; o servidor recusa venda inválida.
- Replay com vendas e consumíveis que acabaram; a mochila da batalha acompanha.
- Previsão mostra "sem espaço".
- Sem migração de banco (o plano previa): a venda vai no JSON que já existia.

## Verificação

| Item | Resultado |
|---|---|
| Motor (`pytest tests`) | 336 passaram, 17 novos |
| API (`manage.py test game`) | 738 testes, OK, 1 pulado (rodados de novo depois do ajuste de montador e bots) |
| Front (`npm run test:*`, 22 roteiros) | todos passaram (`test:sales` novo) |
| Chave desligada | mesma impressão (hash) de partidas, bots e montador que o commit anterior |
| Tela, Decks | botão com aviso "falta espaço", passos por fase, venda marcada, salvar, remover item tira a venda com aviso |
| Tela, Sandbox | os 5 botões aparecem no deck salvo do `pt075` |
| Tela, não conferida | Preparar desafio e a batalha de uma partida com venda (a mochila está coberta por teste) |

## Montador e bots em 6 espaços (ajuste pedido pelo dono, 2026-12-08)

Na primeira medição, 1.000 de 1.000 heróis do montador com critério e 68 de 125 das 25 etapas antigas tinham item que
não cabia. Agora montador e bots marcam a venda dos iniciais (o mais barato primeiro, a bota por último). Nenhum item
saiu das listas.

| Medida (sem calibrar) | Heróis sem espaço | Vendas marcadas |
|---|---|---|
| Etapas antigas (bots do PvP e do Sandbox) | 0 de 125 | 181 (20 botas) |
| Carreira por time | 0 de 605 | 12 |
| Carreira Pro Net | 0 de 1.200 | 0 |
| Montador com critério (simulações) | 0 de 1.000 | 3.779 (1.000 botas) |
| "Sugerir time" | 0 de 1.000 | 0 |

Correção do relato anterior: "Sugerir time" nunca teve o problema (monta até 3 iniciais e 3 completos), e só as
vendas bastam, porque nenhum montador lista mais de 6 completos.

Na tela: bot copiado no Sandbox mostra "Sequência de compra/venda · 4 vendas" sem aviso de espaço. Como o **Copiar
bot** já respondia "Etapa inexistente" para as etapas da carreira (defeito anterior ao lote), a conferência usou uma
etapa antiga forçada pelo navegador, sem salvar.

## Outras notas

- Tempo por partida: 26 ms nesta amostra.
- Power Treads, Phase, Arcane e Tranquil Boots contam como iniciais (tabela §6A), então podem ser vendidas.
- O banco do ambiente de teste (`dota86-075-db-1`) estava parado durante a execução; foi religado.
- Fora: Manual e Guia (lote I), chance de vitória (J).

## Roteiro do seu playtest (uns 10 minutos)

Ambiente: **http://localhost:5195**, usuário `pt075`.
Subir (se estiver parado): `docker compose -p dota86-075 -f docker-compose.yml -f .atena/generated/combate-075.yml up -d`.

1. **Modo playtester → Sandbox**, no deck salvo. Na Pos 1, deixar 3 itens iniciais, 3 no Mid e 2 no Late.
2. Abrir **Sequência de compra/venda**: conferir fases, preços e a mochila depois de cada passo.
3. No item com "Sem espaço", escolher **Vender antes deste item…**. O aviso deve sumir.
4. Reordenar um item com as setas; tirar da lista um item vendido e ver o aviso "Saiu da sequência".
5. **Salvar** e, em **Partida de teste**, jogar. Na batalha, ver o item vendido sair da mochila e o Tango sumir aos 12 min.

Responder: o botão é claro? Falta alguma informação na sequência? A regra de travar a fila quando não há espaço faz
sentido?
