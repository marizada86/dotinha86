# Tarefas — SPEC-DOTA86-058 r2

## Tarefas planejadas

- [x] T1 — Confirmar B-006, comparar diffs e classificar pontos das duas gravações frente a SPEC-055/056/057/019 e demais planos.
  - Evidência: matriz cobertura/lacunas/hipóteses/conflitos; sem substituir arquivo compartilhado.
  - Resultado: B-006 pendente em outra conversa; matriz registrada em `AUDIO-DOTA86-B001-RECONCILIACAO-2026-12-04.md`.
- [x] T2 — Busca por posição/função, atributo e fase; sugestões táticas só com cartas possuídas e escolha/salvamento explícitos.
  - Resultado: filtros de atributo/posição e fila contextual; prévia tática exige escolha e salvar separado; deck persistido ficou igual no check. Ver `../evidence/AUDIO-DOTA86-S002-2026-12-04.md`.
  - Evidência: verificação de posse, seleção, salvar e cancelar.
- [x] T3 — Reparo por favoritos/lote/filtro com custo, preview e confirmação; cancelamento sem mutação.
  - Resultado: seleção de lote até 60, resumo/custo por item, confirmação exata e atualização somente dos escolhidos; sem mudança de preço. Ver `../evidence/AUDIO-DOTA86-S003-2026-12-04.md`.
  - Evidência: build, 8 testes de reparo e fluxo visual de selecionar/cancelar/confirmar em conta playtester.
- [x] T4 — Nível qualitativo por força relativa com texto/ícone/cor; manter replay 2×/pulo/resultado.
  - Resultado: quatro faixas relativas ao Power Deck com nome do adversário colorido, setas e legenda; replay/barra preservados. Limiares extremos são heurísticos e ainda sem calibração. Ver `../evidence/AUDIO-DOTA86-S004-2026-12-04.md`.
  - Evidência: build e tela do Modo Carreira em viewport desktop, sem iniciar partida.
- [ ] T5 — Navegação contínua/categorizada da coleção, imagens e detalhe de carta.
  - Evidência: componentes/campos existentes, uso de teclado/toque e retorno sem perder contexto.
- [ ] T6 — Detalhe de pro-player com heróis de assinatura por posição e demais informações existentes.
  - Evidência: origem de cada campo; lacunas declaradas, sem conteúdo inventado.
- [ ] T7 — Avaliar cartas viradas, ação de revelar todas e sinal acessível de raridade no baú.
  - Evidência: contagem/recompensas atuais preservadas; sem pulo pago/alteração de economia.
- [ ] T8 — MMR só se cinco defesas ativas e checkpoint SPEC-019 válidos.
  - Evidência: resolver a divergência da base SPEC-019 contra a decisão posterior na revisão r2; cumprir gate de cinco defesas, S1–S4, API/motor/UI e dez calibrações com bots contando sem dobro; caso contrário adiar.
- [ ] T9 — Checks integrados, viewport desktop/celular, playtest humano e reconciliação.
  - Evidência: checks pertinentes e feedback humano sobre clareza, dificuldade e diversão.

## Lotes

- `B-001` — T1.
- `B-002` — T2–T4.
- `B-003` — T5–T7.
- `B-004` — T8 se elegível.
- `B-005` — T9.

## Adiados

- VIP/Marizetes/quests, composição de pacotes, contagem e preço de baús, financiamento só por cosméticos — revisão de economia, simulação e aprovação próprias.
- Durabilidade, desgaste, grind/recompensas e limite diário — revisão de economia/regras própria.
- Lutas por lane, solos/solo kills e gráficos estatísticos — diagnóstico do motor e revisão de combate própria.
- Reset global, permissões/admin e autenticação — fora desta spec e com autorização própria.
- 15 em vez de 10 calibrações — requer revisão explícita da SPEC-019.
- Percentual de vitória sem calibração, cartas customizáveis e conteúdo profissional sem fonte.
