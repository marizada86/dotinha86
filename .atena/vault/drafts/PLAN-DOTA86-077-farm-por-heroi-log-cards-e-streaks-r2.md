# PLAN-DOTA86-077 · Farm por herói, log mais claro, cartão do herói, cor de slot e streaks · r2 (RASCUNHO)

Estende o PLAN-075 (combate, farm na tela) e o PLAN-076 (mapa). Pedido do dono (2026-12-09), pedindo fidelidade ao Dota, adaptada
ao Dotinha86. Atrás de `COMBAT_V2`; números provisórios, **sem calibrar** (duração, chance de vitória e índice de força ficam como estão).
Nada aqui foi implementado. Estado: **aprovado (★ D1 a D10) e implementado em 2026-12-09; evidência em .atena/evidence/PLAN-077-farm-cartao-streaks.md**.

**r2 (2026-12-09):** refeito depois de analisar a página de economia do Dotabuff que você indicou (seção 3). O dado real mudou o N1: o motor já
acerta a divisão do farm entre as posições; o que falta é a diferença **entre heróis da mesma posição**. A r1 fica ao lado, só para histórico.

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

## 3. Pesquisa: Dotabuff, economia dos heróis

Fonte: [Dotabuff, heróis, visão Economia](https://pt.dotabuff.com/heroes?show=heroes&view=economy&mode=all-pick&date=7d) (últimos 7 dias, Escolha Livre,
todas as faixas e todas as posições; lida em 2026-12-09). A tabela traz, por herói, patrimônio (NW), GPM, XPM, last hits (LH) e negados (DN) **por partida**.
Li os 127 heróis; os **60 do Dotinha86 têm todos correspondência**, sem nenhum faltando.

**O que a tabela diz, agrupando os nossos 60 pela posição principal (média por herói):**

| Posição | GPM | XPM | LH | `farm` atual |
|---|---|---|---|---|
| 1 | 562 | 869 | 315 | 1,18 |
| 2 | 512 | 851 | 246 | 1,09 |
| 3 | 475 | 758 | 214 | 0,98 |
| 4 | 374 | 668 | 109 | 0,92 |
| 5 | 339 | 622 | 80 | 0,85 |

**Comparação com o motor** (5 partidas de amostra, 10 heróis por posição somados, fatia de cada posição no total do time):

| | pos 1 | pos 2 | pos 3 | pos 4 | pos 5 |
|---|---|---|---|---|---|
| LH: Dotabuff | 33% | 26% | 22% | 11% | 8% |
| LH: motor | 28% | 27% | 28% | 12% | 5% |
| Ouro: Dotabuff (GPM) | 25% | 23% | 21% | 17% | 15% |
| Ouro: motor | 26% | 24% | 21% | 15% | 14% |
| XP: Dotabuff (XPM) | 23% | 23% | 20% | 18% | 17% |
| XP: motor | 24% | 23% | 20% | 17% | 16% |

**Conclusões**

1. **Ouro e XP por posição já estão fiéis** (diferença de até 2 pontos). Não mexo nisso.
2. **Last hits** têm três desvios: a pos 3 farma demais (28% contra 22%), a pos 1 de menos (28% contra 33%) e a pos 5 de menos (5% contra 8%).
3. **O maior vazio é dentro da posição.** Pelo LH do Dotabuff, o herói varia muito em torno da média da sua posição. Exemplos, como razão à média da posição: pos 1
   Luna 1,31 e Medusa 1,24 contra Lone Druid 0,81 e Gyrocopter 0,62; pos 2 Templar Assassin 1,38 e Tinker 1,36 contra Invoker 0,73 e Windranger 0,68; pos 3 Nature's
   Prophet 1,39 e Sand King 1,25 contra Tidehunter 0,90 e Largo 0,61; pos 4 Earthshaker 1,95 e Snapfire 1,36 contra Dark Willow 0,60 e Bounty Hunter 0,49;
   pos 5 Warlock 1,36 e Jakiro 1,25 contra Lion 0,80 e Witch Doctor 0,59. O `farm` do `heroes.json` varia só ±10% dentro da posição e não separa esses heróis.
4. **Limites do dado:** é por herói e mistura as posições em que ele é jogado; não traz a duração média da partida (o motor tem mediana de 52 min, então
   comparo **fatias e razões, não números absolutos**); o DN (negados) não existe no Dotinha86 e fica fora; o LH do Dotabuff inclui neutros.
5. **Streaks e multi-abate:** a página não traz nada disso. Os limiares continuam de memória, a confirmar na Liquipedia antes do N6.

**Streaks (de memória, a confirmar):** sequência de abates sem morrer: 3 Killing Spree, 4 Dominating, 5 Mega Kill, 6 Unstoppable, 7 Wicked Sick, 8 Monster Kill,
9 Godlike, 10 ou mais Beyond Godlike. Multi-abate (cada abate novo dentro de ~18 s do anterior): 2 Double Kill, 3 Triple Kill, 4 Ultra Kill, 5 Rampage. Morrer com
sequência de 3 ou mais é Shutdown, com o bônus maior para quem matou; a morte zera a sequência. O motor já paga isso em ouro (`STREAK_GOLD`); falta a cena.

## 4. Proposta

### 4.1 Farm com o status do herói (N1, motor atrás da chave)

Novo `data/seed/farm_profile.json`, **dados fixos, sem chamada de rede em tempo de execução**, por herói:

