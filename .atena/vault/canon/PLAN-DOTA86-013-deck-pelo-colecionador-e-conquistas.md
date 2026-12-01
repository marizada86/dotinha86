---
id: PLAN-DOTA86-013
title: Deck montado pelo caminho do colecionador, Arena como conquista, conquistas e títulos
status: APROVADO r1 (2026-12-01, "recomendações aprovadas": D1–D11 na opção (a), lista da §3, fases K0–K3)
evidence: .atena/evidence/K-DOTA86-013.md, ECON-r6, PVE-r6
touches: PLAN-DOTA86-012 (pacote inicial), PLAN-DOTA86-010 / SPEC-011 (guia), SPEC-008 (PvP), PLAN-003 (economia), SPEC-007 (playtest M1.4), VISUAL-001 (bíblia)
supersedes: PLAN-012 §2 (baús iniciais com garantia por tema), PLAN-010 §2 Capítulos 1 e 2
---

# Deck pelo caminho do colecionador, Arena como conquista, conquistas e títulos

> **Execução (2026-12-01).** K0–K3 feitas: K-DOTA86-013. Calibração: o piso da D1 ficou **por posição** (pros de 3
> posições e heróis aptos a 3 posições), porque o piso por contagem deixava 0,6% das seeds sem deck no dia 1; com
> ele, o kit aprovado de 160 Pontos fecha 100%. "Deck completo" = pro da posição, herói apto e ≥ 1 item
> utilizável em cada lane. Forja, Fusão e economia foram para o Capítulo 3 do guia; o Capítulo 1 tem 5 tarefas
> (abrir, conhecer, ver o que falta, completar, salvar).

## 0. Pedido do dono (2026-12-01)

1. O jogador começa abrindo **5 baús aleatórios**. O **primeiro objetivo é montar o deck pelo caminho do
   colecionador**. **Entrar no PvP é uma conquista**. O guia ensina a montar o deck com **dicas da trilha do
   colecionador**.
2. **Lista de conquistas**. Conquistas **desbloqueiam títulos** que o jogador usa na conta.

## 1. O que já existe e o que muda

| Hoje | Depois |
|---|---|
| Conta nova sem cartas e com 5 baús iniciais **temáticos com garantia** (19 de 35 cartas garantidas: o pacote já monta o deck, E7) | 5 baús **aleatórios**. O deck **não vem pronto**: o jogador completa o que falta com as ferramentas do colecionador |
| Capítulo 1 do guia ensina Forja, Fusão e economia **em abstrato**; o deck é a Missão 1, feito por "Preencher" | Capítulo 1 vira **"Monte seu deck"**: o guia lê o que falta no deck e indica qual ferramenta resolve cada buraco |
| Arena PvP aberta para qualquer conta | Arena **trancada** até a conquista "Pronto para a Arena" |
| Não há conquistas nem títulos; o nome público é "Jogador N" | Lista de conquistas permanentes; cada uma dá um **título**; o jogador escolhe um e ele aparece ao lado do nome |

O ponto central: se os baús continuarem garantindo o deck, não há o que montar e as dicas do colecionador ficam
decorativas. A troca para baús aleatórios **é o que dá sentido** ao novo objetivo; o risco é deixar alguém travado,
e o plano trata isso na D2.

## 2. Decisões (opção recomendada marcada)

### Início

- **D1. Os 5 baús iniciais.**
  - **(a, recomendada)** 5 baús comuns de 7 cartas, **sem tema e sem garantia visível**, chances normais de
    raridade (35 cartas). Por baixo, um **piso mínimo** invisível só para evitar o pior caso: pelo menos 3 pros e
    3 heróis no total. O resto do deck sai do caminho do colecionador.
  - (b) 100% aleatório, sem piso nenhum (mais puro; mais seeds dependem do kit da D2).
  - (c) Manter os baús temáticos com garantia de hoje e mudar só o guia (o deck já vem completo; o objetivo
    novo fica fraco).
