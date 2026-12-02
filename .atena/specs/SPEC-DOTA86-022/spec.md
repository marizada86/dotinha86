---
id: SPEC-DOTA86-022
title: Motor da partida por lutas, até um trono cair (desligado por chave)
status: APROVADA em 2026-12-02 pelo dono ("Aprovo e libero": L1 a L6 do DESIGN-DOTA86-027); IMPLEMENTADA e desligada, em commit local (evidence/LUTAS-r1.md)
origem: .atena/vault/canon/DESIGN-DOTA86-027-partida-por-lutas.md
---

# SPEC-DOTA86-022 — motor por lutas

## 1. Escopo
**Dentro:** motor novo em `engine/dota86/fights.py`, constantes em `rules.py`, chave `MATCH_ENGINE` (padrão `"duels"`),
replay versão 2, log em texto, testes e uma ferramenta de linha de comando para ver uma partida.

**Fora:** ligar a chave; telas, API, banco, migração; recalibrar bots, índice, ranking, MMR ou economia; conquista de virada,
bônus de trono antes do late, Manual, Guia, console do playtester, métricas; balanceamento.

## 2. Comportamento
Como o §2 do desenho, com L1 (vivos = time inteiro; no early, a rota) e L2 (dano permanente).

Detalhes de implementação:
- Sem seed, o motor usa a seed 0: continua reproduzível.
- `play_match` mantém a assinatura. Com a chave em `"fights"` devolve um `MatchResult` (subclasse) com `reason="throne"`.
- `bar` final é ±100 para o vencedor; `bar_after_phase` é a vantagem em dano de estruturas.
- `duels` fica vazio; os confrontos estão em `fights`.
- A tela atual mostra o replay 2 pelo log em texto.

## 3. Aceite
- **F1** Com a chave desligada, as mesmas seeds dão resultado, log, replay e trace idênticos aos de antes.
- **F2** Toda partida termina com um trono derrubado, inclusive nos casos extremos (sempre fugir; poderes iguais).
- **F3** Mesma seed, mesma partida; o motor não altera os decks.
- **F4** Estruturas nunca recuperam vida; o trono só sofre com as três torres da trilha no chão; no early só a T1; no mid o
  trono exige o time inimigo morto.
- **F5** Os vivos batem com os abates e os retornos; o push é sempre do lado com mais vivos.
- **F6** Itens comprados saem no mesmo formato (durabilidade continua funcionando).
- Testes do motor e da API passam. Sem metas de equilíbrio (L4). Commit só com autorização.
