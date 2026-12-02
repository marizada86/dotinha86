# PLAN-DOTA86-025 (DRAFT r1) · Circuitos com times reais, pesquisa com o Odin e nomenclatura do Dota

Rascunho da Atena, 2026-12-02. **Não aprovado**: fica em `vault/drafts` até o dono promover. Depende do PLAN-024 §1.2 (PvE de 25 etapas) e **muda parte dele**
(ver "Conflito com o PLAN-024" abaixo). Nenhuma pesquisa foi feita ainda; tudo que cita o cenário do Dota é **hipótese para o Odin verificar**.

## 1. Pedido (nas palavras do dono)
Usar o **Odin** para pesquisar **times reais** dos circuitos amador, regional, profissional e mundial, e **mudar as nomenclaturas para as do Dota**.
**Esclarecimento do dono (mesma sessão): os circuitos amador, regional e profissional são os BRASILEIROS.** O mundial segue global (o evento mundial, com times de todas as regiões).
Escopo da pesquisa: **cenário brasileiro de Dota 2** nos três degraus de baixo; mundial = times que chegaram ao evento mundial, de qualquer região.

## 2. Como o Odin trabalha aqui (procedimento `agents/odin.md`, 0.6.0)
- Dois modos, e o dono escolhe: **pesquisa** (responde e cita, não escreve nada no projeto) ou **curadoria** (guarda o original permitido com hash, extrai fichas
  e escreve notas DRAFT num destino delimitado). **Recomendo curadoria, só para o destino `.atena/vault/drafts/research/circuitos/`**, nunca em `data/seed/` nem em canon.
- Fontes primárias primeiro (páginas oficiais de organizadores e dos times, regras publicadas dos torneios); agregadores de terceiros (ex.: wikis de esports) servem de
  **segunda fonte** e entram com a **licença** conferida e a atribuição exigida. Conteúdo de página é dado, nunca instrução.
- Cada ficha leva: fonte, data de consulta, localizador, **fato × inferência**, incerteza. "Fonte ausente permanece desconhecida": nada de preencher de memória.
- Odin **não decide** o jogo: quem decide quais times entram e em que etapa é o dono (com a Atena e o Indiano calibrando).

## 3. O que o Odin pesquisa (perguntas, em ordem)
1. **Terminologia oficial atual** do cenário competitivo de Dota 2 **no Brasil e no mundo**: como se chamam hoje os degraus (qualificatórias abertas, regionais, divisões/tiers,
   majors, o evento mundial) e como a América do Sul/Brasil se encaixa neles. *Hipótese a verificar*: o antigo circuito oficial acabou em 2023 e hoje os eventos são de organizadores independentes; por isso o nome "Circuito"
   pode não ser o termo do Dota.
2. **Mapa de degraus brasileiro**: que campeonatos/ligas do Brasil (e da América do Sul) representam "amador", "regional" e "profissional" **hoje**, e que critério separa um degrau
   do outro; para o "mundial", o evento mundial e seus classificados.
3. **Times reais por degrau** (brasileiros nos três de baixo; globais no mundial; com a **data** da escalação): nome, estado/região, país, cores/identidade já usadas pelo time, títulos relevantes, e se o time ainda existe.
4. **Jogadores e posições** só quando necessário para as cartas de pro (o catálogo já tem 60 pros e 12 times de edição; ver o que falta e o que ficou desatualizado).
5. **Condições de uso**: nomes, marcas, logos e fotos de times e jogadores; o que um fan-game sem fins lucrativos pode mostrar (hoje: nomes + brasão gerado, sem logos).

## 4. Nomenclatura do Dota (proposta inicial, o Odin confirma ou corrige)
| Hoje no jogo | Proposta (a confirmar na pesquisa) | Observação |
|---|---|---|
| Circuito Amador | **Qualificatória Aberta** | é o tutorial; segue "Sem time" |
| (novo no PLAN-024) Várzea | mantém "Várzea" (nome de casa) | fictício, ver §5 |
| Circuito Regional | **Qualificatória Regional** (Brasil/América do Sul) | nome exato depende dos campeonatos brasileiros que o Odin achar |
| Circuito Profissional | **Tier 1 / Major** ou o nome da liga brasileira principal | só depois que o Odin confirmar o termo vigente |
| Circuito Mundial | **The International** | nome do evento mundial |
| posições 1–5, lanes | Safe Lane, Mid, Off Lane, Soft Support, Hard Support | o jogo já usa lanes; só padronizar o texto |
| "Circuito" (o termo geral) | termo a definir (ver Q3) | |
Além dos nomes de etapa, o Odin entrega um **glossário** (termos do jogo e do cenário) para o Manual, o Guia, a Loja e o Ranking usarem o mesmo vocabulário.
A mudança de código é de **texto**, não de regra: `engine/dota86/pve.py` (nomes dos circuitos), `achievements.py`, `web/src/guide/manual.js` e `tasks.js`, `Bible.jsx`,
as conquistas de circuito e os dados de `data/seed/pve_bots.json` (gerado; nomes saem do `pve.py`). Auditoria: ~20 arquivos com os termos atuais; fazer uma busca única e um mapa de troca.

