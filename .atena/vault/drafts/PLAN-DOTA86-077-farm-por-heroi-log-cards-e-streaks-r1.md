# PLAN-DOTA86-077 · Farm por herói, log mais claro, cartão do herói, cor de slot e streaks · r1 (RASCUNHO)

Estende o PLAN-075 (combate, farm na tela) e o PLAN-076 (mapa). Pedido do dono (2026-12-09), pedindo fidelidade ao Dota, adaptada
ao Dotinha86. Atrás de `COMBAT_V2`; números provisórios, **sem calibrar** (duração, chance de vitória e índice de força ficam como estão).
Nada aqui foi implementado. Estado: **aguardando D1 a D10** (★ = recomendada).

## 1. O que você pediu

1. Pesquisar estatísticas de farm para que o status do herói seja a base do farm dele.
2. Melhorar as estatísticas do log, para o jogador entender o que acontece.
3. Informações do herói: KDA, itens, ícone miniatura e ouro atual, com o ganho ou a perda de ouro subindo ao lado (luta ou farm).
4. Tirar os creeps das rotas (não ficou bom).
5. Mostrar se o creep está normal, super ou mega.
6. Uma cor por slot de herói, em volta do ícone, e as informações do herói na cor do slot.
7. Os streaks do jogador na tela, fiéis ao Dota.

## 2. O que existe hoje (conferido no código)

- **Farm:** `LH_PER_MIN` é igual para quem farma (6, 7 e 8 por minuto em early, mid e late). O que diferencia o herói é só o `farm` do `heroes.json`
  (de 0,80 a 1,30 de ouro por last hit), que hoje mora na posição e no perfil: pos 1 ≈ 1,10 a 1,30; pos 2 ≈ 1,00 a 1,15; pos 3 ≈ 0,95 a 1,05;
  pos 4 ≈ 0,90 a 0,95; pos 5 ≈ 0,80 a 0,85. Itens de farm (Radiance, Battle Fury, Soul Ring) já somam bônus (lote H).
- **Streak:** o motor já guarda o streak de cada herói e paga o bônus por derrubar quem está em sequência (`STREAK_GOLD`, de 3 a 10 abates), mais o
  First Blood. Cada abate do replay traz `streak` (o que **terminou**) e `first`. O front não mostra nada disso como evento.
- **Log:** `MatchStats` mostra A/M/As, dano, torres, ouro, nível e LH só no fim; o placar por fase tem abates, LH e vantagem. O cartão do herói na batalha
  tem nome, LH, patrimônio e nível (`FarmCell`), sem KDA, itens, ícone nem ouro em caixa.
- **Creeps:** `Creeps` desenha bolinhas na rota; o estado (`normal`, `super`, `mega`) já vem em `farm.lanes`.
- **Ouro por herói no replay:** só o patrimônio (`farm.gold`). O ouro em caixa (`pocket`) existe no motor, mas não vai no replay.

## 3. Pesquisa (o que achei e o que não achei)

Fiz duas buscas na web. O resultado foi fraco: blogs comerciais de ranking e fóruns, sem tabela por posição confiável, e nada oficial sobre streaks. Por isso:

- **Referências de farm que uso como ordem de grandeza (de memória, não verificadas):** carry de pro ≈ 70 a 85 last hits aos 10 min e 600 a 750 GPM;
  mid ≈ 60 a 75 aos 10 min e 600 a 700 GPM, com XPM alto; offlane ≈ 40 a 55 e 450 a 550 GPM; suporte 4 ≈ 25 a 40 e 350 a 450; suporte 5 ≈ 15 a 30 e 300 a 380.
  Os pubs ficam bem abaixo (carry de 380 a 660 GPM, conforme o ranking).
- **Fonte boa para fechar os números:** a API pública do OpenDota (`/benchmarks`) traz, por herói, os percentis de GPM, XPM e last hits por minuto.
  Dá para gerar uma tabela fixa uma vez, por um script de ferramentas, **sem dependência nova nem chamada em tempo de execução** (ver D2).
- **Streaks (de memória, a confirmar na Liquipedia/wiki antes de implementar):** sequência de abates sem morrer: 3 Killing Spree, 4 Dominating, 5 Mega Kill,
  6 Unstoppable, 7 Wicked Sick, 8 Monster Kill, 9 Godlike, 10 ou mais Beyond Godlike. Multi-abate (cada abate novo dentro de ~18 s do anterior): 2 Double Kill,
  3 Triple Kill, 4 Ultra Kill, 5 Rampage. Quando um herói com sequência de 3 ou mais morre, é um Shutdown e quem matou ganha o bônus maior. A morte zera a sequência.
  O motor já segue esse desenho em ouro; falta a cena.

## 4. Proposta

### 4.1 Farm com o status do herói (N1, motor atrás da chave)

A base do farm passa a vir de uma tabela de dados e não mais de um `farm` solto:

