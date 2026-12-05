# Reconciliação das gravações · B-001 · 04/12/2026

**Plano:** PLAN-DOTA86-058 r2  
**Checkpoint:** B-001 aprovado pelo usuário em 2026-12-04 às 19:34 UTC; escopo autorizado: S-001.  
**Estado:** conclusão de análise/documentação. Nenhum código de produto foi alterado e nenhum teste de produto foi executado.

## Entradas revisadas

- `.atena/evidence/AUDIO-DOTA86-2026-12-04-analise.md` e transcrição da primeira gravação.
- `.atena/evidence/AUDIO-DOTA86-2026-12-04-13-43-29-analise.md` e transcrição da segunda gravação.
- SPEC-DOTA86-055 r2, evidências B-004/B-005 e estado da conversa proprietária de preparação.
- SPEC-DOTA86-056 r4 e estado/evidência da carreira.
- SPEC-DOTA86-023, SPEC-DOTA86-019 e revisão r2/MMR-r4.
- PLAN-DOTA86-047 (roleta), PLAN-DOTA86-018 e documentos/plano de baús 012/042.
- Estado de `git status` e leitura focal dos componentes existentes de coleção, seletor de cartas e revelação de baús.

## Matriz de cobertura e lacunas

| Pedido/tema das gravações | Evidência atual | Classificação e tratamento |
| --- | --- | --- |
| Preparação com filas Early/Mid/Late, edição por herói, alerta de itens quebrados e retratos | SPEC-055 r2: B-004/B-005 implementados; filas e compatibilidade documentadas em `PREPARACAO-DESAFIO-B005.md` | **Coberto, integração não aceita.** B-006 segue pendente na conversa `local-dotinha86-preparacao-desafio-20261204`, cujo estado aguarda navegador/API e playtest. Não duplicar nem editar os mesmos caminhos enquanto esse gate estiver aberto. |
| Cartas quebradas esmaecidas, identificadas e excluídas da seleção inválida | `Card.jsx` usa estado `broken` e texto de durabilidade; `DeckLanes.jsx` exibe aviso “quebrado: não entra”; SPEC-055 B-005 cobre disponibilidade | **Coberto em implementação; validar integrado em B-006.** |
| Filtro de herói/pro por posição e seletor contextual; atributos de itens | `Collection.jsx` tem filtros de posição/atributo; `CardPicker` (`ui.jsx`) tem busca e raridade, e candidatos de item exibem atributo mas não têm filtro por atributo | **Parcial.** A coleção já filtra; o seletor usado ao montar deck ainda não filtra por atributo. Posição e fila/fase são contextualizadas pelo slot e pelo seletor atual. Só considerar a lacuna residual após B-006. |
| Sugestão por tática usando cartas possuídas, sem sobrescrever deck | `deck.js` ordena candidatas e explica sinergia/aptidão; `Decks.jsx` mantém fluxo de salvamento; não foi localizada aplicação explícita de uma composição sugerida pela tática | **Lacuna provável, requer confirmação funcional depois de B-006.** Manter sugestão como proposta; não aplicar automaticamente. |
| Reparo em lote/favoritos/filtros, custo e exclusão de cartas comuns | `Decks.jsx` tem reparo do deck e `QuickRepairList` limita-se a IDs fornecidos; `Collection.jsx` tem reparo individual. Não foi localizada seleção global por favoritos/filtro | **Lacuna provável.** A própria gravação chama exclusão de comuns um teste, portanto continua hipótese, sem alterar regra/economia. |
| Informação qualitativa de força do oponente | Carreira tem poder/adversário e progressão no estado atual; SPEC-056 r4 registra B-003 concluído sem calibração de dificuldade/taxa | **Lacuna de apresentação, ainda sem faixas validadas.** Rótulo qualitativo requer usar escala existente e não prometer win rate. Reconciliar a tela alterada no B-006 antes de definir mudanças. |
| Coleção visual, categorizada e com detalhe sem voltar páginas | `Collection.jsx` já oferece modos Colecionador/Combate, abas por tipo, busca, filtros e ordenação; cards usam imagem e detalhe abre drawer/modal com cópias, estados e combinações | **Coberto em grande parte pelo produto existente.** S-005 deve verificar a lacuna residual/contexto e não refazer álbum, navegação ou modal. |
| Perfil de pro-player com posição e heróis de assinatura | `Card.jsx`/`cardStats.js` mostram posição e todos os nomes de `signature_pool` no detalhe grande; catálogo atual não comprova histórico de majors/títulos solicitado de modo pouco inteligível no ASR | **Coberto para posição/assinaturas; restante indeterminado.** Não inventar dados nem ampliar o catálogo; S-006 só continua se identificar campo existente/fonte. |
| Baú com carta virada, revelar todas e sinal de raridade | `OpeningOverlay.jsx` já mostra costas das cartas, efeitos por raridade e “Abrir todos” conforme perk `open_all`; `ChestOpening.jsx` já aplica animação/efeito | **Interação principal já existe.** S-007 é conferência/reuso, não nova implementação. Não mexer na contagem, prêmio, pulo ou monetização. |
| Roleta lenta/individual, abrir tudo e progresso pago ou grátis | PLAN-DOTA86-047 r3 aprova prêmios/janela e exclui giro múltiplo; o estado da roleta está em B-004 à espera de decisão do dono. A gravação não é autorização para rever a economia | **Conflito/fora do escopo.** Qualquer ajuste exige uma revisão da roleta/economia; não executar por SPEC-058. |
| Desgaste, manutenção de comuns, continuar grindando com menos recompensa e limite diário | PLAN-DOTA86-005/007/012/018/024 e revisão do baú 042 estabelecem regras econômicas vigentes | **Fora desta spec.** Simular e obter aprovação numa revisão própria. Horários/quantidades da transcrição são incertos. |
| VIP/Marizetes, cosméticos-only, preço, baús/pacotes | PLAN-DOTA86-007/012/023/024 e SPEC-047 fixam economia/prêmios vigentes | **Conflito com decisões atuais; diferir.** Exige proposta e aprovação própria, não promoção de fala a canon. |
| Progressão gradual dos bots (sem itens → itens → heróis/pros adequados) | PLAN-DOTA86-056 r4/B-003 implementa quatro fases do Pro Net com essa progressão; B-004a inventário anual continua em outra conversa | **Coberto em carreira conforme escopo B-003.** Sem calibração nova por esta gravação. |
| Lutas por lane, 1v1/2v2 cedo, 4v4/5v5 tarde e gráficos/solo kills | SPEC-DOTA86-023 rege replay/apresentação; a conversa contém observação e hipótese, não decisão de alterar o motor | **Indeterminado e fora desta spec.** Diagnóstico separado de combate/playtest; não mudar regras nem recalibrar bots aqui. |
| MMR: bot na calibração e gate para integração | `SPEC-DOTA86-019/spec.md` ainda contém o texto antigo; `revisao-r2.md` registra a decisão posterior do dono de contar bot como uma das 10 calibrações (±10, sem dobro) e só construir M5.2–M5.4 com pelo menos 5 defesas ativas; `MMR-r4.md` mede a recomendação. `CONCLUSAO-r3.md` registra última coleta de 2 defesas | **Usar a decisão mais recente da revisão r2 para a proposta; implementação continua bloqueada pelo gate.** A spec base está desatualizada; registrar a inconsistência e verificar a regra consolidada na revisão MMR antes de qualquer integração. A fala incerta “15” não muda 10. |

