---
id: "SPEC-DOTA86-058"
title: "Usabilidade de coleção, deck e leitura de combate"
revision: 2
status: "approved"
origin: "planned"
implementation_preceded_spec: false
created: "2026-12-04"
canonical_refs:
  - PLAN-DOTA86-005
  - PLAN-DOTA86-007
  - PLAN-DOTA86-008
  - PLAN-DOTA86-012
sources:
  - ".atena/evidence/AUDIO-DOTA86-2026-12-04-analise.md"
  - ".atena/evidence/AUDIO-DOTA86-2026-12-04.txt"
  - ".atena/evidence/AUDIO-DOTA86-2026-12-04-13-43-29-analise.md"
  - ".atena/evidence/AUDIO-DOTA86-2026-12-04-13-43-29.txt"
  - ".atena/evidence/AUDIO-DOTA86-B001-RECONCILIACAO-2026-12-04.md"
---

# Usabilidade de coleção, deck e leitura de combate

**Maturidade do conteúdo:** DRAFT r2. Estado operacional `approved`; o usuário aprovou somente B-001 (S-001). Isso não promove conteúdo a CANON nem aprova os lotes seguintes.

## Objetivo

Concluir os ajustes de usabilidade explícitos nas duas gravações sem duplicar preparação de desafio, carreira ou replay já planejados. O jogador deve distinguir coleção de combate, percorrer e entender cartas e pro-players, achar cartas por posição, atributos e fase, compreender os estados de itens/adversários e reparar apenas o grupo escolhido. A integração MMR segue SPEC-DOTA86-019 r2 e seu gate.

## Contexto e evidência

- A [análise da gravação](../../evidence/AUDIO-DOTA86-2026-12-04-analise.md) separa falas afirmadas, ideias e assuntos incidentais; a transcrição integral é ASR DRAFT, sem timestamps/diarização.
- A [análise da segunda gravação](../../evidence/AUDIO-DOTA86-2026-12-04-13-43-29-analise.md) registra pedidos de navegação visual de coleção, detalhes de cartas/pro-jogadores e revelação de baú; ideias de economia e regras de combate permanecem fora do escopo executável. Também é ASR DRAFT sem timestamps/diarização.
- [SPEC-DOTA86-055](../SPEC-DOTA86-055/spec.md) r2 cobre preparação, retratos, filas por fase e alerta de itens quebrados. B-004/B-005 registram implementação; validação integrada/playtest B-006 continuam pendentes na conversa proprietária.
- [SPEC-DOTA86-056](../SPEC-DOTA86-056/spec.md) r4/B-003 concluiu progressão de trilhas; dificuldade/calibração não foi medida.
- [SPEC-DOTA86-023](../SPEC-DOTA86-023/spec.md) cobre replay, barra de vantagem, 1×/2× e pulo para resultado.
- [A revisão r2 da SPEC-DOTA86-019](../SPEC-DOTA86-019/revisao-r2.md) registra a decisão posterior do dono: manter 10 partidas, contar bot em uma das dez sem dobro e iniciar M5.2–M5.4 só com pelo menos cinco defesas ativas. A base `spec.md` ainda diz o contrário sobre bot; a revisão r2 governa a proposta e a inconsistência fica explícita. O “15” incerto do áudio não altera os dez.
- PLAN-DOTA86-007/023/024 fixa produto e preço atuais; PLAN-DOTA86-012 aprova baús. Mudanças referidas no áudio conflitam com esses registros.
- Há alterações locais não commitadas e etapas em outras conversas nos mesmos caminhos. Nenhum arquivo compartilhado será substituído; cada diff será conferido antes de editar.

## Escopo

1. Após B-006, mapear lacunas reais do áudio contra trabalho aprovado/em andamento.
2. Melhorar busca/montagem por posição/função, atributo e fase. Uma tática pode sugerir cartas compatíveis que o jogador possui, sem sobrescrever seleção/deck salvo.
3. Mostrar carta quebrada como indisponível/esmaecida com texto/ícone; nenhum estado depende só de cor.
4. Oferecer reparo por favoritos ou seleção de lote/filtro, com resumo de quantidade/custo e confirmação. Reparo em massa nunca é automático.
5. Exibir nível relativo do desafio com rótulo, ícone e cor, usando escala de força existente. Percentual de vitória só após calibração e validação.
6. Preservar batalha detalhada, 2× e resultado de SPEC-023. Ajustar densidade somente após playtest confirmar que resumo melhora compreensão sem eliminar contexto.
7. Integrar MMR apenas conforme SPEC-019 r2 e depois de comprovar cinco defesas ativas. Se o gate não passar, adiar M5.2–M5.4.
8. Validar integração e recolher feedback humano sobre clareza, dificuldade percebida e vontade de continuar.
9. Dar à coleção uma navegação organizada, visual e contínua; permitir abrir detalhes da carta e do pro-player com informações confirmadas pelos dados existentes.
10. Avaliar revelação de cartas de baú viradas com ação de revelar todas e sinal visual de raridade, sem alterar as recompensas nem introduzir custo para pular.

