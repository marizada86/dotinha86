---
id: GUIDE-r3
spec: SPEC-DOTA86-011 (G4: Capítulo 3, "Manter e evoluir")
plan: PLAN-DOTA86-010 r2
date: 2026-12-01
tool: tools/guide_shots.py + api/game/management/commands/dev_worn_account.py
images: .atena/generated/guide-r3 (Capítulo 3) e .atena/generated/guide-r3-full (caminho inteiro, regressão)
---

# GUIDE-r3: Capítulo 3 com uma conta gasta

## Por que uma conta gasta

Com conta nova, a GUIDE-r2 percorreu o Capítulo 3 sem falha, mas os alvos de Reparo, Treino e Fusão não existiam
(nada desgastado, sem Fragmentos, sem repetidas) e os passos caíam no "não está na tela agora → Próximo". Para
conferir de verdade, `dev_worn_account` cria um jogador que já passou do Amador. A conta tem o pacote aberto, um
deck salvo, os itens do deck com durabilidade 1, um par de cartas iguais, 600 Fragmentos e 400 Pontos. O comando
só roda com DEBUG e só cria contas novas.

```
docker compose exec api python manage.py dev_worn_account guia_g4b_desktop guia_g4b_mobile
python tools/guide_shots.py --out .atena/generated/guide-r3 --user guia_g4b --tasks free-chest,repair,train,fuse-real,themed
```

O `guide_shots.py` agora anota em cada passo se o alvo estava ausente ou desativado.

## Resultado

| Medida | 1ª rodada (`guia_g4a`) | Depois da correção (`guia_g4b`) |
|---|---|---|
| Passos | 38, **1 falha** | **39, nenhuma falha** |
| Alvo ausente ou desativado | nenhum | **nenhum**: Reparo (barra, Reparar, Queimar), Treino (opções) e Fusão (Fundir) aparecem nas 2 telas |
| Progresso no servidor | — | baú grátis e fusão feitos pela ação real; Reparo, Treino e baú temático **não** (o tutorial só mostra, GT5) |

### Defeito achado e corrigido

No celular, o roteiro **Fundir na prática** travava no passo 3. A folha do balão cobria o botão "Fundir" e o clique
não chegava ao alvo (`mobile-fuse-real-FALHA.png` da 1ª rodada). Causa: o tutorial rolava o alvo para cima da
folha uma vez só, ao abrir o passo. As cartas da Fusão carregam depois e empurravam o botão para baixo. Correção
em `web/src/guide/Guide.jsx`: nos primeiros 1,5 s do passo (`SETTLE_MS`) o tutorial confere a posição de novo e
rola se o layout mudou. Depois disso para, para não brigar com a rolagem do jogador.

## Critérios

| # | Situação |
|---|---|
| GT2 | **ok nos 3 capítulos** (1440 e 390 px): o Capítulo 3 passou com os alvos reais na tela |
| GT5 | **ok**: Reparo, Treino, Queima e baú temático só mostram e avisam o custo; Fusão e baú grátis avisam antes do clique; o modal de confirmação nunca é confirmado pelo tutorial |
| GT6 | ok (Tab preso no balão; foco no alvo do passo de ação) |

A regressão do caminho inteiro com conta nova, depois da correção, está em `guide-r3-full`.

## Regressão do caminho inteiro (conta nova, depois da correção)

`python tools/guide_shots.py --out .atena/generated/guide-r3-full --user guia_r3full`: **133 passos, nenhuma falha,
nenhum passo pulado** (o pulo intermitente da Forja no celular, visto na GUIDE-r2, não voltou). O progresso no
servidor deu o mesmo da GUIDE-r2 (8/13). Com conta nova, os alvos de Fusão e Reparo continuam ausentes (não há par
nem desgaste) e o passo cai no "use Próximo", como esperado. É por isso que o Capítulo 3 é conferido com a conta gasta.
