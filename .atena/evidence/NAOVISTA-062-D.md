# PLAN-DOTA86-062 · Lote D: resposta perdida

Aprovação do dono: "Prepare o Lote D" (2026-12-07). Implementação local, sem commit e sem publicação.

## O que muda

- **Chave de idempotência.** `Match.nonce` (migração `0056_match_nonce`, única por jogador quando preenchida). `POST pve/battle` (Carreira, Pro Net, Início) e `POST pvp/battle` (Ranked) aceitam `nonce` (8 a 40 caracteres). Repetir com a mesma chave devolve a mesma partida, sem gravar, pagar nem desgastar de novo. Sem `nonce` o comportamento é o anterior. A web guarda a chave só quando a resposta se perde (sem conexão) e o pedido é o mesmo.
- **Batalha não vista.** `GET matches/unseen`: partidas das últimas 24 h, não casuais, com replay por lutas e não assistidas até o fim; no máximo 3; sem o resultado.
- **Aviso na tela.** Adversário, com **Ver resultado**, **Assistir** e **Dispensar**; não trava a tela. Fica escondido enquanto há trava ou a batalha está aberta.
- **Visto.** Assistir até o fim marca no servidor (como antes). Ver só o resultado, pular ou dispensar vale **neste navegador** e não conta como batalha assistida (essa contagem libera a Melhoria Batalha rápida).
- **Manual:** parágrafo na seção "Fechar a batalha no meio".

## Conferências

- `api/game/test_match_once.py` (13): mesma chave devolve a mesma partida sem cobrar, chave nova joga, sem chave como antes, chave inválida recusada, chave por jogador, partida recusada não gasta a chave, Pro Net, lista não vista (vazia, sem resultado, assistida sai, antigas/casuais/de outro fora, no máximo 3, exige login).
- `npm run test:unseen` e os demais checks web passam; build OK.
- Navegador, porta 5190 (`qa-b014-beto`): o mesmo POST duas vezes devolveu a mesma partida; ao recarregar apareceu o aviso; **Ver resultado** abriu o resultado e, depois de fechar e recarregar, o aviso não voltou.
- Não exercitado no navegador: **Assistir**, **Dispensar**, Ranked, queda real de rede, 390 px.

## Limites

- O duelo com Diamantes de teste não entra no aviso (não tem `Match`); ele já tem a trava e **Ver batalha**.
- "Visto" por resultado não passa para outro aparelho.
- Conta playtester joga partidas casuais, que não entram.

## Playtest

Ambiente em [127.0.0.1:5190](http://127.0.0.1:5190), `qa-b014-ana`, sem senha.

1. Numa janela normal, Modo Carreira: desafiar e, no meio da batalha, **fechar a aba**.
2. Entrar na mesma conta numa **janela anônima**: aparece o aviso. (Na janela normal quem segura é a trava de tela; ao ver o resultado por ela, o aviso não aparece.)
3. No aviso: **Assistir** até o fim; o aviso não volta.
4. Repetir os passos 1 e 2 com outra partida e tocar em **Dispensar**; recarregar; o aviso não volta, e a partida continua no histórico.
5. Conferir que Pontos e desgaste mudaram uma vez só.
6. Em 390 px, o aviso não corta nem cobre o botão Chat.

## Aceite

Playtest aprovado pelo dono em 2026-12-07 ("tudo aprovado"). Lote D aceito. Commit ainda nao autorizado.