## Fora de escopo

- Alterar preparação, Early/Mid/Late, retratos ou filas cobertos por SPEC-055; só tratar lacunas residuais após B-006.
- Reabrir trilhas/catálogo/migração concluídos por SPEC-056 B-003.
- Alterar preço/recompensas VIP, converter baús em pacotes ou mudar contagens; requerem revisão de economia, decisão e canon próprios.
- Alterar calibração MMR de 10 para 15, resetar rating ou mudar regras de SPEC-019 sem revisão própria.
- Reset global de contas, permissões/admin ou autenticação. Gates independentes.
- Cartas customizáveis, arte nova, outros jogos, commit, publicação ou deploy.
- Regras de distribuição/composição das lutas por rota, solos/estatísticas de lane ou ajuste de durabilidade, desgaste, recompensa, ritmo de grind, limites diários, preço e monetização. Exigem diagnóstico e revisão própria.
- Campos profissionais sem fonte/estrutura disponível, conteúdo de catálogo novo ou animação/cosmético novo; identificar lacunas antes de propor qualquer dado/arte.

## Decisões propostas

| Decisão | Recomendação | Evidência/motivo | Estado |
| --- | --- | --- | --- |
| Sugestão de deck | Suggest-only; só aplicar após escolha e salvar | Evita sobrescrever deck; áudio pede sugestão usando cartas possuídas | DRAFT |
| Carta quebrada | Cinza + rótulo/ícone; indisponível até reparar | Confirmação no áudio e regra de acessibilidade PLAN-008 U2 | DRAFT |
| Reparo | Favoritos/lote/filtro com custo e confirmação | Reparar o que foi selecionado, sem gasto acidental | DRAFT |
| Nível do desafio | Categoria por força relativa; texto/ícone além da cor | Career ainda não foi calibrada | DRAFT |
| Replay | Preservar 2×/pulo/detalhe; testar mudança de densidade | Explicação explícita do owner e critério humano de SPEC-023 | DRAFT |
| MMR | Usar a decisão registrada na revisão r2 (dez, bot conta sem dobro, cinco defesas para construir); resolver a divergência da base antes de integrar | Revisão r2 posterior e MMR-r4; áudio diz “acho 15” | DRAFT |
| Coleção | Gaveta/lista categorizada, imagens e detalhe em contexto; distinguir coleção de combate | Pedido explícito para achar cartas sem voltar telas e consultar detalhes | DRAFT |
| Perfil de pro-player | Mostrar heróis de assinatura por posição e demais dados existentes; definir lacunas antes de ampliar catálogo | Pedido explícito; parte dos campos está pouco inteligível no ASR | DRAFT |
| Baú | Avaliar cartas viradas, revelar todas e sinal de raridade; preservar contagem/recompensa atual | Ideia concreta em conversa, sem decisão de monetização | DRAFT |
| Reparo de comuns | Testar exclusão de itens comuns e avaliar efeito na economia antes de decidir | Owner chamou isso de primeiro teste, não regra final | DEFERRED |

## Gaps

### BLOCKING

- Nenhum para preparar a proposta em DRAFT. A spec não é executável até escolha do modo/checkpoint.

### RESOLVABLE

- Campos disponíveis para filtro: recomendação de reutilizar dados existentes; se faltar metadado, expor lacuna sem migrar no mesmo passo.
- Limiares do nível de desafio: derivar da escala existente e conferir; sem faixa validada, usar rótulo neutro.
- Sobreposição com B-006 e diffs compartilhados: comparar no início e excluir trabalho coberto.
- Dados confirmados para detalhe de carta/perfil e comportamento atual da revelação de baú: inventariar campos/componentes; sem fonte, não exibir valores inferidos.
- Navegação já entregue em outra etapa/conversa: conferir árvore e B-006/estado proprietário antes de definir os arquivos restantes.
- MMR: comprovar cinco defesas ativas com evidência autorizada; sem gate, manter integração adiada.

### DEFERRED

