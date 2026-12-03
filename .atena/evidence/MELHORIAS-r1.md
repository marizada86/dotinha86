# MELHORIAS-r1 · PLAN-DOTA86-032 B-004, Melhorias de Lote (2026-12-02)

Spec: SPEC-DOTA86-027. Local; commit autorizado ("Sim, tranque e commite"); não está no pacote `ed771a973d31`. Sem migração nem dependência nova.

## Entregue
Bancada de reparo, Prensa, Triagem, Fornalha e Treino em grupo (novo, `combat/train-batch`). Com Mãos extras, 6 de 21.
Travas na API e nos botões; Bancada, Manual, Guia e fixture do Manual atualizados.

## Verificado
| Verificação | Resultado |
|---|---|
| API | 370 OK (1 pulado), com teste de cada trava e do treino em grupo |
| Motor | 199 OK |
| `npm run test:*` (11) | OK (o do Guia depois de encurtar um texto) |
| `vite build` | OK |
| Navegador 1440×900, conta `atena_b4` (apagável) | travas com motivo; compra e Reparar tudo cobram certo (3.000 → 2.662); treino em grupo treina os 5 |
| 375×812, cinco abas da Oficina | sem transbordo lateral |
| Coleção | "Selecionar as repetidas" desligado sem a Triagem |

## Não coberto
Prensa, Fornalha e Triagem liberadas na tela (só por teste da API); `ui_checks`, `guide_shots`, leitor de tela, celular real;
custos sem simulação; revisão do dono.

## Ficou fora
"Forjar vários" da Fornalha (a Forja não tem ação em lote). O reparo do deck (Início e Decks), antes fora, foi trancado com a
Bancada de reparo por decisão do dono.

## Antes de publicar
Contas de teste: `manage.py grant_perk <id> <contas>` para cada Melhoria nova. Nota de patch (rascunho): "Reparar tudo,
Fundir em lote, Forja grátis no reparo, Queimar sugeridas e Selecionar as repetidas agora são Melhorias da Bancada. Novo:
Treino em grupo. O que você já fez à mão conta para liberar."
