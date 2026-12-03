# MELHORIAS-r3 · PLAN-DOTA86-032 B-006, painel e capacidade (2026-12-02)

Spec: SPEC-DOTA86-029. Commit local autorizado ("Sim, commite"). Migração `0026` (aditiva, com preenchimento das vagas). Sem dependência.
Catálogo: 16 Melhorias das 17 ativas; falta `replay_2x` (lote 7). As 4 "em breve" não entraram.

## Verificado
| Verificação | Resultado |
|---|---|
| API | 374 OK (1 pulado): vagas, Montador, reparo automático (desligado, reserva, teto) e trava dos dois endpoints novos |
| Motor | 199 OK |
| `npm run test:*` (11) e `vite build` | OK (o do Manual depois de tirar números escritos à mão) |
| Banco local migrado | `0026` aplicada; nenhuma conta ficou com menos vagas que decks |
| Navegador (conta `atena_b4`, apagável) | painel Pendências; "+ Novo deck" desligado com 1 de 1; Preencher só os itens; selos; reparo automático ligado; 375 px sem transbordo em Início, Decks, Coleção e Bancada |

## Não coberto
Compra de vaga e partida com reparo automático pela tela (só por teste da API; o reparo no PvP não tem teste próprio);
volta da imagem antiga sobre a `0026` (fazer no pacote); `ui_checks`, `guide_shots`, custos sem simulação, revisão do dono.

## Diferente do canon
Sem "Planejar esta Épica", selos no menu, selo "falta no seu deck" e atalhos que executam a ação. "Tarefas do dia em 3 dias"
virou "baú grátis aberto em 3 dias". A escolha dos selos fica no aparelho.

## A observar
A Bancada virou uma lista longa de 16 itens sem agrupamento por família. O Dashboard conta os itens gastos de toda a coleção.
Antes de publicar: `grant_perk` nas contas de teste e nota de patch (conta nova com 1 deck; o resto se compra).
