# Análise da gravação Dota86 — 2026-12-04

**Estado:** DRAFT r1 · evidência, não decisão canônica  
**Fonte:** `D:/gravacoes/2026-12-04 10-40-26.mp4`  
**Transcrição:** [AUDIO-DOTA86-2026-12-04.txt](AUDIO-DOTA86-2026-12-04.txt)  
**Processamento:** `video-editor/src/transcribe.py`, faster-whisper `small`, português (`pt`), CPU `int8`; 680 segmentos; duração 54:50,9.  
**Limites:** ASR sem timestamps nem identificação de falantes; sem revisão humana palavra por palavra. Nomes e termos pouco inteligíveis não viraram requisito. O trecho incidental de conta/autenticação foi excluído da análise do plano.

## Conteúdo pertinente

- O montador de deck confunde o tester; foi pedido filtrar heróis/jogadores por posição, itens por atributos (ex.: redução de recarga e regeneração) e por fase. A tática pode sugerir uma composição com cartas que o jogador possui.
- O owner concorda que cartas quebradas fiquem esmaecidas ao montar a build. Reparo por favoritos e por lote/filtro de raridade também recebe concordância; custo e seleção precisam ficar explícitos.
- A preparação de desafio, retratos e filas por fase já estão em SPEC-055. B-004/B-005 registram implementação parcial; teste integrado e playtest seguem pendentes na conversa proprietária.
- O tester relata excesso de informação na batalha. O owner explica que a sequência é para ver em 2× e consultar o resultado, mantendo a luta/grind contínuos. O áudio não aprova forçar o pulo nem remover a batalha detalhada.
- Foi sugerido indicar nível do adversário (muito fraco, equivalente, mais forte, muito mais forte). Recomenda-se rótulo/ícone junto da cor e escala existente; sem porcentagem de vitória não calibrada.
- Trilhas regionais alternáveis estão cobertas por SPEC-056 B-003; calibração não foi feita.
- O MMR aparece com valores distintos contra jogador/bot e “acho” sobre 15 partidas; ASR não permite validar o número como decisão. A revisão posterior `SPEC-DOTA86-019/revisao-r2.md` registra a decisão do dono de manter 10 partidas, contar partida contra bot como uma das dez sem dobro e só construir M5.2–M5.4 com pelo menos cinco defesas ativas. A spec base `SPEC-DOTA86-019/spec.md` ainda contém o texto antigo (bot não conta), então esta proposta usa a decisão posterior e registra a inconsistência; não implementa nem promove essa regra.
- A fala sobre transformar baús temáticos em pacotes de três e baús de seis cartas + 50% para uma sétima conflita com PLAN-DOTA86-007/012 (sete por baú; temáticos de cinco). Não escolher nem promover automaticamente.
- VIP a 3 Marizetes, quests mensais com 3 Marizetes e eventualmente remover VIP foram ideias futuras, não decisão fechada. PLAN-DOTA86-007/023/024 continua aprovado; nova economia requer simulação e aprovação própria.
- “Resetar todas as contas” é intenção gravada, não aprovação para apagar dados. SPEC-057 trata apenas da própria conta Playtester; reset global fica fora desta spec.

## Sobreposição revisada

| Tema | Registro existente | Tratamento proposto |
| --- | --- | --- |
| Preparação, retratos, fases e aviso de itens quebrados | SPEC-055 r2, B-004/B-005; B-006 pendente | Validar primeiro; fazer somente lacunas comprovadas |
| Trilhas/carreira | SPEC-056 r4, B-003 concluído | Reutilizar; sem reabrir calibração |
| Replay, barra de vantagem, 1×/2× e pulo | SPEC-023 | Preservar; mudanças de densidade exigem playtest |
| Regra MMR | SPEC-019/revisao-r2.md e MMR-r4; base spec desatualizada | Dez calibrações, bot conta sem dobro e gate de cinco defesas; não mudar para 15 |
| Reset de conta de teste | SPEC-057 em outra conversa | Não ampliar a reset coletivo |