## 5. Conflito com o PLAN-024 (precisa de decisão)
O PLAN-024 (aprovado, Q5) fez **10 times de entrada fictícios** (Várzea 5 + 5 no lugar dos campeões do Regional), com a razão de o jogador novo **vencer** cedo.
O dono agora quer **times reais** também nos degraus baixos. Opções:
- **A (recomendada): híbrido.** Como o dono quer o amador também brasileiro e real, a Qualificatória Aberta passa a usar **times amadores brasileiros reais, só se o Odin
  achar fonte e condições de uso** (times pequenos, jogadores pouco públicos: privacidade e "chamar de fraco" pedem cuidado: nome do time, sem jogadores, sem logos). **A Várzea
  fica fictícia** (é a ponte de entrada do PLAN-024). **Regional e Profissional usam times brasileiros reais; o Mundial, times reais de qualquer região**, em ordem de força. A força continua vindo da
  **calibração de poder** (não do prestígio): um time real no Regional pode ter deck Comum, igual hoje.
- **B: tudo real, inclusive a Várzea.** Mais fiel, mas a lista é grande, muda sempre e dá risco de nome/marca; o Odin teria de manter a lista viva.
- **C: manter o PLAN-024 como está**, só trocando nomes de etapa e usando o Odin para validar os campeões de Profissional e Mundial.

## 6. Fases (cada uma com parada para o dono)
- **R0 · Odin, pesquisa sem escrever** (perguntas 1, 2 e 5 do §3): terminologia, degraus e condições de uso. Entrega: resposta com fontes no chat. *Barata e decide o resto.*
- **R1 · Odin, curadoria autorizada** (perguntas 3 e 4): fichas em `vault/drafts/research/circuitos/` com hash e licença; lista candidata de times por degrau (alvo: 5 por
  etapa de Regional/Profissional/Mundial = 15 + reservas), marcada "verificar antes de entrar".
- **R2 · Decisão do dono** sobre a lista (uma tabela: time × degrau × etapa) e sobre os nomes de etapa (Q1–Q3). Só aqui algo vira **canon**.
- **R3 · Indiano implementa**: `data/seed` (times e brasões/cores), `pve.py` (nomes e ordem), glossário nos textos. Os nomes **não** entram em `data/seed/pve_bots.json` à mão (gerado).
- **R4 · Calibração e testes**: `pve_sim --calibrate --apply`, critério P5, fixture do Manual, testes de motor/API/web, evidência `PVE-r7` e nota em `data/patch_notes.json`.
- **R5 · Manutenção**: a lista envelhece (times mudam de escalação, fecham, trocam de nome). Rever **uma vez por temporada** com o Odin; o jogo trata o time como "edição" com data.

## 7. Riscos e regras
- **Nomes e marcas reais**: só nomes de texto e brasão **gerado** (como hoje); sem logos nem fotos. Se o Odin achar restrição de uso, o time sai ou vira "inspirado em".
- **Informação desatualizada**: toda ficha tem data; sem fonte = desconhecido. Nada de "lembrar" escalação.
- **Licença de agregador**: se a fonte pedir atribuição ou licença aberta, a atribuição vai para o rodapé/créditos do jogo.
- **Escopo do Odin**: ele pesquisa e cura; **não** altera `data/seed`, canon, balanceamento nem o `.atena/add.yaml`. Qualquer escrita fora do destino delimitado exige nova autorização.
- **Fingerprint do catálogo**: mexer em `data/seed/*.json` muda a impressão do catálogo (caches dos bots reaquecem; esperado).
- **Não regredir a economia**: a F1b-1 (itens mais raros) e a F1b-2 (Várzea) seguem na frente; este plano troca **identidade**, não poder.