- Novo `data/seed/farm_profile.json`, por herói: `lh_per_min` por fase (early, mid, late, superlate) e `gold_mult` (o `farm` de hoje, que passa a ser derivado).
- **Como se monta:** a posição dá a base (pos 1 e 2 farmam mais, pos 5 menos), o perfil do herói (`early`, `mid`, `late`, `push`) muda a curva entre as fases
  (um herói late farma devagar no early e acelera no late; um push limpa a rota mais rápido) e o atributo e a vida ajustam pouco. Se D2 for aprovada, um script
  ajusta cada herói pelos benchmarks do OpenDota.
- O motor usa `lh_per_min[fase]` do farmer no lugar do 6/7/8 fixo. Quando a chave está desligada, nada muda e o hash fica igual.
- Fiel ao Dota: o ouro e o XP por last hit continuam vindo do creep e do nível, e o herói muda **quanto** ele farma, não o valor do creep.

### 4.2 Log que explica (N2)

Painel "Por que" e estatísticas, tudo derivado do replay que já existe (sem mudar o motor, salvo o que as outras seções pedem):

- **Linha do tempo de eventos:** First Blood, streaks, torres e barracas caídas, mega creeps liberados, high-ground perdido, itens que decidiram a luta (o replay já traz `fx`).
- **Gráfico de vantagem de ouro e de XP** do time ao longo da partida, como a aba de gráficos do Dota (o replay já tem `farm.gold` e `farm.xp` por confronto).
- **Tabela por herói, como o placar do Dota:** nível, K/D/A, patrimônio, LH, GPM, XPM, dano, dano em torres e itens. Passa a existir também na batalha ao vivo.
- **Por que o confronto foi ganho:** as vantagens que pesaram (counters, high-ground, item, nível), em uma linha por confronto, usando `counters`, `high` e `fx`.
- **Ouro perdido na morte** (`lost`) e **ouro gasto** (`spent`) no resumo, para o jogador ver para onde o ouro foi.

### 4.3 Cartão do herói (N3)

Cada herói, na lista do time e no placar, mostra: miniatura com anel do slot, **K/D/A**, **itens** em miniaturas (até 6 mais o que for do cinto da mochila), **nível**,
**LH**, **ouro atual** (o que ele tem no bolso, como o HUD do Dota) e, ao lado dele, a variação que sobe e some: `+198` (abate), `+68` (assistência), `+31` (farm),
`−38` (morte). O patrimônio vai na dica.

- **Replay:** `farm.cash` (ouro em caixa) por herói, opcional, inteiro. Todo o resto sai do que já existe: K/D/A acumulados, `kills[].gold`, `assist`, `lost` e a diferença de `farm.gold`.
- **Compras** não entram como perda (são troca de ouro por item); aparecem como um `−custo` cinza discreto. Ver D5.

### 4.4 Tirar os creeps das rotas e mostrar o estado deles (N4)

- O componente `Creeps` sai do mapa. Nenhuma bolinha anda pelas rotas.
- **Estado do creep:** um selo por rota e lado, junto à barraca caída (que é onde o estado nasce): `S` (super) e `M` (mega), na cor de quem manda os creeps, com dica
  "super creeps desta rota" ou "mega creeps: todas as barracas caíram". Mais uma linha de legenda sob o mapa: "Creeps contra você: cima normal · meio super · baixo mega".
- Fiel ao Dota: **super** aparece quando uma barraca do lado cai e **mega** quando as três caem; os creeps normais não têm selo.

### 4.5 Cor de slot (N5)

- **Cinco cores**, uma por posição (slot 1 a 5), usadas **nos dois times**: azul, verde-água, roxo, amarelo e laranja, ao estilo das cores de jogador do Dota, como tokens
  `--slot-1` a `--slot-5` em `styles.css`, escolhidas para contrastar com o fundo escuro e entre si (inclui conferência de daltonismo). O time continua distinto pelo lado
  da tela, pelo nome do time e pelo traço do lado, já que o verde e o vermelho do time deixam de ser as cores do herói.
- **Onde aplica:** anel em volta da miniatura (mapa, lista, cartão, placar), nome, K/D/A, LH, ouro e as variações de ouro do herói, e a linha dele no log.
- **Acessibilidade:** a cor nunca é a única pista (o número do slot e o nome continuam). Texto na cor do slot precisa de contraste mínimo 4,5:1 no fundo `--pedra-800`.
- No Dota original os dois times têm cinco cores diferentes cada (dez no total); com 10 cores a leitura piora. Adapto para 5 cores e mantenho o lado como segundo sinal (D6).

### 4.6 Streaks na tela (N6)

Tudo derivado dos abates do replay (K/D acumulados por herói e abates por confronto); nenhum dado novo do motor:

