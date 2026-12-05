# PREPARACAO-DESAFIO · B-005 · 04/12/2026

[Revisão 2](../specs/SPEC-DOTA86-055/revisao-2.md). B-005 autorizado por lote na conversa.

- Modal, editor Decks e sandbox organizam Início, Mid e Late em filas de compra. A modal mantém cada item na fila escolhida e mostra a previsão de atraso, falta de ouro ou quebra. A loja inicial abre com 600 de ouro. O limite por posição é de seis cartas somadas entre Início e Mid e seis no Late.
- Drum of Endurance e Vanguard podem ser programados para Mid ou Late. Kaya and Sange permanece no Late. No fim do Early, a fila Mid é tentada primeiro e as compras iniciais pendentes usam o ouro restante. Prévia e os dois motores usam a mesma rotina de compra.
- A fila do Mid usa o JSON do deck, sem migração de banco. Editores que omitem a fila ao salvar preservam o conteúdo existente. Um envio explícito com `mid_items: []` limpa a fila. Retratos com Mid usam a versão 3. Builds sem Mid continuam saindo em v2, e retratos antigos v1 e v2 seguem legíveis. A fila entra no cálculo de força, na defesa congelada, na proteção das cartas da coleção, no sandbox e no desgaste das cartas compradas.
- Passaram a compilação de produção do front, 219 testes Python do motor e os checks web de Guia, batalha, cartas, sandbox, coleção, Oficina e Manual. Os testes do motor conferiram Mid nos dois motores, previsão, prioridade, desgaste e retratos. O Django passou nos 10 testes focados de Decks e prévia com SQLite local, incluindo o salvamento com e sem o campo Mid, duplicidade, elegibilidade e exclusão da carta reservada ao preencher as outras filas.
- O módulo Django `game.tests` também passou com 111 testes em SQLite, incluindo Carreira, Ranked e sandbox.
- Teste em navegador com a API, mesa e celular e playtest do jogador seguem para B-006.
