---
id: PLAN-DOTA86-054
revision: 3
status: draft
approval:
  mode: unconfigured
  checkpoint: PLAN
  status: pending
baseline: "59c1405"
---

# Dotinha86 · Trocas, Leilão e Chat

O dono aprovou a revisão 3 por lote em 04/12/2026. Este arquivo preserva a proposta apresentada. O [registro aprovado e os checkpoints](../../specs/SPEC-DOTA86-054/plan.md) controlam a execução.

**Recomendação.** Depois de validar o núcleo e a economia, entregar **Trocas como primeira operação do M3** e usar o mesmo serviço de transferência auditada no Leilão. Após o playtest, o Chat Geral pode ter um piloto moderado em paralelo ao mercado, se a revisão do F7 for aprovada. Os canais de negociação entram quando suas páginas estiverem disponíveis.

As três referências novas mostram Trocas vazia, Histórico de Trocas preenchido e Leilão com vitrine. Nas três, o Chat fica acessível pelo botão no canto inferior. As quatro referências anteriores detalham os canais e a central de atividade. Os prints servem como referência de navegação, hierarquia e interação. A identidade visual segue a bíblia do Dotinha86.

## O que está especificado

| Frente | Regras registradas | O que falta |
| --- | --- | --- |
| Trocas (M3) | Proposta com várias cartas, limite de 40, 24 h, aceitar, recusar e contrapropor. Duas propostas podem disputar a mesma carta. A primeira aceita prevalece. Revisão dos dois lados e espera configurável de 3 s antes de aceitar. Preferência de quem pode propor e bloqueio por pessoa. | Página, entrada pelo perfil ou carta compartilhada, cálculo do valor de referência, interpretação do limite de 40 e regra de taxa para permuta. |
| Leilão (M3) | Mercado em Pontos. Taxa de 5% só na venda. Leilão de 24 h, um lance por minuto, extensão com lance no fim, devolução imediata quando coberto, carta reservada, piso por raridade e limites de anúncios simultâneos e criados em 72 h. Dotinha+ só dobra as vagas. Pro volta ao nível 1, raridade acompanha a carta e item mantém a durabilidade. | Spec executável, valores dos pisos e limites, incremento, duração e teto das extensões, arredondamento, cancelamento e tratamento de cartas especiais. |
| Chat (F7, B-013 parte 2) | Conversa de texto 1 a 1 entre amigos, até 200 caracteres, limite por minuto, histórico de 30 dias, consulta a cada 10–15 s, lista de palavras dos nicks, silenciar, bloquear e denunciar. O dono modera pela fila no admin. Links, imagens e canal geral ficam fora da primeira entrega. Exclusão da conta apaga mensagens. | Spec própria, limite exato, regras de acesso após desfazer amizade e destino de denúncias pendentes. Confirmar acesso operacional privado para moderar. |

