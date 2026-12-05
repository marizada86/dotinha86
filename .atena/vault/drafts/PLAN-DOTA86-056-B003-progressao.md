---
id: PLAN-DOTA86-056-B003-DRAFT
parent_plan: PLAN-DOTA86-056
revision: 1
status: DRAFT
origin: approved-batch-proposal
---

# B-003 — Pro Net, trilhas e progresso da Carreira

## Autorização e decisões herdadas

- Aprovação por lote (`per-batch`); este lote está **PENDENTE**. A aprovação autorizará apenas o escopo abaixo.
- Usar os dados já aprovados dos 35 times recomendados e os 37 snapshots/180 cartas adicionados em B-002. Não reabrir a pesquisa anual nem acrescentar times neste lote.
- Povoar/implementar a progressão antes de qualquer calibração. Não alterar valores de poder, seeds de calibração, alvos de vitória ou quantidades/raridades econômicas para balancear.
- Manter esta proposta como DRAFT; a aprovação do lote não promove intenção de jogo a CANON.

## Objetivo

Substituir a escada linear de 25 partidas por um prólogo Pro Net e seis trilhas alternáveis (WEU, EEU, CN, SEA, SA e NA), com progresso independente, adversários ligados aos dados povoados e recompensa garantida na primeira conclusão de cada competição. A estrutura deve aceitar novos eventos e roster snapshots sem refazer o modelo de progressão.

## Escopo executável proposto

1. **Pro Net:** adicionar um prólogo antes do Circuito Amador, dividido em quatro fases progressivas, com dez adversários por fase (40 desafios), conforme decisão do usuário.
   - **Fase 1 — aleatório sem itens:** vários adversários/times sorteados, heróis aleatórios e nenhum item equipado.
   - **Fase 2 — aleatório com itens:** times e heróis continuam aleatórios; adversários passam a usar itens.
   - **Fase 3 — funções corretas:** composição de heróis respeita as funções/posições esperadas, mantendo o estágio de progressão de itens definido no manifesto.
   - **Fase 4 — pros nas posições corretas:** lineups usam cartas de pro-player do catálogo, em suas posições corretas; a proposta original de combinar jogadores de organizações diferentes continua valendo para os times Pro Net.
   Não alterar regras/estatísticas de cartas para criar a facilidade das primeiras fases; a acessibilidade vem da composição aleatória e da ausência/força de itens.
2. **Circuito Amador:** os times adversários passam a usar carta de time, além do lineup de jogadores. Essa regra é específica do Circuito Amador; demais trilhas seguem o manifesto de cada competição.
3. **Trilhas regionais:** criar seis sequências com IDs estáveis, etapas associadas a competições/regiões e lineups que referenciem snapshots específicos. WEU e EEU ficam separadas no manifesto da Carreira, sem inferi-las do `Team.region=EU`. Um time/evento só entra numa trilha quando a associação estiver sustentada pelos dados disponíveis.
4. **Cobertura desta entrega:** implementar as etapas que os 35 times aprovados e seus snapshots sustentam. A lista aprovada tem 8 times EU, 11 SA, 3 CN, 1 SEA, 1 NA e 2 WORLD. Portanto, SEA e NA terão progressão inicial curta; WORLD e Europa sem divisão verificada não serão atribuídos artificialmente. O modelo deve permitir expansão posterior.
5. **Troca e persistência:** após concluir o Pro Net, liberar as seis trilhas; permitir alternar entre elas sem perder o último estágio concluído de cada uma. Contas antigas entram com o prólogo já dispensado para evitar replay obrigatório.
6. **Migração conservadora:** preservar `pve_cleared` e registros/recompensas históricos como legado. Para contas existentes, registrar uma única migração versionada, liberar o conteúdo novo sem exigir replay do prólogo antigo e iniciar cursores regionais em zero; não atribuir clears a região sem evidência e não conceder recompensas retroativas. A migração deve ser idempotente e compatível com contas sem progresso.
7. **Recompensas:** registrar clears/recompensas por etapa e por trilha para impedir duplicação ao alternar ou repetir. No primeiro clear de cada competição, oferecer uma carta garantida, ainda não coletada, ligada ao roster daquela competição. Se não houver carta elegível, conceder somente as recompensas de primeira vitória já existentes e registrar a exceção; não inventar conversão nem fixar quantidades, raridades ou taxas de drop neste lote. Repetições continuam usando as recompensas/limites atuais.
8. **Integração:** ajustar serviço/API, desbloqueios dependentes da Carreira e tela atual `web/src/pages/Pve.jsx` para exibir fases do Pro Net, Circuito Amador, seleção/troca de trilha, avanço e recompensa. Preservar compatibilidade com achievements, replay, limites diários e clientes existentes.

