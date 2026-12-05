---
id: SPEC-DOTA86-054
title: "Dotinha86 · Trocas, Leilão e Chat"
revision: 3
status: approved
---

# Escopo aprovado para planejamento por lote

A revisão 3 foi aprovada por lote em 04/12/2026. A [proposta apresentada](../../vault/drafts/PLAN-DOTA86-054-leilao-e-chat.md) contém as referências, dependências e critérios de aceite. O [plano operacional](plan.md) registra a liberação de cada lote.

- Trocas é a primeira operação do Mercado. A página oferece Recebidas, Enviadas e Histórico, com propostas auditadas e validação de posse.
- Leilão reutiliza a transferência auditada e usa Pontos. O lote cobre anúncios, lances e encerramento.
- Chat começa com um piloto moderado do Geral após o playtest, conforme a direção da revisão 3. Os canais de negociação acompanham as operações correspondentes do Mercado.

## Detalhamento do B-001

Os números abaixo são parâmetros iniciais de piloto. A [simulação de cenários](../../evidence/MERCADO-CHAT-B001.md) dá a referência econômica para revisar os parâmetros antes da abertura a jogadores.

### Regras comuns do Mercado

- Cada operação identifica o exemplar pelo ID da carta e valida posse e disponibilidade no servidor. Entram exemplares regulares fora de decks e defesas ativas. Cartas forjadas, marcadas como protegidas ou declaradas especiais ficam fora. No piloto, usar uma lista explícita de origens elegíveis e recusar quando a origem não puder ser comprovada. Validar essa lista contra os dados existentes antes de abrir o piloto.
- Preservar raridade e durabilidade atual e máxima. Para pro, zerar XP e progresso diário de treino e entregar no nível 1. Mostrar o efeito na confirmação antes da operação.
- Usar relógio do servidor e em cada operação confirmar posse, bloqueios, prazo e saldo na mesma transação. Repetições do mesmo pedido devolvem o resultado original. Usar ordem de travas consistente e registrar com o identificador da operação o resultado, as mudanças de dono e as movimentações de Pontos no `Ledger`. A capacidade de realizar a operação depende da validação no PostgreSQL.

### Trocas

- **Permuta de cartas sem taxa.** Limite de 40 exemplares somando os dois lados, pelo menos um de cada. Usar valor de referência de 10, 30, 90 e 270 para Comum, Rara, Épica e Lendária, em qualquer tipo. Esse valor é usado na comparação da proposta. Na criação, o ofertado precisa valer pelo menos o pedido. Uma contraproposta pode inverter essa relação, com ambos os valores visíveis. Rejeitar se os conjuntos dos dois lados forem iguais em tipo, identidade de catálogo e raridade, independentemente dos IDs dos exemplares.
- Opt-in no perfil para mostrar cartas elegíveis. Política padrão «Ninguém», com opções «Só amigos» e «Qualquer jogador». A ação de disponibilizar a primeira carta apresenta essa escolha. O bloqueio por pessoa prevalece. A prévia ou o perfil só expõe exemplares disponibilizados. Proposta e histórico são visíveis aos dois participantes e à operação autorizada de moderação.
- Proposta dura 24 h. Contrapropor cria nova versão, com prazo de 24 h, e encerra a anterior na mesma transação. Limites de piloto: cinco propostas enviadas pendentes e dez enviadas em janela móvel de 24 h, incluindo contrapropostas. A confirmação exibe os dois lados por 3 s antes do aceite. A consulta de aceite pelo servidor também respeita esse prazo. Uma carta pode aparecer em várias propostas pendentes. A primeira operação confirmada transfere todos os exemplares ou nenhum e invalida as propostas que perderem a disponibilidade. Propostas pendentes são invalidadas quando um exemplar entra em leilão.
- Histórico visível por 30 dias após o encerramento, com motivo do desfecho e retrato dos dois lados na data da operação. Auditoria de transferências fica em registro restrito, com prazo operacional inicial de 90 dias para metadados de negociação e política própria do `Ledger` para lançamentos financeiros. Consultas de suporte dentro desse período partem do ID da operação.

