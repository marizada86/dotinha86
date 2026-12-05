---
id: PLAN-DOTA86-060
spec_id: SPEC-DOTA86-060
revision: 3
status: ACTIVE
approval:
  mode: per-batch
  checkpoint: B-005
  status: APPROVED
  scope_approval: "plano aprovado por lote"
  checkpoint_approval: "autorizado"
---

# Roteiro de implementação

| Lote · etapa | Entrega | Aceite |
| --- | --- | --- |
| B-001 · S-001 | Pro Net jogável desde o início e reconstrução da curva de ensino. Ajustar guia, CTA, gate PvE e a entrada na modal. | Conta vazia joga pela Carreira, mantém ou edita a formação sugerida, recebe progressão e completa uma formação própria na saída. Conta existente preserva estado. Entrada da Ranked respeita suas regras atuais. |
| B-002 · S-002 | Decks visual e fechamento da preparação existente. | Desktop e celular: identificar posições, cartas, itens por fase e desgaste. Salvar no Decks, reabrir a mesma formação em Desafiar e confirmar que a previsão corresponde às compras do replay. |
| B-003 · S-003 | Temporada 2026, seis trilhas, classificatória e TI. Consumir inventário e povoamento de SPEC-059. Validar uma trilha ponta a ponta antes de expandir. | Trocar SA → WEU → SA preserva ambos os cursores, coleção e deck. Região nova fica mais acessível após evolução anterior. Europa fica no topo da dificuldade regional medida. Ao menos uma rota comprovada chega ao TI. Uma temporada de ensaio pode ser adicionada sem duplicar prêmio, alterar cartas já possuídas ou perder progresso antigo. |
| B-004 · S-004 | Combate, coleção, diárias, prêmios semanais e Plus. Integrar com a carteira central em ambiente autorizado. | Percurso curto concede prêmio semanal. Grind segue útil após a cota. Mês civil completo credita 3 Marizetes uma vez, valor cobre o plano de 30 dias, falha de entrega pode ser reprocessada e a virada do mês funciona nos diferentes calendários. |
| B-005 · S-005 | Piloto social. Pode avançar em paralelo após aprovação, com ambiente isolado e sem sobrepor dados de outros lotes. | Três contas convidadas e uma externa, em desktop e celular. Disputas simultâneas no PostgreSQL não duplicam carta nem Pontos. Aceite operacional do moderador e do responsável pela liquidação e expurgo. |
| B-006 · S-006 | Forja e cartas avulsas. | Item de raridade-base Comum recusado na Forja, inclusive inicial; item Raro elegível continua funcionando. Compras distintas chegam a cinco, repetição não cobra, sexta compra é recusada e a próxima janela reabre a cota. Tentativas simultâneas da mesma compra não concedem duas cartas. |
| B-007 · S-007 | Álbum expansível e detalhe da carta. | Expandir e recolher uma coleção mostra progresso e grade. Contagem não infla com duplicatas. Abrir pro, herói e item exibe seus dados. Voltar leva de volta à mesma coleção com rolagem e foco preservados, em desktop e celular. |
| B-008 · S-008 | Abertura de baús e pacotes. | No fluxo padrão, cada baú da fila tem cinco segundos até apresentar os versos. Uma carta só revela a identidade ao ser acionada. Raras ou superiores recebem efeitos por raridade. Testar teclado, movimento reduzido, benefícios explícitos e abertura de vários baús sem perder cartas nem conceder recompensas duas vezes. |
| B-009 · S-009 | Refinamento da Roleta. | A animação termina no prêmio registrado pela API. Recarregar ou repetir a requisição não duplica a recompensa. Chances da tela batem com a tabela do servidor. Comparar composição e valor esperado dos prêmios atuais e propostos antes de aplicar a tabela revisada. |

## Dependências e checkpoints

