# PLAN-DOTA86-030 — quem mata quem e estatísticas da partida (APROVADO 2026-12-02, "Aprovo e libero"; construído, BATALHA-r2)

Origem: dono, depois de assistir a janela da SPEC-023: mostrar o herói que mata e o que morre durante a luta; resumo com
quem deu mais dano e estatísticas, no resumo da partida.

## O que o motor tem hoje (`engine/dota86/fights.py`)
- Cada abate guarda o lado que matou e quem morreu. O herói que leva o ouro já é sorteado (`taker`), mas não é gravado.
- Não existe dano em herói: a luta é decidida abate a abate pelo poder somado.

## Recomendações
- **E1 Quem matou.** Gravar `killer` em cada abate, sorteado **com peso pelo poder** (recomendado): carry forte mata mais.
  Muda o ouro e, com ele, alguns resultados. Alternativa: gravar o sorteio uniforme de hoje, sem mudar resultado nenhum.
- **E2 Assistências.** Os demais vivos do lado que matou, naquela luta.
- **E3 Dano em heróis.** Número calculado a partir da luta, sem sorteio e sem mexer no resultado (recomendado): cada abate
  vale a "vida" da vítima (base que cresce com o minuto), com a maior parte para quem matou e o resto para os aliados por
  poder; sobreviventes do lado perdedor também causam uma fração. É estatística de apresentação, não simulação de combate.
  Alternativa: simular vida e dano de verdade (motor novo de novo; não recomendo agora).
- **E4 Dano em estruturas.** O dano do push dividido entre os que lutaram, pelo atributo de push.
- **T1 Durante a luta.** Faixa sobre o mapa, "miniatura do assassino ⚔ miniatura da vítima" com os dois nomes e a cor do
  lado; no mapa, linha do assassino até a vítima; a lista de abates passa a "Lina matou Mars".
- **T2 Ritmo.** Cada abate fica ao menos 0,8 s em 1× (no 2×, 0,4 s). Teamfight passa a durar conforme o número de abates;
  a partida deve alongar (medir antes de fechar; hoje mediana estimada de 65 s). Nas 3 rotas do early, uma faixa por rota.
- **R1 Resumo.** Abaixo do resultado: destaque de **maior dano**, e tabela dos 10 heróis com A/M/As, dano em heróis, dano
  em torres e ouro, agrupada por time; linha do tempo curta com torres caídas. Mesma tabela no histórico. No celular, dano
  e A/M/As visíveis, o resto ao tocar no herói. Partida sem esses campos esconde o resumo.

## Lotes
1. **B-001 Motor:** E1 a E4, replay 2 com os campos novos e o total por herói; testes; amostra regenerada.
2. **B-002 Janela:** T1 e T2, `test:battle`, conferência no navegador.
3. **B-003 Resumo:** R1 na janela e no histórico, evidência.

Fora: balanceamento, MVP com prêmio, ranking de estatísticas, ligar o motor em produção. Sem migração e sem dependência.

## Aceite
- Todo abate mostra assassino e vítima; totais da tabela batem com os abates do replay.
- Soma de abates de um time = mortes do outro.
- Nada do resumo aparece antes do fim.
- (Humano) dá para acompanhar quem matou quem sem pausar.
