# PLAN-DOTA86-063 · Lote A (servidor): item quebrado

Aprovação: "Aprovo, segue Lote A" (2026-12-06), com as recomendações D1 a D7. Implementação local, sem commit e sem publicação. O Lote B (telas e Manual) e o C (playtest) não foram feitos.

## O que muda no servidor

- **Campo novo** `Card.broken_at` e migração `0052_broken_items` (D1): item já quebrado sai de todos os decks e ganha 24 h a partir da migração.
- **Único ponto de escrita da durabilidade**: `services.set_durability`. Chegar a 0 liga o relógio; consertar o desliga. Passam por ele a partida (`_wear`), `repair`, `repair_batch`, `burn` (inclui "forjar e queimar"), `auto_repair` e `run_auto_repair` (Melhoria).
- **Equipar**: `_draft` recusa item com durabilidade 0 em qualquer fila: "Item quebrado: conserte X antes de equipar". Vale para salvar deck e para a prévia.
- **Ao quebrar numa partida** (`_apply_payout`, usado por Carreira, Pro Net, Início e Ranked): o item sai de todos os decks do jogador e a resposta traz `rewards.broken = [{card, card_id, rarity, until}]`.
- **Prazo**: `expire_broken` apaga o que passou de 24 h e registra `broken_expired` no Ledger. Roda ao abrir a Coleção e os Decks, antes de reparar, queimar e salvar deck, e pelo comando `python manage.py broken_expire` (D2).
- **API**: `broken_until` em cada carta (item quebrado: hora do sumiço; senão `null`).
- **Mercado e trocas** (D3): `market.eligible` recusa item com durabilidade 0, então não lista, não leiloa e não troca. **Desmontar** continua permitido (D4). **Queimar** um doador quebrado não repara nada (D4).
- D5: a trava de segurança não impede o sumiço (a expiração apaga a carta mesmo travada ou forjada).

## Conferências

- `api/game/test_broken_items.py` (13 testes, PostgreSQL): recusa equipar e a prévia; item funcionando aceito; quebrar na partida tira de dois decks e informa `rewards.broken` com o prazo; item que não zera não é marcado; apagar depois de 24 h uma só vez com Ledger e manter o de 23 h; item vencido não repara; consertar, reparo em lote e queima limpam o relógio; doador quebrado não repara; item quebrado fora do Mercado e desmontável; Coleção mostra `broken_until` e apaga o vencido; Decks apaga o vencido; deck com posições sem itens salva e joga (D7, lado do servidor).
- Suíte completa do app `game`: 564 testes, 3 falhas por execução, nenhuma nos 13 testes novos. São duas famílias já existentes:
  - `game.test_achievements.PveGateTests` (o erro de antes, registrado no B-017 e B-018);
  - testes que supõem as faixas antigas de durabilidade: `CombatShopTests.test_repair`, `ForgeTests.test_forged_copies_cannot_fuse_or_dismantle_but_can_burn` e, em algumas execuções (a sorte do sorteio decide), `DurabilityRollTests.test_card_json_traz_maximo_e_faixa` e `test_dr6_fusao_tem_piso`. O `engine/dota86/rules.py` e o `durability.py` do diretório de trabalho já estão alterados (faixas `RARITY_DURABILITY_RANGE` comum 2–6, rara 5–8 etc., pesos por raridade), e esses testes ainda esperam as faixas antigas (por exemplo, durabilidade da rara = 4 em vez de 6). Não mexi nessas regras nem nesses testes; fica a atualização deles para quem aprovar as faixas novas.
- Não exercitado: a migração com linhas de verdade (o banco de teste nasce vazio), a Ranked ponta a ponta com item quebrando (o código passa pelo mesmo `_apply_payout`, coberto pelas suítes existentes) e o comando `broken_expire` agendado.

## Pontos para o dono

1. **Defesa da Ranked**: é um retrato congelado (SPEC-008 §3): não muda quando a carta quebra no deck vivo. Item que quebrou **não sai da defesa já salva**, e o retrato continua jogando com ele até o jogador salvar outra defesa. Se quiser que a defesa também perca o item, é um ajuste à parte (muda o índice de força da defesa).
2. **Comando agendado**: `broken_expire` existe, mas **não foi ligado a nenhum agendador** (o `pilot_operations` do Mercado tem testes próprios; ligar é parte da publicação). Enquanto isso, o item some quando o jogador abre Coleção ou Decks, repara, queima ou salva deck, e pelo comando manual.
3. **Servidor recusa e a transação volta**: quando o reparo de um item vencido é recusado, a recusa desfaz a transação e o item só some na leitura seguinte. Para o jogador o resultado é o mesmo (não repara; a próxima abertura da Coleção o apaga).
4. **D7**: no servidor, posição sem item salva e joga. A tela ainda não explica isso (Lote B).

## Agendador (2026-12-07)

Aprovado ("o resto as recomendacoes estao aprovadas"): `broken_expire --every` e servico `janitor` no docker-compose.prod.yml (a cada 15 min). 2 testes (`test_broken_job.py`), 15 com os do item quebrado passam. Nao exercitado na VPS; sobe na publicacao.
