---
id: PLAN-DOTA86-060
spec_id: SPEC-DOTA86-060
revision: 6
status: ACTIVE
approval:
  mode: per-batch
  checkpoint: B-014
  status: APPROVED
  scope_approval: "plano aprovado por lote"
  checkpoint_approval: "aprovado"
---

# Roteiro de implementação

| Lote · etapa | Entrega | Aceite |
| --- | --- | --- |
| B-001 · S-001 | Pro Net jogável desde o início e reconstrução da curva de ensino. Ajustar guia, CTA, gate PvE e a entrada na modal. | Conta vazia joga pela Carreira, mantém ou edita a formação sugerida, recebe progressão e completa uma formação própria na saída. Conta existente preserva estado. Entrada da Ranked respeita suas regras atuais. |
| B-002 · S-002 | Decks visual e fechamento da preparação existente. | Desktop e celular: identificar posições, cartas, itens por fase e desgaste. Salvar no Decks, reabrir a mesma formação em Desafiar e confirmar que a previsão corresponde às compras do replay. |
| B-003 · S-003 | Temporada 2026, seis trilhas, classificatória e TI. Consumir inventário e povoamento de SPEC-059. Validar uma trilha ponta a ponta antes de expandir. | Trocar SA → WEU → SA preserva ambos os cursores, coleção e deck. Região nova fica mais acessível após evolução anterior. Europa fica no topo da dificuldade regional medida. Ao menos uma rota comprovada chega ao TI. Uma temporada de ensaio pode ser adicionada sem duplicar prêmio, alterar cartas já possuídas ou perder progresso antigo. |
| B-004 · S-004 | Combate, coleção, diárias, prêmios semanais e Plus. Integrar com a carteira central em ambiente autorizado. | Percurso curto concede prêmio semanal. Grind segue útil após a cota. Mês civil completo credita 3 Marizetes uma vez, valor cobre o plano de 30 dias, falha de entrega pode ser reprocessada e a virada do mês funciona nos diferentes calendários. |
| B-005 · S-005 | Piloto social. Pode avançar em paralelo após aprovação, com ambiente isolado e sem sobrepor dados de outros lotes. | Três contas convidadas e uma externa, em desktop e celular. Disputas simultâneas no PostgreSQL não duplicam carta nem Pontos. Aceite operacional do moderador e do responsável pela liquidação e expurgo. |
| B-006 · S-006 | Forja, favoritos da Oficina e cartas avulsas. | A Forja aceita itens de raridade-base Rara. Favoritos são compartilhados com o Reparo e a forja em lote respeita a cota do dia. A Loja aceita cinco compras distintas por janela. Repetição e sexta compra são recusadas sem cobrança. Tentativas simultâneas da mesma compra concedem uma carta. |
| B-007 · S-007 | Álbum expansível e detalhe da carta. | Expandir e recolher uma coleção mostra progresso e grade. Contagem não infla com duplicatas. Abrir pro, herói e item exibe seus dados. Voltar leva de volta à mesma coleção com rolagem e foco preservados, em desktop e celular. |
| B-008 · S-008 | Abertura de baús e pacotes. | No fluxo padrão, cada baú da fila tem cinco segundos até apresentar os versos. Uma carta só revela a identidade ao ser acionada. Raras ou superiores recebem efeitos por raridade. Testar teclado, movimento reduzido, benefícios explícitos e abertura de vários baús sem perder cartas nem conceder recompensas duas vezes. |
| B-009 · S-009 | Refinamento da Roleta. | A animação termina no prêmio registrado pela API. Recarregar ou repetir a requisição não duplica a recompensa. Chances da tela batem com a tabela do servidor. Comparar composição e valor esperado dos prêmios atuais e propostos antes de aplicar a tabela revisada. |
| B-015 · S-015 | Auditoria das entregas ausentes do site e preparação da candidata. | Comparar release efetiva com código, configuração e evidências locais. Separar entregas prontas de pendências. Preparar candidata isolada e validada, com escopo e rollback para o checkpoint de publicação. |
| B-010 · S-010 | Regressão de Leilão e Trocas. | API real, PostgreSQL isolado e sessões distintas em desktop e celular. Uma transferência por carta e liquidação única em concorrência. |
| B-011 · S-011 | Carteira de Diamantes. | Conversão 1:1 com histórico, cotação imutável, reconciliação e entrega única. Isolamento do saldo de teste. |
| B-012 · S-012 | Loja VIP e migração das compras. | Skins, Dotinha+ e melhorias elegíveis em Diamantes. Direitos adquiridos e cotações antigas preservados. |
| B-013 · S-013 | Recompensas de missões. | 55 Fragmentos por diária concluída e 6 de 7 dias completos para a meta semanal. Ciclos de 28 dias, prêmios únicos e transição auditável. |
| B-014 · S-014 | Simulação de PvP com Diamantes. | Consentimento explícito, reserva, liquidação e estornos com saldo sintético. |
| B-016 · S-016 | Melhoria do Baú e Virar todas. | Uma compra de 1 Diamante libera todos os botões de melhoria do baú, incluindo Virar todas. A compra é idempotente e a ação só revela o baú atual. |
| B-017 · S-017 | Chance de vitória e inventário inimigo. | Percentuais calibrados sem dados futuros e cinco inventários inimigos visíveis durante todo o replay. |
| B-018 · S-018 | Loja por fase em Preparar desafio. | Abrir Loja em Início e Mid, Abrir Loja Secreta no Late e regras de elegibilidade consistentes com a previsão e a partida. |
| B-019 · S-019 | Pro Net e progressão por região. | Escolha no primeiro acesso com deck completo, elencos regionais e troca de trilha com progresso independente. |