| Campo | De onde vem |
|---|---|
| `lh_index` | LH do herói no Dotabuff dividido pela média da posição principal dele (limitado a 0,6 a 1,4 para não distorcer; a raiz suaviza os extremos) |
| `xp_index` | XPM do herói dividido pela média da posição (limitado a 0,85 a 1,15, porque o XP varia pouco) |
| `gold_mult` | o `farm` atual, **mantido** (o ouro por posição já bate com o Dotabuff) |
| `source` | `dotabuff-economia-20261209` e o filtro (7 dias, Escolha Livre, todas as faixas) |

- **No motor:** o último golpe do farmer passa a render `LH_PER_MIN[fase] × lh_index` e o XP da trilha, `× xp_index`. Isso dá a diferença entre Luna e Gyrocopter sem
  mudar a divisão por posição. Nada muda com a chave desligada (mesmo hash).
- **Retoque da divisão de last hits por posição** (provisório): mover a pos 3 de 28% para perto de 22% e subir a pos 1 e a pos 5, ajustando um peso por posição no
  último golpe. É o único ajuste de calibragem e fica numa constante só; se preferir, deixo fora (D1).
- **Melhoria opcional de fidelidade (D2):** o Dotabuff tem o filtro de posição. Com cinco leituras a mais (uma por posição), cada herói passa a usar o índice **na
  posição em que ele joga no Dotinha86**, em vez da mistura de posições. Eu leio as páginas pelo navegador, uma vez, na implementação.
- **Fiel ao Dota:** o valor do creep continua vindo do creep e do nível; o herói muda **quanto** ele farma.
- **Direitos do dado:** guardo só os índices derivados e a citação da fonte e da data, não a tabela copiada nem o logotipo do site.

### 4.2 Log que explica (N2)

Painel "Por que" e estatísticas, tudo derivado do replay que já existe (sem mudar o motor, salvo o que as outras seções pedem):

- **Linha do tempo de eventos:** First Blood, streaks, torres e barracas caídas, mega creeps liberados, high-ground perdido, itens que decidiram a luta (o replay já traz `fx`).
- **Gráfico de vantagem de ouro e de XP** do time ao longo da partida, como a aba de gráficos do Dota (o replay já tem `farm.gold` e `farm.xp` por confronto).
- **Tabela por herói, como o placar do Dota:** nível, K/D/A, patrimônio, LH, GPM, XPM, dano, dano em torres e itens. Passa a existir também na batalha ao vivo.
- **Por que o confronto foi ganho:** as vantagens que pesaram (counters, high-ground, item, nível), em uma linha por confronto, usando `counters`, `high` e `fx`.
- **Colunas do placar iguais à visão Economia do Dotabuff:** patrimônio, GPM, XPM e LH (o DN não existe aqui), mais K/D/A e itens, para o jogador comparar com o que já conhece.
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
| N1 | `farm_profile.json` (índices de LH e XP por herói) e motor lendo os índices | testes do motor; chave desligada com hash igual; medição de 1.500 partidas (só reporto, sem calibrar) |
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
| D1 | Base do farm | ★ Índices `lh_index` e `xp_index` por herói (Dotabuff), mantendo o `farm` atual no ouro e retocando só a fatia de LH por posição | Só os índices, sem retocar a fatia por posição |
| D2 | Fonte dos números | ★ Dotabuff, com as 5 leituras por posição na implementação, gravando só índices fixos e a citação (sem dependência nova, sem rede em execução) | Usar só a leitura que já fiz (todas as posições misturadas) |
| D3 | Escopo do log | ★ Linha do tempo, gráfico de ouro e XP, placar por herói e "por que" | Só placar por herói e linha do tempo |
| D4 | Ouro mostrado no cartão | ★ Ouro em caixa (como o HUD do Dota), com o patrimônio na dica | Mostrar o patrimônio |
| D5 | Compras na variação de ouro | ★ Mostrar como `−custo` cinza discreto, separado de perda por morte | Não mostrar compras |
| D6 | Cores de slot | ★ 5 cores iguais nos dois times, com o lado como segundo sinal | 10 cores, como no Dota original |
| D7 | Estado do creep | ★ Selo S/M junto à barraca caída e legenda sob o mapa | Só a legenda sob o mapa |
| D8 | Nomes dos streaks | ★ Mesmo escalonamento do Dota (3 a 10 e Double a Rampage), nomes em português próprio e curto | Nomes idênticos ao anunciador do Dota |
| D9 | Multi-abate | ★ Mesmo herói, mesmo confronto | Janela de 18 s entre confrontos seguidos |
| D10 | Ordem de entrega | ★ N1, N3, N5, N4, N6, N2 (o dado e o cartão antes do log), um commit no fim | Um commit por lote |

## 8. Riscos e pendências

- **Dado de uma semana:** o Dotabuff muda a cada patch; o índice é uma foto de 2026-12-09 (7 dias). Os índices são razões e ficam estáveis, mas a data vai na fonte.
- **Streaks continuam de memória** até eu conferir na Liquipedia, antes do N6.
- **Cores:** cinco cores e verde/vermelho do time brigam se o anel e o preenchimento ficarem juntos; o desenho precisa do seu olho.
- **Densidade do cartão:** KDA, itens, ouro e variações cabem no painel lateral só com a caixa fixa (PLAN-035, sem mudar de tamanho). Em 375 px os itens ficam numa segunda linha.
- Replay antigo (sem `farm.cash` e sem `farm`) abre como hoje, sem o ouro em caixa e sem as variações.
- Sem commit, push ou dependência nova sem a sua autorização.

Fonte principal: [Dotabuff, economia dos heróis](https://pt.dotabuff.com/heroes?show=heroes&view=economy&mode=all-pick&date=7d). Dota 2 é marca registrada da Valve; os dados do Dotabuff entram só como índices derivados.
