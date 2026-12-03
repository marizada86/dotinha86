# OFICINA-CONQ-r2 — PLAN-DOTA86-031, lote B-002 (nova Oficina) e topo em 360 px

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), Edge sem janela via Playwright, contas de dev novas
(`atena_b002*`, apagáveis). Aprovação: por plano; o dono mandou começar pelo B-002, com o conserto do topo junto.
Havia outra sessão (PLAN-DOTA86-032, menu) gravando no mesmo checkout durante a verificação.

## Entregue

- `CombatShop.jsx` dividido em `web/src/pages/workshop/` (linha comum, cinco abas, regras em `plan.js`).
- Abertura na primeira aba com algo a fazer (Reparo de item de deck, Fusão pagável, Forja livre, Treino); contadores só
  do que pede ação.
- Linha única: arte, nome, raridade e selo "no deck · Pos N", estado, uma ação principal, "Mais". Deck primeiro; Reparo e
  Forja separam "Dos seus decks" e "Resto da coleção" (recolhido quando há o que fazer nos decks).
- Forja: faixa de estado e "Como funciona" recolhido. Reparo: Forja grátis (+N) e Queimar outra carta em "Mais".
  Treino: barra de XP e motivo escrito. Fusão: o ganho (teto, durabilidade ou potencial); as cartas em "Mais".
- Cabeçalho sem saldo repetido, com "Como se ganham Fragmentos" (abre o Manual). Abas em duas linhas até 560 px.
- Guia e Manual ajustados; `npm run test:workshop` novo.
- Topo: alvo do título com 40 px; até 420 px o título sai do topo (segue visível em Conquistas).
- Achado na verificação e corrigido: com um pedido no ar (cerca de 2 s no local) o clique em outro botão era ignorado sem
  sinal; agora os botões da aba mostram que estão esperando.

## Verificado

| Verificação | Resultado |
|---|---|
| Aceitação do §5: Reparo só com ação principal e "Mais" | 2 botões por linha, em 360, 1024 e 1440 px |
| Toda linha de deck marcada | 16 de 16 |
| 5 abas inteiras em 360 px | duas linhas, sem rolagem lateral |
| Gastos com um pedido só (clique duplo) | Reparo, Forja, Fusão, Treino |
| Forja grátis em "Mais", queima de outra carta, lote, "o que couber" | saldo e durabilidade conferidos |
| Link com aba, troca por link, reabrir sem aba | OK |
| Teclado: "Mais" com Enter e Tab para dentro | OK |
| Alvos do Guia visíveis nas quatro abas | OK |
| `ui_checks` combate 360 e 1440 | sem transbordo, alvo pequeno, contraste abaixo da meta ou foco perdido |
| Suíte | motor 199 OK; 11 `npm run test:*` OK; `vite build` OK |

Capturas em `.atena/generated/oficina-b002/` (fora do git). Os testes da API não foram rodados (o lote não muda a API).

## Não coberto

Fusão em lote (a conta de teste tem um par só), Bancada (compra e clique duplo), "Resto da coleção" com itens gastos fora
de deck, fusão de item (o texto de durabilidade), "no deck" em vários decks no navegador (só no teste de regra), aparelho
real, leitor de tela, coleção grande.

## Decisões de execução (o plano não dizia)

- "Deck usado por último" = o editado por último (é o que `/api/decks` informa).
- Fusão: o par é sempre de fora do deck; o selo diz "outra cópia no deck".
- "Lugar reservado para o estado travado" das Melhorias: os botões de lote ficam num bloco próprio; nada visível a mais.

## Fora do escopo (não corrigido)

De 412 a 1024 px o topo quebra em duas ou três linhas mesmo sem título (contadores do dia e saldo).

## Pendente

Dono ver a tela; playtest; B-004. Sem commit.
