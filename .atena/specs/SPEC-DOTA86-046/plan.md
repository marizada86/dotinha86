---
id: PLAN-DOTA86-036
spec_id: SPEC-DOTA86-046
revision: 3
status: approved
approval:
  mode: per-plan
baseline: "785320c"
---

# Plano de conclusão do Dotinha86

**Recomendação.** Padronizar **Dotinha86** como nome do jogo e **Dotinha+** como nome da assinatura no primeiro lote. Depois, fechar a Batalha rápida e estabilizar uma versão candidata para o playtest. Condicionar o MMR à base de jogadores e levar o restante da visão original em marcos posteriores.

## Estado conferido em 03/12/2026

| Frente | Situação |
| --- | --- |
| Jogo base | Coleção, Loja, decks, Oficina, Guia, Avisos, Perfil e Coleção em dois modos. Carreira de 25 etapas com bots calibrados, 346 cartas e Ranked assíncrona por índice. Partidas por lutas ligadas. |
| Ambiente dev | Último pacote documentado: `871b85ad1092`, migrações até `0032`, conforme o [DEV-r13](../../evidence/DEV-r13.md). O HEAD local `785320c` tem alterações posteriores. |
| Batalha rápida | O HEAD já traz `replay_fast`, botões, versão curta em etapa repetida e `Match.watched`. A [SPEC-045](../SPEC-DOTA86-045/spec.md) ficou desatualizada em relação ao código. O campo novo ainda não tem migração no repositório. A configuração local usa 20 batalhas completas e 300 Fragmentos. A comprovação de conclusão vem do cliente e merece teste específico. |
| MMR | A [revisão r2](../SPEC-DOTA86-019/revisao-r2.md) registra faixa 8,0, bot contando na calibração com ±10 e início com cinco defesas ativas. Há duas na última contagem documentada. |
| Loja e social | Bônus do baú aprovado em princípio, aguardando autorização para simular. Roleta, Amigos e Chat ainda exigem novas specs. O Discord já usa Dotinha86. Vínculo com conta, permissões e avisos do Fundador ainda pedem conferência ou integração. |
| Validação desta análise | Motor: 203 passaram e 1 falhou. O fixture do Manual não reflete os números atuais após a inclusão de `replay_fast`. Web: 12 scripts de checagem passaram. O build não pôde rodar porque o Vite está ausente na instalação local. A suíte da API não rodou porque a conexão ao Docker foi negada. |

## Lotes e critérios de saída

| Lote e etapa | Entrega | Condição de saída |
| --- | --- | --- |
| **B-001 / S-001** | **Dotinha86** no jogo e **Dotinha+** na assinatura, incluindo a documentação ativa, conforme a [spec](spec.md). | Os dois nomes aparecem nas superfícies vigentes do jogador. Inspeção a 360, 390 e 1440 px e testes do web. Verificar sessão, rotas e a assinatura existente com o mesmo produto e benefícios. |
| **B-002 / S-002** | Encerrar a sobra do B-007 antigo. Reconciliar a SPEC-045 com o HEAD, confirmar se valem as 20 batalhas e 300 Fragmentos, a regra para partidas antigas e a versão curta. Gerar migração de `Match.watched`, atualizar Manual, Guia, fixture e patch. | Migração em banco limpo e em cópia de teste com esquema 0032, suite da API e build verdes. Verificar conclusão, idempotência, dono da partida, controles bloqueados/liberados, tutorial, replay e partidas encurtadas. Validar progresso com dados de teste. |
| **B-003 / S-003** | B-011 antigo. Baús comuns, incluindo os gratuitos, com seis cartas e 20% de chance de uma sétima, Rara ou melhor, conforme a [SPEC-042](../SPEC-DOTA86-042/spec.md). | Registrar critérios de economia e efeito sobre tempo para completar o deck. Conferir a resposta da API, o lançamento no Ledger e a Loja no navegador. Adiar Fragmentos e pacote de três cartas. |
| **B-004 / S-004** | Organizar a passagem para o site central. Conferir o que já existe para carteira, planos de 3/6 meses, produtos de Melhorias, métricas/faixas de MMR, aviso de pagamento e vínculo Discord com cargo Membro. Coordenar o nome público **Dotinha+** no catálogo e nos textos vigentes do site. | Cada integração tem pendência, responsável e aceite ponta a ponta. Para Dotinha+, conferir a exibição no site e a correspondência com `dota86_vip`. Para o Fundador, conferir a fila de comunicações e a data configurada de 02/01/2027. Confirmar papel do bot e vínculo/desvínculo do Discord. |
| **B-005 / S-005** | B-009 antigo. Completar API/migração, telas, medalhas e métricas do MMR assim que a população permitir. | Pelo menos cinco defesas ativas em 14 dias, com faixa 8,0, bot contando provisoriamente e ±10, calibração de 10 partidas e histórico V/D preservado. Testar população pequena, limite por defensor e fallback. |
| **B-006 / S-006** | Consolidar versão candidata no dev e realizar o [playtest M1.4](../SPEC-DOTA86-007/roteiro-playtest-2026-12.md) ao fim dos lotes dessa versão. | Registrar hash e migrações aplicadas, confirmar perfil e conta normais, rodar testes e smoke no PC/celular. Depois, 3–5 pessoas, com ao menos três novatos, testam o onboarding e o Amador. Medir travas, entendimento da batalha, tempos e dificuldade. Corrigir bloqueios e repetir tarefas afetadas. |
| **B-007 / S-007** | Preparar a decisão de abertura e ordenar o pós-beta. | Revisar uso de ativos e oferta do Fundador, registrar decisão de lançamento e aprovar marcos posteriores. |

