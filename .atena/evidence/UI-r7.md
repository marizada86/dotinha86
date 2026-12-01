---
id: UI-r7
spec: SPEC-DOTA86-009 (fase 7: celular e acessibilidade; fecha o PT5 da SPEC-DOTA86-007)
date: 2026-12-01
status: FEITA (2026-12-01): F1–F9 corrigidas e medidas de novo; U1, U2, U3, U5 e U7 ok
tool: tools/ui_checks.py (Playwright + Edge), contas e2e159567 (só leitura) e ui_r7_a_*/ui_r7_b_* (novas, para os fluxos com ação)
images: .atena/generated/ui-r7/base e ui-r7/acoes (fora do git)
---

# UI-r7: celular e acessibilidade

## Como foi medido

`python tools/ui_checks.py --out .atena/generated/ui-r7/base --user e2e159567 --shots` percorre entrada, inicio,
colecao, loja, combate, decks, pve, partidas, marizetes e biblia em **360, 768 e 1440 px** e mede:

- **transbordo**: página e `<main>` (é ele que rola), e elementos que passam da borda;
- **alvos de toque** < 40 × 40 px (larguras < 768);
- **contraste WCAG** pela cor que o navegador aplica: `color-mix`, opacidade dos ancestrais, fundo herdado e pior
  parada de gradiente. Texto ≥ 4,5:1 (grande ≥ 3:1), ícones ≥ 3:1; controles inativos (`disabled`,
  `aria-disabled`) ficam fora, como manda o WCAG 1.4.3;
- **foco por Tab**: ordem, contorno visível, paradas fora da tela, clicáveis sem papel acessível e interativos
  que o Tab não alcança;
- **gavetas e modal**: abre com Enter, roda 30 Tab e 30 Shift+Tab, fecha com Esc e confere o foco devolvido
  (detalhe da carta, seletor de carta em Decks e na bíblia, modal de confirmação, menu do celular);
- **movimento reduzido**: animações rodando com `prefers-reduced-motion: reduce`.

Com `--actions ui_r7_b` (contas novas) roda também os fluxos que gastam ou criam algo: baú grátis, Preencher +
Salvar deck, Desafiar a 1ª etapa (replay), modo desmontar e o holofote do guia.

Durante a medição corrigi três erros da própria ferramenta. Primeiro, o ícone era medido pelo `fill` do SVG em vez
de `currentColor`. Segundo, o transbordo dentro do `<main>` não aparecia porque ele rola sozinho. Terceiro, o Tab
que sai do `<dialog>` modal para a barra do navegador era contado como fuga.

## Medição de base (antes das correções)

### O que passa
| Verificação | Resultado |
|---|---|
| Transbordo horizontal (U5) | **nenhum** nas 30 combinações página × largura (página e `<main>`) |
| Contorno de foco (U1) | 100% das paradas com contorno `--ouro` 2 px; nenhum clicável sem papel; nada fora do Tab |
| Gavetas e modal (U1) | detalhe da carta, seletor (Decks e bíblia) e modal de confirmação: foco entra no "Fechar"/"Cancelar", fica preso, Esc fecha e o foco volta ao gatilho |
| Contraste de texto (U3) | 0 texto abaixo da meta, exceto o "?" da carta não descoberta (F8) |
| Contraste de ícones (U3) | todos ≥ 3:1 (o mais apertado: `--sombra` sobre pedra-700, 4,45) |
| Estado sem cor (U2) | vitória/derrota com ícone e palavra; etapa do PvE com "vencida/próxima/bloqueada"; durabilidade com engrenagem; carta bloqueada com selo "no deck" ou de Forja |
| Movimento reduzido (U7) | 0 animações em todas as páginas; baú abre já pronto; replay vai direto a "Partida resolvida"; pulso do holofote parado |
| `aria-live` | toasts (`role=status`, polite), resultado do replay, abertura de baú; erros com `role=alert` |
| Console | só os 401 antes do login |

