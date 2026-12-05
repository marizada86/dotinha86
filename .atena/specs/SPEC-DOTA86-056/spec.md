---
id: SPEC-DOTA86-056
title: "Modo Carreira · Pro Net e trilhas regionais"
revision: 1
status: approved
origin: planned
implementation_preceded_spec: false
created: "2026-12-04"
canonical_refs:
  - PLAN-DOTA86-024
  - SPEC-DOTA86-005
  - PLAN-DOTA86-032
  - CANON-DOTA86-B008c2-alvos
---

# Escopo proposto

## Objetivo

Transformar a Carreira em uma progressão longa de coleção e domínio de decks: um prólogo Pro Net com equipes mistas; depois, seis trilhas independentes (WEU, EEU, CN, SEA, SA e NA), que o jogador pode alternar. Cada competição deve introduzir adversários e cartas, e a primeira conclusão deve melhorar o deck de forma perceptível. O conteúdo completo de eventos, equipes e jogadores será povoado antes da calibração dos bots.

Este documento e o plano relacionado são DRAFT. Não aprovam conteúdo canônico, implementação, ajuste de dificuldade, commit ou publicação.

## Contexto e evidência

- A carreira atual tem 25 etapas lineares em cinco circuitos. `engine/dota86/pve.py` define os circuitos e `data/seed/pve_bots.json` fixa as seeds dos adversários.
- A evidência [PVE-r10](../../evidence/PVE-r10.md) mede 25 etapas. A [PVE-r11-ferramenta](../../evidence/PVE-r11-ferramenta.md) registra inconsistências anteriores entre poder de etapas/circuitos; a recalibração de conteúdo novo foi deliberadamente deixada para depois.
- `Player.pve_cleared` guarda um cursor linear. Alternância regional com progresso independente requer estado por trilha e uma migração compatível com contas existentes.
- O catálogo atual registra time, região, jogadores, posição e pool de assinatura em `data/seed/{teams,pros}.json`. O modelo `Pro` associa cada carta a um time e uma posição; times e jogadores precisam de identificadores estáveis e fonte/competição rastreável.
- O catálogo aceita `EU` como região do time, mas não separa `WEU` e `EEU`. A trilha competitiva deve viver no manifesto da carreira (recomendação) ou exigir mudança explícita no modelo; não inferir essas trilhas do `Team.region` atual.
- A [SPEC-DOTA86-005](../SPEC-DOTA86-005/spec.md) estabelece recompensas de primeira vitória, repetição e limites diários. A nova economia precisa ser revisada para seis trilhas, preservando a intenção de grind sem duplicações acidentais ou inflação não observada.
- A página [oficial de The International 2026](https://www.youtube.com/watch?v=GMbjTK8UVks) identifica os participantes do TI. O [portal de torneios de 2026 da Liquipedia](https://liquipedia.net/dota2/Portal:Tournaments) pode servir como índice de eventos, com conferência dos participantes em fontes dos organizadores quando disponíveis. Participantes, elencos e posições devem ser congelados por evento; uma equipe pode mudar de roster durante o ano.

## Escopo

1. Definir um manifesto versionado de todos os torneios competitivos de Dota 2 realizados em 2026 que tenham registro e participantes verificáveis, incluindo tiers 1–4, qualificatórias abertas e fechadas, com região/trilha, tier, datas, formato, lista de participantes, fonte e snapshot de roster por evento.
2. Criar o prólogo Pro Net antes das trilhas: times adversários montados com pros de organizações distintas e posições deliberadamente fora das funções habituais nas primeiras etapas. Usar as penalidades existentes como ponto de partida, sem garantir que sejam suficientes para equilibrar esses bots.
3. Abrir as seis trilhas após o Pro Net. Progresso e recompensas de primeira conclusão ficam guardados por trilha; alternar de trilha não apaga nem reinicia o progresso de outra.
4. Representar a carreira como uma sequência ordenada de competições e partidas dentro de cada trilha, usando adversários e participantes reais dos eventos selecionados de 2026. Incluir todos os times participantes desses eventos no manifesto e todos os jogadores de seus rosters congelados.
5. Popular cartas de time e de jogadores para os elencos escolhidos. Cada carta deve ter posição, pool de assinatura e associação ao snapshot de evento. Registrar WEU/EEU no manifesto, sem alterar silenciosamente o campo `Team.region`. Quando uma pessoa aparece por organizações diferentes, preservar as edições/equipes sem colidir IDs ou atribuir retroativamente um roster atual ao evento antigo.
6. Fazer a primeira vitória em cada competição/circuito garantir progresso de coleção perceptível, combinando cartas elegíveis/relevantes com as recompensas existentes. Repetições continuam permitindo grind nos limites/regras aprovados. A economia e o volume cumulativo das seis trilhas serão medidos antes de publicar valores.
7. Ordenar os patamares para que WEU e EEU formem a faixa europeia mais difícil, com WEU no topo proposto; o restante das trilhas terá rampas próprias e pontos de ultrapassagem que permitam trocar de região para continuar progredindo/farmando.
8. Depois de todo o conteúdo estar povoado e auditado, calibrar bots e validar gaps de poder entre etapas, campeonatos, trilhas e tiers. A calibração fica explicitamente proibida antes da conclusão da população integral do escopo aprovado.

## Recomendações de desenho

- Tratar Pro Net como prólogo global curto (recomendação: 5 etapas), com elencos mistos e alguns pros deslocados de função, para ensinar posição e criar desafio acessível. Após vencê-lo, o jogador escolhe qualquer trilha desbloqueada.
- Usar competições organizadas por etapa/tier dentro de cada trilha; não fazer todas as seis trilhas dependerem de uma única escada linear. Persistir o cursor por trilha. Derrota não apaga progresso; etapas vencidas podem ser repetidas.
- Capturar rosters por evento e não somente o roster atual do time. Por decisão do dono, cobrir também eventos Tier 3/4 e qualificatórias abertas, além das fechadas e principais. Usar o índice de torneios de 2026 para criar o universo inicial, então rastrear fontes/participantes de cada evento. Eventos sem registro suficiente ficam explicitamente listados como não verificáveis, nunca preenchidos por inferência.
- Manter identidade do jogador distinta da edição de carta por organização/evento. A implementação deve primeiro verificar se os IDs atuais e um manifesto lateral atendem; mudança estrutural no modelo ou novos campos de proveniência exigem decisão no escopo antes de migrar.
- Reservar recompensas garantidas de carta para primeira conclusão e deixar repetição dar moedas/progresso de grind. Não balancear os valores agora: registrar parâmetros provisórios e manter a recalibração como etapa posterior à população completa.
- Medir a rampa inicialmente por Poder do Deck e composição/recompensa oferecida; a taxa de vitória só entra na etapa posterior de calibração. O Poder do Deck não deve ser tratado como substituto da taxa de vitória, conforme achados da SPEC-005.

## Fora de escopo

- Recalibrar bots, taxas de vitória, nível/raridade/itens dos adversários ou `pve_bots.json` antes de popular e auditar todo o conteúdo aprovado.
- Publicar, fazer commit, merge, instalar dependências ou atualizar imagens/fotos/logos oficiais.
- Rever lore, direção visual ou identidade canônica. Usar cartas e componentes existentes; imagens oficiais permanecem sujeitas à revisão de uso já pendente para publicação aberta.
- Incluir showmatches e exibições sem caráter competitivo verificável.

## Critérios de aceitação

1. Pro Net aparece antes de qualquer circuito regional e oferece adversários de equipes mistas; o fluxo de escolha regional abre depois de sua conclusão.
2. As seis regiões têm manifesto de competições e roster snapshots completos conforme o escopo aprovado. Cada entrada tem fonte e identificador estável; não há time ou jogador duplicado sem distinção de edição, nem jogador participante omitido dentro dos eventos selecionados.
3. Cada partida de carreira referencia a competição, trilha, time e roster do snapshot corretos. Todas as cartas requeridas existem e passam a validação do catálogo antes da construção dos bots.
4. Trocar de trilha preserva progresso e recompensas únicas das demais trilhas; a migração conserva o progresso já conquistado por contas existentes e não duplica recompensa histórica.
5. Cada conclusão inicial concede os prêmios/recrutas previstos uma única vez; repetir etapas mantém o grind sem repetir recompensas únicas e respeita limites de economia existentes ou sua revisão aprovada.
6. Todos os times e jogadores do manifesto estão povoados e auditados antes de qualquer busca/calibração de bots. A evidência da etapa de conteúdo confirma contagens, referências, posições, pools de assinatura e ausência de órfãos.
7. Só após o aceite de conteúdo, a calibração mede evolução perceptível do Poder do Deck entre etapas, circuitos e trilhas, testa WEU/EEU como faixa superior e não produz quedas não intencionais entre patamares. As taxas de vitória e percepção de dificuldade ficam pendentes até a calibração e playtest humano.
8. Fluxo, migração, API e interface permanecem compatíveis com contas existentes e são conferidos em celular e desktop; não há regressão em carreira bloqueada/desbloqueada, repetição, recompensas ou desgaste.

## Impactos e riscos

- Crescimento grande do catálogo e carga manual de validação de dezenas/centenas de rosters; fontes incompletas podem gerar cartas inventadas ou posições incorretas.
- Elencos mudam durante 2026. Sem snapshot por competição, as cartas podem representar um roster que não competiu junto.
- O progresso atual é linear e as recompensas foram dimensionadas para cinco circuitos; seis caminhos geram inflação, repetição de recompensa e impacto em economia/tempo de coleção.
- Pro Net com função deslocada reduz sinergia segundo as regras existentes (pro fora de posição ×0,90; herói inapto ×0,80, sujeito à regra de assinatura). Essa redução altera poder sem necessariamente representar o desafio estratégico pretendido.
- A dificuldade europeia deve ser verificada depois da população, sem presumir que região geográfica prediz força competitiva.
- Uso de nomes, marcas, fotografias e logos de esports está sujeito à revisão de propriedade intelectual já registrada no README antes de eventual abertura pública.

## Gaps

- **RESOLVIDO PELO DONO:** cobertura de todos os eventos competitivos de 2026, incluindo Tier 3/4 e qualificatórias abertas; usar registro rastreável e roster congelado. B-001 entrega inventário e dimensionamento antes de começar a população.
- **RESOLVABLE:** a estrutura regional de circuito. Recomendação: Pro Net global de 5 etapas; cada trilha com seus próprios eventos ordenados por tier e progresso independente.
- **RESOLVABLE:** política de repetição e cartas garantidas. Recomendação: uma recompensa de coleção por primeira conclusão, repetição com recompensas comuns e regras diárias existentes.
- **DEFERRED:** números finais de recompensas, limiares de Poder do Deck, configurações dos bots e taxas de vitória; resolver depois da população integral.
- **DEFERRED:** direitos/licenças e publicação de imagens, logos ou marcas.
- Nenhum BLOCKING para aprovar o planejamento como DRAFT. Eventos sem fontes/rosters suficientes permanecem uma lista explícita para decisão, sem completar dados por inferência. Decisões canônicas e aprovações por lote continuam necessárias antes de execução.

## Validação e evidência planejadas

- Comparar o manifesto com páginas oficiais dos organizadores e resultados; usar o índice de Liquipedia para localizar eventos e registrar URL, data de acesso e roster snapshot.
- Validar integridade dos IDs, referências team→pro, posição 1–5, hero pool, edição, região, tier e cobertura de cada roster do manifesto.
- Validar migração do cursor linear para progresso regional com snapshots de conta nova, conta parcial e conta que concluiu a carreira antiga; verificar Ledger e idempotência de rewards.
- Só depois da aprovação da etapa de população, executar simulações de progressão/calibração com o catálogo completo e guardar evidência comparável à PVE-r10.
- Playtest humano posterior mede clareza de escolha, incentivo a alternar de trilha, ritmo de coleção e dificuldade percebida. Simulações não substituem avaliação de diversão.

## Reconciliação

Ao concluir, reconciliar catálogo/manifestações aprovados, progresso migrado, economia, evidência de calibração e mudanças operacionais autorizadas. Manter este plano como DRAFT até aprovação explícita do conteúdo e da revisão que se tornará CANON.
