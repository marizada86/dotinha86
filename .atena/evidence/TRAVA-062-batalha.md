# Trava de tela ao fechar uma batalha em andamento

Pedido do dono (2026-12-06), depois do PLAN-DOTA86-062 (rascunho): "se mesmo fechando a partida conta, gostaria que a página ficasse travada e um contador para liberar o botão 'Resultado da Partida' ou o botão de pular para ver logo, que vem das Melhorias. O jogador, mesmo fechando a janela, é obrigado a esperar o tempo do combate para fazer qualquer outra coisa." Implementação local, sem commit e sem publicação.

## O que muda

- **Ao ver uma batalha ao vivo** (Carreira, Início e Ranked, pela mesma `BattleOverlay`), o jogo grava uma trava com o tempo do combate em 1× (`playbackMs`: soma das batidas; a versão curta em etapa já vencida). A trava fica no `localStorage`, por conta, e sobrevive a recarregar a página.
- **Se a janela for fechada antes do fim**, a tela inteira fica travada (`BattleLockGate`, no `Shell`): fundo opaco, resto do app inerte, "Batalha em andamento", o oponente, um contador (`0:23`) com barra e o aviso de que a partida já foi registrada.
- **Botões:** **Resultado da Partida** só libera quando o contador chega a zero. **Ir para o resultado** vale na hora só para quem tem a Melhoria Batalha rápida; sem ela fica bloqueado com a explicação. **Assistir à batalha** reabre a batalha do começo (fechar de novo mantém a trava).
- **Liberação:** a trava sai quando a batalha termina (assistida até o fim ou pulada) ou ao continuar depois de ver o resultado. Vale mesmo depois de o tempo acabar: ela fica até alguém ver o resultado.
- **Não trava:** rever o resultado de uma partida antiga, partida de teste de playtester (casual) e o tour do Guia.
- **Manual:** parágrafo "Fechar a batalha no meio".

## Conferências

- `npm run test:lock` (novo): tempo cheio e curto nos 3 replays do fixture, início, não reiniciar a contagem, tempo que falta, outra conta não trava e não libera, liberar por id e sem id, armazenamento corrompido, janela aberta, formato do contador. Também passam `test:battle`, `test:manual`, `test:guide`, `test:shop`, `test:opening`, `test:workshop`, `test:collection`, `test:cards`, `test:account`, `test:sandbox`, `test:trace`, `test:report`, `test:weekly`, `test:achievements` e `test:wheel`.
- Navegador com API real (ambiente isolado, porta 5191, `qa-b017-ana`):
  - Iniciar a partida na Carreira e fechar aos 4 s: a tela travou com 0:29 e os botões de resultado ficaram bloqueados, com o app inerte.
  - Recarregar a página: continuou travada (0:22 depois do reload).
  - Ao zerar: "Pronto" e **Resultado da Partida** habilitado; abriu o resumo da vitória; **Continuar** liberou a tela e removeu a trava.
  - Com a Melhoria: **Ir para o resultado** habilitado desde o início e abriu o resultado na hora; **Assistir à batalha** reabriu do começo e, fechada, voltou à tela travada com a trava mantida.
  - 390 px: o cartão cabe, com contador e botões sem corte.
- Não exercitados na tela: a Ranked (usa a mesma janela, sem captura própria), o teclado ponta a ponta e movimento reduzido.

## Limites que valem saber

1. **A trava é do cliente.** Ela impede o uso normal do jogo, mas quem apaga o `localStorage` ou muda o relógio do aparelho a contorna. A partida já está registrada no servidor, então não dá para fugir de uma derrota; a trava só cobra o tempo. Se quiser exigir de verdade, o passo seguinte é o servidor gravar `unlock_at` na partida e recusar nova partida antes disso.
2. **O duelo com Diamantes de teste não tem janela de batalha** e o furo dele (resolver só quando o cliente pede, com devolução depois de 2 minutos) segue como está no PLAN-DOTA86-062, Lote B.
3. A trava mede o tempo em 1×; pausar a batalha não a estende.

## Aceite

Playtest do dono em 2026-12-06 (partes 1 a 4 do roteiro: trava básica, rever a batalha, Melhoria Batalha rápida e outros caminhos): "Tudo passou". Aceita sem ajustes. Continua valendo o limite 1 (trava só do cliente) e o furo do duelo (Lote B do PLAN-062).

## Roteiro do playtest

1. `& 'D:\dev\marizverso\games\dota86\.atena\generated\b016-chest-qa.ps1'` (ambiente em [127.0.0.1:5191](http://127.0.0.1:5191), já com o pacote novo). Entrar como `qa-b017-ana` (sem a Melhoria).
2. Carreira → Desafiar → Iniciar partida. Fechar a janela no X depois de alguns segundos. Conferir a tela travada, o contador e os botões.
3. Tentar usar o menu, o Guia e o teclado: nada deve responder. Recarregar a página: a trava continua.
4. Esperar o contador zerar, clicar em **Resultado da Partida** e depois em **Continuar**.
5. Repetir com **Assistir à batalha**: fechar no meio mantém a trava.
6. Com a Melhoria: `docker exec dotinha86-b016-qa-api-1 python manage.py shell -c "from game.models import Player; p=Player.objects.get(user__username='qa-b017-ana'); p.perks=[*(p.perks or []),'replay_fast']; p.save()"` e repetir: **Ir para o resultado** libera na hora.
7. Repetir na Ranked e em tela estreita.
