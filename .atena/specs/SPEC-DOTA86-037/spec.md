---
id: SPEC-DOTA86-037
title: Discord r2, B-A (nova estrutura e ferramenta, só local)
status: APROVADA (2026-12-03, junto do PLAN-DOTA86-034 r2, por lote)
canonical_refs: [PLAN-DOTA86-034, PLAN-DOTA86-004]
---

# SPEC-DOTA86-037

## Escopo
- Site, `services/discord`: acessos `membro`, `membro-readonly` e `membro-write`; `guild.adoptChannels`; testes; README e
  adendo na SPEC-003.
- Dota86, `discord/`: nova `discord.yaml`, textos e README.
- Fora: qualquer chamada ao Discord, página e vínculo no site (B-C), publicação, commit.

**Ajuste de implementação sobre o risco M1:** em vez de mudar a limpeza, a ferramenta passa a **mover** o canal de mesmo
nome e tipo que esteja em categoria fora do arquivo (só com `adoptChannels`). Não sobra duplicata nem se perde mensagem.

## Aceitação
| Id | Critério |
|---|---|
| A1 | Testes e checagem de tipos verdes; o arquivo do Marizverso não muda e não passa a gerenciar `Membro` |
| A2 | Sem cargo, só `ademirs` e `dotinha`; sem cargo não se escreve em `🪲-bugs`, `📢-avisos` e `📌-regras` |
| A3 | Com `Membro`, abrem `comunidade` e `chats`; `playtest` só com `Playtester`; `equipe` só a equipe |
| A4 | Simulação da migração: sem canal duplicado, 2ª passada sem ações, lista do que será apagado |
| A5 | Nenhum texto promete a página de vínculo, que ainda não existe |

Lacunas BLOCKING: 0. Recuperação: git nos dois repositórios.