- **B-001** é o primeiro lote recomendado. Usar a estrutura do Pro Net existente e validar a menor jornada completa antes de escalar. O contrato de entrada da Ranked deve ser registrado em teste de regressão.
- **B-003** depende dos rosters auditados por evento. Ligar a expansão à evidência do outro plano e trabalhar com as seis trilhas visíveis. Manter WEU/EEU distintos, sem atribuir região a eventos unificados por inferência. Relatórios de simulação devem avaliar deck inicial aleatório, deck sem Plus em evolução, deck com Plus e deck de volta a uma região mais fácil. Um teste humano valida duração e se os saltos dão motivo para trocar de região.
- **B-004** pode desenhar e medir as diárias antes da integração, mas a entrega de Marizetes e a atualização de preços ficam condicionadas ao contrato aprovado com a carteira central e a um ensaio de sobrevivência ao reset semanal. A recomendação ainda está sujeita à aprovação da revisão econômica.
- **B-005** tem ensaio de acesso e Chat com quatro contas em desktop e celular. A disputa em Trocas, a liquidação do Leilão e a retenção do Chat passaram em PostgreSQL. Seguem pendentes os responsáveis e a confirmação das rotinas no ambiente do piloto.
- Revisão 2: B-006 a B-009 adicionados antes de qualquer implementação deste plano. B-007 e B-008 podem acompanhar B-002 por tratarem da jornada visual de cartas. Simular B-006 com B-004 e B-009 para medir o efeito conjunto na oferta de cartas, Fragmentos e baús. B-009 reaproveita o SPEC-047 e mantém seu checkpoint de ativação.
- Revisão 3 aprovada por lote. B-001 a B-003 estão implementados localmente, com playtests pendentes. A spec registra a intenção de trabalho em DRAFT. As operações de conta do SPEC-059, carteira central, publicação e abertura de pilotos seguem seus próprios checkpoints.
- [Evidência do B-001](../../evidence/PRONET-060-B001.md).
- [Evidência de Decks B-002](../../evidence/DECKS-060-B002.md). Playtest visual pendente.
- [Auditoria do povoamento do B-003](../../evidence/CARREIRA-060-B003-POVOAMENTO-2026.md) e [calibração e ensaio anual](../../evidence/CARREIRA-060-B003-CALIBRACAO.md).
- [Evidência do B-004](../../evidence/MISSOES-060-B004.md). Implementação local pronta, com crédito mensal e paridade de preços pendentes na Central. O checkpoint B-004 permanece aberto para o aceite financeiro.
- [Evidência do B-005](../../evidence/PILOTO-SOCIAL-060-B005.md). Inclui o ensaio da moderação e da retomada da liquidação em processos separados.
- [Painel de moderação no site](painel-moderacao.md). Entrega aprovada para a revisão de denúncias do piloto.
- [Painel de operação e rotinas do piloto](painel-operacao.md). Worker e painel verificados no Compose local com PostgreSQL.
- [Gestão de tipos de conta pelo painel](painel-contas.md). Concessão, revogação e auditoria conferidas no navegador com PostgreSQL do piloto.
- Participação sequencial: Atena coordenou e conciliou os planos. Indiano auditou código, contratos e operação. Miyazaki estruturou progressão, tutoria e playtests.

## Verificações desta auditoria

- O validador do manifesto conferiu 67 bots: 40 do Pro Net, cinco Amadores e 22 regionais.
- As suítes focadas de Carreira, Mercado e Chat selecionaram 21 cenários em SQLite isolado: 20 passaram e um teste de concorrência foi pulado porque exige PostgreSQL. O check do Django passou.
- O check web de Coleção passou. A evidência citada em SPEC-060 registra a validação anterior do pré-game no navegador. O estado publicado e o PostgreSQL ficaram sem verificação nesta rodada porque o daemon Docker local estava indisponível.
- Na revisão 2, a inspeção dos fluxos atuais confirmou a cota de avulsas, a permissão de forjar Comuns, o painel de detalhe já existente, a virada automática de cartas no overlay, a duração atual da arte do baú e os pesos vigentes da Roleta. Os checks anteriores são da auditoria r1. Os aceites específicos da revisão 2 serão executados nos lotes.
