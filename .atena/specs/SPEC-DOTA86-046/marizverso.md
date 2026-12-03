# Dotinha86 · Passagem para o Marizverso

03/12/2026 · B-004 do PLAN-DOTA86-036 r3 · Preparado para a equipe que mantém a Central e o Discord.

| Frente | Situação conferida | Entrega e aceite |
| --- | --- | --- |
| Nome **Dotinha+** | O jogo usa o novo nome. A cópia local da Central tem os IDs e os preços dos três planos definidos em `apps/central/domain/dota86-wallet-lab.mjs`. | A Central atualiza o rótulo público no catálogo, na carteira e nas mensagens atuais. Verificar os mesmos IDs `dota86_vip`, `dota86_vip_3m` e `dota86_vip_6m` a 5, 15 e 30 Marizetes. |
| Carteira e Melhorias | Contrato local revisado. Estado de ativação da Central e disponibilidade dos produtos de Melhorias precisam de confirmação. | Jogo e Central ensaiam autenticação, orçamento, repetição idempotente, entrega e cancelamento em homologação. Validar cada produto de Melhoria e Bancada completa antes de exibi-lo para compra. [Contrato](../../evidence/CONTRATO-CARTEIRA-r1.md) · [Pedido de homologação](../../vault/drafts/PEDIDO-para-conversa-do-site-carteira-marizetes-dota86-dev.md) |
| Avisos do Fundador | O jogo tem uma API interna para avisos de pagamento. A configuração e a fila na Central ainda exigem conferência, inclusive a data configurada de 02/01/2027. | A Central lista pendências para administradores autorizados, mantendo o token no servidor. Conferir um aviso sintético de ponta a ponta e o tratamento de conta playtester. [Pedido do Fundador](../../vault/drafts/PEDIDO-para-conversa-do-site-avisos-fundador.md) |
| Métricas de Ranked | O MMR aguarda cinco defesas ativas. As faixas atuais são da pontuação antiga. | A Central combina a transição das faixas e mantém o contrato da pontuação vigente até ativar o MMR. Validar a ingestão da versão atual e da futura antes de publicar a mudança. [Faixas do MMR](../../vault/drafts/PEDIDO-para-conversa-do-site-faixas-de-mmr-dota86.md) · [Métricas](../../vault/drafts/PEDIDO-para-conversa-do-site-metricas-dota86-dev.md) |
| Discord | A configuração do servidor já usa Dotinha86. A integração de vínculo precisa de confirmação da Central. | Central e responsável pelo servidor conferem o vínculo da conta, a atribuição do cargo Membro e sua remoção ao desvincular. Conferir permissões do bot. [Fluxo e aceite](../../vault/drafts/PEDIDO-para-conversa-do-site-vinculo-discord-dotinha86.md) |

A conferência da outra cópia foi restrita à leitura dos arquivos acima. O acesso Git dessa cópia foi negado e o estado publicado continua por verificar. Este documento foi preparado localmente.