- **Contador no cartão do herói:** ícone de chama com o número de abates seguidos, a partir de 3, na cor do slot; some na morte.
- **Anúncio no mapa e no log** (faixa curta, sem som), com o nome do streak em português: 3 a 10+ conforme a tabela da seção 3. Ao quebrar, **Shutdown** com o ouro do bônus.
- **Multi-abate:** Double, Triple, Ultra e Rampage quando o mesmo herói derruba 2, 3, 4 ou 5 no **mesmo confronto** (o motor resolve um confronto por vez, dentro da janela de ~18 s do Dota).
- **First Blood** com destaque (já existe `first`).
- **Fim de partida:** o placar mostra o maior streak e o maior multi-abate de cada herói.
- Nomes: o Dota usa os nomes do anunciador; adapto para português próprio e curto, no mesmo escalonamento, para não copiar texto do jogo (D8).

## 5. Lotes

| Lote | Entrega | Verificação |
|---|---|---|
| N1 | `farm_profile.json`, motor lendo `lh_per_min` por herói e fase | testes do motor; chave desligada com hash igual; medição de 1.500 partidas (só reporto, sem calibrar) |
| N2 | linha do tempo, gráficos, placar por herói ao vivo, "por que" | `check_battle.mjs`; captura de tela |
| N3 | `farm.cash` + cartão do herói (KDA, itens, ouro e variações) | testes do motor e do front; captura |
| N4 | sem creeps nas rotas, selos S/M e legenda | teste de geometria e captura |
| N5 | tokens `--slot-*` e aplicação nas telas | teste de contraste e captura em 375 px |
| N6 | streaks, multi-abate, Shutdown e faixas | testes de timeline com replays reais |

## 6. Fora do escopo

- Calibrar duração, chance de vitória e índice de força (ficam como estão, como combinado).
- Som de anunciador, replay com posição real de heróis, last hit por herói individual dentro de um mesmo grupo de rota além do que o motor já separa.
- Qualquer chamada de rede em tempo de execução; só o script de ferramentas do D2, e só com a sua aprovação.
- Commit, push ou dependência nova sem a sua autorização.

## 7. Decisões

| # | Pergunta | ★ Recomendação | Alternativa |
|---|---|---|---|
| D1 | Base do farm | ★ Tabela `farm_profile.json` com `lh_per_min` por fase e `gold_mult`, montada por posição, perfil e atributo | Só ajustar o `farm` atual por posição |
| D2 | Fonte dos números | ★ Script de ferramentas que lê os benchmarks do OpenDota **uma vez** e grava a tabela fixa (sem dependência nova) | Usar só as ordens de grandeza da seção 3, sem fonte externa |
| D3 | Escopo do log | ★ Linha do tempo, gráfico de ouro e XP, placar por herói e "por que" | Só placar por herói e linha do tempo |
| D4 | Ouro mostrado no cartão | ★ Ouro em caixa (como o HUD do Dota), com o patrimônio na dica | Mostrar o patrimônio |
| D5 | Compras na variação de ouro | ★ Mostrar como `−custo` cinza discreto, separado de perda por morte | Não mostrar compras |
| D6 | Cores de slot | ★ 5 cores iguais nos dois times, com o lado como segundo sinal | 10 cores, como no Dota original |
| D7 | Estado do creep | ★ Selo S/M junto à barraca caída e legenda sob o mapa | Só a legenda sob o mapa |
| D8 | Nomes dos streaks | ★ Mesmo escalonamento do Dota (3 a 10 e Double a Rampage), nomes em português próprio e curto | Nomes idênticos ao anunciador do Dota |
| D9 | Multi-abate | ★ Mesmo herói, mesmo confronto | Janela de 18 s entre confrontos seguidos |
| D10 | Ordem de entrega | ★ N1, N3, N5, N4, N6, N2 (o dado e o cartão antes do log), um commit no fim | Um commit por lote |

## 8. Riscos e pendências

- **Pesquisa fraca:** sem o D2, os números de farm por posição ficam de memória e provisórios. Eu aviso na evidência.
- **Cores:** cinco cores e verde/vermelho do time brigam se o anel e o preenchimento ficarem juntos; o desenho precisa do seu olho.
- **Densidade do cartão:** KDA, itens, ouro e variações cabem no painel lateral só com a caixa fixa (PLAN-035, sem mudar de tamanho). Em 375 px os itens ficam numa segunda linha.
- Replay antigo (sem `farm.cash` e sem `farm`) abre como hoje, sem o ouro em caixa e sem as variações.
- Sem commit, push ou dependência nova sem a sua autorização.

Fontes consultadas (fracas): [teamsmurf — GPM por ranking](https://teamsmurf.com/dota-2-gpm-by-rank/), [cyberscore — métricas por minuto](https://cyberscore.live/en/glossary/per-minute-metrics/), [ludo.guide — Monster Kill](https://www.ludo.guide/guide/dota-2/gameplay-mechanics-systems/game-systems-features/kill-streaks/monster-kill).