### Achados
| # | Achado | Onde | Critério | Correção proposta (pequena e local) | Arquivo |
|---|---|---|---|---|---|
| F1 | Com o menu do celular **fechado**, os 9 links e o "Sair" continuam no Tab, fora da tela | ≤ 820 px, todas as páginas | U1 | `visibility: hidden` na gaveta fechada (com atraso na transição) | `styles.css` |
| F2 | Com o menu **aberto**: Esc não fecha, o foco fica no botão e o Tab sai para a página escurecida | ≤ 820 px | U1 | foco no 1º link ao abrir, Esc fecha, resto da página `inert`, foco volta ao botão | `main.jsx` (compartilhado) |
| F3 | Alvos de 30–32 px no celular: chips, `button.small` ("tirar", "+ item", "Editar", "Sair"), contadores do dia e selo DOTA86+ no topo, link "ver todas" (20 px). A regra `button { min-height: 40px }` perde para `button.small`/`button.chip` por especificidade | ≤ 820 px | §10 | `min-height: 40px` para esses seletores dentro da mídia do celular | `styles.css` |
| F4 | Coleção em 360 px sai em **1 coluna** de cartas de 336 px: 52 mil px de rolagem (2 colunas de 168 px não cabem em 336) | 360 px | U5 | 2 colunas abaixo de 420 px (`repeat(2, minmax(0, 1fr))`, espaço 8 px) e conferir a carta M com ~160 px | `styles.css` |
| F5 | Chip ligado só muda a cor da borda (pedra-500 → ouro); o `aria-pressed` está certo, o visual não | filtros da Coleção, Partidas, seletor | U2 | marca de "ligado" (glifo de check ou fundo) além da borda | `styles.css` |
| F6 | Etapa selecionada no PvE usa o **mesmo contorno do foco** (`outline` ouro 2 px): não dá para distinguir seleção de foco | `#/pve` | U1/U2 | seleção com borda interna e fundo; o `outline` fica só para o foco | `styles.css` |
| F7 | Topo do celular em 3 linhas (~137 px, 18% da tela de 740 px), sempre visível | ≤ 400 px | U5 (conforto) | **proposta**, não correção: contadores do dia só no Início e no menu abaixo de 400 px | a decidir |
| F8 | "?" da carta não descoberta: `--pedra-600` sobre pedra-900, **1,56:1** | Coleção | U3 | "?" em `--texto-2` (6,9:1) | `styles.css` |
| F9 | Holofote do guia: balão `role=dialog` sem `aria-modal`; o clique fora é bloqueado, mas o **Tab sai do balão** para a página escurecida (e, ≤ 820 px, para o menu escondido) | tutorial (PLAN-010) | U1 | foco preso no balão nos passos de leitura; no passo de ação o Tab alterna entre o alvo e o balão | `web/src/guide/` (outra sessão) |

## Falta
- Correções F1–F6 e F8 (e F7 se aprovada); F9 com o dono do tutorial ou depois do commit dele.
- Repetir a varredura completa depois das correções e do commit do tutorial (o guia inteiro, não só a demonstração).
- Contraste por token: rascunho de r5 da §2.5 em `.atena/vault/drafts/VISUAL-DOTA86-001-r5-contraste.md`.
- Leitor de tela real (NVDA) não foi usado: papéis, rótulos e `aria-live` conferidos pelo DOM.
- Critérios U1–U7 e fechamento do PT5 entram depois das correções.

## Correções e nova medição (2026-12-01, COORD-DOTA86-001 D9–D11)

Comando: `python tools/ui_checks.py --out .atena/generated/ui-r7/final --user e2e159567 --shots --actions ui_r7_d`
(base + ações com conta nova; o passo "pacote inicial" foi incluído porque a conta nova agora nasce sem cartas,
PLAN-DOTA86-012). Alvos conferidos de novo depois do último ajuste: `--checks targets --widths 360` (`final-targets`).

| # | Correção | Arquivo | Medido |
|---|---|---|---|
| F1 | gaveta fechada com `visibility: hidden` (muda depois da transição) | `styles.css` | nada fora da tela no Tab |
| F2 | gaveta abre com foco no 1º link; Esc fecha; topo e `<main>` ficam `inert`; foco volta ao botão do menu | `main.jsx` | `foco_escapou: []`, `fechou_com_esc`, `foco_devolvido` nas 3 larguras |
| F3 | `button.small`, chips, `.day`, `.seal` e `a.small` com 40 px no celular | `styles.css` | **0 alvos < 40 px** nas 10 páginas a 360 px |
| F4 | 2 colunas de carta abaixo de 420 px (Coleção e revelação do baú) | `styles.css` | sem transbordo; captura `final/360-colecao.png` |
| F5 | chip ligado com ✓ e fundo, além da borda | `styles.css` | U2 |
| F6 | etapa selecionada com borda interna e fundo; `outline` só no foco | `styles.css` | seleção ≠ foco |
| F7 | abaixo de 400 px, contadores do dia saem do topo e vão para a gaveta do menu (o Início já os mostra) | `styles.css`, `main.jsx` | topo em 2 linhas (`guide-r2/mobile-99-guia.png`) |
| F8 | "?" da carta não descoberta em `--texto-2` | `styles.css` | 0 textos abaixo da meta |
| F9 | Tab preso no balão do guia; no passo de ação, alterna alvo ↔ balão | `web/src/guide/Guide.jsx` | ações: o Tab percorre só o balão |

Ainda: nenhum transbordo nas 30 combinações; 100% de foco visível; detalhe da carta, seletor, modal e menu
certos; 0 animações com movimento reduzido (baú, replay, holofote); console só com os 401 de antes do login.
Elementos novos desta noite (pacote inicial, baús temáticos, página do Guia, convite) entraram na mesma medição.

Critérios: **U1, U2, U3, U5 e U7 ok** na medição automática. U4 não mudou. U6 é medido no playtest. Leitor de tela
real (NVDA) continua fora do escopo: papéis, rótulos e `aria-live` foram conferidos pelo DOM.
