# OFICINA-CONQ-r3 — PLAN-DOTA86-031, lote B-004 (sensação)

Data do projeto: 2026-12-02. Ambiente local, Edge sem janela via Playwright, contas `atena_b004*` (apagáveis; a `e`
recebeu pares de item criados direto no banco local). Aprovação: por plano; o dono mandou começar o B-004.

## Entregue

- Ícones próprios de troféu (desbloqueada) e cadeado (bloqueada) no sprite; raridade do título escrita nas Conquistas.
- Resultado da fusão: janela com a carta nova virando com o brilho da abertura de baú, o ganho de fato e "Continuar";
  vale também para o lote.
- Bíblia visual: r13 (a r12 é da conversa do menu), aprovada pelo dono. Manual ajustado.

## Verificado

| Verificação | Resultado |
|---|---|
| Fusão de pro-player, 1440 e 360 px | carta nova, "Teto de nível 15 → 20", foco em "Continuar", Esc fecha |
| Movimento reduzido | animação com duração 0 s |
| Fusão de item e lote de 4 | janela com as cartas e o ganho de cada uma |
| Defeito achado e corrigido | a foto carregava antes de a janela abrir e saía enquadrada na camisa |
| `ui_checks` Conquistas e Oficina, 360 e 1440 | sem transbordo, alvo pequeno ou contraste abaixo da meta |
| `test:workshop`, `guide`, `manual`, `achievements`; `vite build` | OK |

O texto "segue N" (durabilidade que não mudou) foi ajustado depois dos testes de tela. Capturas em
`.atena/generated/oficina-b004/` (fora do git).

## Não coberto

Brilho de Épica e Lendária olhado quadro a quadro, resultado Lendário, o passo de fusão do Guia com a janela aberta,
aparelho real, leitor de tela.

## Pendente

O dono **aprovou os ícones e o momento da fusão** em 2026-12-02 ("Sim, aprovados"); com isso a r13 da bíblia visual está
aprovada. Falta o playtest. Aprovar o visual não autoriza commit nem publicação.