### Leilão

| Raridade | Lance inicial mínimo do piloto |
| --- | ---: |
| Comum | 40 Pontos |
| Rara | 60 Pontos |
| Épica | 120 Pontos |
| Lendária | 270 Pontos |

- Uma carta por anúncio. Prazo de 24 h. Incremento mínimo de 1 Ponto, intervalo de 60 s entre lances do mesmo jogador no mesmo anúncio e limite de três leilões liderados simultaneamente por conta. Nenhum lance próprio. O teto de anúncios abertos é um no plano gratuito e dois no Dotinha+. O teto de novos anúncios é dois por 72 h para ambos. Permitir retirada somente antes do primeiro lance.
- Reserva integral do maior lance no saldo disponível. Quando o mesmo líder aumentar sua aposta, reservar apenas a diferença. Quando outro jogador cobrir, liberar a reserva anterior na mesma transação. Lance aceite faltando menos de 2 min deixa até 2 min após o lance, com teto global de 10 min extras. Atingido o teto, o prazo é fixo. Lance no instante do término ou depois é recusado.
- Na liquidação, consumir a reserva, transferir o exemplar e creditar o vendedor com o líquido em uma única transação. Taxa é 5% do valor final arredondado para o próximo inteiro quando houver fração. Mostrar a estimativa líquida no formulário e o valor real no encerramento. Expiração sem lance libera a carta. Processo de fechamento retomável, inclusive quando os jogadores estão offline. Fechar cada operação uma única vez mesmo após repetição ou atraso do processo.

### Chat e moderação

- Geral em piloto por convite após o playtest. Texto de até 200 caracteres, até seis mensagens por conta por minuto, 10 s entre envios no canal e atualização incremental em até 15 s com painel aberto. Aviso fixado por moderador. Resposta e menção referenciam IDs do servidor. Citação e central de atividade respeitam exclusão, expurgo e bloqueio. Imagens, GIFs, links externos e conversas privadas ficam para depois.
- Botões **Denunciar**, **Silenciar** e **Bloquear**. Escolher categoria ao denunciar e abrir um caso por mensagem e denunciante. Silenciar afeta avisos. Bloquear oculta mensagens, citações e menções da conta bloqueada para quem aplicou o bloqueio. Adaptar a lista de palavras dos nicks para texto corrido, com verificação por palavra e testes de termos legítimos. Aplicar no servidor junto com limite de envio e permissões.
- Fila no admin Django para teste local. No dev, recomendar comandos administrativos restritos no contêiner da API, pelo mesmo padrão operacional de `ban_account`, sem expor `/admin`. Moderador responsável: dono. Permitir revisar, dispensar denúncia, ocultar mensagem, suspender escrita e pausar o canal. Registrar operador, ação, motivo e data. O dono precisa conseguir tratar uma denúncia no ambiente escolhido antes do piloto. Acesso operacional e comandos a implementar no lote do Chat.
- Mensagem expira em 30 dias a partir do envio e é eliminada quando a conta for excluída. Denúncia referencia a mensagem enquanto retida. Quando o conteúdo expirar ou for excluído, remover também citações e qualquer acesso ao texto pela fila. Uma denúncia ainda pendente fica com estado «conteúdo indisponível» até revisão. Manter por até 90 dias apenas os metadados mínimos do caso, sem trechos ou texto livre do jogador.
- **Trocas** e **Leilões** compartilham referências internas de itens do Mercado. Validar visibilidade novamente ao abrir. Mostrar o estado Atual, Encerrado ou Indisponível conforme a operação. A proposta, o aceite e o lance acontecem na página correspondente e passam pelas mesmas confirmações do Mercado.

### Esboço de navegação e aceite do piloto