## Dependências e checkpoints

- **B-001** é o primeiro lote recomendado. Usar a estrutura do Pro Net existente e validar a menor jornada completa antes de escalar. O contrato de entrada da Ranked deve ser registrado em teste de regressão.
- **B-003** depende dos rosters auditados por evento. Ligar a expansão à evidência do outro plano e trabalhar com as seis trilhas visíveis. Manter WEU/EEU distintos, sem atribuir região a eventos unificados por inferência. Relatórios de simulação devem avaliar deck inicial aleatório, deck sem Plus em evolução, deck com Plus e deck de volta a uma região mais fácil. Um teste humano valida duração e se os saltos dão motivo para trocar de região.
- **B-004** pode desenhar e medir as diárias antes da integração, mas a entrega de Marizetes e a atualização de preços ficam condicionadas ao contrato aprovado com a carteira central e a um ensaio de sobrevivência ao reset semanal. A recomendação ainda está sujeita à aprovação da revisão econômica.
- **B-005** tem ensaio de acesso e Chat com quatro contas em desktop e celular. A disputa em Trocas, a liquidação do Leilão e a retenção do Chat passaram em PostgreSQL. Seguem pendentes os responsáveis e a confirmação das rotinas no ambiente do piloto.
- Revisão 2: B-006 a B-009 adicionados antes de qualquer implementação deste plano. B-007 e B-008 podem acompanhar B-002 por tratarem da jornada visual de cartas. Simular B-006 com B-004 e B-009 para medir o efeito conjunto na oferta de cartas, Fragmentos e baús. B-009 reaproveita o SPEC-047 e mantém seu checkpoint de ativação.
- Revisão 3 aprovada por lote. B-001 a B-003 estão implementados localmente, com playtests pendentes. A spec registra a intenção de trabalho em DRAFT. As operações de conta do SPEC-059, carteira central, publicação e abertura de pilotos seguem seus próprios checkpoints.
- A r4 foi aprovada por lote. A auditoria documental do B-015 identifica as entregas locais ausentes da release registrada. O B-015 prepara a candidata e o B-010 usa essa mesma build para validar Leilão e Trocas. Publicação, alterações na Central e cobranças reais têm autorizações próprias. [Auditoria inicial](../../evidence/PUBLICACAO-060-B015.md).
- A r5 foi aprovada no modo por lote. O usuário confirmou que as Diárias funcionam e fixou a Melhoria do Baú em 1 Diamante. Os novos lotes aguardam seus checkpoints individuais.
- A r6 incorpora a decisão do usuário de conceder 55 Fragmentos por missão diária concluída no B-013.
- [Evidência do B-001](../../evidence/PRONET-060-B001.md).
- [Evidência de Decks B-002](../../evidence/DECKS-060-B002.md). Playtest visual pendente.
- [Auditoria do povoamento do B-003](../../evidence/CARREIRA-060-B003-POVOAMENTO-2026.md) e [calibração e ensaio anual](../../evidence/CARREIRA-060-B003-CALIBRACAO.md).
- [Evidência do B-004](../../evidence/MISSOES-060-B004.md). Implementação local de missões pronta. A [passagem da carteira](passagem-b004-carteira.md) registra a publicação da paridade de preços e o aceite da cotação de 30 dias. O crédito mensal segue pendente.
- [Evidência do B-005](../../evidence/PILOTO-SOCIAL-060-B005.md). Inclui o ensaio da moderação e da retomada da liquidação em processos separados.
- [Painel de moderação no site](painel-moderacao.md). Entrega aprovada para a revisão de denúncias do piloto.
- [Painel de operação e rotinas do piloto](painel-operacao.md). Worker e painel verificados no Compose local com PostgreSQL.
- [Gestão de tipos de conta pelo painel](painel-contas.md). Concessão, revogação e auditoria conferidas no navegador com PostgreSQL do piloto.
- [Forja, avulsas e favoritos B-006](forja-avulsas-b006.md).
- [Álbum expansível e detalhe das cartas B-007](album-b007.md).
- [Abertura de baús e pacotes B-008](abertura-b008.md).
- [Tabela aprovada, animação e retomada da Roleta B-009](roleta-b009.md).
- Participação sequencial: Atena coordenou e conciliou os planos. Indiano auditou código, contratos e operação. Miyazaki estruturou progressão, tutoria e playtests.

