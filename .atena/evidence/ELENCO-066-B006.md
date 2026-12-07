# ELENCO-066-B006 — Apresentação do Elenco: botão na carta e janela de evoluir

PLAN-DOTA86-066 §9 (U1–U6), liberado pelo dono em 2026-12-07. **Local, sem commit, sem publicação.**

## Entrega

- Grade de cartas, uma por cópia, com botão **Evoluir** (Rara ou melhor), **Fundir** (Comum com par) ou o motivo.
- Janela `pages/EvolveDialog.jsx` (folha de baixo no celular): nível, XP, treino do dia, Patrocínio da carta, treinar e fundir esta cópia.
- Barra com filtros (Todos, No deck, Dá para treinar, Dá para fundir) e treino do deck (`workshop/Training.jsx` ficou só com ele).
- Patrocínio em uma linha no Elenco (`slim`), com janela e tabela em "Detalhes".
- Seção de fusão do rodapé removida; a fusão em lote continua na Oficina.
- Guia (`elenco.card-action`), Manual e nota de patch `2026-12-07.3` atualizados.

## Corrigido durante a verificação

- O aviso de treino ficava atrás da janela: o "+X XP" agora aparece dentro dela.
- Depois de fundir pela janela, o foco ia para o começo da página: agora vai para o botão da carta nova.
- O painel de Patrocínio não recarregava quando a renda mudava (fusão): recarrega.
- Botões de treino da janela alinhados em três colunas (uma no celular).

## Verificação

- `test:guide` (88 marcas, 0 pendentes), `test:workshop` (com 4 checagens novas do Elenco), `test:manual`, `test:collection`, `test:achievements` OK; `vite build` compila.
- Navegador local, conta de teste `atena_patro`:
  - 1024×768: 4 cartas inteiras sem rolar.
  - Teclado: Enter abre a janela, Esc fecha, foco volta ao botão.
  - Treino pela janela atualiza nível, XP e Fragmentos.
  - Fusão pela janela: aviso "fica com 100 XP; perde 50 XP", carta nova com o maior XP, foco no botão dela.
  - 375 px: janela como folha de baixo, sem rolagem horizontal.

## Limites

- O treino do deck (`GroupTraining`) não foi exercitado no navegador: a conta de teste não tem deck. O código dele não mudou, só o lugar.
- "Mostrar como" do Guia não foi percorrido no navegador; só `test:guide`.
- Botão **Fundir** em Comum com par não foi visto no navegador (a conta não tem par de Comum).
- Fusão e treino foram acionados por script na página, não por clique ou toque real; teclado real só em abrir e fechar.
- Celular real não testado.
- Para testar, criei 2 cópias extras de pro-player no banco local da conta de teste (consumidas nas fusões).
- Suíte da API não rodou neste lote: nenhuma mudança de servidor.

## Ajuste do dono (2026-12-07): carta clicável no lugar do botão

Pedido: "o botão evoluir embaixo ficou muito feio. Coloque para o jogador clicar na carta, ela abre e depois clicar em evoluir". Substitui U2 e o "botão na carta" descrito acima.

- Sem botão sob as cartas; a carta é o alvo (com a dica "Toque numa carta para abrir.").
- A janela abre com a carta grande, o Patrocínio dela e o botão **Evoluir**; só então aparecem treino e fusão. Comum sem par mostra o motivo no lugar do botão.
- Guia (`elenco.card`), Manual e nota de patch ajustados.
- `test:guide`, `test:manual`, `test:workshop`, `test:cards` OK; build compila.
- Navegador: Enter abre a carta, Evoluir foca a primeira opção, Esc volta o foco à carta; a 375 px a carta e o botão cabem sem rolar.
- Não repetido depois do ajuste: treino e fusão com gasto (o código das duas ações não mudou), foco depois de fundir, Comum sem par.

## Ajuste do dono (2026-12-07): dentro da carta

Pedido: "coloque o botão de evoluir e a informação do patrocínio dentro da carta". Na carta aberta, o Patrocínio e o botão Evoluir agora ficam dentro da moldura. `test:guide`, `test:cards` e build OK; conferido a 1024×768 e 375 px.

## Aceite do dono (2026-12-07)

"Sim, ficou bom", sobre a carta aberta com o Patrocínio e o botão Evoluir dentro dela. O aceite é da apresentação; não autoriza commit, publicação nem aceita o texto da nota de patch.

## Nota de patch

Texto `2026-12-07.3` aprovado pelo dono em 2026-12-07 ("Sim, preparar lista", respondendo a "Aprova o texto da nota e preparo a lista?").
