# PLAN-DOTA86-062 · Lote A: prova de abandono por caminho

Aprovação: "Aceito e aprovo" (2026-12-06), junto com o aceite do B-018. Só testes e mapa: nenhuma regra mudou. Sem commit e sem publicação.

## Como a prova foi feita

`api/game/test_abandon_paths.py` (6 testes em PostgreSQL). Cada teste faz só o POST que o botão faz, descarta a resposta e não chama mais nada (nem marca a partida como vista). Depois confere no servidor o que ficou: `Match`, Ledger, pagamento, desgaste, etapa e ranking, e que recarregar e listar as partidas não cobra de novo.

## Mapa de caminhos

| Caminho | Entrada | Resultado do abandono | Teste |
| --- | --- | --- | --- |
| Circuito PvE (etapa 6) | `POST pve/battle` | **Conta.** Partida gravada (`watched=False`), um lançamento `match_reward`, Pontos pagos, itens desgastados. | `PveAbandonTests` |
| Pro Net / Carreira (10001) | `POST pve/battle` | **Conta.** Mesmo conjunto, e a etapa avança na vitória. Uma segunda tentativa é uma segunda partida, nunca uma devolução. | `CareerAbandonTests` (2 testes) |
| Ranked contra humano | `POST pvp/battle` | **Conta.** Partida, lançamento `pvp_reward`, desgaste e rating movido. | `RankedAbandonTests` |
| Duelo com Diamantes de teste | `start` e depois nada | **Não conta.** Passado o prazo (`RUN_TTL`), o duelo termina em `no_result` e as duas reservas voltam: quem ia perder escapa. | `DuelAbandonTests` |

O "Início" (botão Desafiar do painel) usa o mesmo `pve/battle` da Carreira e entra no caso de Pro Net.

## Resultado

- 5 testes verdes: o servidor liquida a partida dentro do POST em todos os caminhos de PvE, Carreira e Ranked. Fechar a janela, recarregar ou perder a resposta não desfaz nada.
- Duelo: o teste que descreve o comportamento desejado (depois do `start`, as apostas não voltam para os dois) está marcado `expectedFailure` e falha como previsto. O irmão que documenta o furo de hoje passa. Quando o Lote B liquidar o duelo no `start`, o primeiro vira verde (e o segundo precisará ser removido).
- Nenhum caminho novo apareceu além do duelo, então a hipótese do plano se confirma: a "partida que não conta" que o dono relatou não vem do servidor em PvE, Carreira ou Ranked.

## Pendente

- Q0 do PLAN-062 (onde o dono viu a partida não contar) segue sem resposta. Se houver um caminho fora deste mapa (por exemplo conta playtester, onde nada conta por desenho), ele entra aqui.
- Lote B (duelo liquidado no `start`), Lote C restante (aviso ao fechar no Início e na Ranked) e Lote D (chave de idempotência e batalha não vista) seguem aguardando aprovação.
- Não testado: queda de conexão no meio do POST (o servidor conclui a transação, mas o cliente não confirma), que é o Lote D.