## Verificações desta auditoria

- O validador do manifesto conferiu 67 bots: 40 do Pro Net, cinco Amadores e 22 regionais.
- As suítes focadas de Carreira, Mercado e Chat selecionaram 21 cenários em SQLite isolado: 20 passaram e um teste de concorrência foi pulado porque exige PostgreSQL. O check do Django passou.
- O check web de Coleção passou. A evidência citada em SPEC-060 registra a validação anterior do pré-game no navegador. O estado publicado e o PostgreSQL ficaram sem verificação nesta rodada porque o daemon Docker local estava indisponível.
- Na revisão 2, a inspeção dos fluxos atuais confirmou a cota de avulsas, a permissão de forjar Comuns, o painel de detalhe já existente, a virada automática de cartas no overlay, a duração atual da arte do baú e os pesos vigentes da Roleta. Os checks anteriores são da auditoria r1. Os aceites específicos da revisão 2 serão executados nos lotes.

## Base verificada

- A r3 contém B-001 a B-009. A passagem mais recente do B-004 registra paridade publicada de 3/9/18 Marizetes e cotação autenticada de 30 dias por 3. A evidência dessa rodada cobre a cotação. O crédito mensal de missões segue pendente. Hoje são 60 Pontos por cinco dias completos na semana e um resgate pendente de 3 Marizetes ao cumprir todos os dias do mês civil, com conta vinculada.
- O checkout existente registra intenções com `quantity=1` e procura intenção aberta por jogador e produto. A conversão precisa incluir a quantidade na identidade da intenção reutilizável e preservar quantidade, preço e recibo durante confirmação e entrega. Um deck de defesa no PvP atual representa a formação salva para desafio assíncrono.
- A evidência do B-005 cobre disputa em Trocas e regressões de liquidação, extensão, reembolso e expiração em PostgreSQL. Desktop e celular com API real cobriram acesso ao Mercado e interações no Chat. Compra, lance e troca completos pela interface ainda precisam de evidência no build-alvo.
- A árvore de trabalho contém alterações de outras frentes, inclusive em Mercado, Loja e Coleção. Identificar commit e diff aprovados para o build-alvo. O Docker Desktop estava inacessível pelo pipe `dockerDesktopLinuxEngine` na checagem inicial. O B-010 requer PostgreSQL acessível e duas instâncias do comando de liquidação no banco isolado.

## Critérios detalhados da r4

O B-011 precede B-012 e B-013. A jornada de gastar o prêmio do B-013 usa a Loja VIP do B-012. O B-014 segue em ambiente isolado com saldo sintético e checkpoint próprio. Os IDs de todos os lotes foram preservados.

### B-015 · S-015 · Auditoria de publicação e candidata

- O checkpoint de preparação da candidata r2 foi concluído. A atualização em PostgreSQL e os 167 testes da API passaram. O usuário confirmou as Diárias, o resgate semanal e a fila Mid em Desafiar. A consulta na VPS confirmou `643e3e05579d` na web, na API e nos workers, com web, API e banco saudáveis. A candidata r2 segue para o B-010. A geração do pacote oficial e a publicação têm checkpoints próprios.
- A comparação inicial com `643e3e05579d` encontrou quatro entregas locais para a candidata: Pro Net, Decks e tela de desafio, Carreira regional e Diárias com resgate semanal. A cotação do Dotinha+ já está registrada como publicada. O crédito mensal segue pendente na Central. As diferenças de motor e ferramentas de playtest ainda precisam ser associadas aos respectivos aceites.
- Verificar a versão efetiva do site, funções ativas, arte, migrações e workers por evidência de deploy e sondas autorizadas. Comparar a versão com a árvore local, incluindo arquivos ainda fora do Git, e cruzar cada diferença com a spec, testes e aceite. Classificar cada entrega como publicada, implementada localmente e ausente da release, dependente de configuração, ou pendente de implementação/teste. [Auditoria inicial](../../evidence/PUBLICACAO-060-B015.md).
- Após aprovação do B-015, preparar uma candidata isolada baseada na release verificada e incluir só as entregas selecionadas com cadeia de migrações coerente. Validar upgrade em PostgreSQL isolado, build, ativos oficiais e regressões de Carreira, Decks, Missões, Carteira, Ranked e Mercado. Fechar com escopo, checks, hashes, procedimento de backup, rollback e conferência após publicação. Aprovar a publicação em checkpoint independente.

#### Playtest · Diárias e resgate semanal

- A candidata r2 renderiza **Missões diárias** no **Início**. O botão **Resgatar Pontos** aparece na semana elegível. O usuário confirmou as Missões diárias, o resgate de 60 Pontos uma única vez e o item Mid salvo em Decks na fila correta em Desafiar.
- Levar o destaque de **Diárias e recompensas** no Início para a interface do B-013, junto com a transição do programa de recompensas. Exibir o atalho de resgate quando houver prêmio disponível e o estado após resgatar. O B-015 ainda verifica a regra vigente, incluindo resgate de 60 Pontos uma única vez, persistência após recarregar e estado da conta sem semana elegível.

