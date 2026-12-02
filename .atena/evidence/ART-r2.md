# ART-r2 · Abertura em sobreposição, fila de baús e arte nas telas (PLAN-DOTA86-022 A3 e U2)

Data: 2026-12-02. Aprovação do dono: "Sim, seguir A3 + U2". Continuação do [ART-r1](ART-r1.md). **Nada commitado.**

## O que mudou

| Item | Entrega | Arquivos |
|---|---|---|
| U2 | **Abertura em sobreposição** sobre o Altar (tela cheia, `role="dialog"`, foco preso, Esc e clique fora = pular, devolve o foco, trava a rolagem do fundo). Resolve o achado "a abertura acontece abaixo da dobra" | `web/src/OpeningOverlay.jsx`, `opening.css` |
| U2 | **Fila baú a baú** ("Abrir os 5", "Abrir 2 baús grátis"): um baú por vez, "Próximo baú · 2 de 5", "Ver resumo", "Pular" (baú atual) e "Pular tudo"; no fim, resumo com todas as cartas ordenadas por raridade e botão "Continuar" fixo no rodapé. Antes, as 35 cartas apareciam de uma vez | idem |
| U2 | Esc em baú que não é o último vai ao resumo (nunca perde carta: os baús já foram abertos no servidor); só o resumo ou o último baú fecham | idem |
| A3 | `Shop.jsx` usa a sobreposição; carta avulsa abre sem baú; ilustração (baú fechado ou estojo) no canto dos cartões Pacote inicial, Baús, Baús temáticos e Carta avulsa | `web/src/pages/Shop.jsx` |
| A3 | Oficina: cristal ao lado do título | `pages/CombatShop.jsx` |
| A3 | Login: cenário Entrada atrás do cartão (carrega só nessa tela) | `main.jsx`, `own-art.css` |
| ajuste | `ChestOpening` ganhou `still` (pular mostra o baú já aberto) | `ChestOpening.jsx` |
| ajuste | `tools/ui_checks.py` fecha a sobreposição ("Continuar") no pacote inicial e aceita o novo título da abertura | `tools/ui_checks.py` |

**Correção de passagem**: o "+N itens forjáveis" do resumo era calculado com a lista de itens descobertos **recarregada ao fim da abertura**, o que podia zerar a contagem. Agora usa o retrato de antes da abertura.

## Conferências

- Navegador (contas de teste, dev): baú 1 de 4 com a luz tingida pela raridade; fila com os passos "Baú 1…4"; "Próximo baú" começa a sequência (entreaberto aos ~350 ms, aberto e primeira carta aos ~750 ms); Pular mostra as 7 cartas na hora; Esc no baú 2 de 4 vai ao resumo de 28 cartas; "Continuar" fecha, solta a trava de rolagem e devolve o foco.
- **Movimento reduzido** (simulado trocando `matchMedia`): as 7 cartas aparecem direto, sem atlas de luz.
- Tutorial real (conta nova, "Abrir o pacote inicial"): os 5 passos funcionam com a sobreposição; o balão do Guia fica por cima dela.
- `tools/ui_checks.py --actions` (movimento reduzido, 1440 e 390 px): pacote inicial (5 baús) e abertura de baú **ok nas duas larguras, contraste 0 abaixo da meta** nas telas medidas (Loja e Oficina). Numa rodada o "salvar deck" a 390 falhou (conta de teste com sorteio sem deck completo para "Preencher"); numa segunda rodada passou: é variação do sorteio, não da abertura.
- `test:guide` (84 marcas), `test:manual`, `vite build` e `art_own_manifest.py --check` OK.

## Limites e pendências

- O **balão do tutorial cobre o resumo** da abertura no passo "As cartas viram uma a uma". Funciona, mas vale mover o balão ou o texto na próxima rodada de Guia.
- **Moeda ainda não entrou** em nenhuma tela (não há lugar natural no resumo; fica para quando a Q2 da moeda for fechada). Cristal só no título da Oficina.
- **Pacote rasgando (Q3)** e **verso da carta (A4)** não foram feitos: o leque ainda usa o verso em CSS (listras + "86").
- Fechar a sobreposição quando o botão de origem some (pacote inicial acabou): o foco cai no corpo da página.
- Não medi ≤ 3 clarões por segundo com o atlas em movimento (A5), nem conferi a abertura em tela real de celular (só a Loja a 390 px).
- Outra sessão altera `main.jsx`, a API e `WeeklyNotice.jsx`; minhas trocas em `main.jsx` foram pontuais (import do CSS e a classe do login).