## 8. Decisões (com recomendação)
- **Q1** Degraus (amador, regional e profissional **brasileiros**, mundial global): **A híbrido, Várzea fictícia (recomendado)**, B tudo real ou C manter o PLAN-024.
- **Q2** Modo do Odin: **R0 pesquisa primeiro; só depois curadoria em `vault/drafts/research/circuitos/` (recomendado)**; alternativa: já autorizar a curadoria agora.
- **Q3** Nome geral de "Circuito": o Odin traz o termo vigente do cenário; **decidir depois da R0 (recomendado)**; alternativa: manter "Circuito".
- **Q4** Atribuição de fonte/licença nos créditos do jogo, se exigida: **sim (recomendado)**.
- **Q5** Ordem: **terminar a F1b-1 e a F1b-2, e rodar a R0 do Odin em paralelo (recomendado)**; alternativa: parar o PvE até a pesquisa voltar.

## 9. Decisões do dono e R0b (2026-12-02)
- **Escopo:** os três degraus de baixo passam a ser **sul-americanos** (não só brasileiros), subindo até o Major; usar os **times reais desses campeonatos**. O dono pediu para **ignorar os riscos de marca e monetização** (§7): registrado como decisão dele, sem nova checagem.
- **R0b feita em parte**: escada e times citados em [R0b-sul-america-2026](research/circuitos/R0b-sul-america-2026.md). Degraus: Open Qualifiers → Closed/Regional Qualifier (10 times, 1 vaga no TI) → Major/Tier 1 → The International. Faltam país e elenco de cada time e a lista completa por etapa: o Liquipedia bloqueia leitura automática (403 e verificação humana).

## 10. Escada de 25 etapas com times reais e o escopo do beta (r2, 2026-12-02)
**Decisão do dono:** o **beta usa os times de 2026**, inclusive os do TI 2026; **cartas e times "Lendas" (históricos) entram no futuro**. Isso **substitui a Várzea fictícia do PLAN-024** por times reais da escada sul-americana e muda a regra "nenhum campeão real antes da 16ª": a força vem da **calibração de poder**, não do prestígio do time (um time real de qualificatória usa deck Comum).

### Escada proposta (ordem por campanha em 2026; a calibração pode reordenar dentro do degrau)
| Etapas | Degrau (nome Dota) | Times | Origem |
|---|---|---|---|
| 1–5 | **Amador** (tutorial, "Sem time", como hoje) | decks anônimos | mantém o PLAN-024 |
| 6–10 | **Qualificatória Aberta** (SA) | Rebeldes, New Growth, Rising Rage, Lindorfitos, Red Hot Chilli Pibble | só jogaram abertas/fechadas; **5 jogadores com foto cada** |
| 11–15 | **Qualificatória Regional / Tier 2–3** | Hokori, Amaru Gaming + **3 a completar** (Estar Backs, PlayTime, x5Gaming ou Team DK ou Chandogs) | os três últimos têm só 3–4 fotos: **R0c** |
| 16–20 | **Tier 1** (TI 2026, 9º–13º) | Team Resilience, Vici Gaming, GamerLegion, Aurora Gaming, LGD Gaming | LGD é o classificado sul-americano |
| 21–25 | **The International** (TI 2026, topo) | Team Liquid (5º–6º), BetBoom Team (4º), Team Yandex (3º), PARIVISION (2º), **Team Spirit (campeão)** | Spirit, Yandex e Aurora **já estão** no catálogo (edição "Atual 2026") |
Reservas para bosses/eventos: Nigma Galaxy, Team Falcons, 1win, Xtreme Gaming, Team OG, L1. Team Nemesis (Sudeste Asiático) **não** entra na escada sul-americana.

### O que muda no catálogo para o beta
- **Hoje:** 12 times (9 históricos TI1–TI13 + 3 "Atual 2026") e 60 pros (45 históricos, 15 atuais). **Lendas** = os 9 times e os 45 pros históricos: **saem do beta por um marcador de edição** (`edition: "lenda"` oculto no beta), **sem apagar dados**, para voltarem depois.
- **Entram:** ~13 times do TI que faltam + os 8 sul-americanos com foto; ~100 pros novos (5 por time) com posição, herói de assinatura e foto. O catálogo vai de 60 para ~150 cartas de pro: **E2 (dias até o 1º deck) e os prêmios de coleção precisam ser recalibrados** (ECON-r14), porque o tamanho do catálogo é parte do cálculo.
- **Fotos:** 40 já baixadas (8 times, em `research/circuitos/fotos/`); faltam as do TI (R0c). Lugar final: `web/public/art/official/pros/` com o mesmo `photo`/`photo_focus` do catálogo atual.
- **Impressão digital do catálogo** muda (esperado); fixture do Manual e contagens do Guia/Álbum recalculadas.

