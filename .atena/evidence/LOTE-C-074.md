# PLAN-DOTA86-074 · Lote C (Loja) · 2026-12-08

Spec: `specs/SPEC-DOTA86-074/spec-lote-c.md`. Autorização: "Sim, abrir o lote C".
Estado: **aceito pelo dono no playtest (2026-12-08: "aprovado")**, commit local autorizado ("autorizado"), sem merge, push ou publicação.

## A D4 mudou (2026-12-08)

Repassado pela sessão "Plano de melhorias do jogo", com as palavras do dono:

1. "Sim, liberar e subir": quem não é adversário em nenhuma etapa da Carreira pode ser comprado avulso.
2. "Atualize a regra: É necessário ganhar do pro-player e do time para liberar ele no avulso": substitui a D4 ("jogou
   contra, vencendo ou não"). Derrota não libera.

## Feito

| # | Entrega | Onde |
|---|---|---|
| C1 | Loja em fileiras: pacote inicial (5 baús, aberto/fechado), grátis · Dotinha86 · missão, 4 temáticos, Escolher uma carta; Chances no mouse; Sorte acumulada numa faixa | `Shop.jsx`, `shop.css` |
| C2 | Avulso de pro-player e time da Carreira só depois de vencer; os de fora da Carreira, livres; servidor recusa o resto; `single_allowed` no `/api/me` | `services.py` `single_allowed`, `beaten_cards`, `views.py` |
| C2 | A lista de Pro e Time explica quem aparece nela | `Shop.jsx` |
| C3 | D3: nada pendente (abaixo) | |
| | Manual, Guia, nota `2026-12-08.8` | `manual.js`, `tasks.js`, `anchors.js`, `data/patch_notes.json` |

Sem migração e sem dependência nova. Motor sem alteração.

## D3 (garantia no Baú de Itens)

Corrigida no lote A (`_pity` com `item_only`). Conferido agora no código: só o Baú de Itens e o baú comum trazem item;
os outros três temáticos não têm item no sorteio, então a troca da carta garantida não os alcança. Preço (80), cartas
(5) e limite diário compartilhado batem com o Manual. O Baú de Itens sorteia só itens completos.

## Regra de liberação (confirmar no playtest)

- **Vitórias antigas de contas existentes contam:** cursores do Pro Net por região, das trilhas e da escada antiga.
- Não contam: derrota, partida casual (playtester), Competitivo e o Pro Net **dispensado** a contas antigas. Antes
  deste lote essas contas tinham esses pros liberados; agora precisam vencer.
- Conta antiga que vence um desafio dispensado: anotado em `career_progress.pro_net_won`. Vitória dessas anterior a
  este lote não guardou a região e não conta.
- **113 pro-players e 12 times** fora da Carreira são vendidos desde a conta nova, entre eles os times campeões do TI
  (`navi_ti1`, `ig_ti2`, `alliance_ti3`, `eg_ti5`, `liquid_ti7`, `og_ti8`, `spirit_ti10`, `tundra_ti11`,
  `liquid_ti13`), pelo preço normal do avulso. Se a Carreira ganhar um adversário com um deles, ele passa a pedir vitória.
- `pve.career_pros` / `pve.locked_singles` **não servem**: só olham a escada antiga de 25 etapas (não o Pro Net nem as
  trilhas) e não tratam times. Ficaram sem uso no app; mantidos com os testes deles.
- Quantidade dos baús por "− n +" no lugar dos botões 1 a 8; nos temáticos, uma quantidade para os quatro.

## Verificação

- API (`docker compose -p lotec074`, `DOTA86_FOUNDER_ON=` vazio): suíte completa 737 testes, OK (1 pulado), já com a regra nova.
- `test_single_beaten.py` (novo); 3 testes da regra anterior ao lote removidos.
- Motor: 313 OK. Web: os 22 `test:*` e o build OK.
- Tela local, antes da mudança da D4 (o layout não mudou depois): 1366×650 sem rolagem (conta nova, com o pacote
  inicial); 1920×950 sem rolagem (2/5 abertos); 375×812 sem rolagem lateral; Chances no mouse; abertura dos 5 baús e
  a fileira some; confirmação do temático de posição.
- Tela local, com a regra nova: conta nova com 113 pros e 12 times na lista; vitória no primeiro desafio do Pro Net
  levou os pros a 118. A derrota não liberar está coberta por teste.
- Não conferido: faixa do Fundador na Loja (pode criar rolagem), baús de missão disponíveis, limite diário esgotado,
  conta Dotinha+, toque real, tour do Guia na Loja.

## Roteiro de playtest (PC e celular)

1. Conta nova > Loja: os 5 baús grandes aparecem? "Abrir o baú 1" e "Abrir os restantes"; depois do 5º a fileira some.
2. Passe o mouse em "Chances" de um baú comum e de um temático.
3. Baú Dotinha86: mude a quantidade com − e +; os temáticos usam uma quantidade só. Está claro?
4. Escolher uma carta > Time e > Pro na conta nova: só quem não joga na Carreira (12 times, 113 pros). A frase no topo
   da lista explica? Herói e Item como antes.
5. Perca um desafio da Carreira: nada muda na lista.
6. Vença um desafio: os pros daquele adversário passam a aparecer.
7. Vença um time do Campeonato Regional: o time e os pros dele aparecem.
8. No computador, a tela cabe sem rolar? No celular, nada corta nas laterais?

Esperado de volta: passou / o que ajustar.

## Ambiente local

Projeto Docker próprio `lotec074`, usado no playtest e removido com `down -v` depois do aceite.

## Pacote de publicação (2026-12-08)

- Autorização: "Sim, preparar o pacote".
- Branch local `publicacao/074-lote-c`: `e67083a` (no ar) + `31ff563` (cherry-pick de `2e7d7d8`, com a nota
  `2026-12-08.8`). Sem o PLAN-DOTA86-075.
- Na cópia: motor 269 OK; API 731 OK (1 pulado); web `test:*` (22) e build OK.
- `Dota86-31ff563ff6d3.tar` sha256 `74f1f841df37e7e5bed7d57f160ac004aaf2e21a7d2183e3c57c75455a570c70`; 632 arquivos,
  arte igual (`22cb4dca...`); sem migração, Docker ou dependência nova. Sem push.
- Publicação: pendente.