## Critérios de aceitação

- O Pro Net aparece antes do Circuito Amador e entrega 40 desafios na progressão: aleatório sem itens → aleatório com itens → heróis nas funções certas → pro players nas posições certas, com dez adversários em cada fase.
- Os desafios aleatórios do Pro Net não equipam carta de time; adversários do Circuito Amador usam a carta de time correspondente.
- As seis trilhas podem ser selecionadas conforme a regra de desbloqueio, mantêm cursores separados e retomam o avanço correto após alternância.
- Contas novas desbloqueiam as trilhas ao concluir as cinco etapas Pro Net; contas antigas não precisam repetir o prólogo para acessar as trilhas.
- Nenhuma etapa regional usa time sem vínculo regional/evento sustentado pelo manifesto; WORLD e EU não são inventados como regiões.
- Cada primeiro clear tem um registro único por conta e competição; alternar trilha/repetir não duplica carta ou prêmio. Uma competição sem carta elegível mantém apenas o prêmio atual de primeira vitória e fica auditável.
- Contas com progresso legado 0, parcial e total mantêm histórico/recompensas, não recebem prêmio retroativo, não precisam repetir o conteúdo antigo para acessar o conteúdo novo e não são migradas duas vezes.
- Endpoints, tela, achievements, replay e limites/recompensas existentes seguem coerentes; conteúdo e progressão carregam sem referências órfãs.
- Nenhum parâmetro de calibração, valor de poder ou balanceamento é alterado.

## Impactos e recuperação

- Dados: novo manifesto da Carreira; novo estado por prólogo/trilha/competição; cursor antigo preservado. Seeds de lineup existentes devem manter chaves legadas ou ter migração explícita e verificável.
- Economia/coleção: o primeiro clear passa a incluir uma carta além dos recursos atuais; isso acelera a coleção e pode alterar a disponibilidade de cartas em outras atividades. Quantidades, raridades e calibração continuam fora deste lote.
- Persistência: migração de banco aditiva e idempotente; rollback documentado. Não apagar nem reescrever clears/recompensas históricos.
- Serviço/interface: mudanças na validação de etapa, seleção, recompensas e exibição de progresso; conferir dependentes que leem `pve_cleared`.
- Recuperação: reverter manifesto/UI/serviços e manter a coluna/registro legado; migração não pode exigir destruição de dados para rollback.

## Fora do lote e pendências visíveis

- Calibração de bots, Poder do Deck, taxa de vitória, dificuldade final WEU/EEU e economia/drop.
- Pesquisa ou adição de outros times/eventos fora da tabela recomendada de 35. Assim, **a duração/variedade pretendida para SEA e NA não fica atendida nesta entrega**; ampliar essas regiões exige revisão de escopo e outro checkpoint.
- Preencher dados faltantes de `signature_pool`/arte, atribuir os 2 times WORLD ou separar EU entre WEU/EEU sem fontes confiáveis.
- Garantir upgrade de coleção em toda repetição; o upgrade garantido vale somente no primeiro clear e depende de carta elegível.
- Playtest subjetivo, publicação, commit, merge, deploy ou assets oficiais.

## Plano de voo e validação

- **S-005a:** definir manifesto executável das quatro fases do Pro Net, número/IDs dos adversários, regra de sorteio e carga de itens; mapear as cartas de time do Circuito Amador; conferir cobertura e vínculos nos dados aprovados.
- **S-005b:** implementar Pro Net, trilhas, estado independente e migração legada idempotente.
- **S-005c:** implementar clears/recompensas únicas e integrar serviços, dependentes e tela.
- **S-005d:** validar catálogo/manifesto, contas legadas (0/parcial/total), troca de trilha, clear/repetição, recompensas e interface; registrar evidência. Não executar calibração.

## Aprovação

**B-003 aprovado pelo usuário em 2026-12-04.** Escopo aprovado: quatro fases do Pro Net e dez adversários por fase (40 desafios no total), Circuito Amador com carta de time, seis trilhas, migração compatível, recompensas únicas no primeiro clear e integração sem calibração. A ampliação de SEA/NA permanece fora deste lote conforme o recorte previamente escolhido (35 times recomendados).