#### Plano de correção do B-015 · Aprovado

Usar a candidata de 69 arquivos e comparar com `643e3e05579d`, a última release registrada. A correção do piso do baú inicial e da asserção de preço do Dotinha+ já passaram em teste. A rodada de API teve 179 aprovações e dois testes pulados em SQLite. As oito falhas do motor e a falta do PostgreSQL isolado impedem o aceite do lote. [Evidência da candidata](../../evidence/PUBLICACAO-060-B015.md).

| Ordem | Correção recomendada | Aceite |
| --- | --- | --- |
| 1. Catálogo e circulação | Trocar as expectativas fixas do catálogo anterior por testes das regras aprovadas. Validar cinco posições **por elenco de evento**, distinguir times regionais da nova Carreira e verificar os filtros de circulação. Conferir que os IDs e cartas anteriores continuam resolvendo. | Cobrir as quatro falhas de catálogo e circulação. Manifesto, elencos e seeds passam. Contas antigas preservam cartas, decks e cursores, inclusive na ida e volta de região. |
| 2. Conjuntos e economia | Medir com as mesmas sementes e perfis a release e a candidata. Separar o aumento do número de conjuntos do efeito de juntar todos os pros que passaram pelo mesmo time. Recomendar manter conjuntos já publicados, seus membros e resgates como referência, com conjuntos novos identificados por elenco ou temporada. Avaliar decisões de catálogo e elegibilidade antes de trocar limites de teste. | Comparar tamanho, possibilidade de completar, custo e prêmios. O teste de soma passou de um teto provisório de 1.200 para 2.004 Pontos na candidata. Medir também E9a, que usa a relação entre Pontos de conjuntos e de partidas até o dia 90. Preservar resgates anteriores e comprovar uma concessão no máximo por conjunto em repetição, concorrência e upgrade. Se o impacto pedir outra regra de prêmio, submeter a decisão antes da mudança. |
| 3. Escada legada e replay | Comparar as transições 2→3, 4→5, 13→14 e 18→19 com a release. Corrigir os dados ou o cálculo que quebrou o salto mínimo vigente e preservar os identificadores. Para replay, fixar formações, táticas, filas e seeds idênticas nas duas versões. Comparar eventos de loja, vencedor e leitura do histórico salvo. | Escada legada atende ao salto documentado de 2% e a Carreira nova passa no validador. A previsão de Início, Mid e Late bate com as compras registradas. Corrigir divergências antes de regenerar a fixture. Qualquer resultado diferente mantém um caso reproduzível e uma justificativa relacionada às regras aprovadas. |
| 4. PostgreSQL isolado | Procurar em paralelo um executor Docker ou uma instância PostgreSQL de QA já disponível. Se o Docker local continuar inacessível, usar um ambiente isolado autorizado com dados sintéticos e integrações financeiras desligadas. Aplicar a candidata a um banco criado pela release de referência. | Conferir as 47 migrações, abrir contas criadas antes da atualização, validar inventário, decks, saldos e históricos e executar os casos pulados em SQLite. Verificar a versão efetiva do site por leitura antes de escolher a base definitiva. |
| 5. Candidata final | Reaplicar o patch numa cópia limpa, reexecutar as suítes do motor, API e web, conferir as artes na interface com API real e registrar hash, escopo e rollback. Conferir o prêmio semanal de Diárias e o texto do crédito mensal pendente. | Nenhuma falha sem resolução no escopo, imagens legíveis com arte oficial ou fallback verificado, smoke test da Ranked e registro dos fluxos exercitados. Esta build segue para a regressão transacional do B-010 após a aprovação desse lote. |

Para o playtest da candidata validada, usar contas sintéticas em desktop e celular. Com a conta nova, entrar no Pro Net antes de abrir os baús e editar a formação. Com a conta existente, abrir um deck salvo, ajustar filas Início/Mid/Late, jogar e comparar as compras no replay. Alternar de região, resgatar a semanal em uma conta elegível e voltar ao progresso anterior. Registrar em que ponto o jogador ficou sem entender o próximo objetivo, o estado do prêmio ou o destino de uma carta. No B-010, exercitar lances e trocas completos conforme o roteiro do Mercado.

Usar a referência de até 5% de E9a por perfil, com a [pendência anterior do perfil casual](../SPEC-DOTA86-016/spec.md) registrada ao comparar as versões. O crédito mensal pela Central, os Diamantes, a Loja VIP e a publicação seguem seus próprios checkpoints. Os limites atuais de ambiente impedem a conclusão da validação em PostgreSQL. O diagnóstico de catálogo, conjuntos, escada e replay pode começar com a candidata local após o aceite desta proposta. Atena integrou o plano, Indiano conferiu contratos e evidências técnicas, e Miyazaki revisou progressão e economia em consulta sequencial.