## Caminhos compartilhados a preservar

O estado de trabalho contém muitas alterações não commitadas em tarefas paralelas. Entre elas, os caminhos que cruzam esta proposta são:

- Preparação/Decks: `web/src/pages/Dashboard.jsx`, `Pve.jsx`, `PvpPage.jsx`, `Decks.jsx`, `DeckLanes.jsx`, `deck.js`, `CardArt.jsx`, `Challenge.jsx`, `ChallengeModal.jsx`; motor `engine/dota86/forecast.py`, `durability.py`, `shops.py`; API `api/game/services.py`/`pvp.py`.
- Coleção/perfil/baú: `web/src/pages/Collection.jsx`, `web/src/Card.jsx`, `web/src/cardStats.js`, `web/src/OpeningOverlay.jsx`, `web/src/ChestOpening.jsx` foram somente lidos nesta etapa; `Profile.jsx` e outros arquivos têm mudanças paralelas.
- Outras conversas: preparação aguarda B-006; carreira B-003 foi concluído e B-004a ainda trabalha em inventário; roleta está no B-004 pendente. Não substituir arquivos, handoffs ou estados desses chats.

As lacunas de filtros/reparo/dificuldade precisam de nova leitura de diffs no B-002. O B-002 incide em arquivos com alterações compartilhadas e deve esperar o resultado de B-006 onde houver interseção; se B-006 continuar pendente, delimitar primeiro qualquer caminho independente e obter checkpoint antes de editar.

## Resultado de B-001

- Cobertura identificada: preparação por fase, estados quebrados, álbum/detalhe de coleção, assinaturas de pros, abertura/revelação de baús e progressão de carreira já existem em planos/código.
- Lacunas candidatas: filtro de atributo no seletor de deck, sugestão de deck não destrutiva, reparo em lote/favoritos, rótulo qualitativo do desafio. A confirmação funcional permanece dependente de B-006 e dos diffs atuais.
- Conflitos/adiamentos: economia e roleta; formação/regra de combate por lane; histórico profissional sem dados-fonte; MMR até gate de cinco defesas.
- Não foram feitos testes de produto nem alterações de código. Validação ADD do estado anterior: `valid=true`, `executionReady=true` para B-001 antes da conclusão; a validação após mover o cursor será registrada em seguida.

**Próximo objetivo:** S-002 (parte de B-002) — antes de qualquer edição, confirmar B-006/diffs e reduzir o lote ao filtro de atributo e sugestão tática que faltarem. Entrada: esta matriz, estado atualizado de SPEC-055 e diffs atuais. Saída: escopo/file list final. Check: dados de posse/fase/atributo, salvar/cancelar deck. **Checkpoint B-002 está pendente de aprovação; não executar até aprovação e resolução da dependência B-006 nos caminhos coincidentes.**
