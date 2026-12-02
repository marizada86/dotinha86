---
id: SPEC-DOTA86-020
title: Batalha ao vivo, lote B-001 (janela da partida, cadência e fim do vazamento de resultado)
status: SUSPENSA (2026-12-02): o DESIGN-DOTA86-027 aprovado muda o replay; reescrever sobre o replay 2, junto com o minimapa. Nada implementado.
origem: .atena/vault/canon/PLAN-DOTA86-026-batalha-ao-vivo.md §4.1, §4.2, §4.5 e §6
---

# SPEC-DOTA86-020 — B-001: janela e cadência

## 1. Escopo
**Dentro:** janela da batalha no Modo Carreira e na Ranked; roteiro de tempo; tela de resultado; segurar a atualização da
página até o fim; ajustes no Guia e nas checagens de tela.

**Fora:** minimapa, momentos e "por quê" (B-002); Melhorias, travas de pular e 2× e versão curta (B-003). Sem mudança de motor,
API, banco ou dependência. **Neste lote, pular e 2× continuam livres.** Partidas (histórico) e o console do playtester não mudam.

## 2. Comportamento
1. **Abrir:** ao responder o desafio, abre uma sobreposição no padrão da abertura de baú (`OpeningOverlay.jsx`): `role="dialog"`,
   `aria-modal`, foco preso, volta o foco a quem abriu, página sem rolagem. **Não usar `<dialog showModal>`**: ele cobriria o
   holofote do Guia. Tela inteira no celular. Clicar fora **não** fecha.
2. **Cadência em 1×** (2× divide por dois):

   | Batida | Duração | Conteúdo (do replay v1) |
   |---|---|---|
   | Confronto | 4 s | nomes, tática e poder (a página já tem; nada novo na API) |
   | Loja inicial | 2 s | suas compras |
   | Duelos do early | 3,5 s cada | heróis, números subindo, veredito, barra andando |
   | Intervalo | 2,5 s | líder, ouro dos duelos, compras |
   | Duelos do mid | 3 s cada; luta 3v3 4 s | idem |
   | Intervalo do late | 3 s | seus itens completos comprados |
   | Teamfight | 6 s | pausa antes de revelar os números |
   | Desfecho | 3 s | trono ou placar final |

   Total de uma partida completa: **44 s**. Trono derrubado cedo corta o resto.
3. **Controles:** 1× e 2×, "Ir para o resultado" e fechar (X). Aba escondida pausa. Esc: primeiro vai ao resultado, depois fecha
   (como na abertura de baú).
4. **Resultado, na própria janela:** o bloco de hoje (`Result` de `Replay.jsx`: recompensas, ranking, 1ª vitória, circuito),
   os baús do circuito e os botões atuais, mais **"Ver duelo a duelo"** (o `ReplayBoard` de hoje, já completo).
5. **Sem vazamento:** `refresh()`, o circuito, o ranking e o avanço de etapa rodam **uma vez**, quando a batalha chega ao fim, é
   pulada, é fechada ou a tela é abandonada. Antes disso a página mostra o estado anterior.
6. **Depois de fechar:** no lugar do replay no corpo da página fica uma linha "Última batalha contra X" com **Ver resultado**,
   que reabre a janela já no fim.
7. **Movimento reduzido:** mesma sequência e mesmos tempos, sem deslocamento nem clarões.
8. **Acessibilidade:** veredito anunciado por `aria-live`; vitória e derrota com ícone e palavra; alvos ≥ 40 px no celular.

## 3. Decisões que a leitura do código trouxe
- **D1 Guia:** a Missão 1 aponta `replay.phase` e `replay.map` logo depois de Desafiar. Recomendado: **com o tutorial ativo, a
  batalha avança até o 1º duelo e espera** o jogador passar esses passos; o teclado e o Esc ficam com o balão do Guia.
- **D2 Fechar no meio:** o topo atualiza e, com isso, revela o resultado. Aceito pelo plano (Q7).

## 4. Arquivos
- Novos: `web/src/battle/` (`timeline.js` sem React, `BattleOverlay.jsx`, `battle.css`), `web/scripts/check_battle.mjs`,
  `tests/fixtures/battle_sample.json` com a ferramenta que o gera.
- Alterados: `web/src/pages/Pve.jsx`, `web/src/pages/PvpPage.jsx`, `web/src/Replay.jsx` (exportar `Result`),
  `web/src/guide/` (âncoras e passos), `web/package.json` (script `test:battle`), `tools/ui_checks.py`.
- **Coordenação:** o M5.3 (MMR, SPEC-DOTA86-019) vai mexer em `PvpPage.jsx` e `Replay.jsx`. Conferir `git status` antes de
  começar e não editar por cima de trabalho de outra frente.

## 5. Verificação
- `npm run test:battle`: partida completa soma 44 s; trono cedo é menor; ordem das batidas; barra final igual à do replay.
- `npm run test:guide`, `test:manual` e os demais `test:*`; `npm run build`.
- No navegador, a 1440 e 390 px: Carreira e Ranked, vitória e derrota, fecho de circuito com baús, conta playtester, tutorial da
  Missão 1, teclado e movimento reduzido.
- Conferir que moedas, etapa e ranking não mudam antes do fim (critério C1 do plano; C2 e a parte de teclado de C6).
- Evidência em `.atena/evidence/`. Commit só com autorização.
