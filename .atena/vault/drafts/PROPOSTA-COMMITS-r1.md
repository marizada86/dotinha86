---
id: PROPOSTA-COMMITS-r1
title: Proposta de commits locais das entregas aceitas (2026-12-06)
status: EXECUTADA em 2026-12-07 (opção 1, dois commits locais: `f8fc527` docs(atena) e `73449e3` feat(dota86), feitos em outra sessão; o Patrocínio está dentro). Nada foi empurrado ou publicado.
---

# Proposta de commits locais

Último commit: `18dc1c3 subindo`. Árvore atual: **163 caminhos** (92 modificados, 71 novos), cerca de 2.500 linhas inseridas e 730 removidas só nos arquivos já rastreados. Merge e publicação seguem fora deste pedido.

## O que está na árvore, por origem

| Grupo | Conteúdo | Estado |
| --- | --- | --- |
| PLAN-060 B-010 a B-018 | Mercado, carteira de Diamantes, Loja VIP, missões, duelo com Diamantes, baú, chance de vitória, lojas por fase | aceitos pelo dono (B-014 com a ressalva jurídica de publicação) |
| Trava da batalha | `battleLock.js`, `BattleLockGate.jsx`, Manual | aceita (playtest "Tudo passou") |
| PLAN-063 | item quebrado, Lotes A e B, migração `0052` | aceito (playtest "Tudo passou") |
| PLAN-062 | Lote A (testes de abandono) e Lote B (duelo liquidado no `start`) | A aceito; **B aguarda playtest** do duelo |
| **PLAN-064 Patrocínio** | motor, API, telas, Manual, tarefa do Guia e nota de patch, atrás de `DOTA86_SPONSORSHIP_ON` (desligado por padrão); migração `0054`; lista de arquivos em `.atena/evidence/PATROCINIO-064-COMMIT.md` | **aceito** pelo dono em 2026-12-07 (B-001 a B-005; playtest do B-004 aceito) |
| **Não são desta conversa** | `SPEC-DOTA86-061/`; roleta (`wheel.*`, `Wheel.jsx`); abertura (`opening.*`, `OpeningOverlay.jsx`); `0053_durability_ranges`, `rules.py`/`durability.py`/`economy.py`; `collection_roster.json`; `Marizete`/`Marizetes`; arte (`card-art.css`, `own-art.css`, `ownArt.js`) | **preciso que você confirme** que entram e o estado de cada um |

## Por que não dá para um commit por lote

Os lotes tocam os mesmos arquivos: `services.py`, `views.py`, `models.py`, `urls.py`, `main.jsx`, `manual.js`, `deck.js`, `Challenge.jsx`, `DeckBuild.jsx`, `package.json`, `battle.css`. Separar por lote exigiria selecionar trechos (`git add -p`), que este ambiente não oferece (sem modo interativo), e cada commit parcial teria de compilar e passar nos testes. Preferi não fingir essa separação.

## Opções

1. **(Recomendada) Dois commits por camada, sem separar lote.**
   - `docs(atena): ...`: `.atena/` (HANDOFF, planos, specs, evidências, rascunhos e estado). Sem código.
   - `feat(dota86): ...`: todo o código e testes, com a mensagem listando os lotes aceitos (B-010 a B-018, trava da batalha, PLAN-063, PLAN-062 A e B) e as exclusões.
   Um commit de código só é consistente, porque os lotes se sobrepõem nos mesmos arquivos.
2. **Um commit único** com tudo. Mais simples, pior para ler o histórico.
3. **Por lote com seleção de trechos.** Histórico ideal, mas pede trabalho manual seu ou um ambiente com `git add -p`; só vale se você quiser o histórico por lote.

## Antes de commitar (recomendo)

- Playtest do duelo (PLAN-062 B) feito, ou o lote B fica de fora do commit.
- Atualizar os testes que ainda esperam as faixas antigas de durabilidade (`CombatShopTests.test_repair`, `ForgeTests...burn`, `check_sandbox.mjs`, e dois de `DurabilityRollTests` conforme o sorteio). Vem das faixas novas do `rules.py` (migração `0053`), que não é desta conversa. É uma mudança pequena, mas toca regra de outro lote: só com o seu OK.
- Rodar uma vez motor, web e API completas e anexar o resultado à mensagem. Erro conhecido anterior: `PveGateTests`.
- `.atena/generated/` (bundles e scripts de QA) já é ignorado pelo `.gitignore` (verificado): não entra.

## Patrocínio (PLAN-064) na opção 1

- Entra no commit `feat(dota86)` (código e testes) e no `docs(atena)` (plano, evidências `PATROCINIO-064-*`). A lista por arquivo, com o que é do Patrocínio em cada arquivo compartilhado, está em `.atena/evidence/PATROCINIO-064-COMMIT.md`.
- Migrações: a `0054_sponsorship` depende da `0053` e a `0055_duel_replay` depende da `0054`; vão juntas, na mesma árvore.
- A mensagem do commit deve dizer que o Patrocínio nasce **desligado** (`DOTA86_SPONSORSHIP_ON`) e que a nota de patch e a tarefa do Guia só aparecem com ele ligado.
- `tests/fixtures/manual_numbers.json` mistura números de várias frentes: regenerar (`python -B tools/manual_fixture.py`) depois de juntar tudo e antes do commit.
- Ligar o interruptor no dev e publicar seguem com autorização própria.

## Fora do pedido

`git push`, merge e publicação. Continuam exigindo autorização própria.
