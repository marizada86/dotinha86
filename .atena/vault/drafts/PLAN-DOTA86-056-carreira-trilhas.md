---
id: PLAN-DOTA86-056-DRAFT
type: decision
title: "Pro Net e trilhas regionais da Carreira"
status: DRAFT
created: "2026-12-04"
reviewed: "2026-12-04"
relations:
  - type: supports
    target: SPEC-DOTA86-056
sources:
  - .atena/specs/SPEC-DOTA86-056/spec.md
  - .atena/specs/SPEC-DOTA86-056/plan.md
---

# Recomendação DRAFT — expansão da Carreira

**Decisão de sequência já dada pelo dono:** povoar todo o conteúdo primeiro; calibrar os bots depois. Esta é a regra central do plano.

## Experiência proposta

1. Pro Net global, antes do Circuito Amador, apresenta times mistos de jogadores de organizações diferentes. Nas etapas iniciais, alguns adversários usam funções trocadas para criar desafios acessíveis com o motor atual.
2. Ao vencer Pro Net, o jogador escolhe WEU, EEU, CN, SEA, SA ou NA. O primeiro torneio de cada região ocupa o patamar Amador; os demais escalam por tier. O jogador alterna de região sem perder progresso.
3. Cada primeiro clear de evento deve dar avanço concreto na coleção. Repetições mantêm o grind sem repetir prêmios únicos. O jogador pode avançar até o limite do próprio deck numa região, trocar para outra e continuar crescendo.
4. WEU e EEU formam o teto de dificuldade; recomendação inicial é WEU no topo, EEU logo abaixo. Isso será validado após o conteúdo completo e antes de declarar dificuldade final.

## Conteúdo e recomendação de cobertura

Por decisão do dono, o manifesto cobre todos os torneios competitivos de Dota 2 registrados para 2026, incluindo tiers 1–4 e qualificatórias abertas e fechadas. O inventário deve identificar todos os eventos, times e jogadores participantes em snapshots por evento. Usar fontes oficiais dos organizadores quando possível e o índice de torneios como universo auxiliar; registrar eventos sem fonte/roster suficiente como não verificáveis, sem inferir dados. Showmatches e exibições sem competição verificável ficam fora.

Uma carta representa um pro-player ligado a time/edição; se a pessoa atuar por organizações diferentes durante os eventos selecionados, cada edição precisa ter ID e roster corretos. A estrutura atual associa `Pro.team` a um único time, então o plano deve auditar primeiro se IDs por edição e manifesto lateral resolvem isso sem mudança estrutural.

## Ganho por etapa e grind

Recomendo prêmios garantidos de cartas na primeira conclusão de cada evento, acompanhados das recompensas econômicas já existentes. A repetição pode continuar rendendo recursos sob os limites diários vigentes; números de quantidade/raridade ficam provisórios até a economia das seis regiões ser revisada. Não usar caixas aleatórias como único meio de garantir que o deck melhore a cada campeonato.

## Critério de calibração posterior

A calibração só começa quando o manifesto, os seis catálogos regionais, os rosters e os adversários estiverem completos e auditados. Então validar crescimento do Poder do Deck entre etapas e eventos, ausências de quedas involuntárias, diferença legível entre regiões e WEU/EEU como a faixa mais difícil. Medir taxa de vitória em simulação; playtest humano decide sensação e diversão.

## Fontes locais e limites

- Base atual: `engine/dota86/pve.py`, `data/seed/pve_bots.json`, `data/seed/teams.json`, `data/seed/pros.json`.
- `Player.pve_cleared` é um cursor único linear; trilhas independentes exigem migração que preserve progresso e não duplique recompensas.
- Evidência da escada: `.atena/evidence/PVE-r10.md` e `.atena/evidence/PVE-r11-ferramenta.md`.
- Fonte pública de participantes TI 2026: https://www.youtube.com/watch?v=GMbjTK8UVks. Índice de eventos: https://liquipedia.net/dota2/Portal:Tournaments. Roster de cada evento precisa de validação própria.
- Risco de direitos de imagem/logos permanece para publicação aberta; este plano cobre inicialmente dados locais e não autoriza a inclusão de assets oficiais.