- **D2. Kit do colecionador** (para ninguém ficar travado).
  - **(a, recomendada)** A conta nasce com um kit **só para o dia 1**: Pontos iniciais para baús temáticos e
    cartas avulsas, mais Fragmentos para a 1ª fusão. Valor inicial proposto: **160 Pontos e 10 Fragmentos**,
    calibrado na simulação (E7′) para que **100% das seeds** completem um deck válido no dia 1 usando pacote +
    kit + Forja + baú grátis. Se a calibração pedir mais que 240 Pontos, o piso da D1 sobe em vez do kit.
  - (b) Sem kit: quem tiver azar espera o baú grátis dos dias seguintes (fere a meta PT1).
  - (c) Um "baú de resgate" automático quando o deck não fecha (resolve, mas não ensina nada).
- **D3. Contas antigas.** **(a, recomendada)** Ficam como estão (só contas de dev). Conquistas são avaliadas
  retroativamente na migração; quem já tem o Amador fechado ganha a Arena.

### Guia: "Monte seu deck"

- **D4. Capítulo 1 refeito.** **(a, recomendada)** O capítulo 1 passa a se chamar **"Caminho do colecionador:
  monte seu deck"**, e o deck salvo é o fim do capítulo:
  1. Abrir os 5 baús.
  2. Ver o deck provisório: "Preencher com a coleção" monta o que dá e **marca os buracos** (lane sem pro, sem
     herói, item que não chega).
  3. **Dicas por buraco**, uma tarefa viva que se repete até o deck fechar (abaixo).
  4. Salvar o deck completo → conquista **"Deck completo"**.

  O Capítulo 2 ("Missão 1") passa a ser só combate: desafiar a 1ª etapa → vencer o Amador → **conquista "Pronto
  para a Arena"**. O Capítulo 3 (rotina) fica como está.
- **D5. Dicas do colecionador.** **(a, recomendada)** O servidor calcula os buracos do melhor deck possível
  (`deck_gaps` no motor, puro e testável) e devolve **uma dica por buraco**, com a ferramenta mais barata que
  resolve:

  | Buraco | Dica | Ferramenta |
  |---|---|---|
  | Item que você já descobriu, mas não tem cópia livre | "Forje o {item}: grátis, 1 por dia" | Forja |
  | Item nunca descoberto | "Baú temático de Itens, ou carta avulsa do {item}" | Loja |
  | Posição sem pro ou sem herói apto | "Baú de Posição {n}: traz pros e heróis aptos" | Loja (temático) |
  | Carta abaixo da raridade pedida (rende menos) | "Você tem 2 cópias: funda para subir a raridade" | Fusão |
  | Falta Fragmentos para fundir | "Desmonte repetidas que não entram no deck" | Desmontar |
  | Falta Pontos | "Abra o baú grátis de hoje / vença uma etapa do Amador" | Rotina |

  A dica aparece em três lugares: no **Guia** (tarefa "Completar o deck: faltam 3"), no **editor de Decks**
  (ao lado da lane com buraco, com o botão "Mostrar como" que abre o tutorial da ferramenta) e no **Início**
  (cartão "Próximo passo"). O guia continua sem comprar nem confirmar nada pelo jogador (GT5).
  (b) Dicas fixas, sem ler o deck (mais simples, mas genéricas).

### Arena como conquista

- **D6. O que destrava a Arena.**
  - **(a, recomendada)** Conquista **"Pronto para a Arena"** = deck completo salvo **e** Circuito Amador vencido.
    O Amador ensina as regras; o PvP pareia por força (SPEC-008 §10) e um deck recém-montado sem nenhuma partida
    vira saco de pancada.
  - (b) Deck completo + 1ª vitória no PvE (mais rápido; o jogador chega cru à Arena).
  - (c) Só o deck completo.
- **D7. Como a trava funciona.** **(a, recomendada)** Trava **na API** (`opponents`, `battle` e `set_defense`
  respondem "Conquista necessária: Pronto para a Arena") e na UI (Arena mostra a conquista com o progresso e o
  botão do guia). O item "Arena PvP" fica no menu com cadeado, para o jogador saber que existe. Contas
  **playtester** têm a Arena aberta para testar (suas partidas já são casuais).

### Conquistas e títulos

- **D8. Recompensa.** **(a, recomendada)** Conquista dá **só título** (e o registro com data). Nada de Pontos,
  Fragmentos ou cartas: E2–E5 não mudam e não há farm de conquista. (b) Pequena recompensa em Pontos em algumas
  (exige recalibrar a economia).
