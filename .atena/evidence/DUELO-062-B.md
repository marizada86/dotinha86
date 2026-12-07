# PLAN-DOTA86-062 · Lote B: duelo liquidado no início

Aprovação: "Aprovo o Lote B" (2026-12-06). Implementação local, sem commit e sem publicação. O duelo segue sendo ensaio com Diamantes sintéticos; a publicação com Diamantes reais continua exigindo análise jurídica separada (B-014).

## O que muda

- **`start` liquida na hora** (`api/game/diamond_pvp.py`): sorteia a semente, roda o motor com os decks congelados e paga ou captura as reservas na mesma transação. Depois do início não existe ação de cliente que devolva a participação: fechar a tela, recarregar ou perder a resposta não escapam do resultado.
- **`resolve`** virou leitura idempotente: num duelo já liquidado devolve o resultado, sem chamar o motor de novo (aba antiga continua funcionando).
- **`forfeit` e `cancel` depois do início** não decidem nada: devolvem o resultado já liquidado. Antes do início, `forfeit` é recusado; `cancel` continua libertando as reservas.
- **`no_result` só por falha técnica**: se o motor falhar no `start`, as duas reservas voltam com `no_result`, e o erro vai para o log. Abandonar nunca chega aí.
- **Duelos `RUNNING` herdados**: `settle_due` e a próxima ação os jogam com a semente guardada e liquidam, sem devolver reservas. Contas removidas continuam devolvendo (`account_removed`).
- **Tela** (`web/src/pages/DiamondPvp.jsx`): "Iniciar partida" pede confirmação ("o resultado é decidido na hora e não pode ser desfeito"); o texto dos termos foi atualizado; o botão "Simular e ver resultado" e "Desistir" saíram (sobra "Ver resultado" só para duelo herdado); "Concluindo" no lugar de "Partida iniciada".

## Conferências

- `api/game/test_diamond_pvp.py` (atualizado, 15 testes) e `test_abandon_paths.py`: iniciar duas vezes liquida uma só; `resolve` e `sync` são leitura; depois do início `forfeit`/`cancel` não mudam o resultado; passado o prazo antigo nada muda; duelo `RUNNING` herdado é liquidado pela semente guardada sem devolver; falha do motor devolve as duas reservas com `no_result`; dois inícios simultâneos liquidam uma vez (concorrência); o teste de abandono do duelo, antes `expectedFailure`, passa como teste comum. 19 testes, todos passam.
- Suíte completa do app `game`: 573 testes; as mesmas 3 falhas de antes, nenhuma nova (`PveGateTests`, e dois testes que supõem as faixas antigas de durabilidade, ver QUEBRADO-063-A). `test:manual`, `test:guide`, `test:shop`, `test:broken`, `test:lock` e o build passam.
- Não exercitado: o duelo no navegador (o ambiente de QA do B-016 não liga o ensaio de Diamantes; seria preciso o ambiente do B-014 e duas contas), e o texto de confirmação em tela estreita.

## Não feito (fica para o dono decidir)

- **Replay do duelo.** O plano falava em o replay virar leitura de um `Match` gravado. O duelo hoje não grava `Match` nem tem janela de batalha, e o teste existente exige que não grave. Fazer isso é uma mudança maior (gravar o replay, abrir a janela, travar a tela com o contador); não foi incluída neste lote.
- Lote D (chave de idempotência e "batalha não vista") e o restante do Lote C (aviso ao fechar no Início e na Ranked) seguem aguardando aprovação.

## Playtest sugerido

Usar o ambiente do B-014 com duas contas: convidar, aceitar, **Iniciar partida** (a confirmação aparece), conferir que o resultado e o saldo saem na hora nas duas contas, recarregar e fechar a aba logo após o início, e conferir que o resultado e o saldo não mudam. Duelos `running` herdados: criar um por SQL e ver que `settle_due` o liquida sem devolver.