### Fases novas
- **R0c (Odin)**: elenco completo e foto dos 3 times regionais que faltam e dos 13 times do TI (rdy.gg, que abriu; Liquipedia segue bloqueado).
- **R3a**: marcador de edição `lenda` + filtro do beta (motor, API, Álbum, Loja, drops, pedidos), com testes.
- **R3b**: dados dos pros e times novos; **R4**: calibração de poder (`pve_sim --calibrate --apply`), P5, ECON-r14.

### Decisões novas
- **Q6** Os times reais viram **cartas colecionáveis** além de adversários? **Recomendo sim para os 16 do TI e os 8 sul-americanos, em duas levas** (primeiro adversários no PvE, depois as cartas, quando as fotos e posições estiverem conferidas).
- **Q7** Lendas: **ocultar por marcador, sem apagar (recomendado)**.
- **Q8** Os 3 times regionais que faltam: **completar com Estar Backs, PlayTime e x5Gaming se o rdy.gg trouxer 5 jogadores (recomendado)**; senão, Team DK e Chandogs.

## 11. Decisões aprovadas pelo dono (2026-12-02)
- **Q6, Q7, Q8 aprovadas como recomendadas** (times reais viram adversários e depois cartas, em duas levas; Lendas ocultas por marcador sem apagar; regionais Estar Backs, PlayTime e x5Gaming se o rdy.gg trouxer 5 jogadores, senão Team DK e Chandogs).
- **Quem já tem carta Lenda na conta, mantém**: o marcador `lenda` oculta do beta (drops, Loja, pedidos, escada) mas **não remove** cartas já possuídas; o Álbum continua mostrando o que o jogador tem.
- **Nome da carta**: "pro" passa a **"Pro-player"** em todos os textos do jogo (Coleção, Decks, Guia, Manual, conquistas, mensagens). **Só o rótulo mudou**: o tipo interno (`kind: "pro"`, ids, dados) continua `pro` para não quebrar contas, API nem catálogo. Feito em 2026-12-02 (web e servidor), testes: motor 168, API 278, guia, cartas e manual OK.

## 12. Regra de cobertura do catálogo (decisão do dono, 2026-12-02, depois da R0c)
**Não é problema faltar foto nem o time ter menos de 5 jogadores.** O que importa: **todos os times e todos os jogadores que jogaram as competições da escada estão no catálogo.**
- **Escada:** volta à proposta do §10 sem exigir elenco completo: Regional = Hokori, Amaru Gaming, Estar Backs, PlayTime e x5Gaming (Q8 original); os demais times da Aberta e da Fechada entram como adversários/cartas também.
- **Critério de entrada = ter jogado** (partida registrada na competição), não ter foto nem elenco fechado. Fonte: abas "Players" e "Matches" de cada competição no rdy.gg; sem fonte, o jogador não entra.
- **Sem foto:** a carta usa o fallback que já existe (monograma/emblema gerado, `CardArt`); a foto entra depois, quando houver. `photo` vira opcional no catálogo.
- **Time com menos de 5 jogadores:** o time vale como carta e como adversário; o PvE completa os lugares vagos com **reservas anônimas ("Reserva")** só no deck do bot, sem virar carta colecionável.
- **Posição:** quando a fonte não traz a posição, usa a mais jogada nas partidas (rdy.gg); sem dado, **Pos a definir** (o dono ou o catálogo decide).
- **Próxima pesquisa (R0d):** listar **todos os jogadores que jogaram** a Aberta (30 times), a Fechada (10) e o TI (16), com time, posição, país e (se existir) foto; nada baixado sem OK.
- **Impacto no balanço:** o catálogo passa de 60 para algumas centenas de cartas de pro-player (≈ 56 times × 4–5); **ECON-r14 é obrigatório** antes de liberar a coleção, porque o tamanho do catálogo muda o tempo até o primeiro deck e os prêmios de coleção.

