# LOJA-B001 — abertura em três faixas (PLAN-DOTA86-028, SPEC-DOTA86-021)

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), Edge sem janela via Playwright. Contas de teste novas
`atena_b001_*`, `atena_g001_*`, `atena_fx_*` e `atena_fy_*` (apagáveis).

## Entregue
- `web/src/OpeningOverlay.jsx`: título e ✕ no topo, cartas no meio (só o meio rola), barra de ação no pé; um só botão
  principal (Pular → Próximo baú → Continuar); guarda de 400 ms; tecla segurada ignorada; `Esc` e clique fora não saltam
  para o resumo.
- `web/src/opening.css`: faixas, barra, avisos no alto durante a abertura, abertura acima da folha do Guia no celular.
- `web/src/pages/Shop.jsx`: aviso "As cartas já estão na sua Coleção" ao fechar com carta por revelar.

## Medido
| Critério | Resultado |
|---|---|
| L2 botão no mesmo lugar | 1440 × 900: (600, 828) 240 × 44 em todos os estados; 390 × 844: (20, 780) 350 × 44. Pacote inicial, fila de 4 e avulso, com e sem movimento reduzido |
| L3 clique duplo | dois cliques em "Pular" param no baú aberto; dois em "Próximo baú" avançam um só (movimento reduzido) |
| Teclado | foco no botão principal ao abrir; `Esc` pula o baú atual e não faz nada entre baús; Enter segurado avança uma vez |
| ✕ | fecha; com carta por revelar mostra o aviso (visto a 390 px) |
| Tutorial "Abrir o pacote inicial" | 390 e 360 px: o balão não cobre o botão |
| `npm run test:*` (8, no host) | todos OK |
| `vite build` | OK |

Capturas e medidas em `.atena/generated/loja-b001/` (fora do git).

## Achado e corrigido durante a verificação
No celular, o aviso de conquista ficava sobre o botão principal e segurava o clique. Os avisos agora sobem durante a
abertura.

## Limites e pendências
- **Tutorial a 1440 px:** no passo "As cartas viram uma a uma" o balão cobre o botão. O passo é só de leitura (o tutorial já
  bloqueia o clique) e some em "Próximo".
- **Tutorial no celular:** durante o tutorial o botão fica mais alto (acima do balão) e volta ao pé quando ele fecha.
- **Quadrado de luz sobre o baú:** em parte das capturas o efeito aparece como um quadrado da cor da raridade. Aconteceu
  também com os estilos antigos; `ChestOpening.jsx` não mudou neste lote. Não confirmado em navegador com tela.
- O "sem 500" não foi garantido: outra sessão editava o motor e a API reiniciava durante parte das medidas
  (`ECONNREFUSED` no proxy do Vite); as medidas afetadas foram repetidas.
- A 1440 px, o ✕ com carta por revelar e o aviso não foram medidos com movimento ligado (foram a 390 px).
- `tools/ui_checks.py` e `guide_shots.py` não foram rodados (âncoras `loja.opening*` mantidas).
- A bíblia visual ainda não descreve a barra de ação: entra com os componentes do B-002.
- Falta o julgamento do dono (L7).

## Git
Esta conversa **não fez commit**. Outra sessão commitou o lote em andamento (`69c7ea8`). Depois disso só mudaram o rótulo
de acessibilidade da faixa das cartas (`OpeningOverlay.jsx`), este registro e o estado do plano.
