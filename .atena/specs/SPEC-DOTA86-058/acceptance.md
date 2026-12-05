# Aceite — SPEC-DOTA86-058 r2

## Critérios

| ID | Critério | Evidência | Resultado |
| --- | --- | --- | --- |
| AC-1 | Filtros por posição/função, atributos e fase usam dados existentes e opções válidas/possuídas quando necessário | roteiro/teste Decks | pendente |
| AC-2 | Sugestão não sobrescreve deck sem escolha/salvamento explícitos | teste deck | pendente |
| AC-3 | Carta quebrada é acessível por texto/ícone além de cor e não entra em seleção inválida | check UI/teclado | pendente |
| AC-4 | Reparo respeita seleção/custo e cancelar não altera estado | teste API/motor/UI | pendente |
| AC-5 | Nível qualitativo respeita escala; win rate só após calibração | validação escala | pendente |
| AC-6 | Replay preserva 2×/pulo/resultado; mudança de densidade tem feedback humano | SPEC-023 + playtest | pendente |
| AC-7 | Coleção navega visual/categorizada; detalhe de carta/jogador mantém contexto e só exibe dados existentes | revisão UI/catálogo | pendente |
| AC-8 | Perfil de pro-player indica heróis de assinatura por posição e identifica lacunas sem inferir | revisão de campos/fontes | pendente |
| AC-9 | Baú avaliado com cartas viradas, revelar todas e raridade acessível, sem mudar contagem/prêmio | revisão UI + PLAN-012 | pendente |
| AC-10 | MMR só após resolver divergência da base com revisão r2, gate de cinco defesas e critérios S1–S4; bots contam nas dez sem dobro; caso contrário permanece adiado | revisão r2, MMR-r4 e evidência do gate | pendente |
| AC-11 | Checks, viewport, regressões e feedback são registrados sem alterar planos paralelos | evidência final | pendente |
| AC-12 | Economia, combate por lanes, reset coletivo e permissões não são alterados nesta spec | revisão de diff | pendente |

## Resumo de validação

- Checks executados nesta etapa: transcrição local e revisão de evidência; nenhuma validação de produto.
- Regressões avaliadas: nenhuma.
- Exceções aceitas: nenhuma.

## Evidência de aprovação

- Modo: `unconfigured`.
- Checkpoints aprovados: nenhum.
- Pendência: escolha do modo pelo usuário; depois registrar `PLAN`, B-001–B-005 ou S-001–S-009 conforme escolhido.

## Reconciliação

- Canon atualizado: nenhum.
- Fatos operacionais: transcrições/análises DRAFT preparadas; artefatos r1 preservados em `revisions/r1/`; estados de outras conversas preservados.
- Itens adiados: economia, baús/pacotes/preços, combate por lanes, reset global, calibração para 15 e percentuais não calibrados.

## Estado final

`pending`
