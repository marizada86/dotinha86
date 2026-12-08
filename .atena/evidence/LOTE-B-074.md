# PLAN-DOTA86-074 · Lote B (menu e Início) · 2026-12-08

Spec: `specs/SPEC-DOTA86-074/spec-lote-b.md`. Autorização: "Sim, abrir o lote B".
Estado: **aprovado pelo dono com um ajuste** (2026-12-08: "Troque o botão 'Hoje' para 'Agora' / o resto está aprovado"),
ajuste feito. Commit local autorizado em 2026-12-08 ("Pode commitar"), sem push e sem publicação.
Branch: `claude/lote-b-menu-inicio-877fa9` (a partir de `769428b`).

## Feito

| # | Entrega | Onde |
|---|---|---|
| B1 | Menu com 10 itens; telas agrupadas viram abas; rotas antigas continuam abrindo | `main.jsx`, `sections.js`, `nav.css` |
| B1 | "Ranked" vira "Competitivo"; "Loja VIP" vira a aba "Diamantes" | telas, Guia, Manual, conquistas, mensagens do servidor |
| B2 | Botão "Agora" no topo, com o número de linhas por fazer, no lugar de "Baú grátis" | `Today.jsx`, `today.js`, `today.css` |
| B2 | Melhoria Dashboard fora da venda; Monitor de cartas passa a pedir 3 dias de baú grátis | `perks.py`, `services.py` |
| B3 | Início novo: um próximo passo, Agora, Sua trilha, decks em uma linha, Novidades recolhidas | `Dashboard.jsx`, `home.css`, `MissionPanel.jsx` |
| | Guia e Manual atualizados | `guide/` |
| | Teste novo `test:menu` (rotas, apelidos, abas, lista Agora) | `scripts/check_menu.mjs` |

`Pending.jsx` foi apagado (a lista Agora o substitui). Sem migração e sem dependência nova.

## Interpretações a confirmar no playtest

- O número do "Agora" conta linhas, não unidades (10 partidas contam 1).
- Pares para fundir e baús para comprar aparecem na lista, mas não contam no número.
- O resgate do Patrocínio em um clique saiu do Início; a linha leva ao Elenco.
- O cartão "Próximo passo do guia" saiu do Início; o convite do primeiro acesso é um link no próximo passo.
- O menu diz "Carreira"; o título da tela continua "Modo Carreira".
- Em celular estreito (até 420 px), Guia e Relógio ficam só com o ícone e a coroa da Dotinha+ sai do topo (segue na
  Loja), para o topo caber em uma linha.

## Ajuste depois do playtest

"Hoje" virou "Agora" no botão, no título da lista do Início, no Guia, no Manual e na descrição do Quick abrir.
Nomes internos (`today.js`, `topo.hoje`) não mudaram. Depois do ajuste: os 22 `test:*`, o build, o motor (298) e
`game.test_perks` (13) passaram; a suíte completa da API (733) é anterior ao ajuste, que no servidor só mudou um texto.
Tela: topo em uma linha em 375×812 (também com saldos de 5 dígitos) e Início sem rolagem em 1366×650.

## Decisão em aberto

Devolver o que foi pago pelo Dashboard. Não foi feito (exigiria migração). Recomendação: não devolver, porque as
contas de teste serão zeradas na estreia.

## Verificação

- API: 733 testes, OK (1 pulado).
- Motor: 298 testes passaram.
- Web: os 22 `test:*` e o build passaram (rodados depois da última mudança).
- Tela local, conta nova `atena_loteb`:
  - 1366×650: Início sem rolagem (conta nova, sem região e com desafio pronto); "Agora" abre ao passar o mouse.
  - 28 rotas abertas sem erro de JavaScript.
  - Guia: o roteiro da Arena passa por Comunidade > aba Conquistas.
  - Celular emulado 375×812: topo em uma linha, "Agora" abre ao clicar, menu, abas (Comunidade quebra em duas
    linhas), Sua trilha e Novidades, sem rolagem para os lados.

Não conferido em tela: abas "Desafio apostado" e "Diamantes" com as funções ligadas (só o `test:menu`), Comunidade
desligada, aparelho de toque real, gaveta do Guia aberta em 1366×650.

## Roteiro de playtest

No computador, a versão local desta branch está em `http://loteb.localhost:5191/` (banco próprio, entrar só com um
nome de usuário). No celular, só depois de publicar no `dota86-dev`, o que exige commit e publicação autorizados.

Para desligar o ambiente local depois: parar o preview, `docker rm -f dota86lotebui-api`,
`docker compose -f docker-compose.yml -p dota86lotebui down -v`, e apagar os arquivos temporários
`web/vite.loteb.config.js` e `.claude/launch.json` (não entram em commit).

Computador:

1. Menu: são 10 itens? Você acha Roleta, Dotinha+, Leilão, Conquistas, Pedir personagem e Log sem procurar muito?
2. Passe o mouse em "Agora": a lista abre sem clicar? Cada linha leva à tela certa?
3. Faça uma ação (abrir o baú grátis, girar a Roleta): o número do "Agora" acompanha?
4. Início: o próximo passo é o que você faria agora? Cabe sem rolagem?
5. Competitivo: abas Ranqueado e Histórico. Mercado: Trocas e Leilão.
6. Abra o Guia e faça um roteiro que passe por uma aba (Conquistas ou Pedir personagem).

Celular:

7. Topo em uma linha; "Agora" abre no toque e fecha ao tocar fora.
8. Menu lateral e abas: dá para tocar sem errar?
9. Início até o fim: Agora, Sua trilha, Novidades.

## Rascunho da nota de atualização

Entra em `data/patch_notes.json` só na publicação, com autorização.

- novidade: O botão Agora, no topo, reúne o que há para fazer no dia. É livre para todos.
- ajuste: O menu ficou com 10 itens; as telas parecidas viraram abas.
- ajuste: O Início mostra um próximo passo, a lista de hoje e a sua trilha.
- ajuste: Ranked agora se chama Competitivo, e a Loja VIP é a aba Diamantes.
- ajuste: A Melhoria Dashboard saiu da venda; Monitor de cartas passa a pedir 3 dias de baú grátis.
