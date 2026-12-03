---
id: SPEC-DOTA86-023
title: Janela da batalha com cadência e minimapa (sobre o replay 2)
status: APROVADA (2026-12-02, "Aprovo e libero", J1 a J4 como recomendado). Construída, sem commit; W6 "aprovado" pelo dono, com pedidos novos no PLAN-030. Ver evidence/BATALHA-r1.md.
origem: DESIGN-DOTA86-027 (L5 e L6) e PLAN-DOTA86-026 §4. Substitui a SPEC-DOTA86-020 (suspensa).
referência visual: .atena/generated/mecanica-lutas.html (página de conferência; regenerar com tools/fight_html.py)
---

# SPEC-DOTA86-023 — janela da batalha

## 1. Escopo
**Dentro:** janela da batalha no Modo Carreira e na Ranked; minimapa; cadência; resultado na própria janela; nada revelar
antes do fim; rever pelo histórico; ajustes no Guia; modo de ver tudo no ambiente local.

**Fora:** ligar o motor em produção; índice de força, MMR e recalibração; Melhorias (travas de pular e de 2×) e versão curta;
"momentos" e "por quê"; console do playtester para o replay 2; Manual e nota de patch (vão junto com o ligar); som.

## 2. Comportamento
1. **Quando abre:** só em partidas com replay versão 2. Partidas do motor atual continuam na tela de hoje.
2. **Janela:** sobreposição no padrão de `OpeningOverlay.jsx` (`role="dialog"`, `aria-modal`, foco preso e devolvido, página
   sem rolagem). **Não usar `<dialog showModal>`**, que cobriria o holofote do Guia. Tela inteira no celular. Clicar fora não
   fecha.
3. **Conteúdo:** topo com os dois lados, relógio, fase e barra de vantagem; minimapa; ao lado (embaixo no celular), os dez
   heróis (quem luta, quem está morto), abates na ordem e o resultado do confronto.
4. **Minimapa:** SVG próprio, três trilhas, torres com vida, tronos, ponto da luta entre as torres de pé, destaque da
   estrutura atingida. Sem o minimapa oficial e sem os nomes "Radiant/Dire" (bíblia §1.2). Heróis com a miniatura quando a
   chave de arte estiver ligada; senão, o número da posição.
5. **Cadência em 1×** (2× divide por dois):

   | Batida | Duração |
   |---|---|
   | Confronto (os dois times) | 4 s |
   | Loja inicial | 2 s |
   | Early: 3 rodadas, as três rotas juntas | 3 s cada |
   | Intervalo (farm e compras) | 2,5 s |
   | Escaramuça (até 3x3) | 1,2 s |
   | Teamfight (algum lado com 4 ou 5) | 4 s |
   | Intervalo do late | 2,5 s |
   | Desfecho (trono) | 3 s |

   Estimativa em 3.000 partidas: **mediana 65 s**; 10% abaixo de 50 s; 90% abaixo de 77 s; máximo 97 s.
6. **Controles:** 1×, 2×, "Ir para o resultado" e fechar (X). Aba escondida pausa. Esc: vai ao resultado; de novo, fecha.
   Neste lote pular e 2× continuam livres.
7. **Resultado, na janela:** o bloco de hoje (`Result` de `Replay.jsx`), os baús do circuito, os botões atuais e a lista de
   todos os confrontos, em que cada linha leva o mapa até ela.
8. **Sem vazamento:** `refresh()`, circuito, ranking e avanço de etapa rodam uma vez, quando a batalha termina, é pulada, é
   fechada ou a tela é abandonada.
9. **Depois de fechar:** a página mostra "Última batalha contra X" com **Ver resultado**.
10. **Movimento reduzido:** mesma sequência e tempos, sem deslocamento nem clarões. Veredito anunciado por `aria-live`; nada
    indicado só por cor; alvos de 40 px ou mais no celular.

## 3. Decisões (a recomendada vem marcada)
- **J1** Rever pelo histórico usa o mesmo minimapa **(recomendado)**. Ou fica só o log em texto.
- **J2** Com o tutorial da Missão 1 ativo, a batalha avança até o fim da 1ª rodada do early e espera os passos do balão
  **(recomendado)**. Os textos desses passos falam em "super trunfo" e precisam de versão para a partida por lutas.
- **J3** Para ver no ambiente local, uma variável `DOTA86_MATCH_ENGINE=fights`, lida só com `DEBUG` ligado
  **(recomendado)**. Produção não muda.
- **J4** A janela vale só para o replay 2 **(recomendado)**. Ou também refazer a apresentação do motor atual.

## 4. Arquivos
- Novos: `web/src/battle/` (`timeline.js` sem React, `BattleOverlay.jsx`, `BattleMap.jsx`, `battle.css`),
  `web/scripts/check_battle.mjs`, amostra de replay 2 em `tests/fixtures/` e a ferramenta que a gera.
- Alterados: `web/src/pages/Pve.jsx`, `web/src/pages/PvpPage.jsx`, `web/src/Replay.jsx`, `web/src/guide/`,
  `web/package.json` (script `test:battle`), `api/dota86_api/settings.py` (J3), `docker-compose.yml` (J3),
  `tools/ui_checks.py`.
- Sem migração, sem dependência nova, sem mudança no motor.
- Outras conversas mexem nesta árvore: conferir `git status` antes de editar `PvpPage.jsx` e `Replay.jsx`.

## 5. Aceite
- **W1** Com o motor atual, Carreira, Ranked e histórico ficam como hoje.
- **W2** Com o motor novo, Desafiar abre a janela e nada na página revela o resultado antes do fim.
- **W3** O mapa mostra a mesma vida de torres, mortos e vencedor do replay do motor.
- **W4** Os tempos seguem o roteiro; pular e fechar sempre funcionam.
- **W5** Teclado, foco preso, movimento reduzido, 1440 e 390 px, tutorial da Missão 1.
- **W6** (humano) O dono diz se dá vontade de assistir e se entende por que ganhou ou perdeu.

## 6. Verificação
`npm run test:battle`, os demais `test:*`, `npm run build`, testes do motor e da API, conferência no navegador com o motor
novo no local e evidência em `.atena/evidence/`. Commit só com autorização.