- **D9. Permanência.** **(a, recomendada)** Conquista é **gravada** quando acontece (tabela `Achievement`:
  jogador, id, data) e nunca se perde, ao contrário das tarefas do guia, que são derivadas do estado. Avaliação nos
  serviços que mudam o estado (abrir baú, salvar deck, partida, forja, fusão…) e também ao ler `/api/achievements`
  (rede de segurança idempotente). Partidas **casuais e sandbox nunca contam** (mesma regra PC4 do guia).
- **D10. Onde o título aparece.** **(a, recomendada)** Só **dentro do Dota86**: na barra do topo, na lista de
  oponentes e no ranking da Arena, no cabeçalho do replay e no retrato da defesa ("Jogador 12 · Forjador"). O
  título escolhido fica em `Player.title`; só pode escolher título desbloqueado; "sem título" é permitido.
  (b) Também no perfil da conta Marizverso (exige mudança no central; entra na próxima passagem para o site).
- **D11. Conquistas escondidas.** **(a, recomendada)** Algumas são **secretas** (nome "???" até desbloquear),
  para dar descoberta. (b) Todas visíveis.

## 3. Lista inicial de conquistas (r1, 24)

Títulos na voz da bíblia (§9). A cor do título segue a dificuldade (Comum, Rara, Épica, Lendária), reaproveitando
as cores de raridade; o texto sempre diz a raridade, não só a cor (U2).

| # | Categoria | Conquista | Condição | Título | Cor |
|---|---|---|---|---|---|
| 1 | Colecionador | Primeiros baús | abrir os 5 baús iniciais | Novato | Comum |
| 2 | Colecionador | **Deck completo** | salvar o 1º deck com 5 lanes válidas | Colecionador | Comum |
| 3 | Colecionador | Álbum 25% | descobrir 25% do catálogo | Curador | Comum |
| 4 | Colecionador | Álbum 50% | descobrir 50% | Arquivista | Rara |
| 5 | Colecionador | Álbum completo | descobrir 100% | Enciclopédia | Lendária |
| 6 | Colecionador | Primeira Épica | ter uma carta Épica | Afortunado | Rara |
| 7 | Colecionador | Primeira Lendária | ter uma carta Lendária | Lendário | Épica |
| 8 | Colecionador | Todos os times | descobrir os 12 times | Torcedor | Rara |
| 9 | Oficina | Primeira forja | forjar 1 item | Ferreiro | Comum |
| 10 | Oficina | Forja diária | forjar em 30 dias diferentes | Mestre da Forja | Épica |
| 11 | Oficina | Primeira fusão | fundir 1 carta | Fundidor | Comum |
| 12 | Oficina | Alquimia | fundir até Lendária | Alquimista | Épica |
| 13 | Oficina | Treinador | um pro no nível 10 | Treinador | Rara |
| 14 | Circuito | Primeira vitória | vencer 1 etapa PvE | Estreante | Comum |
| 15 | Circuito | **Pronto para a Arena** | deck completo + Amador vencido (destrava o PvP) | Desafiante | Comum |
| 16 | Circuito | Regional | vencer o Circuito Regional | Semiprofissional | Rara |
| 17 | Circuito | Profissional | vencer o Circuito Profissional | Profissional | Épica |
| 18 | Circuito | Mundial | vencer o Circuito Mundial | Campeão Mundial | Lendária |
| 19 | Arena | Primeiro duelo | vencer 1 partida na Arena | Gladiador | Comum |
| 20 | Arena | Muralha | a sua defesa vencer 10 vezes | Muralha | Rara |
| 21 | Arena | Ancestral | chegar ao rank Ancestral | Ancestral | Épica |
| 22 | Arena | Imortal | chegar ao rank Imortal | Imortal | Lendária |
| 23 | Rotina | Fiel | abrir o baú grátis em 7 dias diferentes | Fiel | Comum |
| 24 | Secreta | Virada no late (???) | vencer uma partida perdendo as duas primeiras fases | Comeback | Épica |

Números (25/50%, 30 dias, nível 10, 10 defesas) são ajustáveis antes da implementação; ficam numa tabela de dados
no motor (`engine/dota86/achievements.py`), não espalhados no código.

## 4. Arquitetura (resumo)

