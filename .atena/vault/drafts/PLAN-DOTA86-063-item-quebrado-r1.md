---
id: PLAN-DOTA86-063
title: Item quebrado não se equipa, sai do deck ao quebrar e some em 24 horas se não for consertado
status: APROVADO r1 (2026-12-06, "Aprovo, segue Lote A", com D1 a D7). Lote A (QUEBRADO-063-A) e Lote B ("Aprovo o Lote B", QUEBRADO-063-B) implementados local; Lote C (playtest do dono, "Tudo passou", 2026-12-06) aceito: plano concluído localmente, sem commit e sem publicação.
base: PLAN-DOTA86-060 B-018 (loja), SPEC-DOTA86-002 (durabilidade e desgaste), SPEC-DOTA86-022 (reparo em lote)
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena (plano), Indiano (modelo e API), Miyazaki (regra e incentivos)
---

# PLAN-DOTA86-063 · Item quebrado

Regra do dono (2026-12-06): "Itens quebrados não podem ser equipados. Se estiverem equipados, saem ao quebrar. Um item quebrado tem 24 horas para ser consertado, senão ele desaparece. O resto está tudo certo."

## 1. Como é hoje (verificado no código)

- Um item chega a durabilidade 0 em `_wear` (`api/game/services.py`), depois de uma partida. Ele **continua no deck** e continua contando no limite de 6 itens, mas a compra o pula (`engine/dota86/shops.py`) e o poder o ignora (`power.py`).
- O servidor **aceita** item quebrado em deck (`decks` só confere dono, reserva e limite). A loja do B-018 e o seletor antigo o mostram com a etiqueta "Quebrado".
- Reparo: `repair`, `repair_batch` (4 fragmentos por ponto), queima (`burn`) e as Melhorias de reparo automático da Oficina. Cada um escreve `durability` por conta própria.
- Não existe relógio nem expiração em `Card`. O padrão de expiração do projeto é `settle_due` (leilão, duelo) por comando de gestão mais leitura preguiçosa.

## 2. Regra proposta

1. **Equipar:** o servidor recusa colocar em deck (Início, Mid e Late) um item com durabilidade 0: "Item quebrado: conserte antes de equipar". Vale para Decks, Preparar desafio, loja e Mercado (carta recebida quebrada).
2. **Ao quebrar:** no fim da partida, o item que chegou a 0 sai do deck na mesma transação (de todos os decks da conta em que estiver, inclusive a defesa da Ranked). A resposta da partida traz `broken: [{card, nome, posição}]` e a tela mostra "Quebrou: X (sai do deck, 24 h para consertar)".
3. **Relógio:** `Card.broken_at` (novo campo, nulo). É gravado no instante em que a durabilidade chega a 0. Limpa ao consertar (reparo, reparo em lote, queima que devolve durabilidade, Melhorias).
4. **Prazo:** passadas 24 h de `broken_at`, a carta **é apagada** e o Ledger registra `broken_expired` com o item, a raridade e a hora.
5. **Mostrar o prazo:** Coleção, Decks, Oficina e a loja mostram "Quebrado · some em 14 h 22 min". Ele vem do servidor (`broken_until`), não do relógio do aparelho.

## 3. Decisões que preciso de você (com recomendação)

- **D1 · Itens já quebrados hoje.** Recomendo: a migração tira os quebrados dos decks e dá **24 h a partir do deploy** (`broken_at` = agora), para ninguém perder item por uma regra que não existia. Alternativa: apagar na hora (não recomendo).
- **D2 · Como o prazo é cobrado.** Recomendo expirar em duas frentes: leitura preguiçosa (Coleção, Decks, Oficina e Mercado apagam o que venceu antes de responder) e comando de gestão `broken_expire` agendado (como `diamond_pvp_expire`). Assim o sumiço não depende de o jogador abrir a tela.
- **D3 · Mercado e trocas.** Recomendo **recusar listar, leiloar ou trocar item quebrado**, para o jogador não empurrar o prejuízo para outro. Item reservado no Mercado não está em deck, então não gasta durabilidade e não quebra enquanto estiver reservado.
- **D4 · Desmontar item quebrado.** Recomendo **permitir** (rende fragmentos como hoje): é o jeito de recuperar algo antes de perder. Queimar um item quebrado como doador não rende nada (durabilidade 0), então fica permitido sem efeito.
- **D5 · Carta travada e cópia da Forja.** Recomendo que **a trava de segurança não impeça o sumiço** (é regra de jogo), mas o aviso no item travado e quebrado fica mais forte. Cópia da Forja segue a mesma regra.
- **D6 · Aviso antes de vencer.** Recomendo um aviso no Quadro de avisos quando faltar 3 h, além do contador na carta. Sem notificação fora do jogo.
- **D7 · Slot sem item.** Posição que perde o único item pode deixar o deck sem item utilizável (a regra `usable_item` da Carreira exige ao menos um). Preciso confirmar no código quais telas bloqueiam e mostrar o motivo; não mudo essa regra sem você.

## 4. Lotes (aprovar por lote)

- **Lote A · Servidor:** migração (`broken_at`, tira dos decks, 24 h do deploy), recusa de equipar, saída do deck ao quebrar, `broken_until` na API, expiração (leitura e comando), Ledger e testes (incluindo a Ranked e o Mercado).
- **Lote B · Telas:** loja e seletor desabilitam o item quebrado com o prazo, aviso de quebra no resultado da partida, contador em Coleção, Decks e Oficina, aviso de 3 h, Manual.
- **Lote C · Playtest:** conta de QA com item perto de quebrar, quebrar numa partida, ver a saída do deck, consertar dentro do prazo e deixar vencer (com o prazo encurtado só no ambiente de QA).

## 5. Riscos

- **Apaga dado do jogador:** só entra com a migração de D1 revisada por você e com Ledger completo para suporte.
- Muda a Ranked (defesa que perde item sem o jogador estar online) e o reparo automático da Oficina: ambos entram nos testes.
- Mudança de mecânica: sem calibração agora, só verificar que funciona (regra do projeto). Se o prazo de 24 h ou o preço do reparo ficar duro, é decisão posterior.
- Publicação e migração em produção continuam com autorização à parte.

## 6. Aceite

- O servidor recusa equipar quebrado em qualquer fila e qualquer tela.
- Quebrar numa partida tira o item de todos os decks e mostra o aviso.
- Consertar dentro de 24 h limpa o prazo; depois dele o item some, uma vez, com Ledger.
- Item quebrado não é listado nem trocado; desmontar vale.
- A loja do B-018 mostra o quebrado desabilitado com o prazo.
