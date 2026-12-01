---
id: UI-r1
spec: SPEC-DOTA86-009 (fase 1)
date: 2026-11-30
tool: tools/ui_shots.py + roteiros de interação e de transbordo (Playwright + Microsoft Edge), conta de teste e2e159567
images: .atena/generated/ui-r1 (todas as páginas, 1440 e 390 px), ui-r1-sec (guia por seção), ui-r1-int (menu, modal, seletor, foco). Fora do git.
---

# UI-r1: fundação da bíblia no site inteiro

A parte da carta (tokens, fontes, ícones da carta, moldura, `#/biblia`) entrou antes pela SPEC-DOTA86-010 C2
([CARD-r2](CARD-r2.md)). Esta rodada fecha o resto da fase 1.

## O que entrou

| Peça | Arquivo |
|---|---|
| **Migração completa** para os tokens da bíblia: os nomes antigos (`--accent`, `--panel`…) saíram; nenhum hex fora do `:root` (os translúcidos viraram `color-mix` dos tokens) | `web/src/styles.css` |
| Tipografia: títulos em Cinzel, texto em Barlow, números e rótulos em Barlow Semi Condensed; título de seção com fio e losango em `--brasa` | `styles.css` |
| Botões: primário `--luz`, secundário, fantasma, destrutivo; 36 px (40 px no celular); painel chanfrado | `styles.css` |
| Ícones novos: moeda 86, cristal, baú, trono, espadas, escudo vitória/derrota, coroa +, engrenagem quebrada (durabilidade ≤ 1/3 na carta), alerta, menu, fechar; favicon próprio | `web/src/icons.svg`, `web/public/favicon.svg` |
| Componentes: Moeda, Contador do dia (anel), Abas (setas do teclado), Modal de confirmação (`<dialog>`, Esc, foco em Cancelar), Toast (4 s, pausa com o mouse, ícone, `aria-live`), Estado vazio, Esqueleto, Seletor de carta (gaveta; folha inferior no celular; busca, chips, motivo da sugestão) | `web/src/ui.jsx` |
| **Navegação agrupada** (Jogar · Cartas · Gastar · Conta), Loja/Oficina com o glifo da moeda que gastam; no celular, marca no topo e menu em gaveta que fecha ao navegar | `web/src/main.jsx` |
| **Topo novo**: Pontos e Fragmentos com ícone e dica; contadores do dia com anel; limite DOTA86+ só na dica; selo DOTA86+ à direita (sai o "Seja VIP: +50%" fixo, PLAN-008 §2.10) | `main.jsx` |
| Nomes: **Loja** (Pontos), **Oficina** (Fragmentos), **DOTA86+** em todo texto da interface (Q5), inclusive o rótulo do produto | páginas, `engine/dota86/economy.py` (só o `label`; o id `dota86_vip` não muda) |
| `window.confirm` substituído pelo modal (desmontar na Coleção, reparar deck no Início) | `Collection.jsx`, `Dashboard.jsx` |
| Barra de push: sua base verde à esquerda, adversário vermelho à direita (princípio 3) | `styles.css` |
| Guia vivo `#/biblia`: cores, tipografia, ícones, botões, moedas, contadores, selos, erro, abas, modal, toasts, seletor, vazio, esqueleto + as cartas | `web/src/pages/Bible.jsx` |

## Critérios do PLAN-008

| Critério | Resultado |
|---|---|
| **U1** foco visível e teclado | `:focus-visible` em `--ouro`; abas por setas; modal abre com foco em Cancelar e fecha com Esc; seletor devolve a carta escolhida (roteiro de interação) |
| **U2** nada só por cor | moedas com ícone e nome; derrota/vitória com palavra; durabilidade baixa com engrenagem; raridade com gema e nome |
| **U3** contraste | só tokens já conferidos na §2.5 (fundos novos são mais escuros, o contraste só sobe) |
| **U4** sem código de erro cru | mantido da fase 0 (`ERROR_TEXT`) |
| **U5** sem quebra em 360 / 768 / 1440 | conferido por script em todas as 9 páginas. Achado e corrigido: em 360 px a tabela de Partidas empurrava a página (filho de grade com `min-width: auto`) e a carta L passava 4 px |
| **U7** movimento reduzido | durações zeram; reflexo da Lendária some |
| Console | só os 401 esperados antes do login (o 404 do favicon, N6 da UI-r0, sumiu) |
| Suítes | motor 73 OK, API 69 OK, paridade das cartas 9/9, build OK |

## Observações

- Toast disparado com um modal aberto fica atrás dele (o `<dialog>` ocupa a camada do topo do navegador); aparece
  ao fechar. Aceitável; rever se algum fluxo precisar avisar durante o modal.
- Nos Decks, o deck selecionado usa o estilo de botão primário (dois primários na mesma área). A página é refeita
  na fase 2.
- "Poder efetivo" e "barra" ainda aparecem em algumas telas (§9 pede "Poder" e "por pontos"): ficam para as fases
  2, 3 e 6, que refazem essas telas.
- O seletor de carta está pronto e no guia, mas ainda não é usado nas páginas: entra nos Decks (fase 2), na Loja
  e na Oficina (fase 5).
