# SPEC-DOTA86-008 — M2: PvP assíncrono e ranking

Status: **APROVADA r1** (2026-11-30: Q1–Q6 aprovadas pelo dono conforme as recomendações). Derivada de PLAN-DOTA86-001 §7 (M2: "times de defesa salvos, desafio, patente por
categoria de poder, recompensas com limite"; saída: "matchmaking sem extremos de poder; replay reproduzível pela seed"),
PLAN-DOTA86-003 §3.4 item 3 (matchmaking por poder efetivo), PLAN-DOTA86-007 §4 (VIP no PvP) e no achado 1 da
SPEC-DOTA86-005 §7 (o poder efetivo prevê mal a dificuldade real).
Nada aqui depende do central: o M2 pode andar enquanto a conta e a carteira esperam a conversa do site.

## 1. Objetivo

O jogador salva um **deck de defesa**; outros jogadores o desafiam a qualquer hora, sem o dono estar online. O desafiante
escolhe um entre poucos oponentes de força parecida, a partida roda no servidor com seed registrada, e o resultado move
uma **pontuação de ranking** com patentes.

## 2. O problema central: como medir a força de um deck

O plano aprovado manda casar por **poder efetivo** (`power.effective_power`). O circuito PvE mostrou que isso falha:
dois bots com poder quase igual deram 95% e 23% de vitória ao mesmo deck, porque times, heróis e táticas pesam mais que a
soma de PW.

**Recomendação: índice de força medido.** Quando o deck de defesa é salvo, o servidor joga o deck contra os **20 bots do
circuito PvE** (fixos, já calibrados, poder crescente) com seeds fixas, alguns duelos por etapa, e resume a curva de
vitória num número: a etapa em que o deck vence 50% (com interpolação). Ex.: índice 12,4 = "um pouco acima do
Profissional 2/5".

| Por que | |
|---|---|
| Mede o que importa | vitória real contra um painel fixo, não soma de PW |
| Legível | "seu deck está no nível da etapa 12" casa com a escada que o jogador já conhece |
| Determinístico | painel e seeds fixos: o mesmo deck dá sempre o mesmo índice |
| Barato (medido em 2026-11-30) | 20 etapas × 10 seeds = 200 partidas em **0,13 s** (0,64 ms por partida, Python 3.14 local) |
| Muda junto | se os bots forem recalibrados, os índices são recalculados (mesmo controle do `StaleBotsError`) |

O poder efetivo continua na tela como sinal de progresso, mas não decide o matchmaking. O M2.0 compara os dois
(critério MM3) antes de implementar.

## 3. Desenho proposto

| Item | Proposta |
|---|---|
| Deck de defesa | Um por jogador, escolhido entre os decks salvos. Ao salvar, vira um **retrato congelado** (cartas, raridade, nível, durabilidade, tática); mudanças na coleção não alteram a defesa até salvar de novo. Cartas da defesa continuam livres para uso (o retrato é uma cópia de valores) |
| Desgaste | Atacante gasta durabilidade como em toda partida (D13). **Defesa não gasta** (o dono não está jogando; senão a defesa quebra sozinha) |
| Desafio | O desafiante vê **3 oponentes** dentro da faixa de índice (±1,5 etapa, alargando se faltar gente), com time, tática, heróis e índice visíveis, como no PvE. Pode trocar a lista 1× por hora |
| Partida | `play_match` no servidor com seed do servidor; `Match` guarda modo `pvp`, os **dois retratos** e a seed → replay idêntico a qualquer momento (MM2) |
| Pouca gente (beta) | Se não houver 3 humanos na faixa, completar com **bots do circuito** de índice próximo, marcados como bot (rendem só Pontos de partida normal, sem ranking) |
| Ranking | Pontuação tipo Elo (começa em 1000, K = 32, esperado pelo índice dos dois decks). Patentes por faixa: Arauto, Guardião, Cruzado, Arconte, Lenda, Ancestral, Divino, Imortal (nomes provisórios) |
| Categoria de poder | A "patente por categoria de poder" do PLAN-001 vira a **faixa de índice**: só se ganha ranking contra oponentes da própria faixa (sem "farmar" decks fracos) |
| Recompensas | Partidas PvP **dividem o mesmo limite diário** de recompensa cheia do PvE (10 / VIP 15). Vitória na defesa: +Pontos pequenos, até 5 por dia. Sem baú por vitória no M2 (recompensa de temporada fica para o M4) |
| Anti-abuso | Mesmo oponente no máximo 3× por dia com ranking; vitória contra bot ou fora da faixa não mexe no ranking; ledger registra tudo (`pvp_reward`, `pvp_defense_reward`) |
| VIP | Igual ao PvE: só progressão (+50% de recompensa). O matchmaking por índice faz o VIP enfrentar decks de força parecida |
| Temporada | Sem reset no M2 (o reset de 90 dias é do M4); o ranking do M2 é "pré-temporada" |

## 4. Etapas

| Etapa | Entrega | Depende de |
|---|---|---|
| **M2.0 Medir** | `engine/dota86/strength.py` (índice contra o painel do PvE) e `tools/pvp_sim.py`: população simulada de decks (coleções de 1 a 90 dias, gratuito e VIP, do `economy_sim`), matchmaking pelo índice × pelo poder efetivo, evidência **PVP-r1** | aprovação desta spec |
| **M2.1 Motor** | índice, faixa, Elo esperado, testes | M2.0 passar MM1–MM3 |
| **M2.2 API** | `DefenseSnapshot`, `Rating`, `Match` com os retratos; `GET /api/pvp/opponents`, `POST /api/pvp/battle`, `PUT /api/pvp/defense`, `GET /api/pvp/ranking`; limites e ledger; testes | M2.1 |
| **M2.3 Front** | página PvP (defesa, oponentes, desafio, replay), ranking, histórico de defesas | M2.2 |

## 5. Critérios (medidos no `pvp_sim.py`, depois nos testes)

| ID | Critério | Alvo inicial |
|---|---|---|
| MM1 | Sem extremos: vitória real do desafiante nas partidas casadas | 35–65% em ≥ 90% das partidas |
| MM2 | Replay reproduzível: refazer a partida com seed e retratos dá o mesmo log | 100% |
| MM3 | O índice prevê melhor que o poder efetivo: erro médio entre vitória esperada e real | índice ≤ 5 p.p. e menor que o do poder efetivo |
| MM4 | Jogador novo (deck dos baús iniciais) nunca casa com deck a 100% | 0 casos |
| MM5 | Economia: PvP não muda E2–E5 (o limite diário é o mesmo) | E2–E5 continuam passando |
| MM6 | Custo do índice ao salvar a defesa | ≤ 1 s no servidor local |

## 6. Riscos

- **Índice "decorável"**: jogadores podem otimizar contra os 20 bots em vez de contra pessoas. Mitigação: o painel é só
  medida de faixa; o ranking vem das partidas reais.
- **Push cedo** domina os bots do circuito; o painel pode favorecer decks anti-Push. Medir no M2.0 por tática.
- **Defesa forte e parada**: quem não joga mais continua no ranking. Mitigação: defesa sem uso há 14 dias sai da lista.
- **Base pequena no beta**: o preenchimento com bots resolve a lista, mas o ranking só tem sentido com gente.

## 7. Perguntas (recomendação marcada)

- **Q1**: Casar pelo **índice medido contra os bots do PvE** (recomendado) ou pelo poder efetivo, como no plano?
- **Q2**: Defesa **não gasta durabilidade** (recomendado) ou gasta como o resto (D13 pura)?
- **Q3**: PvP **divide o limite diário** com o PvE (recomendado) ou tem limite próprio?
- **Q4**: Completar a lista com **bots do circuito** quando faltar gente, sem ranking (recomendado)?
- **Q5**: Elo simples com patentes por faixa e sem reset até o M4 (recomendado)?
- **Q6**: Começar pelo **M2.0 (só medir, evidência PVP-r1)** antes de qualquer modelo ou tela (recomendado)?

## 8. Execução do M2.0 (2026-11-30)

`engine/dota86/strength.py` (índice: soma das vitórias contra os 20 bots, 20 seeds por etapa; `expected_win`
logística) e `tools/pvp_sim.py` (600 decks do novo ao 100%, 1.500 pares aleatórios, 100 partidas por par casado).
Evidência: [PVP-r1](../../evidence/PVP-r1.md).

| Critério | Resultado |
|---|---|
| MM1 | **FALHA**: casando pelo índice, 46% dos pares ficam em 35–65% (poder efetivo: 18%); alvo 90% |
| MM2 | PASS (replays idênticos) |
| MM3 | PASS: erro de calibração 1,9 p.p. (índice) × 2,3 p.p. (poder efetivo) |
| MM4 | PASS (novo nunca casa com deck a 100%) |
| MM5 | PASS por construção |
| MM6 | PASS: 0,33 s por índice |

Achados:
1. **O índice é melhor que o poder efetivo** para casar (46% × 18% de pares equilibrados), e prevê bem a vitória
   média (MM3), mas o confronto entre dois decks específicos de índice parecido ainda costuma ter favorito claro.
2. Causa provável: a variação de ±10% por duelo quase não muda o vencedor entre decks diferentes; o resultado de um
   par é quase determinístico. É o mesmo achado do PvE (§7 da SPEC-005): o confronto de times, heróis e táticas pesa
   mais que a força total.
3. Viés por tática pequeno (−2,2 a +2,1 p.p.): o painel de bots não favorece uma tática.
4. Índice repetível: o mesmo deck com outras seeds muda 0,14 etapa em média.

MM1 fica para decisão do dono (próximo passo).

## 9. Decisão sobre o MM1 (2026-11-30): casar pelo confronto simulado (opção A)

Aprovada pelo dono. O índice continua como **triagem** (faixa ±1,5, até 30 candidatos mais próximos); depois o servidor
**testa o confronto** do desafiante contra cada candidato (partidas com seeds fixas) e só oferece os que ficam na faixa
de equilíbrio. A lista mostra até 3; sem candidato, entram os bots do circuito (sem ranking). O teste é refeito quando o
desafiante muda de deck ou de tática. Motor e balanceamento não mudam. Alternativas descartadas: aumentar a variação
das partidas (fere D1 e pede recalibrar tudo) e rever a meta (aceitaria confrontos desequilibrados).

Validação antes do M2.1: PVP-r2 mede variantes do teste (20, 40 e 80 partidas; faixa aceita 35–65% e 40–60%), a
fração de listas cheias, parciais e só de bots (600 e 150 decks) e o custo por lista.

## 10. Revisão da decisão (2026-11-30): busca simples pelo poder do deck

O dono achou a triagem com teste de confronto complexa demais e pediu para **começar simples: buscar o oponente pelo
poder do deck**, um valor aproximado conforme as recomendações. Substitui o §9.

| Item | Decisão |
|---|---|
| Valor de poder | **Índice de força** (0–20, §2), calculado ao salvar a defesa. Na PVP-r1/r2 prevê melhor que o poder efetivo (MM3: 1,9 × 2,3 p.p.; pares equilibrados 44% × 20%) |
| Busca ("procurar oponente") | Decks de defesa com índice a **±1,5** do deck do desafiante; se houver menos de 3, a faixa abre de 0,5 em 0,5 até ±3; depois disso, bots do circuito (sem ranking). Lista de até 3, sorteados entre os mais próximos |
| Vitória esperada (Elo) | `expected_win` pela diferença de índice (escala ajustada na PVP-r2: 0,52) |
| Teste de confronto (§9) | **Fora do M2.1.** Fica registrado na [PVP-r2](../../evidence/PVP-r2.md) como melhoria possível (88% de pares equilibrados, ~2 s por lista) |

**MM1 revisto** (o alvo de 90% só era alcançável com o teste de confronto): com a busca pelo índice, **mediana de
|vitória do desafiante − 50%| ≤ 20 p.p.** (PVP-r2: 18 p.p.; poder efetivo: 39 p.p.). MM4 continua (novo nunca casa com
deck a 100%: PASS). Aceita-se que confrontos de força parecida possam ter favorito por tática e heróis: é parte do
"super trunfo", e o jogador vê time, tática e heróis do oponente antes de desafiar.

## 11. Execução do M2.1 (2026-11-30)

`engine/dota86/strength.py`: `find_opponents` (faixa ±1,5 abrindo de 0,5 em 0,5 até ±3, sorteio de 3 entre os 6 mais
próximos, bots completam a lista), `rating_update` (Elo, K = 32, vitória esperada pelo índice com escala 0,52) e
`rank_name` (patentes provisórias de 100 em 100 a partir de 900). Testes: 5 novos em `tests/test_strength.py` (faixa e
tamanho da lista, ampliação e bots, novo nunca encontra deck a 100%, soma zero e zebra, patentes). Próximo: M2.2 (API).

## 12. Preparação do M2.2 (2026-11-30, sem tocar na API)

Feito em arquivo novo, para não cruzar com a outra frente (que está mexendo na API e no replay):
`engine/dota86/snapshot.py` — retrato congelado do deck (`lineup_to_json` / `lineup_from_json`, versão 1,
`snapshot_hash`). Testes em `tests/test_snapshot.py`: ida e volta idêntica pelo JSON, replay igual a partir dos
retratos e da seed (MM2), valores congelados (mudar a coleção não muda a defesa), impressão digital estável, versão
desconhecida recusada.

Desenho da API (implementar quando a API estiver livre; migração depois da `0007_match_replay`):

| Peça | Desenho |
|---|---|
| `DefenseDeck` (1 por jogador) | `player` (1:1), `deck` (origem, opcional), `snapshot` (JSON do retrato), `snapshot_hash`, `index` (índice de força), `updated`, `last_challenged` |
| `Rating` (1 por jogador) | `player` (1:1), `rating` (1000), `wins`, `losses`, `defense_wins`, `defense_today`, `day` |
| `Match` | `mode = "pvp"`; `opponent` = nome do defensor ou do bot; guardar os dois retratos e o índice dos dois no `replay` (campo da 0007) para reproduzir |
| `PUT /api/pvp/defense {deck}` | valida o deck pelo `_lineup` existente, congela o retrato, calcula o índice (~0,2 s) |
| `GET /api/pvp/opponents` | `find_opponents` com o índice do deck escolhido pelo desafiante contra as defesas (sem a própria; sem defesa parada há 14 dias); completa com bots do circuito pelo índice mais próximo; troca a lista no máximo 1×/hora |
| `POST /api/pvp/battle {deck, opponent}` | só oponentes da lista vigente; seed do servidor; atacante gasta durabilidade (D13), defesa não; recompensa no **mesmo limite diário** do PvE; ranking só contra humanos da faixa, no máximo 3×/dia contra o mesmo defensor; vitória da defesa paga Pontos pequenos ao defensor (até 5/dia); ledger `pvp_reward` e `pvp_defense_reward` |
| `GET /api/pvp/ranking` | top 50 por `rating`, patente (`rank_name`) e a posição do jogador |
| Testes | defesa congelada; lista sem a própria defesa; bots quando falta gente; limite diário compartilhado; anti-abuso (3×/dia); Elo soma zero; defesa não gasta durabilidade; replay pela seed e retratos |

## 13. Execução do M2.2 (2026-12-01)

API do PvP em `api/game/pvp.py`, na ordem do COORD-DOTA86-001 (migração `0011_pvp`, depois da PT0 do playtester).

| Peça | Implementação |
|---|---|
| `DefenseDeck` (1 por jogador) | retrato (`lineup_to_json`), `snapshot_hash`, `index`, `updated`, `last_challenged`; Ledger `pvp_defense_set` |
| `Rating` (1 por jogador) | `rating` (1000), vitórias e derrotas, defesas vencidas e perdidas, `defense_paid_today`, e a lista vigente (`offer`, `offer_at`) |
| `PUT/GET /api/pvp/defense` | congela um deck salvo e calcula o índice |
| `GET /api/pvp/opponents?deck=&refresh=1` | `find_opponents` sobre as defesas, sem a própria, sem playtester (Q9 do PLAN-011) e sem quem está parado há 14 dias; bots do circuito completam pelo índice mais próximo; time, tática, heróis e índice visíveis; troca 1×/hora |
| `POST /api/pvp/battle {deck, opponent:{kind,id}}` | só quem está na lista; seed do servidor; o atacante gasta (D13), a defesa não; recompensa de partida normal no **mesmo limite diário** do PvE (Ledger `pvp_reward`); Elo só contra humanos da faixa (±3) e no máximo 3×/dia contra o mesmo defensor; defesa vencida paga 5 Pontos ao defensor, até 5 por dia (`pvp_defense_reward`); `Match.mode = "pvp"` com os dois retratos, os índices e o defensor em `replay.pvp` |
| `GET /api/pvp/ranking` | top 50 (sem playtesters), patente (`rank_name`) e a posição do jogador |
| Playtester (PT5 antecipada) | desafio casual: não gasta, não paga, não mexe no ranking nem no defensor; guarda o trace e o "teria ganho" |

Regras numéricas novas em `engine/dota86/economy.py` (`PVP_*`). O cálculo da recompensa de partida foi extraído do
`battle_pve` (`_payout`, `_wear`, `_apply_payout`) e é o mesmo para PvE e PvP.

Testes (11 novos; 103 da API): defesa congelada; lista sem a própria, sem playtester e sem parado, completada por
bots; troca 1×/hora; só oponente da lista; defesa não gasta e atacante gasta; limite diário compartilhado; 3×/dia
contra o mesmo defensor; Elo soma zero (±0,1 de arredondamento); bot nunca ranqueia; pagamento da defesa com teto
diário; **MM2** (os retratos e a seed refazem o mesmo log); playtester casual; rotas da API.

**MM6**: índice de um deck em 0,49 s no contêiner (alvo ≤ 1 s). Ponto de atenção: a primeira lista de oponentes
depois que o servidor sobe calcula os índices dos 20 bots (6,3 s, em cache depois). Melhoria possível: gravar esses
índices junto dos bots na calibração (`pve_bots.json`).

**Feito em 2026-12-01 (evidência PVP-r4)**: o índice dos bots fica num arquivo no diretório temporário, com nome pela
impressão digital do motor e do catálogo (`dota86.fingerprint`), e é aquecido em segundo plano quando o servidor sobe
(`api/game/apps.py`). Processo novo: 0,22 s (antes 6,9 s). Preferido a gravar no `pve_bots.json` porque se invalida
sozinho quando o motor ou os bots mudam e não mexe em `data/seed`.

Próximo: **M2.3** (front do PvP e do ranking, seguindo a bíblia visual).

## 14. Execução do M2.3 (2026-12-01)

Página **Arena PvP** (`#/pvp`, grupo Jogar; `web/src/pages/PvpPage.jsx`, estilos em `play.css`), seguindo a bíblia
(você em verde à esquerda, adversário em vermelho à direita, estado com ícone e texto):

- **Patente**: nome, pontos, posição, vitórias e derrotas no ataque e na defesa.
- **Sua defesa**: deck congelado com índice, time, tática e heróis; definir ou trocar.
- **Desafiar**: deck de ataque, "Procurar oponentes", 3 cartões com nome, "jogador · vale ranking" ou "bot do
  circuito · sem ranking", time, tática, heróis, índice dos dois lados com barra e chance estimada (`expected`, vinda
  do motor), "Desafiar"; "Trocar a lista" com a hora da próxima troca.
- **Fim de partida**: o replay de trunfo de sempre, mais a linha do ranking (antes → depois e patente) ou "sem efeito
  no ranking". Partida de teste mostra o selo **Teste** e o "teria ganho" (antecipa parte da PT3).
- **Ranking**: top 50 com a sua linha destacada.
- **Partidas**: etiquetas "PvP" e "Teste".

API: a lista de oponentes traz `expected` e `ranked`; o JSON da partida traz `mode`; sem lista ainda, `GET
/api/pvp/opponents` responde `{opponents: null}`. Evidência: [PVP-r3](../../evidence/PVP-r3.md).
