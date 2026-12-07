# B-012 · Loja VIP

Implementação local do PLAN-DOTA86-060 r5. QA em PostgreSQL concluído. O playtest confirmou equipagem, Dotinha+ e débito. O usuário aprovou o lote após a versão corrigida ficar disponível.

## Entregas

- Loja VIP com Dotinha+ por 3, 9 e 18 Diamantes, para 30, 90 e 180 dias. Cada compra estende a data vigente. O recibo do checkout usa uma referência idempotente. Débito e entrega ficam na mesma transação.
- Melhorias elegíveis por 1 Diamante. Reparo inclui Bancada de reparo, Fornalha, Triagem, Quick reparar e Reparo automático. Fusão inclui Prensa e Quick fundir. Treino inclui Treino em grupo. A Bancada mantém o caminho de conquistas e Fragmentos. As compras de outras melhorias seguem o fluxo anterior. A compra da Melhoria do Baú pertence ao B-016.
- Primeira skin do catálogo, **Brasa** para Axe, por 1 Diamante como preço inicial de teste. A skin usa acabamento visual próprio, com comparação, compra, equipagem na Coleção e restauração da arte padrão. A posse é da conta e da identidade-base da carta. Não altera os dados das cópias, a raridade, as regras de combate, o inventário usado no Mercado ou os replays.
- Menu, saldo em Diamantes, tela Dotinha+ e Manual atualizados. O checkout mostra a diferença quando falta saldo. A conversão em Marizetes segue indisponível até a Central comprovar a origem do débito e seu comportamento no reset semanal.

## Migração dos pagamentos

A chave `DOTA86_VIP_SHOP_ENABLED` vem desligada e requer a migração `0049_vip_shop` antes de ser ativada. A ativação deve abranger todos os processos que recebem pedidos da API para suspender novas intenções em Marizetes dos produtos migrados. Os produtos em migração são os três planos de Dotinha+ e as melhorias listadas acima. A Loja comum, os benefícios pagos anteriores, as datas de validade e os desbloqueios por jogo continuam disponíveis.

Cotações antigas registradas e ainda válidas podem ser confirmadas pela tela Dotinha+. Operações confirmando ou pendentes de entrega bloqueiam a cobrança em Diamantes para o mesmo benefício na mesma conta, incluindo todos os prazos de Dotinha+. Antes de liberar a compra, a entrega precisa estar concluída, estornada ou efetivamente encerrada. Em caso de confirmação sem resposta, reconciliar pela Central antes de liberar manualmente a conta. O perfil de QA exige `DOTA86_VIP_SHOP_SANDBOX=1` e ambiente local, com banco isolado e carteira sintética.

## Evidências

- SQLite executou 77 dos 82 testes descobertos. Os cinco restantes exigem PostgreSQL, incluindo a compra concorrente da skin. A cobertura inclui migração das cotações, extensão da assinatura, débito idempotente, saldo separado, entrega atômica e regressão de Mercado e conta. A checagem do Django confirmou que os modelos correspondem às migrações.
- Build do frontend e checagens do Manual, Oficina, Coleção, conta e Guia passaram.
- O Compose isolado passou na verificação de configuração. O terminal recebeu `permission denied` do Docker antes de subir o banco. O navegador integrado não conseguiu abrir a prévia local.
- A primeira execução em PostgreSQL, feita pelo usuário, rodou 82 testes e registrou uma falha e um erro em `BundleTests`. O runner herdava as flags do playtest e ativava a migração também nos cenários que verificam o catálogo e a compra em Marizetes. Reproduzimos os dois resultados em SQLite. O runner agora desativa a Loja VIP no container da suíte. Os testes novos ativam o recurso explicitamente, e o perfil visual continua com a Loja VIP e o saldo de teste ativos.
- Na reexecução corrigida pelo usuário, os 82 testes passaram em 15,953 segundos, incluindo a compra concorrente da skin. A saída registrou `PASS_B012_VIP_POSTGRES_QA`. O build web terminou, os três contêineres ficaram saudáveis, e a preparação da conta de teste registrou `PASS_B012_VIP_VISUAL_SEED` e `PASS_B012_VIP_VISUAL_READY` na porta 5187.
- No playtest, o usuário confirmou que Brasa alterou a carta equipada, que a oferta de Dotinha+ apareceu corretamente e que a compra reduziu o saldo. O usuário apontou estranheza no fluxo da skin e mostrou uma captura na qual o efeito Brasa cobria a comparação e o botão. A correção aplicou aos dois quadros as mesmas regras de arte usadas nas miniaturas e confinou o efeito à própria arte. A confirmação da skin passou a mostrar preço, saldo e saldo após a compra no painel da skin.
- O build da correção e as checagens web passaram. O navegador integrado não disponibilizou a aba de teste para conferência visual da revisão. Para rever só a interface, o runner aceita `-SomenteVisual` e prepara a conta separada `qa-b012-compra` com 32 Diamantes de teste, sem redefinir saldos ou compras existentes.
- A execução do usuário com `-SomenteVisual` compilou a revisão, confirmou os três contêineres saudáveis e registrou `PASS_B012_VIP_VISUAL_SEED` e `PASS_B012_VIP_VISUAL_READY` na porta 5187. Na aprovação, o usuário pediu que o cabeçalho destacasse o saldo de Diamantes e retirasse o saldo de Marizetes. O cabeçalho usa o saldo da Loja VIP, com rótulo no desktop e ícone e valor nas telas estreitas. A tela da carteira Marizverso continua acessível.

## Playtest

1. Rodar `& 'D:\dev\marizverso\games\dota86\.atena\generated\b012-vip-qa.ps1'`. O runner publica os resultados locais `PASS_B012_VIP_POSTGRES_QA` e `PASS_B012_VIP_VISUAL_READY`.
2. Abrir [Loja VIP local](http://127.0.0.1:5187/#/loja-vip) e entrar com `qa-b012-vip` pelo login de desenvolvimento. A conta sem assinatura começa com 32 Diamantes de teste.
3. Conferir o preço dos três planos. Comparar as artes do Axe e comprar Brasa. O saldo deve cair para 31. Equipar, abrir a Coleção, recarregar e conferir a skin. Restaurar a arte padrão na Loja VIP e conferir o resultado na Coleção.
4. Abrir a confirmação de Dotinha+ e conferir o prazo, o preço e o saldo antes de cancelar ou concluir. Se comprar 30 dias após a skin, a assinatura deve aparecer como ativa e o saldo deve cair para 28.
5. Registrar se ficou claro onde ver Diamantes e Marizetes e quanto seria debitado antes de confirmar.