- VIP/Marizetes/quests e conversão de baús em pacotes — plano de economia, decisão explícita e simulação próprios.
- Economia de desgaste/grind, recompensa após limite diário, duração/skip pago de abertura, pacote fundador e modelo só com cosméticos — revisão de economia e aprovação explícita próprias.
- Luta por rotas, solo kills, formação por fase e gráficos de combate — diagnóstico do motor e revisão de combate separada.
- Métricas de pro-player além dos campos existentes — definir fontes antes de especificar.
- Reset coletivo — fora desta spec; SPEC-057 cobre só a própria conta Playtester.
- Percentual de vitória antes de calibração, cartas customizáveis e novos jogos.

## Critérios de aceitação

- [ ] Filtros por função/posição, atributos e fase usam os dados existentes e não oferecem cartas não possuídas quando posse for necessária.
- [ ] Sugestão por tática não altera deck até escolha/salvamento explícitos; partida usa deck confirmado.
- [ ] Carta quebrada é identificável por texto/ícone/teclado, não apenas cor, e não entra em seleção inválida.
- [x] Preview do reparo mostra exatamente cartas e custo; cancelar não altera saldo/durabilidade; aplicar afeta somente seleção confirmada. Evidência: `../evidence/AUDIO-DOTA86-S003-2026-12-04.md`.
- [x] Rótulos de dificuldade têm legenda e correspondem às faixas; sem calibração não há porcentagem numérica. As faixas de grande diferença são heurísticas e ainda precisam de feedback/calibração. Evidência: `../evidence/AUDIO-DOTA86-S004-2026-12-04.md`.
- [ ] Coleção tem navegação visual/categorizada; abrir carta ou jogador mostra detalhes confirmados pelo catálogo sem perder o contexto.
- [ ] Perfil indica heróis de assinatura por posição usando dados existentes; dados ausentes aparecem como lacuna, sem conteúdo inventado.
- [ ] A interação de baú pode ser avaliada com cartas viradas, revelar todas e distinção acessível de raridade, mantendo contagem e prêmio atuais.
- [ ] Replay mantém 2×, pulo e resultado; mudanças de densidade têm feedback humano registrado.
- [ ] MMR, se elegível, segue SPEC-019 r2/gate; senão fica explicitamente adiado.
- [ ] Checks focados, regressões, desktop/celular e feedback humano são registrados sem substituir planos de outras conversas.
- [ ] Economia, contagens de baús, reset coletivo e permissões não são alterados por esta spec.
- [ ] Regras de combate por rota, durabilidade, custos, recompensas, grind e monetização permanecem inalteradas nesta spec.

## Impacto

### Sistemas/caminhos possíveis

- UI: `web/src/pages/Decks.jsx`, `web/src/DeckLanes.jsx`, `web/src/pages/ChallengeModal.jsx`, páginas de coleção/Oficina — só após inspeção dos diffs compartilhados.
- Página/componentes de coleção, detalhes de carta/pro-player e abertura de baú — identificar implementação atual e diffs antes de delimitar arquivos.
- Regras: `engine/dota86/strength.py`, `engine/dota86/economy.py`, `api/game/pvp.py` e migrações apenas se SPEC-019 exigir e o gate passar.
- Validação: testes focados existentes de API/motor/front, browser manual desktop/celular e playtest.
- Persistência nova apenas em `.atena/specs/SPEC-DOTA86-058/` e estado desta conversa.

### Impacto canônico

Nenhuma promoção CANON esperada. Preços, prêmios, pacotes/baús e regras MMR exigem aprovação explícita da revisão/conteúdo correspondente. Esta revisão não autoriza mudar conteúdo profissional ou criar campos de catálogo sem fonte validada.

## Riscos

- Arquivos com trabalho concorrente: comparar diffs e alterar somente após checkpoint; nunca restaurar arquivo inteiro.
- Sugestão pode ignorar posse/estado: validar antes de salvar.
- Reparo em massa pode gastar Fragmentos: preview, custo e confirmação.
- Cor pode induzir erro: rótulo/ícone/legenda.
- Win rate não calibrada pode prometer dificuldade errada: usar categorias.
- ASR sem speaker ID/timecodes: não promover fala ambígua nem dados incidentais.

## Reconciliação

Ao concluir, registrar arquivos, checks, evidência e feedback humano. Não editar HANDOFF/estado de outras conversas, canon, economia, dados de contas ou permissões nesta spec.

## Estado de implementação

Origem `planned`, implementação após a spec e autorização do checkpoint. S-002–S-004 concluídas em B-002. S-005–S-007 aguardam aprovação do B-003. Não é reconciliação post-hoc.