| Tela | Desktop · 1440 px | Celular · 390 px | Aceite antes do piloto |
| --- | --- | --- | --- |
| Trocas | Abas no topo, filtros no histórico e propostas em grade. Revisão com os dois lados lado a lado. | Abas no topo, filtros recolhíveis, uma proposta por linha. Revisão com os dois lados empilhados e ação final depois das cartas. | Duas contas enviam, recusam, cancelam, contrapropõem e aceitam. A terceira não lê a proposta. Dois aceites concorrentes nunca duplicam posse. |
| Leilão | Abas, vagas e botão de criar no topo. Busca e duas vitrines lado a lado. Detalhe com preço, prazo e ação de lance. | Abas roláveis, busca e filtros, vitrines empilhadas. Detalhe em tela cheia com preço e confirmação visíveis. | Três contas anunciam, cobrem lance e verificam reservas, vencimento e taxa. Fechamento repetido produz uma transferência e uma taxa. Testar também anúncio sem lance. |
| Chat | Botão no canto inferior e painel recolhível. Canais e atividade no cabeçalho, resposta e envio no rodapé. | Tela cheia, com abas, mensagens e envio acima do teclado. Alvos de toque de pelo menos 40 px. | Três convidados enviam, respondem, marcam e denunciam. Conta fora do piloto fica sem acesso. Testar teclado, retenção, bloqueio e retomada de envio. O dono trata um caso na fila. |

Playtest M1.4, validação da economia do jogo, ensaios de concorrência, demonstração da moderação e liberação de cada lote permanecem critérios dos próximos lotes. O B-001 fecha o contrato de planejamento. A verificação funcional e o retorno dos jogadores ocorrerão nos pilotos.

## Operação do piloto Geral

Operar pelo admin Django local ou pelo comando `chat_moderation` dentro do ambiente privado da API. A migração 0038 cria as tabelas com o chat indisponível para quem ainda não foi convidado. No dev, aplicar a migração e validar com contas de teste antes de convidar jogadores. Executar `chat_moderation purge` pelo agendador privado pelo menos diariamente e verificar seu resultado. O limite de visibilidade de 30 dias já é aplicado em cada leitura, inclusive na fila.

```text
python manage.py chat_moderation queue
python manage.py chat_moderation invite Nick --actor dono --reason "Piloto Geral"
python manage.py chat_moderation hide 42 --actor dono --reason "Violação confirmada"
python manage.py chat_moderation pause --actor dono --reason "Revisão da fila"
python manage.py chat_moderation purge
```

`queue` lista as denúncias pendentes. `hide` recebe o ID da denúncia e remove o conteúdo, inclusive citações. `dismiss` encerra o caso. `pin` recebe o ID da mensagem. `revoke`, `suspend` e `resume` recebem o nick. `open` reabre o envio. Usar os IDs e nicks do ambiente do piloto. Manter os comandos e o agendador no ambiente privado do servidor.

## Operação do piloto do Mercado

- O Mercado inicia desativado. Antes de habilitar no dev, aplicar as migrações até 0041 em PostgreSQL isolado, rodar o teste de concorrência de `game.test_market` e validar o fluxo com três contas. No dev, configurar `DOTA86_MARKET_ENABLED=1` e `DOTA86_MARKET_PILOT_IDS` com os IDs das contas convidadas. O acesso aos canais exige também o convite ao Chat Geral.
- Executar `python manage.py market_settle --every 5` sob supervisão do ambiente privado. O comando sem `--every` liquida um lote de vencidos e sai, para verificação pontual. Manter a liquidação em execução enquanto houver reservas, inclusive quando o acesso a novos anúncios estiver desativado.
- As cartas passam a carregar origem ao receber baú inicial, baú da Loja, compra avulsa ou recompensa de Carreira. Exemplares antigos, forjas, fusões e recompensas sem origem comprovada ficam fora. Defesas antigas sem IDs de exemplares bloqueiam conservadoramente as cartas correspondentes no catálogo. As novas defesas registram os exemplares exatos.
- Verificar inventários dos testers com o Mercado desligado antes da abertura do piloto. Ajustar o procedimento de teste com cartas adquiridas nos fluxos regulares. O admin local tem consultas somente leitura de Trocas, exemplares negociados e Leilões pelo ID da operação.