### B-010 · S-010 · Regressão de Leilão e Trocas

- Regressão técnica concluída na candidata r2, após autorização “autorizado”. Os 16 testes de PostgreSQL passaram, a troca foi concluída a 390 px e a venda de Axe foi confirmada após recarregar o navegador. A fricção do menu ao alternar contas e o reteste futuro com Diamantes estão registrados na [evidência do lote](../../evidence/MERCADO-060-B010.md).
- Usar um banco PostgreSQL isolado e quatro sessões sintéticas. Cobrir a abertura global para contas autenticadas e verificar a restrição de acesso em um cenário isolado com lista explícita de três contas e uma externa. Capturar versão, configuração, resposta da API, estado da interface, cartas, Pontos e lançamentos antes e depois. Usar `game.test_market` como base. Registrar passou, falhou ou bloqueado por cenário, com reprodução e reteste para defeitos corrigidos no lote.
- Leilão em Pontos. Criar anúncio, aceitar lance válido, recusar lance inválido e saldo insuficiente, cobrir oferta concorrente e reembolsar o licitante anterior uma vez. Verificar prorrogação, cancelamento quando permitido, expiração sem lance, taxa vigente, pagamento do vendedor e entrega ao vencedor. Dois processos de liquidação e reinício do worker devem convergir para uma transferência, um pagamento e a liberação da reserva. Conferir o resultado após recarregar.
- Trocas. Listar carta, propor, contrapropor, aceitar, recusar, cancelar e expirar. Verificar permissões e invalidação por perda de propriedade ou elegibilidade. Duas propostas concorrentes pela mesma carta só podem produzir uma transferência válida. Conferir os dois inventários, as propostas e as reservas aplicáveis.
- Cruzar Trocas com Leilão usando a mesma carta e verificar as regras de bloqueio existentes. Exercitar fluxos transacionais em desktop e celular. Reexecutar os fluxos centrais após integrar a carteira para comprovar que lançamentos de Mercado deixam Diamantes intactos.
- Playtest humano no build isolado validado pela Atena. Em desktop, anunciar, dar lance, cobrir o lance e consultar o desfecho. Em celular, propor e aceitar uma troca e consultar o inventário. Conferir saldo, destinatário e estado final após recarregar. Pedir ao jogador que aponte onde teve dificuldade para saber com quem ficou a carta, quanto pagou ou recebeu e se a operação terminou.

### B-011 · S-011 · Carteira local de Diamantes

Implementação local e ensaio sintético concluídos com 75 testes em PostgreSQL, registrados em [DIAMANTES-060-B011](../../evidence/DIAMANTES-060-B011.md). A conversão real segue desabilitada até a validação com a Central.

- Conversão unidirecional a **1 Marizete = 1 Diamante**, em quantidades inteiras positivas. Sem saque, conversão inversa ou transferência geral entre jogadores. Estorno técnico usa uma operação auditada. Registrar saldo disponível, reservas e origem de cada operação na identidade estável do jogador local.
- Adaptar intenção, cotação, confirmação, entrega assíncrona e reconciliação para a quantidade variável. Fixar quantidade e valor no orçamento, validar vínculo da conta e usar recibo único. Um timeout após débito permite retomar a mesma operação. Em concorrência, a conta recebe e gasta apenas o saldo devido. Testar quantidade alterada, repetição, duas confirmações, gasto simultâneo, entrega interrompida, erro de compensação e histórico.
- Ensaio de ponta a ponta com saldo sintético. Validar com a Central a identificação da origem do saldo e seu comportamento antes e depois do reset semanal. Até comprovar a origem, bloquear conversão real. Créditos de teste só convertem no ambiente isolado. Documentar vínculo de conta, exportação e reconciliação para um futuro provedor. Escolha de provedor e preço em reais ficam para uma etapa posterior.

### B-012 · S-012 · Loja VIP e migração das compras pagas

Implementação aprovada pelo usuário após o playtest e o ajuste da compra da skin. O QA com 82 testes aprovados em PostgreSQL e a revisão do cabeçalho com o saldo de Diamantes estão registrados em [LOJA-VIP-060-B012](../../evidence/LOJA-VIP-060-B012.md).

