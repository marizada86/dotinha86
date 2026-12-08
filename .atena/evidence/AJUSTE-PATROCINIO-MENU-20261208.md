# Ajuste: contador do Patrocínio no menu

Data: 2026-12-08. Pedido do dono: "o contador de Patrocínio deveria ficar na frente de Elenco no menu, não lá em cima".

## Mudança
- `web/src/main.jsx` (sai a pílula do topo), `web/src/navMarks.jsx` (`NavSponsorship` ao lado de Elenco),
  `web/src/nav.css`, `web/src/sponsorship.css`, nota `2026-12-08.3` (só com o Patrocínio ligado).

## Verificações
- Build e todos os `test:*` do site OK; testes que leem as notas: 16 OK.
- Na tela, no ensaio local (Patrocínio ligado só no ensaio e cartas de pro dadas à conta de teste):
  "+0,8/dia" na linha de Elenco, com o ponto de janela pronta; o topo não mostra mais o contador.

Commit, push e pacote autorizados ("Sim, autorizo"). Publicação: pendente, pelo dono.

## Pacote (clone limpo, com arte)
- Push `de4cb31..fa4e6f5`. Engine no clone: 269 OK.
- `Dota86-fa4e6f51f24c.tar` sha256 `44d3848c8a2d8f2b62466cc2e59dd2b841b8d940ab267020836a710872744c7b`.
- Arte idêntica à já publicada (sha256 `22cb4dca…`). Sem migração, Docker ou dependência nova.

## Publicação (pelo dono)
- 10:29 UTC: `PASS dota86-dev atualizado: de4cb3189b21 -> fa4e6f51f24c`; sem migração; backup `dota86_dev-20261208T102749Z.dump` conferido (7 contas); sondas públicas ok.
- 10:30 UTC: `PASS sobreposições reaplicadas`; todos os serviços da aplicação em `fa4e6f51f24c`, banco saudável.
- Telas conferidas pelo dono: "Sim, tudo certo".