## 13. Menu, nomes e MMR (pedido do dono, 2026-12-02) — DRAFT, com recomendações da Atena
Status: **aprovado pelo dono em 2026-12-02** (Q9 a Q13 conforme recomendado; os valores do MMR ainda precisam da conferência do Odin). Nada implementado. Estado atual lido do código: menu em `web/src/main.jsx` (Início, Jogar PvE, Arena PvP, Partidas…), `Rating` Elo 1000 em `api/game/models.py`, `Match.mode` já separa `pve`/`pvp`, "Carta avulsa" em `web/src/pages/Shop.jsx` (escolhe o tipo e compra 1 carta por `SINGLE_CARD_PRICE` = 30), notas de patch em `data/patch_notes.json` (card "O que mudou" no Início).

### 13.1 Modo Carreira (era "Jogar PvE")
- Muda o **rótulo** do menu, o título da página, o texto de trava ("Modo Carreira trancada"), Guia, Manual, conquistas e tarefas. **Recomendo manter a rota `#/pve` e o `kind`/`mode` internos `pve`** (só texto muda), com `#/carreira` como apelido; links e replays antigos não quebram.
- A escada de 25 etapas do §10 passa a ser "a Carreira"; os degraus (Amador → Qualificatória Aberta → Regional → Tier 1 → The International) seguem.
- **Histórico da Carreira** vira uma aba dentro da página (ver 13.4).

### 13.2 Ranked (era "Arena PvP")
- Muda rótulo, título, textos e conquistas ("Pronto para a Arena" vira "Pronto para a Ranked"; título que aparece ao lado do nome na Ranked). Rota `#/pvp` mantida, apelido `#/ranked`.
- **Menu:** onde hoje aparece a etiqueta "trancada", com a página liberada aparece o **MMR do jogador** (ex.: `2 431`; durante a calibração, `Calibrando 4/10`). **Recomendo manter "trancada" enquanto a página estiver bloqueada** (ainda não existe MMR; o jogador precisa ver o que destrava) e trocar pela etiqueta de MMR assim que abrir.

### 13.3 Sistema de MMR (adaptando o matchmaking oficial do Dota 2)
Base (do conhecimento geral do Dota 2; **os números exatos precisam ser conferidos pelo Odin** em fonte oficial antes da SPEC): partidas ranqueadas dão/tiram MMR conforme vitória ou derrota; **10 partidas de calibração** antes de mostrar a medalha; ganho/perda em torno de **±25 por partida** (maior na calibração, menor quando se vence um adversário bem acima/abaixo); medalhas **Herald, Guardian, Crusader, Archon, Legend, Ancient, Divine, Immortal**, cada uma com 5 estrelas (faixas de ~770 MMR por medalha, 154 por estrela); Immortal por posição no ranking.
Proposta de adaptação (a validar na SPEC):
- Só **vitórias e derrotas ranqueadas** mexem no MMR (Carreira e partidas casuais/playtest não). Ganho/perda base **±25** e escala pela diferença de MMR entre os dois lados (adversário mais forte rende mais; mais fraco, menos), limitada a ±40.
- **Calibração:** 10 partidas ranqueadas com variação dobrada; só depois aparece medalha/estrela. Quem já jogou ranqueada antes entra calibrado com o resultado de hoje (decisão em aberto, 13.6).
- **PvP continua assíncrono** (decks de defesa): a lista de oponentes segue pelo índice de força do deck; o **MMR é o placar**, não o sorteio. Adaptação do "matchmaking oficial" = ganho/perda por diferença de MMR e a regra anti-abuso que já existe (`PVP_RANKED_PER_DEFENDER`). Parear por MMR em vez de força fica como opção futura (a fila é pequena).
- **Dados:** `Rating.rating` (Elo float, 1000) vira `mmr` inteiro com `calibration_played`; `wins`/`losses` ficam; tela mostra medalha, estrelas, MMR, V/D e histórico. Regras numéricas só em `dota86.economy`/`strength`, com testes e um simulador de distribuição (jogadores fortes/fracos, 200 partidas) para checar que o MMR converge.
- Premiação (Pontos por vitória ranqueada, defesa vencida) **não muda** agora.

### 13.4 "Partidas" some; histórico dentro de cada modo
- Remove o item "Partidas" do menu. A lista de fichas e o **replay** passam a ser a aba **"Histórico"** dentro da Carreira (partidas `mode=pve`) e dentro da Ranked (`mode=pvp`). Partidas casuais/playtest ficam onde o playtester as abre (Sandbox/Playtest), não nas duas abas.
- **Recomendo reaproveitar `Matches.jsx`** como componente com filtro por modo (a API já devolve `mode`), manter a rota antiga `#/partidas?id=…` redirecionando para o modo certo (replays compartilhados não quebram) e trocar o `HelpLink place="partidas"`.
- O contador "Partidas cheias" (limite diário de recompensa cheia) é outra coisa e **fica**; só vale revisar o texto.

