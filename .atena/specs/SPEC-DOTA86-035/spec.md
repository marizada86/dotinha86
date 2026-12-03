---
id: SPEC-DOTA86-035
title: Discord do Dotinha86, B-001 (preparar, só local)
status: APROVADA (2026-12-03, junto do PLAN-DOTA86-034 r1, por lote)
canonical_refs: [PLAN-DOTA86-034, PLAN-DOTA86-004, VISUAL-DOTA86-001, SPEC-DOTA86-007]
---

# SPEC-DOTA86-035

## Escopo
| Etapa | Entrega |
|---|---|
| S-001 | `discord/discord.yaml` e `discord/messages/*.md` |
| S-002 | No site (`D:\dev\marizverso.com\services\discord`): `--config <pasta>`, nomes de canal com emoji, trava de servidor errado; testes e README |
| S-003 | `discord/assets/` com o ícone `D86` (SVG mestre e PNG 512×512) |

Fora: criar o servidor, usar token, qualquer chamada à API do Discord, commit, publicação.

## Aceitação
| Id | Critério |
|---|---|
| A1 | `npm test` e `npm run typecheck` verdes no serviço do Discord |
| A2 | Sem `--config`, o comportamento e o arquivo do Marizverso não mudam |
| A3 | Com `--config`, a ferramenta exige `--guild` e recusa servidor com nome diferente do declarado |
| A4 | A pasta do Dota86 passa no esquema; o plano simulado sobre um servidor já aplicado não tem ações |
| A5 | Canais, cargos e fóruns conferem com a §3 do plano; sem cargo, Playtest e Equipe ficam escondidos |
| A6 | Textos e ícone aprovados pelo dono (**aprovados em 2026-12-03**: ícone `D86`) |

Lacunas BLOCKING: 0. Recuperação: arquivos novos no Dota86 e alteração pequena no site, reversíveis pelo git.