- Leilão: [Plano inicial §6–7](../canon/PLAN-DOTA86-001.md), [Economia §4.4–5](../canon/PLAN-DOTA86-003-economia-raridade.md) e [Adaptação do Cartinha, D9 e §6](../canon/PLAN-DOTA86-019-adaptar-regras-cartinha.md). O resumo do Cartinha traz lances em selinhos ou cartas. O Dotinha86 tem Pontos como moeda aprovada para o mercado. `quick_auction` está reservado ao M3 pelo [PLAN-024](../canon/PLAN-DOTA86-024-inicio-colecao-loja-roleta-e-social.md) e ficou fora da [SPEC-028](../../specs/SPEC-DOTA86-028/spec.md).
- Chat: [PLAN-024 r9, §1.9–1.10 e Q13](../canon/PLAN-DOTA86-024-inicio-colecao-loja-roleta-e-social.md), [PLAN-032, B-013](../canon/PLAN-DOTA86-032-menu-pendencias-e-roteiro.md) e [SPEC-043](../../specs/SPEC-DOTA86-043/spec.md). A SPEC-043 aprovou Perfil completo e Amigos, com construção após o playtest e mediante liberação. O admin do Django fica fora do acesso público segundo o [DEPLOY](../../../DEPLOY.md#L124).
- Sequência vigente: o [plano de conclusão r3](../../specs/SPEC-DOTA86-046/plan.md) recomenda validar núcleo e economia antes do M3 e testar uma troca auditada antes de ofertas, leilão e lista de desejos. Esta revisão propõe também liberar a página de Trocas no primeiro piloto do M3, antes do Leilão.
- Código conferido: há Perfil básico, trava pessoal de carta, Pontos e `Ledger`. A inspeção prévia de `api` e `web` não localizou rotas para as operações propostas. O HEAD conferido continua em `59c1405`.

## Regras recomendadas para fechar as specs

### Página de Trocas

1. **Recebidas** lista propostas pendentes com ações Aceitar, Recusar e Contrapropor. **Enviadas** mostra prazo e permite cancelar enquanto a proposta estiver pendente. **Histórico** registra aceitas, recusadas, canceladas, expiradas, substituídas por contraproposta e invalidadas, com filtros por jogador, carta, tipo, raridade e estado. As miniaturas resumem cada lado, com **Você entrega** e **Você recebe** no detalhe. O estado vazio indica onde começar uma proposta.
2. **Propor troca** parte de uma carta marcada como negociável na vitrine do proprietário ou de uma carta que ele compartilhou no canal Trocas. No primeiro piloto, oferecer uma lista opt-in de cartas disponíveis no perfil para viabilizar propostas antes do canal de chat. Mostrar apenas exemplares compartilhados e visíveis ao usuário. O jogador seleciona as cartas dos dois lados, revisa atributos relevantes, valor de referência e efeitos da transferência. Oferecer a contraproposta como revisão vinculada, substituindo a anterior na mesma operação.
3. Recomendo **cartas por cartas**, com limite proposto de **40 no total** e 24 h por proposta. Aplicar a regra de equivalência do PLAN-019 §6 e fechar no B-001 o cálculo por tipo/raridade e a definição de carta igual. Recomendo **permuta sem taxa** pela D9 do PLAN-019, que diz taxa só na venda. A linha 18 menciona 5% para Trocas de forma genérica. Registrar a interpretação no B-001 antes de implementar. O histórico visível é dos participantes, com política de retenção própria a definir.
4. A proposta pendente deixa a carta disponível para outras propostas. No aceite, o servidor revalida versão, prazo, preferência, bloqueios, elegibilidade e posse das cartas dos dois lados. Confirma tudo em uma transação e invalida propostas afetadas. Carta reservada em leilão fica indisponível. A confirmação mostra ambos os lados e respeita a espera de 3 s antes de aceitar. Preservar raridade e durabilidade e reiniciar pro no nível 1, como no Leilão.

### Página de Leilão

**Navegação.** Abas **Em leilão**, **Meus anúncios**, **Meus lances** e **Encerrados**. Na vitrine inicial, **Terminando em breve** e **Recém-abertos** levam à listagem filtrada. Busca pelo nome da carta e filtros por tipo, raridade, faixa em Pontos e prazo. Contadores mostram vagas utilizadas e novas aberturas na janela de 72 h, com números do servidor. Cada carta mostra preço inicial ou maior lance, tempo restante, vendedor e quantidade de lances. Em Meus lances, destacar liderando, coberto, venceu e perdeu. O detalhe confirma valor, Pontos disponíveis e Pontos reservados. Usar a arte do catálogo do jogo e uma grade responsiva.

1. **Leiloar uma carta** abre o seletor de cartas elegíveis, também acessível pela Coleção. Uma carta por anúncio, lances em Pontos e maior lance vence após o término. As modalidades por selinhos e por cartas dos prints são regras da referência. Impedir lance próprio. Permitir retirada do anúncio até o primeiro lance. Sem lance, desbloquear a carta ao expirar.
2. Reservar a carta separadamente da trava pessoal e reservar os Pontos do maior lance. Cobertura devolve a reserva anterior na mesma transação. Ao finalizar, transferir a carta, debitar a reserva e creditar ao vendedor o líquido, com 5% destinados à taxa. Usar `Ledger` e histórico da negociação. A rotina de fechamento deve liquidar mesmo sem usuário conectado e tolerar repetição sem duplicar efeitos.
3. Usar relógio do servidor. Sugestões para simular: incremento de 1 Ponto, extensão para deixar 2 min após um lance final, teto de 10 min extras e taxa arredondada para cima em Pontos inteiros. Calibrar piso por raridade e limites com renda, preço de carta avulsa e concentração de lances. Validar o efeito da taxa inteira nas vendas de baixo valor.
4. No piloto, aceitar cartas do fluxo regular de aquisição que estejam fora de decks e defesas ativas. Excluir cartas forjadas, travadas e especiais até fechar a política de elegibilidade. Preservar a raridade da carta e a durabilidade do item. Para pros, zerar o XP e restaurar o nível 1 na transferência. Mostrar essa regra antes de publicar o anúncio.
5. Registrar pares de contas com transações repetidas e preços fora da faixa para revisão. Na suspensão de novos anúncios e lances, o fechamento das operações abertas continua. Adiar compra imediata, `quick_auction` e lista de desejos para checkpoints próprios.

### Chat · painel compartilhado pelo jogo

| Tela observada | O que a referência mostra | Aplicação no Dotinha86 |
| --- | --- | --- |
| Geral | Conversa pública, aviso fixado, autor, horário, mídia e resposta com trecho citado. | Texto, respostas e um aviso fixado pela moderação no piloto. Imagens, GIFs e links externos ficam para avaliação posterior. |
| Trocas | Prévias de carta com arte, nome, coleção e dono. | Compartilhar carta própria elegível como referência interna. A prévia abre o detalhe. A proposta e o aceite ficam no fluxo de Trocas. |
| Leilões | Cartão com arte, nome, lance mínimo e tempo restante, no mesmo canal das mensagens. | Compartilhar anúncio ativo do mercado com carta, valor em Pontos, prazo e status. O cartão abre o anúncio. O lance acontece no mercado, com confirmação. |
| Menções | Atalho `@` no cabeçalho e tela com Marcação/Respostas. As referências também mostram sino, expansão e recolhimento. | Central com abas **Marcações** e **Respostas**, contador de não lidas e salto para a mensagem. Ação **Responder** no menu da mensagem, acessível por toque, clique e teclado. Avisos e silêncio dentro do jogo no piloto. |

**Interface.** Botão Chat no canto inferior das telas autenticadas de navegação, incluindo Trocas e Leilão, com contador de não lidas e atalho no menu Social. O painel sobreposto no desktop recolhe e expande. No celular, abre em tela inteira com campo fixo acima do teclado. Preservar aba, rascunho e posição de leitura ao alternar páginas. Ajustar posição para respeitar navegação móvel e confirmações do mercado. Cabeçalho mostra conexão e ações disponíveis. Usar tipografia, superfícies de pedra, ouro para Pontos e componentes de carta conforme a [bíblia visual r13](../canon/VISUAL-DOTA86-001-biblia-visual.md). Nos primeiros testes, apresentar Geral e a central de atividade. Habilitar cada aba de mercado com sua operação.

**Piloto do Geral.** Convidados autenticados após o playtest. Texto de até 200 caracteres, histórico paginado de 30 dias, atualizações incrementais em até 15 s com o painel aberto. Começar com 6 mensagens/min por conta e modo lento configurável. Marcar pelo nick com sugestão de destinatário e resolver identidade pelo ID da conta. Ao apagar uma mensagem ou expirar seu prazo, remover também o trecho citado e o acesso pela central de atividade. Se houver falha de conexão, exibir o estado e permitir tentar novamente sem duplicar o envio. A interface usa «Conectado» ou «Reconectando» de acordo com o estado, sem prometer atualização instantânea.

**Moderação.** Antes de convidar jogadores, validar denunciar, silenciar canal/pessoa, ocultar mensagens de conta bloqueada, remover conteúdo, suspender escrita e fechar o canal temporariamente. Usar fila no admin local/privado, com registro de ação e autor. Aplicar filtro de palavras já adotado nos nicks. Apagar mensagens ao remover a conta e expurgar o conteúdo após 30 dias. Definir a destinação de denúncias pendentes e dos metadados de auditoria antes do piloto. A visibilidade por conta e bloqueio deve ser consistente na timeline, nas citações e nas menções, inclusive na API.

**Integração com o mercado.** Chats de Trocas e Leilões aceitam prévias geradas pelo servidor com referências a registros do jogo. Validar a divulgação e as permissões na leitura. Buscar preço, estado do anúncio e prazo no mercado. Mostrar visualmente quando a oferta ou o anúncio terminar. Impedir que texto, menção ou cartão executem troca ou cobrança. Abrir Trocas com uma operação de troca utilizável pelos jogadores e Leilões quando o leilão manual estiver disponível. A ordem entre as duas abas depende dessas entregas.

**Mudança proposta em relação ao F7.** Geral moderado primeiro, com conversa privada entre amigos para uma fase própria. Reusar o bloqueio da SPEC-043 na moderação ou extrair só esse componente para a primeira entrega, conforme decisão no B-001. A inversão de ordem exige aprovação explícita. A [regra aprovada de chat 1 a 1 primeiro](../canon/PLAN-DOTA86-024-inicio-colecao-loja-roleta-e-social.md) é a alternativa caso o piloto público não seja aprovado. Perfil/Amigos permanece na fila aprovada. Adiar grupos, integrações externas e mídia enviada pelo jogador.

## Lotes propostos e aceite

| Lote / etapa | Entrega | Aceite |
| --- | --- | --- |
| B-001 / S-001 | Fechar as specs das três frentes e esboçar as telas nas larguras de teste. Simular preços/limites e fechar permuta, elegibilidade, privacidade, ordem do F7, moderação e retenção. | Regras, números, responsáveis e critérios para liberar cada piloto registrados. |
| B-002 / S-002 | Construir Perfil/Amigos conforme SPEC-043, após o playtest e a liberação. | Pedido, aceite, remoção, privacidade e bloqueio exercitados ponta a ponta. |
| B-003 / S-003 | Entregar painel, Geral e central de menções/respostas com fila de moderação, após playtest e aprovação da revisão. | Três contas convidadas testam escrever, responder, marcar e denunciar. Uma conta fora do piloto não acessa o canal. Testar bloqueio, silêncio, limites, expurgo, remoção e duplicidade. Dono demonstra que consegue tratar uma denúncia. Em 390 e 1440 px, verificar teclado, rolagem e acesso aos controles. No piloto, observar tempo para localizar/responder menções e trabalho de moderação. |
| B-004 / S-004 | Implementar a transferência auditada do M3 e a página Trocas com Recebidas, Enviadas e Histórico. Validar internamente antes do piloto. | Duas contas propõem, contrapropõem, aceitam e consultam histórico. Uma terceira sem permissão não acessa a proposta. Aceites concorrentes, cancelamento e vencimento preservam posse única, auditoria e visibilidade. Verificar estado vazio e filtros em desktop e celular. |
| B-005 / S-005 | Entregar leilão manual, rotina de fechamento e piloto controlado. | Testar cobertura, extensão e vencimento concorrentes, saldo insuficiente, expiração sem lance e repetição do fechamento. Verificar saldo líquido, taxa e transferência única. No piloto, observar tempo até o primeiro lance, venda efetiva, concentração e entendimento de prazos/custos. |
| B-006 / S-006 | Adicionar as abas Trocas e Leilões, cada uma após a respectiva operação do mercado estar disponível. | Prévia de carta ou anúncio abre o destino correto. Mudança de status e expiração aparecem no painel. Uma prévia inválida ou carta de terceiro não pode ser compartilhada como própria. Ações do mercado continuam passando pelas validações canônicas. |

Após B-001, B-004 → B-005 é a ordem do mercado. B-003 pode começar em paralelo quando houver playtest concluído, bloqueio e moderação operáveis e aprovação da revisão do F7. B-002 permanece obrigatório para conversas privadas e pode ser antecipado para compartilhar o bloqueio. B-006 acompanha a disponibilidade de cada operação e depende do painel de B-003. Reutilizar Django, PostgreSQL e React, com migrações aditivas testadas em banco isolado. Qualquer dependência ou ampliação de acesso segue aprovação própria.

## Pendências e checkpoint

- **Reserva para B-001:** taxa e equivalência da permuta, limite de cartas, elegibilidade, privacidade, retenção, pisos de lance, vagas, incremento, extensão, arredondamento, limites de chat e regras de denúncia. As sugestões estão em DRAFT r3.
- **Travas de liberação:** aprovação da revisão do F7, playtest, bloqueio e moderação operável para o piloto do Geral. Economia validada e transferência concorrente comprovada para o leilão. Mercado disponível por tipo de operação para os canais de Trocas e Leilões.
- **Aprovação pendente:** escolher por plano, por lote ou por etapa. Recomendo por lote e começar pelo B-001. Alterações de produto começam em checkpoints posteriores.
- **Participação:** Atena integrou o plano. Miyazaki orientou regras e escopo de piloto. Indiano orientou persistência, concorrência e aceite técnico, em consulta sequencial.