| Peça | Onde | Observação |
|---|---|---|
| Baús iniciais aleatórios + piso | `engine/dota86/chests.py`, `economy.py` (`STARTER_*`, kit) | `STARTER_CHEST_THEMES` sai |
| `deck_gaps(catalog, coleção)` | motor, puro | reusa `validate_lineup` e o "Preencher" |
| Catálogo de conquistas | `engine/dota86/achievements.py` (dados + condição por id) | testável sem Django |
| Tabela `Achievement`, `Player.title` | migração **0013** | ver §6 sobre a ordem |
| Avaliação | `api/game/achievements.py`, chamado nos serviços + `GET /api/achievements`; `POST /api/title` | idempotente |
| Trava da Arena | `api/game/pvp.py` (3 pontos de entrada) | erro com o caminho para a conquista |
| Guia r3 | `api/game/guide.py` (`tips`), `web/src/guide/tasks.js` | `npm run test:guide` |
| UI | página `#/conquistas` (grupo Jogar), seletor de título, aviso "Conquista desbloqueada", Arena trancada, dicas nas lanes de Decks | 2 componentes novos na bíblia: **Selo de conquista** e **Título** |

## 5. Critérios de aceite

- **E7′** (substitui o E7): em 100% de 1.000 seeds, pacote aleatório + kit + ferramentas do dia 1 completam um
  deck válido (política gulosa que segue as dicas da D5). Medido em `tests/test_chests.py` e `economy_sim.py`.
- **E1–E6** continuam passando; o kit entra na simulação de renda.
- **P5** (ponte Amador → Regional) recalibrada com o deck médio do novo início (`pve_sim.py`; PVE-r6).
- **AC1** Conquistas são idempotentes e permanentes (testes da API: desbloqueio repetido, retroativo, casual não conta).
- **AC2** Nenhuma conquista mexe em moeda (Ledger sem lançamento de conquista).
- **AC3** Sem a conquista, a API da Arena recusa `opponents`, `battle` e `set_defense`; playtester passa.
- **AC4** Só se escolhe título desbloqueado; o título aparece no ranking, na lista de oponentes e no replay.
- **GT8** Toda dica da D5 leva a um tutorial que existe (âncoras conferidas pelo `check_guide.mjs`).
- **PT1′** No playtest M1.4: deck completo em < 15 min e Amador vencido em < 25 min (a meta antiga de 15 min para
  o Amador não cabe mais, porque agora o jogador monta o deck).

## 6. Fases

| Fase | Conteúdo | Evidência |
|---|---|---|
| **K0. Motor** | baús aleatórios + piso, kit, `deck_gaps`, catálogo de conquistas; calibração E7′ e P5 | ECON-r6, PVE-r6 |
| **K1. API** | migração 0013, avaliação, `/api/achievements`, `/api/title`, trava da Arena, `tips` no guia; testes | testes da API |
| **K2. Guia r3** | Capítulo 1 "Monte seu deck", Capítulo 2 só combate, dicas nas lanes | GUIDE-r4 (percurso com conta nova, 1440 e 390 px) |
| **K3. UI** | `#/conquistas`, seletor de título, aviso de desbloqueio, Arena trancada, título no ranking e replay; componentes na bíblia | UI-r8 |
| **K4. Playtest** | junto com a G5 / M1.4, medindo PT1′ | PLAYTEST-M14-* |

**Ordem com o trabalho aberto:** há uma PT3b do modo playtester não commitada no repositório (console de eventos).
Recomendo **fechar e commitar a PT3b antes da K1**, para a migração 0013 e os arquivos de UI não se cruzarem. A K0
(só motor e dados) pode começar já.

## 7. Fora do escopo

- Recompensa em moeda por conquista (D8 b), título no perfil do central (D10 b), apelido escolhido pelo jogador
  (o nome público continua "Jogador N").
- Conquistas de temporada e títulos que expiram (M4).
- Tutorial próprio da Arena (fica para depois desta rodada; a Arena só ganha a tela de trancada).

## 8. Questões para o dono

Um "recomendações aprovadas" aprova D1–D11 na opção (a), a lista da §3 como ponto de partida e as fases K0–K3.
Commits continuam pedindo autorização por rodada (`add.yaml`). Pontos que vale olhar com atenção:

1. **D1/D2**: baús aleatórios com piso invisível e kit de 160 Pontos (calibrável) em vez dos baús com tema.
2. **D6**: a Arena abre depois do **Amador**, não logo depois do deck.
3. **D10**: título só dentro do Dota86 por enquanto.
4. **§3**: nomes de títulos e números das conquistas.
