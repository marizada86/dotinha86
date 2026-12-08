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