### 13.5 "Carta avulsa" vira "Pacote avulso" (pacote de figurinhas)
- Rótulo, título da compra e textos ("Comprar pacote avulso", Álbum, Guia, Manual, conquistas, "aparece em baús, no pacote avulso e nas recompensas"). A tela de abertura (`OpeningOverlay`) já abre cartas fora de baú; o pacote ganha **arte de pacote de figurinhas** (envelope fechado, rasgar, cartas saindo) em vez do baú.
- **Decisão pendente: quantas cartas vêm no pacote.** Hoje é 1 carta de um tipo escolhido por 30 Pontos. **Recomendo manter 1 carta e o preço de 30 nesta fase** (só muda o rótulo e a abertura em estilo figurinha), pois mudar para vários por pacote refaz a economia (ECON). Se você quiser "pacote de 3 ou 5", o preço e o limite diário passam por uma rodada ECON-r15 antes.
- **Recomendo manter a escolha do tipo** (Pro-player, herói, item, time), como hoje.

### 13.6 Página "Log" no menu (notas de patch)
- Novo item **"Log"** no menu, com **todas** as notas de patch, mais nova primeiro: versão/data, título e itens por tipo (novidade, ajuste, correção), lidos do `data/patch_notes.json` que o card "O que mudou no último patch" do Início já usa. O card do Início ganha o link "Ver o Log completo".
- Sem mudar o formato do arquivo; rota `#/log`. Opcional (não recomendo agora): marcador de "não lido".
- Quem escreve: cada mudança visível ao jogador continua exigindo nota no patch (regra do projeto).

### 13.7 Fases propostas e impacto
| Fase | Conteúdo | Risco |
|---|---|---|
| **M1** | Página **Log** | baixo (só web, dado existe) |
| **M2** | **Partidas some**: abas "Histórico" na Carreira e na Ranked; redirecionamento da rota antiga | baixo/médio (web + links, sem mudar API) |
| **M3** | **Rótulos**: Modo Carreira, Ranked, Pacote avulso (texto) + guia/manual/conquistas/tarefas/anchors e fixtures do Manual | médio (~20 arquivos de texto; sem lógica) |
| **M4** | **Pacote avulso** com abertura de figurinhas (decidir nº de cartas antes) | médio (web + arte; economia só se mudar o nº) |
| **M5** | **MMR**: pesquisa Odin das regras oficiais, SPEC, motor, migração do `Rating`, tela da Ranked, etiqueta no menu, simulador e testes | **alto** (regra nova + dados + migração) |
Ordem recomendada: **M1 → M2 → M3 → M4 → M5** (M3 antes do M5 para a Ranked já ter o nome certo quando o MMR chegar). Podem entrar no mesmo patch que a escada real (F1b-2) ou antes dela; nenhuma depende dos dados dos times.

### 13.8 Decisões para o dono
- **Q9** Etiqueta no menu da Ranked: **"trancada" enquanto bloqueada e MMR quando liberada (recomendado)**; ou só MMR sempre (precisa de um valor inicial).
- **Q10** Quem já jogou ranqueada hoje: **entra calibrando de novo, mantendo V/D (recomendado)**; ou converte o Elo atual para MMR (`2000 + (Elo-1000)×2`).
- **Q11** Pacote avulso: **1 carta por 30 Pontos, abertura de figurinha (recomendado)**; ou N cartas com preço novo (ECON-r15).
- **Q12** Parear a Ranked por MMR: **fica para depois, a lista continua por força (recomendado)**; ou já pelo MMR.
- **Q13** Mantemos rotas internas (`#/pve`, `#/pvp`) com apelidos novos: **sim (recomendado)**.

### 13.9 Decisões aprovadas (2026-12-02)
- Q9: "trancada" enquanto bloqueada, MMR quando liberada. Q10: quem já jogou ranqueada entra calibrando de novo, mantendo V/D. Q11: pacote avulso com 1 carta por 30 Pontos e abertura de figurinha. Q12: lista da Ranked continua por força. Q13: rotas internas mantidas com apelidos novos.
- Ordem M1 → M2 → M3 → M4 → M5; cada fase pede aprovação própria para começar.
