---
id: PLAN-DOTA86-056
spec_id: SPEC-DOTA86-056
revision: 1
status: approved
origin: planned
approval:
  mode: per-batch
  checkpoint: B-001
  status: approved
  approved_by: "usuário"
  approved_at: "2026-12-04T09:09:49-03:00"
---

# Plano de voo — Pro Net e trilhas regionais

## Plano e recomendação

Completar primeiro a população e a auditoria de todos os eventos, times e jogadores do escopo aprovado. O dono escolheu todos os eventos competitivos verificáveis de Dota 2 em 2026, inclusive tiers 3/4 e qualificatórias abertas e fechadas. O universo do manifesto será rastreável pelas páginas de torneios/eventos; showmatches e exibições ficam fora. B-001 mede o volume e registra eventos/rosters não verificáveis antes da carga de cartas. Somente depois da população integral conectar o grafo de carreira, recompensas e progresso por trilha; calibrar bots fica no lote final. Não calibrar parcialmente.

Reutilizar `data/seed/teams.json`, `pros.json`, `engine/dota86/catalog.py`, `engine/dota86/pve.py`, `data/seed/pve_bots.json`, `Player.pve_cleared` e recompensas atuais como base. Confirmar compatibilidade antes de alterar contratos. Manter progresso independente em WEU, EEU, CN, SEA, SA e NA. Pro Net é um prólogo global antes da seleção.

## Sequência proposta

1. `S-001` — Preparar manifesto DRAFT: selecionar eventos por região, tiers, fontes e roster snapshots de 2026. Definir formato de IDs e política de jogadores que mudaram de time. Entrega: manifesto revisável sem alterar catálogo.
2. `S-002` — Auditar/popular todos os times participantes do manifesto e seus metadados de região, evento e tier. Conferir fonte e unicidade dos IDs.
3. `S-003` — Auditar/popular todos os jogadores dos rosters congelados, posição jogada/curada e pool de assinatura. Resolver todas as referências antes de montar qualquer bot.
4. `S-004` — Povoar times mistos do Pro Net e a estrutura de competições/adversários de cada trilha; verificar cobertura integral do manifesto e integridade do catálogo. Este checkpoint comprova que o conteúdo completo foi povoado. **Calibração continua vedada até o fim de S-004.**
5. `S-005` — Implementar trilhas intercambiáveis e progresso por região, preservando progresso linear antigo; incluir seleção, visibilidade da escada, repetição e recompensas de primeira conclusão. Ajustar contrato/API/interface somente no escopo aprovado.
6. `S-006` — Revisar modelo de recompensas e degraus de Poder do Deck com catálogo completo; corrigir economia/configurações necessárias por decisão aprovada. A calibração de bots começa apenas após os checks de população de S-004 e aceite de S-005.
7. `S-007` — Validar simulações de progressão/calibração das seis trilhas, auditoria de catálogo, migração, comportamento de alternância e experiência no navegador; registrar evidência e preparar playtest humano.

## Lotes propostos para aprovação

- `B-001`: S-001 — manifesto integral de eventos/rosters e estimativa de volume; sem edição de catálogo.
- `B-002`: S-002 a S-004 — população integral e auditoria de times, jogadores e adversários. Condição de saída: manifesto 100% coberto, fontes rastreáveis, zero referência órfã. Não calibrar neste lote.
- `B-003`: S-005 — grafo regional, escolha/alternância, migração e recompensas com critérios provisórios aprovados.
- `B-004`: S-006 e S-007 — calibração posterior ao conteúdo, revisão de recompensas, integração e evidências.

## Revisão de autorização

O proprietário escolheu aprovação por lote, aprovou cobertura de todos os eventos competitivos rastreáveis de 2026 (tiers 1–4 e qualificatórias abertas/fechadas) e determinou povoar tudo antes de calibrar. B-001 foi aprovado em 2026-12-04; os lotes seguintes continuam pendentes.

```yaml
mode: per-batch
checkpoints:
  - id: B-001
    status: approved
    approved_at: "2026-12-04T09:09:49-03:00"
    approved_by: "usuário"
    scope_revision: 1
    steps: [S-001]
  - id: B-002
    status: pending
    scope_revision: 1
    steps: [S-002, S-003, S-004]
  - id: B-003
    status: pending
    scope_revision: 1
    steps: [S-005]
  - id: B-004
    status: pending
    scope_revision: 1
    steps: [S-006, S-007]
```

## Impactos, recuperação e limites

- Impactos esperados: mudanças no catálogo de times/pros, dados de carreira, progressão/estado da conta, recompensas e telas de Carreira; possível migração aditiva para progresso por trilha.
- Recuperação: preservar backup/versão dos seeds e estado anterior; implementar migração reversível ou compatível e testar uma conta legacy parcial e completa antes de migrar dados do ambiente.
- Dependências externas, publicação, commit, merge e uso de fotos/logos oficiais permanecem fora do plano sem autorização própria.
- Limites: nenhuma calibração ou ajuste de bot até catálogo integral; nenhum número de recompensa/taxa de vitória se torna definitivo sem aprovação e evidência.
- Verificação em jogo e playtest são etapas separadas. Atena confere integridade técnica; o dono avalia diversão, dificuldade percebida e vontade de alternar regiões.

## Validação planejada

- Manifesto: eventos selecionados por região, participantes e rosters congelados com fontes primárias sempre que disponíveis.
- Catálogo: IDs únicos; equipe/pro existente; posições 1–5; pools válidos; participantes completos; sem órfãos.
- Migração: contas com progresso antigo 0, parcial e total preservam acesso e recompensas já concedidas, sem crédito retroativo duplicado.
- Progressão: escolha após Pro Net, troca de região sem perda, retorno ao mesmo ponto, desbloqueios, repetições e pagamentos únicos corretos.
- Depois de S-004: calibrar bots com dataset completo, medir progressão por poder e win rate, comparar gaps entre circuitos e avaliar a faixa europeia como a mais alta.
- Interface/API: carreira bloqueada/desbloqueada, celular e desktop, mensagens e replay coerentes, sem regressões em desgaste e recompensas.

## Estado e próximo checkpoint

Revisão 1 · S-001/B-001 autorizado e em execução, 0/7 etapas concluídas, 7 no total. Atividade: levantar o manifesto integral e estimar volume sem tocar nos seeds. Próximo: fechar o inventário, registrar fontes e lacunas e preparar B-002. Nenhuma carta foi povoada nem bot calibrado.