- Toda compra da Loja VIP usa Diamantes. A loja fica disponível para jogadores elegíveis. Dotinha+ é um produto da loja. A Loja comum mantém seu catálogo e seu fluxo de jogo.
- Skins de cartas ligadas à conta e à identidade-base da carta. Catálogo com preço fixo, prévia, equipar, desequipar e restaurar arte padrão. Aceite compara tipo, raridade, nível, atributos, habilidades, desgaste, poder, inventário e replay. Recusar compra duplicada no backend. A skin fica fora de Trocas e Leilão. Usar arte própria ou autorizada.
- Dotinha+ de **30/90/180 dias por 3/9/18 Diamantes** e melhorias elegíveis da Oficina por **1 Diamante cada**, com preços de outros grupos a confirmar. A **Melhoria do Baú** custa **1 Diamante** no próprio baú e será entregue no B-016. Auditar outras ofertas pagas, preservar dias restantes, melhorias adquiridas e desbloqueios por jogo. Pausar a criação de intenções dos produtos em migração, honrar cotações abertas pelos termos originais, reconciliar entregas e só então liberar a compra pelo novo meio. Validar que uma compra tem apenas um checkout ativo. Atualizar menu, chamadas no jogo, saldos e Manual.
- Itens oficiais de Dota 2 ficam para uma avaliação específica de permissões, integração, entrega e circulação de itens Steam. Vale o [Steam Subscriber Agreement](https://store.steampowered.com/agreement/) para a revisão dos direitos e transferências.
- Playtest humano no build isolado com saldo sintético. Abrir a Loja VIP sem assinatura, conferir os preços, visualizar, comprar e equipar uma skin e voltar à arte padrão. Depois abrir a oferta de Dotinha+. Pedir feedback sobre a distinção entre Marizetes e Diamantes, a visibilidade do saldo e a clareza da confirmação.

### B-013 · S-013 · Recompensas das missões

Implementação local, 119 testes aprovados em PostgreSQL e aceite do usuário registrados em [MISSOES-060-B013](../../evidence/MISSOES-060-B013.md). A ativação no site tem checkpoint separado.

| Semana qualificada no ciclo | Recompensa |
| --- | --- |
| 1ª | 1 baú + 111 Fragmentos |
| 2ª | 2 baús + 222 Fragmentos |
| 3ª | 3 baús + 333 Fragmentos |
| 4ª | 3 Diamantes |

- Cada missão diária concluída concede **55 Fragmentos**, uma vez por jogador, missão e dia no horário de Brasília. Uma diária concluída já rende o seu prêmio. Completar as três rende **165 Fragmentos**. Mostrar o valor por missão no painel e cobrir os cenários de uma, duas ou três missões concluídas, repetição da ação, recarga e virada do dia.
- Completar as três diárias em pelo menos **6 de 7 dias**, com a combinação atual de Combatente e Colecionador. Usar ciclos fixos de 28 dias em `America/Sao_Paulo`, com semanas de segunda a domingo. Semana perdida impede os 3 Diamantes no ciclo, e as semanas qualificadas seguintes continuam contando para os três primeiros prêmios. Exibir progresso, próximo prêmio e data de reinício. Os prêmios semanais somam 6 baús, 666 Fragmentos e 3 Diamantes em um ciclo completo, além dos créditos das missões diárias. As quantidades são iguais para assinantes e demais jogadores.
- Substituir os 60 Pontos semanais e o prêmio mensal legado na virada de segunda-feira. Proposta de migração: preservar resgates elegíveis de períodos legados encerrados antes do corte e operações já registradas. Conciliar recibos e pendências antes de fechar o trilho antigo. A semana e o mês encerrados após a transição seguem o novo programa desde o corte, com aviso prévio para o mês civil incompleto. Testar os casos de elegibilidade à beira da transição e explicar na interface como resgatar prêmios legados.
- Conceder prêmios atomicamente com unicidade por jogador, ciclo e faixa para as recompensas semanais e por jogador, missão e dia para os créditos diários. Baús entram na fila de abertura existente. Testar 5/7, 6/7 e 7/7, semana perdida, ciclo completo, virada de horário, duplicidade, interrupção, corte e jornada de ganhar e gastar. Antes de ativar, incluir os Fragmentos diários e semanais na simulação sobre Roleta, Forja, Dotinha+ e oferta de cartas.
- Playtest humano em ciclo simulado no build isolado. Conferir se o contador explica quando falta um dia, o efeito da semana perdida e onde abrir os baús ou gastar o saldo. Pedir feedback sobre frequência e esforço.

### B-014 · S-014 · Simulação de PvP com participação em Diamantes

Implementação e QA com 66 testes aprovados em PostgreSQL registrados em [PVP-060-B014](../../evidence/PVP-060-B014.md). O playtest humano foi aprovado pelo usuário em 2026-12-06 e o lote está aceito.

- Proposta para aceite do ensaio: uma desconexão do cliente mantém a disputa em andamento e permite reconectar para recuperar o estado. Antes do início, desistência ou expiração devolve ambas as reservas. Após o início, somente a desistência explícita ou o resultado válido do servidor determina o vencedor. Se a partida for interrompida sem resultado válido, devolver integralmente as reservas de ambos.
- Fluxo independente do PvP assíncrono e da Ranked. Convidar dentro das regras vigentes de bloqueio e moderação. Mostrar valor individual, total, taxa, prêmio, prazo e condições antes do aceite explícito de ambos. Reservar os dois valores antes de iniciar. A liquidação usa o resultado do servidor e ocorre uma vez. Avaliar diferença de poder, excesso de convites, conluio e contas alternativas.
- Premissa do ensaio: taxa de **10% do total**, com participações em múltiplos de 5 Diamantes. **5 + 5** paga **9** ao vencedor e retira **1** de circulação. Propor regras de desconexão e abandono antes do aceite do lote. Empate, recusa, expiração, partida sem início ou resultado inválido devolvem integralmente os valores reservados. Simular retomada e auditar disputas com saldos sintéticos.
- O B-014 cobre exclusivamente o ensaio isolado. Qualquer publicação depende de análise jurídica da mecânica concreta e autorização separada. Considerar origem e valor de uso da moeda, prêmio, comissão, peso de sorte e habilidade, idade e jurisdição. A [orientação do Ministério da Fazenda](https://www.gov.br/fazenda/pt-br/composicao/orgaos/secretaria-de-premios-e-apostas/apostas-de-quota-fixa/tire-suas-duvidas/jogos-online/que-tipos-de-jogos-on-line) trata do enquadramento em quota fixa. O [art. 50 do Decreto-Lei nº 3.688/1941](https://www.planalto.gov.br/ccivil_03/decreto-lei/del3688.htm#art50) inclui critério próprio de predominância da sorte. Caso a análise impeça a publicação, a alternativa proposta é desafio gratuito com prêmio fixo do jogo.

## Critérios detalhados da r5 · Aprovados

As mudanças de baús, melhorias pagas, combate, preparação e regionalização ampliam o roteiro. A r5 preserva o cursor do B-015 e o modo de aprovação por lote. Coordenação da Atena, com consulta sequencial de Indiano para contratos e Miyazaki para economia, combate e progressão.

| Lote | Entrega | Dependência |
| --- | --- | --- |
| B-016 · S-016 | Melhoria do Baú e Virar todas | Fluxo de abertura e carteira de Diamantes do B-011. |
| B-012 · S-012 | Grupos de melhorias elegíveis e checkout de Diamantes no local do bloqueio | Carteira B-011. |
| B-017 · S-017 | Probabilidade de vitória e inventário inimigo | Eventos de combate e replay existentes. |
| B-018 · S-018 | Loja por fase dentro de Preparar desafio | Validação de itens e previsão de compra da build. |
| B-019 · S-019 | Entrada regional e progressão independente | Manifesto da Carreira, elencos regionais e migração de progresso. |

### B-016 · Melhoria do Baú e Virar todas

Implementação local e QA registrados em [BAU-060-B016](../../evidence/BAU-060-B016.md): 173 testes em PostgreSQL, motor 220 e conferência na tela com API real. Playtest pendente. Três decisões para confirmar estão na evidência.

- Criar uma única **Melhoria do Baú**, por **1 Diamante**, que desbloqueia todos os botões de melhoria do baú, incluindo **Virar todas**. Oferecer a compra no controle bloqueado com preço e confirmação. Conceder o pacote inteiro uma única vez e preservar os benefícios já adquiridos por quem usou o fluxo anterior.
- Para quem tem a melhoria, habilitar **Virar todas** assim que os versos aparecerem. A ação revela apenas as cartas restantes. A abertura individual e a navegação básica continuam disponíveis.
- Aceite: conta sem melhoria vê o bloqueio e o preço, conta com melhoria usa todos os botões, compra repetida mantém um único débito e conta sem saldo mantém acesso ao fluxo individual. Testar com várias aberturas na fila, teclado e movimento reduzido. A ação revela somente o baú aberto e preserva quantidade e raridade registradas.

### B-012 · Melhorias por categoria e compra no botão bloqueado

- Migrar as demais melhorias pagas elegíveis para Diamantes com a carteira do B-011. Mostrar no próprio controle bloqueado **Desbloquear por N Diamantes**, com confirmação ali na tela, saldo e lista de benefícios. Em saldo insuficiente, indicar a quantidade que falta e abrir a conversão, com retorno ao mesmo controle. A Loja VIP pode oferecer o mesmo produto pelo mesmo checkout. A Melhoria do Baú segue por 1 Diamante no próprio baú, conforme o B-016.
- Inventariar os benefícios existentes antes de agrupar as famílias elegíveis, preservando os direitos adquiridos, dependências e caminhos de desbloqueio pelo jogo. Para quem já possui parte de um grupo, oferecer o pacote complementar com crédito pelos direitos existentes. Preços dos demais grupos e regra monetária desse crédito precisam de aprovação após o inventário.
- Aceite: conta sem melhorias, conta com parte do grupo, conta com todos os benefícios, desbloqueio pelo jogo em paralelo, saldo insuficiente, cancelamento, repetição e falha de entrega. Uma confirmação entrega o conjunto registrado uma única vez. No corte dos produtos elegíveis, concluir as intenções legadas pelos termos originais e usar Diamantes nas novas compras.

### B-017 · Combate e replay

Aceito pelo usuário em 2026-12-06. Implementação local e QA registrados em [COMBATE-060-B017](../../evidence/COMBATE-060-B017.md): modelo logístico por fase calibrado em 6000 partidas e validado em 3000 separadas (Brier 0,2193 contra 0,25), motor 228 testes, conferência na tela em 800 e 390 px e com replay antigo. Playtest pendente. Decisão a confirmar: early e mid ficam perto de 50% por desenho.

- Na barra que hoje representa vantagem em dano a estruturas, mostrar **Chance estimada de vitória**, com a porcentagem de cada time somando 100%. Calibrar com partidas simuladas pelo motor usando estado visível até o instante do replay, incluindo estruturas, fase, abates, heróis e itens já comprados. Validar em uma amostra separada de partidas. A estimativa atualiza por evento e usa o resultado definitivo somente no encerramento. Para replays sem dados suficientes, exibir a vantagem em estruturas com indicação de estimativa indisponível.
- Fixar cinco inventários inimigos, um por herói, inclusive fora da luta, morto ou sem itens. Exibir os seis espaços vazios com identificação do herói e texto acessível **Sem itens**. O histórico de compras segue o ponto atual da reprodução e regride corretamente quando o jogador volta na linha do tempo.
- Aceite: percentuais coerentes em estados equilibrados e desequilibrados, proporções complementares após arredondar, resultados finais e empates quando aplicável, navegação temporal, replay antigo e inventário vazio/com itens. Conferir as duas equipes e a largura de celular sem perder acesso aos retratos e itens.

### B-018 · Loja em Preparar desafio

Implementação local e QA registrados em [LOJA-FASE-060-B018](../../evidence/LOJA-FASE-060-B018.md): regra única de elegibilidade (`sellsIn`) igual à do motor, motor 234 testes, `test:shop`, testes da API e conferência na tela em 800 e 390 px. Playtest pendente. Decisões a confirmar: a loja lista só o que a conta tem, não há receitas no catálogo, item quebrado continua escolhível com aviso.

| Fila | Botão | Catálogo ao abrir |
| --- | --- | --- |
| Início | **Abrir Loja** | Itens elegíveis de Início. |
| Mid | **Abrir Loja** | Itens elegíveis do Mid. |
| Late | **Abrir Loja Secreta** | Itens elegíveis do Late. |

- Abrir o seletor dentro da preparação, lembrando o herói e a fila de origem. Usar a referência enviada para organizar busca, grade de ícones e agrupamentos. A loja terá composição, componentes e estilos próprios do Dotinha86. Cada item exibe nome, custo em ouro da partida, cópias disponíveis e condição de uso. Só mostrar categorias que existam no catálogo da fase. Selecionar um item o coloca na fila do deck e volta à preparação.
- Aceite: filtros do cliente e regras do servidor concordam. Selecionar, cancelar, voltar ao herói, trocar fase, usar teclado, abrir no celular, detectar carta indisponível e respeitar capacidade e ordem de compra vigentes. Salvar, reabrir a preparação e comprovar que a previsão bate com as compras em partida controlada.

### B-019 · Carreira com Pro Net regional

- Na primeira entrada no **Modo Carreira** com um deck completo salvo, abrir o seletor **WEU, EEU, CN, SEA, SA e NA**. Antes desse marco, preservar o tutorial introdutório com cartas emprestadas para o jogador montar seu primeiro deck. Ao selecionar, carregar Pro Net, circuito amador e caminho classificatório com jogadores e times da região escolhida. Reservar os confrontos internacionais para o TI e demais finais que realmente reunam regiões.
- Mostrar o nome da região como controle para trocar de trilha a qualquer momento. Persistir região ativa e progresso separado por conta, temporada e região. Ao voltar para uma trilha, restaurar seu progresso e suas recompensas elegíveis. Inventariar os elencos de cada região antes de expandir. Começar com SA de ponta a ponta, comparar com WEU e depois preencher as outras quatro. Preservar a dificuldade superior de WEU na calibração e trabalhar com dados verificados por evento.
- Contas existentes preservam IDs, cartas, decks, histórico, progressão regional e resgates. A recomendação é creditar o avanço do Pro Net global à primeira região escolhida na migração, uma única vez. As demais trilhas começam com Pro Net regional. Benefícios tutoriais concedidos por conta continuam únicos. Definir a relação de requisitos entre Pro Net, Amador e classificatórias e exercitar a migração antes de publicar.
- Aceite: conta nova sem deck, primeira escolha após salvar deck completo, conta antiga com progresso, troca SA → WEU → SA, persistência ao sair e entrar, conteúdo restrito à região nas etapas regionais, classificação ao TI e proteção contra repetição de prêmios.

### Checkpoints da r5

- Fechar o aceite visual e a confirmação da versão efetiva no B-015. O B-010 continua como próximo checkpoint. O destaque das missões será trabalhado com a interface do B-013.
- B-012 e B-016 dependem da carteira do B-011. B-017 e B-018 podem avançar sem a carteira. B-019 precisa de um piloto regional e verificação de migração antes da expansão. Preços dos demais pacotes e eventual mudança do escopo de finais internacionais têm checkpoint de decisão próprio. Publicação continua com autorização independente.
