# MELHORIAS-MARIZETE-r2 — SPEC-DOTA86-051, B-002 (tela e textos), 2026-12-03

Aprovação do dono: "Sim, B-002". Commit, pacote e publicação não autorizados.

## Entregue
Botão "Liberar · 1 Marizete" na Bancada (`PaidPerk.jsx`), confirmação com preço e saldo, acompanhamento da entrega,
renovação de sessão com volta à Bancada, mensagens, Manual, texto da tela Dotinha+ e nota de patch 2026-12-03.8.

## Testes
- 12 `test:*` OK (o do Manual reprovou "1" escrito à mão; trocado por "um"). Build do Vite OK.
- `game.test_patch_notes`: 6 OK.

## Navegador (ambiente descartável, conta de teste local)
- Carteira, orçamento, entrega e `marizetes` **simulados no navegador**; a API de compra é coberta pelo r1.
- 1440 px: botão ao lado do caminho por Fragmentos; confirmação "Pagar 1 Marizete" com saldo; depois, "Liberada".
- 390 px: sem rolagem horizontal; botões com 40 px.

## Não verificado
Carteira e Central reais; na tela, saldo insuficiente, sessão vencida, estorno e entrega demorada; teclado.

## Para publicar
A nota de patch anuncia a compra: publicar só junto com a Central (B-003) e ligar a chave na mesma janela.
