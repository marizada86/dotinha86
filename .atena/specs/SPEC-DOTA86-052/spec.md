---
id: SPEC-DOTA86-052
title: Pacote Fundador fixado em #/avisos e na página Dotinha+
status: DRAFT (aguarda aprovação do dono)
---

# Situação (leitura de código, 2026-12-03)
- A faixa `FounderBanner` já aparece fixada no quadro de Avisos do Início (SPEC-DOTA86-050) e na Loja.
- Não aparece em `#/avisos` ("Ver todos os avisos") nem na página Dotinha+ e Marizetes.
- Em todos os lugares, só para quem recebe `me.founder.offer`: janela aberta, conta ainda não Fundadora e, no padrão,
  conta playtester (`DOTA86_FOUNDER_AUDIENCE`).

# Escopo
1. `web/src/Notices.jsx`: `NoticesPage` mostra a faixa no topo, com a marca "Fixado"; "Ainda não há aviso" não aparece
   quando houver a faixa.
2. `web/src/pages/Marizetes.jsx`: faixa logo abaixo do título.

Fora: público da oferta, preço, Pix, API, banco, commit, pacote e publicação.

# Aceite
1. Conta que vê a oferta: faixa e "Adquirir" abrindo a janela do Pix em Início, `#/avisos`, Dotinha+ e Loja.
2. Conta sem oferta: nada muda.
3. `npm run test:*`, `vite build` e conferência no navegador em 1440 e 390 px.

Aprovação: por plano. Volta: reverter os dois arquivos.
