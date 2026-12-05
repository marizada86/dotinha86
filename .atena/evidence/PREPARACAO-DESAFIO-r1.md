# PREPARACAO-DESAFIO-r1 · 04/12/2026

[Plano aprovado](../specs/SPEC-DOTA86-055/plan.md) e [especificação](../specs/SPEC-DOTA86-055/spec.md). Aprovação por plano registrada na conversa.

| Lote | Resultado |
| --- | --- |
| B-001 | Início, etapas da Carreira e ações do resultado abrem a preparação. A chamada de batalha fica na confirmação. O Guia e o roteiro automatizado `tools/ui_checks.py` apontam para o novo botão. |
| B-002 | Seletor de deck, build em Início/Meio/Fim, ordem por posição, ouro inicial, itens quebrados e itens fora do orçamento. Edição de composição e tática, salvamento explícito e descarte. A previsão usa `POST /api/decks/preview`. |
| B-003 | A Ranked abre o mesmo editor para o oponente selecionado e confirma com o deck escolhido. Bots, playtester e elegibilidade do ranking usam o contrato existente. |

## Conferido

- Build web aprovado em cópia de validação com dependências locais de um `package-lock.json` idêntico. Aviso do Vite sobre tamanho do bundle.
- Checks web de Guia, batalha, cartas, sandbox e conquistas aprovados.
- 53 testes do motor e 9 testes de força aprovados. O conjunto do motor inclui previsão das lojas e ordem de compra.
- Conferidas por renderização React a apresentação inicial das telas Início, Carreira, Ranked e preparação. A preparação seleciona o deck recebido, tem fallback para a primeira opção e expõe a marca do Guia na Carreira.
- Conferidas a reordenação nas duas direções sem mutar a fila original, a sintaxe de `tools/ui_checks.py` e `git diff --check` das alterações de código.

## Pendente

- A API Django e os testes com banco dependem do Docker local. O pipe `dockerDesktopLinuxEngine` estava indisponível.
- O navegador automatizado não concluiu a inicialização. Layout em 360 px e desktop, fluxo interativo, gravação e partida com a API real ainda precisam de conferência.
- Playtest de clareza das fases e da prioridade de compra segue pendente.