**Ordem recomendada.** B-001 → B-002. Preparar B-004 em paralelo com o restante da versão candidata. Rodar B-003 quando a simulação for liberada. Se ainda faltarem defesas para B-005, registrar o MMR como pendência explícita da versão candidata e pedir aprovação para validar Carreira e onboarding ao fim dessa versão. A aceitação final da Ranked continua no B-005.

## Pendências que ficam no roteiro

- **Produto e conteúdo.** Encerrar a revisão visual da Loja, Oficina, medalhas e mobile. Revisitar times regionais e abertos, cores, logos e táticas após medir o catálogo atual. Conferir verso e efeitos planejados antes de abrir uma encomenda de arte.
- **Roleta e social.** Especificar Roleta só depois de medir a economia e definir seu papel. Priorizar Perfil completo e Amigos. Tratar Chat após ter um fluxo de denúncia, bloqueio e moderação.
- **Visão original.** M3 Mercado vem após validar a economia e o núcleo do jogo. Começar por uma operação de troca com auditoria e teste de concorrência, depois ofertas, leilão e lista de desejos. Para M4, completar a integração comercial e validar temporada de 90 dias, reset parcial e passe cosmético. Patrocínio e Coringa voltam à pauta após os marcos principais.
- **Playtest.** O plano original usava 15 minutos para deck e primeiro circuito juntos. O roteiro r3 usa 15 minutos para montar o deck e 25 minutos até vencer o Amador. Recomenda-se aprovar o r3 e usar fichas por participante, registrando ajuda necessária e resposta sobre dificuldade e clareza.

**Checkpoint.** Plano r3 com aprovação única para a execução local do escopo planejado, registrada em 03/12/2026. B-001 e B-002 aceitos localmente. B-003 aceito localmente com 6 cartas + 20%; o dono ampliou a meta do E2 para 30–65 dias. B-004 tem a passagem da Central pronta. B-006/B-007 têm os critérios de teste e abertura. B-005 continua condicionado a cinco defesas ativas. [Evidência por lote](../../evidence/CONCLUSAO-r3.md).

## Sequência de execução

1. S-001 - Padronizar Dotinha86 e Dotinha+.
2. S-002 - Fechar a Batalha rápida.
3. S-003 - Simular o bônus da Loja.
4. S-004 - Coordenar as integrações com o Marizverso.
5. S-005 - Completar o MMR quando houver defesas ativas suficientes.
6. S-006 - Validar a versão candidata e fazer o playtest.
7. S-007 - Preparar a decisão de lançamento aberto.

## Approval record

```yaml
mode: per-plan
checkpoints:
  - id: PLAN
    status: approved
    scope_revision: 3
    approved_by: "usuário"
    approved_at: "2026-12-03T17:14:37-03:00"
```
