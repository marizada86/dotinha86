// Manual do jogo no Guia (PLAN-DOTA86-016, SPEC-DOTA86-014 MAN1).
// Nenhum número escrito à mão: o texto cita chaves de `GET /api/manual` (engine/dota86/manual.py) com marcadores
// `{chave}`, `{chave|pct}` (0,22 → 22%), `{chave|delta}` (1,15 → +15%; 0,8 → −20%) e `{chave|x}` (1,15 → ×1,15).
// `npm run test:manual` falha se um marcador não existir no motor ou se aparecer algarismo fora da lista curta de
// exceções (posições, "3 lanes", "5v5"…). Linguagem de jogador, frases curtas, um exemplo por seção.

/** Cada seção: id (âncora #/guia/manual/<id>), título, palavras extras para a busca, tela para "Ver na tela" e
 *  blocos: string = parágrafo; {list: [...]} = lista; {h: "..."} = subtítulo. */
export const SECTIONS = [
  {
    id: "partida", title: "A partida", screen: "pve",
    words: "fase early mid late lane barra push trono high ground loja ouro farm fim vitória derrota passos começar início jogo",
    blocks: [
      { h: "O jogo em quatro passos" },
      { list: [
        "Abra o pacote inicial: são {starter_chests} baús na Loja, com {starter_kit_points} Pontos e {starter_kit_fragments} Fragmentos para começar. O pacote sempre traz pro-players e heróis diferentes o bastante para um time.",
        "Monte o deck: um pro-player, um herói e itens para cada uma das cinco posições (veja Montar o deck). Salvar o primeiro abre o Modo Carreira.",
        "Jogue: primeiro o Modo Carreira (Pro Net e Campeonato Regional da sua região, depois as eliminatórias até o TI) e, depois, o Competitivo, que abre por uma conquista.",
        "Evolua: desmonte as repetidas, funda cópias iguais, forje e repare na Oficina e treine os pro-players no Elenco. Os Pontos e os Fragmentos vêm das partidas.",
      ] },
      { h: "A partida" },
      "Uma partida é automática: os dois decks se enfrentam em três fases (early, mid e late) e você assiste ao replay. O que decide é o deck que você montou antes.",
      { h: "Duelos e barra" },
      "Em cada fase acontecem duelos entre as posições dos dois lados. Quem tem mais poder no duelo vence e empurra a barra para o lado do adversário; quanto maior a diferença de poder, maior o empurrão.",
      { list: [
        "Early: {duels_per_phase.early} duelos de lane (Safe × Off, Mid × Mid, Off × Safe), cada um vale até {duel_push.early.safe} de barra.",
        "Mid: as mesmas lanes (até {duel_push.mid.safe} cada) e uma luta 3v3 das posições 2, 4 e 5 (até {duel_push.mid.fight3}).",
        "Late: um teamfight 5v5 que vale até {duel_push.late.fight5}.",
      ] },
      "A barra vai de −{push_limit} a +{push_limit}. Passar de {high_ground_threshold} é entrar no high ground do adversário: ali cada empurrão rende só {high_ground_push_mult|pct}. Chegar a {push_limit} derruba o trono e acaba a partida na hora.",
      "Cada duelo tem uma variação de ±{duel_variance|pct} no poder dos dois lados: um deck um pouco mais fraco às vezes vence. A diferença grande de poder quase sempre decide.",
      { h: "Como termina" },
      { list: [
        "Trono derrubado (barra em {push_limit}), em qualquer fase.",
        "Barra no fim do late: vence quem estiver com a barra a seu favor.",
        "Se a barra terminar exatamente no zero, vence quem somou mais poder na partida.",
      ] },
      { h: "Ouro e lojas da partida" },
      "Cada herói começa com {starting_gold} de ouro. No early e no mid entra ouro de farm (mais para o carry, na posição 1, e menos para o suporte, na posição 5) e de cada duelo vencido. O lado que termina a fase atrás na barra recebe {comeback_gold_mult|delta} de farm.",
      "O ouro compra os itens do deck pela prioridade de cada fila. A loja inicial abre antes do Early, a do Mid no fim do Early e a do Late no fim do Mid. A fila do Mid tem prioridade sobre os itens iniciais pendentes. Cada herói carrega até {max_items} itens.",
      "Ao preparar o desafio, o botão Abrir Loja das filas de Início e Mid e o Abrir Loja Secreta do Late listam os itens da sua coleção que aquela fila compra: nome, custo em ouro, cópias livres e avisos, como desgaste e raridade abaixo do potencial. Item quebrado aparece indisponível, com o prazo para consertar. A loja do Início só mostra o que cabe no ouro inicial de {starting_gold}. Escolher um item o coloca no fim da fila e volta ao herói. Cartas no deck ou à venda no Mercado aparecem indisponíveis.",
      "Limpar inventário, logo acima das filas ao preparar o desafio, tira os itens só do herói selecionado. Os itens dos outros heróis, os pro-players, os heróis, o time e a tática ficam, e nenhuma carta sai da coleção. Para guardar assim, use Salvar alterações; Descartar alterações traz os itens de volta.",
      "Antes de iniciar, a preparação mostra os dois times lado a lado, posição por posição, com miniaturas do pro-player e do herói; passando o mouse numa miniatura, aparece a carta completa. Do seu lado, tocar no herói ou no pro-player mostra os outros para trocar, e tocar no inventário abre as lojas daquele herói. O time e a tática ficam em destaque no alto. Vale na Carreira e no Competitivo.",
    ],
  },
  {
    id: "duelo", title: "O duelo, passo a passo", screen: "decks",
    words: "poder conta fórmula sinergia assinatura tática time nível passivo atributo multiplicador",
    blocks: [
      "O poder de cada herói numa fase é uma conta simples:",
      "poder = (base do herói × potencial + itens + bônus fixos) × passivos × nível do pro-player × sinergia × tática × time",
      { list: [
        "Base do herói: o valor da fase na carta (early, mid ou late).",
        "Potencial: a raridade da sua cópia comparada com a pedida pela carta (veja Cartas).",
        "Itens: o atributo que cada item dá ao herói, mais os passivos que valem naquela fase.",
        "Nível do pro-player: {pro_level_bonus|pct} a mais por nível.",
        "Sinergia: herói de assinatura do pro-player {syn_signature|delta}; herói apto para a posição, sem bônus; herói fora das posições dele {syn_inapt|delta}. Pro-player jogando fora da própria posição: outro {pro_off_position|delta}.",
        "Tática e time: veja Montar o deck.",
      ] },
      "O poder do lado no duelo é a soma dos heróis daquela lane, com a variação de ±{duel_variance|pct}.",
      { h: "Exemplo" },
      "Herói com base {example.base} e potencial cheio, itens somando {example.items}: ({example.base} + {example.items}) = {example.raw}. Com sinergia de assinatura ({syn_signature|x}), pro-player no nível {example.level} ({example.level_mult|x}) e tática Equilibrada ({tactic.balanced.mult.early|x}), o poder fica em {example.pw}.",
      "Quer ver a conta de verdade de uma partida? Abra o replay: cada duelo mostra o poder dos dois lados.",
    ],
  },
  {
    id: "cartas", title: "Cartas", screen: "colecao",
    words: "pro-player herói item time raridade comum rara épica lendária potencial requisito nível xp durabilidade quebrada repetida coleção completa conjunto álbum prêmio filtro",
    blocks: [
      "Há quatro tipos de carta: pro-player (o jogador), herói, item e time. Toda carta tem uma raridade: Comum, Rara, Épica ou Lendária.",
      { h: "Raridade e potencial" },
      "Cada carta pede uma raridade mínima (o requisito, escrito na carta). Na raridade pedida ou acima, ela rende tudo. Cada degrau abaixo tira {potential_step|pct}: uma carta que pede Épica, numa cópia Comum (dois degraus abaixo), rende {example.two_below|pct}.",
      { h: "Pro-player: nível e XP" },
      "Pro-player Comum não sobe de nível. Rara ou melhor sobe de nível com XP: {pro_xp_win} por vitória e {pro_xp_loss} por derrota, para cada pro-player do deck. Subir do nível n para n+1 custa {xp_per_level_step} × n de XP; do nível inicial ao {max_level} são {xp_to_max} de XP. O nível máximo é {max_level}, menos {pro_level_cap_step} por degrau de raridade abaixo do requisito.",
      { h: "Itens: durabilidade" },
      "Item gasta {durability_per_match} de durabilidade por partida. Cada carta de item tem a sua durabilidade máxima, sorteada quando ela sai do baú ou do pacote avulso, numa faixa que depende da raridade: Comum {rarity_durability_range.common.0} a {rarity_durability_range.common.1}, Rara {rarity_durability_range.rare.0} a {rarity_durability_range.rare.1}, Épica {rarity_durability_range.epic.0} a {rarity_durability_range.epic.1}, Lendária {rarity_durability_range.legendary.0} a {rarity_durability_range.legendary.1}. O meio da faixa é o mais comum; a carta no topo ganha o selo “resistente”. A Forja dá sempre o meio da faixa ({rarity_durability.common} na Comum), e a fusão nunca dá menos que o maior máximo das duas cartas fundidas. Item em zero está quebrado: não pode ser equipado e, se estava num deck, sai dele na hora em que quebra. Você tem vinte e quatro horas para consertá-lo na Oficina (reparo ou queima); depois disso a carta desaparece. A Coleção, a Oficina e a loja mostram quanto tempo falta. Item quebrado também não vai ao Mercado nem a trocas, mas pode ser desmontado para recuperar Fragmentos.",
      "Cartas repetidas servem para fundir (subir a raridade) ou desmontar (virar Fragmentos).",
      { h: "Coleções completas" },
      "Abra um conjunto para ver o progresso e suas cartas. Você também pode consultar os detalhes das cartas que faltam. Voltar fecha o detalhe e retorna à carta no conjunto aberto.",
      "A aba Coleções, na Coleção, mostra os conjuntos do álbum: cada time (a carta do time e os cinco pro-players dele), os campeões do TI, os pro-players de uma posição, os heróis de um atributo e os itens de cada loja. Complete um conjunto com uma carta de cada membro, de qualquer raridade, e resgate o prêmio, que vale uma vez só: um time paga {set_reward.team.points} Pontos e {set_reward.team.fragments} Fragmentos, uma posição paga {set_reward.mid.points} e {set_reward.mid.fragments}, e os maiores pagam {set_reward.big.points} e {set_reward.big.fragments}. Se o conjunto reabrir, o prêmio já pago continua pago. As conquistas de coleção só dão título.",
      { h: "Filtros da Coleção" },
      { list: [
        "Dá para fundir: só as cartas que já têm um par para a fusão (fora de deck, sem trava e que não sejam Lendárias).",
        "Repetidos: cartas de que você tem duas cópias ou mais.",
        "Travadas: as cartas com trava de segurança.",
        "Ordem: por raridade e poder, por nome, mais recentes ou com as que dão para fundir primeiro.",
        "Tocar num filtro ligado desliga ele. Limpar desliga todos.",
      ] },
    ],
  },
  {
    id: "deck", title: "Montar o deck", screen: "decks",
    words: "deck posição sinergia tática time carta de time preencher coleção itens iniciais completos build ordem",
    blocks: [
      "Um deck tem 5 posições. Cada uma reúne um pro-player, um herói e três filas de compra: Início, Mid e Late. O deck também tem uma tática e pode ter uma carta de time.",
      "\"Preencher com a coleção\" monta o melhor deck que suas cartas permitem; depois você pode trocar à mão.",
      { h: "Táticas" },
      { list: [
        "Equilibrada: {tactic.balanced.mult.early|delta} de poder em todas as fases.",
        "Push cedo: {tactic.early_push.mult.early|delta} no early, {tactic.early_push.mult.mid|delta} no mid e {tactic.early_push.mult.late|delta} no late; empurra {tactic.early_push.push_mult.early|delta} no early e no mid e dá {tactic.early_push.tower_gold} de ouro por duelo vencido a cada herói.",
        "Farmar para o late: {tactic.farm_late.mult.early|delta} no early e {tactic.farm_late.mult.late|delta} no late; farm {tactic.farm_late.gold_mult.early|delta}.",
        "Gank mid: {tactic.gank_mid.mult.mid|delta} no mid e {tactic.gank_mid.mult.late|delta} no late; o duelo do mid empurra {tactic.gank_mid.mid_lane_weight|x}.",
      ] },
      { h: "Carta de time" },
      "Com a carta de um time, cada pro-player desse time no deck soma bônus de poder: com dois pro-players, {team_bonus.2|pct}; com três, {team_bonus.3|pct}; com quatro, {team_bonus.4|pct}; com cinco, {team_bonus.5|pct}. Se a tática for a de assinatura do time, mais {team_signature_tactic_bonus|pct} na fase favorecida (ou {team_signature_balanced_bonus|pct} em todas, se for a Equilibrada). A raridade da carta de time também tem potencial.",
    ],
  },
  {
    id: "moedas", title: "Moedas e lojas", screen: "loja",
    words: "pontos fragmentos baú grátis temático avulsa limite diário recompensa cheia pacote inicial pacote avulso chance raridade sorte acumulada garantia pity",
    blocks: [
      "Pontos compram cartas (baús e pacotes avulsos). Fragmentos pagam a Oficina (fundir, reparar) e o treino no Elenco. Os dois vêm das partidas.",
      { list: [
        "Vitória: {points_win} Pontos e {fragments_win} Fragmentos ({fragments_throne_bonus} a mais se derrubar o trono antes do late). Derrota: {points_loss} Pontos.",
        "Por dia, as primeiras {limits.free.full_reward_matches} partidas pagam a recompensa cheia; depois, {after_cap_mult|pct} dela.",
        "Fragmentos também vêm de desmontar cartas repetidas, no modo Desmontar da Coleção.",
      ] },
      { h: "Loja" },
      { list: [
        "Baú comum: {chest_price} Pontos, {chest_cards} cartas. Cada baú comum, incluindo o grátis, tem {chest_bonus_rate|pct} de chance de trazer uma carta extra Rara ou melhor. O bônus nunca é item e fica fora da sorte acumulada.",
        "Baú temático (pro-players, heróis, itens ou de uma posição): {themed_chest_price} Pontos, {themed_chest_cards} cartas do tipo escolhido.",
        "Pacote avulso (Escolher uma carta): {single_card_price} Pontos, uma cópia Comum da carta que você escolher. Até {limits.free.singles} cartas diferentes por janela de {singles_reset_hours} h. Herói e item: qualquer um. Pro-player e time que são adversários no Modo Carreira: só depois de você vencê-los; derrota não libera. Quem não é adversário em nenhuma etapa já pode ser comprado. O Pro Net não tem carta de time; os times da Carreira aparecem a partir do Campeonato Regional.",
        "Baú grátis: {limits.free.free_chests} por dia, ao lado do baú comum na Loja.",
      ] },
      "A Loja tem quatro abas: Baús, VIP, Dotinha+ e Roleta. VIP e Roleta aparecem quando estão disponíveis.",
      "A aba Baús tem, de cima para baixo: o pacote inicial (enquanto houver), o baú grátis, o comum e o de missão, os quatro temáticos e Escolher uma carta. Passe o mouse em Chances, no canto de cada baú, para ver as chances por raridade.",
      { h: "Agora" },
      "O botão Agora, no topo de qualquer tela, lista o que há para fazer e leva à tela certa; a mesma lista fica no Início. O número do botão conta o que é de graça ou está esperando por você: baús grátis, do pacote inicial e de missão, forjas, partidas com recompensa cheia, giros, janelas do Patrocínio, itens quebrados, coleções para resgatar, votações e respostas de pedidos. Fundir e comprar baús aparecem na lista, mas não entram no número.",
      "Numa compra só dá para levar vários baús, comuns ou temáticos: até {limits.free.chests} (Dotinha+: até {limits.vip.chests}). Eles abrem um de cada vez. Se faltarem Pontos ou limite para a quantidade pedida, nada é cobrado. Compra de mais de um baú, baú temático e pacote avulso pedem confirmação.",
      "Cada baú leva cinco segundos para mostrar as cartas de costas. Clique, toque ou pressione Enter ou Espaço em uma carta para revelar a frente. Os versos Raros, Épicos e Lendários brilham na cor da raridade. Com movimento reduzido, os versos aparecem de imediato.",
      "A melhoria Mãos extras, na Bancada da Oficina, libera \"Abrir todos\" para mostrar juntos os versos da fila. Pede {perks.open_all.need} baús abertos e custa {perks.open_all.fragments} Fragmentos.",
      "A melhoria Pular abertura permite saltar a animação de um baú. Pede {perks.skip_open.need} baús abertos e custa {perks.skip_open.fragments} Fragmentos. O atalho está sempre disponível para o pacote avulso. Fechar a janela mantém as cartas na Coleção.",
      "Quando a aba VIP da Loja está disponível, a Melhoria do Baú custa uma Gema e libera de uma vez Mãos extras, Pular abertura, Quick abrir e Virar todas. O desbloqueio aparece nos próprios botões trancados da abertura, com o preço e a confirmação. Virar todas mostra de uma vez as cartas do baú aberto e não entrega carta nova: elas já estão na Coleção. O que a conta já liberou por Fragmentos continua dela.",
      "No pacote avulso, \"Falta no seu deck\" abre a lista já filtrada no que falta para o deck completo.",
      "Chance de raridade de cada carta do baú: pro-players, heróis e times: Comum {rarity_odds.common|pct}, Rara {rarity_odds.rare|pct}, Épica {rarity_odds.epic|pct}, Lendária {rarity_odds.legendary|pct}. Itens: Comum {item_rarity_odds.common|pct}, Rara {item_rarity_odds.rare|pct}, Épica {item_rarity_odds.epic|pct}, Lendária {item_rarity_odds.legendary|pct}. Item forte vem sobretudo de carta avulsa e fusão. O pacote inicial não traz item Épico ou melhor, e a carta garantida da sorte acumulada não é item, exceto no Baú de Itens, que só traz itens.",
      { h: "Sorte acumulada" },
      "Se passarem {pity.epic} cartas de baú seguidas sem uma Épica (ou melhor), a próxima Épica vem garantida. Para a Lendária, o limite é {pity.legendary} cartas. A garantia nunca cai no meio de um baú: ela vira a primeira carta do próximo baú que você abrir. Contam as cartas dos baús (comum, grátis, temático e de recompensa do circuito); o pacote inicial, o pacote avulso e a Forja não contam. É igual para o gratuito e para o Dotinha+, e a Loja mostra quantas cartas faltam.",
      { h: "Limites do dia (gratuito · Dotinha+)" },
      { list: [
        "Partidas com recompensa cheia: {limits.free.full_reward_matches} · {limits.vip.full_reward_matches}",
        "Baús: {limits.free.chests} · {limits.vip.chests}; baús grátis: {limits.free.free_chests} · {limits.vip.free_chests}",
        "Pacotes avulsos: {limits.free.singles} · {limits.vip.singles} a cada {singles_reset_hours} horas, contadas a partir da meia-noite de Brasília",
        "Forja: {limits.free.forges} · {limits.vip.forges}; XP de treino: {limits.free.training_xp} · {limits.vip.training_xp}",
      ] },
      "O Relógio do jogo, no botão do topo de qualquer tela, mostra na linha do tempo do dia quando cada limite renova, na hora de Brasília, e quando viram a semana, o ciclo de recompensas ou o mês.",
      "Conta nova começa com o pacote inicial: {starter_chests} baús, {starter_kit_points} Pontos e {starter_kit_fragments} Fragmentos.",
    ],
  },
  {
    id: "oficina", title: "Oficina", screen: "combate",
    words: "forja fusão fundir lote desmontar reparar queimar treino xp fragmentos trava travar travada",
    blocks: [
      "A Oficina abre na primeira aba com algo a fazer, e o número em cada aba conta só o que pede ação. Cartas de deck vêm primeiro, com o selo da posição; quando a carta está em vários decks, vale o editado por último. Cada linha tem a ação principal; as outras ficam em \"Mais\".",
      { list: [
        "Fundir: {fusion_copies} cópias iguais da mesma raridade viram uma da raridade seguinte, mostrada na hora com o que ela ganhou. Custa {fusion_cost.rare} Fragmentos para Rara, {fusion_cost.epic} para Épica e {fusion_cost.legendary} para Lendária.",
        "Fundir em lote (Melhoria Prensa): até {fuse_batch_max} pares de uma vez, pelo mesmo custo de cada fusão. Se um par falhar, nada é cobrado.",
        "Travar: uma carta travada não desmonta, não funde e não é queimada, e continua valendo no deck. Você trava e destrava no detalhe da carta, na Coleção.",
        "Desmontar: a carta vira Fragmentos. Comum {dismantle.common}, Rara {dismantle.rare}, Épica {dismantle.epic}, Lendária {dismantle.legendary}.",
        "Reparar: devolve a durabilidade cheia do item (até o máximo daquela carta) por {repair_fragments_per_point} Fragmentos por ponto que falta.",
        "Queimar: um item que você não quer doa a durabilidade que ainda tem a outro item (até o máximo dele). É o reparo mais barato.",
        "Reparar tudo (Melhoria Bancada de reparo, que também libera o reparo do deck no Início e em Decks): na aba Reparo, um botão repara de uma vez todos os itens desgastados (os de deck primeiro), com um só débito. Com poucos Fragmentos, \"Reparar o que couber\" paga o que o saldo alcança.",
        "Forja grátis no reparo (Melhoria Fornalha): forja uma cópia Comum e já a queima no item gasto, usando uma Forja do dia. Não custa Fragmentos.",
        "Queimar sugeridas (Melhoria Triagem, que também libera \"Selecionar as repetidas\" na Coleção): as cópias da Forja que sobraram (fora de deck e sem trava) doam a durabilidade que têm aos itens mais gastos, em um só pedido.",
        "Treino em grupo (Melhoria, no Elenco): treina de uma vez os pro-players de um deck, pelo mesmo custo e limite de cada um; quem passaria do limite do dia fica de fora.",
        "Melhorias: cada uma pede uso feito à mão e custa Fragmentos, na aba Bancada, e vale para sempre. Com conta Marizverso e a venda ligada, há um segundo caminho: um Marizete libera na hora, sem o uso e sem Fragmentos (cada vaga de deck também). Bancada de reparo: {perks.repair_all.need} itens reparados e {perks.repair_all.fragments} Fragmentos. Prensa: {perks.fuse_batch.need} pares fundidos e {perks.fuse_batch.fragments}. Triagem: {perks.triage.need} cartas desmontadas e {perks.triage.fragments}. Fornalha: {perks.forge_repair.need} forjas e {perks.forge_repair.fragments}. Treino em grupo: {perks.train_all.need} treinos e {perks.train_all.fragments}.",
        "Melhorias Quick (um clique, sem janela): Quick reparar no detalhe da carta, em Decks e no Início ({perks.quick_repair.fragments} Fragmentos, pede a Bancada de reparo); Quick fundir um par no detalhe ({perks.quick_fuse.need} pares fundidos um a um, {perks.quick_fuse.fragments}); Quick sell vende uma repetida no detalhe, e Rara ou melhor pede segurar o botão ({perks.quick_sell.need} desmontadas, {perks.quick_sell.fragments}); Quick abrir abre o baú grátis pelo botão Agora ({perks.quick_open.need} baús abertos, {perks.quick_open.fragments}).",
        "Sim, tenho certeza: você escolhe, na Bancada, quais rotinas não pedem confirmação ({perks.sure.need} compras, lotes e desmontes, {perks.sure.fragments} Fragmentos). Excluir deck, nick, defesa, desmontar Rara ou melhor ou a última cópia, queimar carta que não é da Forja e Marizetes sempre confirmam.",
        "Painel e capacidade: Monitor de cartas põe selos na Coleção, no botão Selos ({perks.card_marks.fragments} Fragmentos, {perks.card_marks.need} dias com o baú grátis); Montador refaz só os itens do deck ({perks.deck_helper.fragments}, {perks.deck_helper.need} decks salvos); Reparo automático repara o deck antes da partida, com reserva e teto por dia que você define na Bancada ({perks.auto_repair.fragments}, {perks.auto_repair.need} itens reparados).",
        "Vagas de deck: a conta começa com um deck e cada vaga a mais se compra na Bancada, até {deck_slots_max} (a primeira vaga extra custa {perks.deck_slots.fragments} Fragmentos, e o preço sobe). Excluir um deck libera a vaga.",
        "Treinar (no Elenco, toque na carta e depois em Evoluir): {training_xp_per_fragment} de XP para um pro-player por Fragmento, até o limite de XP de treino do dia.",
        "Só pro-player Rara ou melhor treina. Ao fundir duas cópias, a carta nova fica com o maior XP das duas e o da outra se perde; o jogo avisa antes. A fusão de pro também está no Elenco.",
        "Forjar: uma cópia Comum, de graça, de um item de raridade-base Rara que você tem na coleção. Cópias forjadas não contam como posse e só podem ser usadas ou queimadas.",
        "Favorite um item na Forja ou no Reparo. Forjar Favoritas usa a cota do dia para fazer uma cópia de cada item elegível, na ordem em que você marcou. No Reparo, use Só favoritas para filtrar os itens desgastados.",
      ] },
    ],
  },
  {
    id: "progressao", title: "Progressão", screen: "pve",
    words: "circuito etapa amador regional eliminatórias abertas fechadas ti pve primeira vitória conquista título trava missão pedir pedido personagem catálogo olheiro",
    blocks: [
      "O Modo Carreira é o caminho de um time até o TI: Pro Net, Campeonato Regional, Eliminatórias Abertas, Eliminatórias Fechadas, Road to TI e The International. Cada etapa é um bot; vencer uma abre a próxima, e quem perde tenta de novo. O caminho tem de {career_path_min} a {career_path_max} etapas, conforme a região.",
      { list: [
        "Na primeira vez, você escolhe a região da sua Carreira: WEU, EEU, CN, SEA, SA ou NA. O Pro Net tem {pro_net_challenges} desafios em quatro blocos: formação misturada sem itens, heróis nas funções certas, pros nas posições certas e itens entrando por fase. Os adversários e as cartas emprestadas são de times da região, misturando organizações.",
        "São {career_region_count} regiões e cada uma guarda o próprio avanço: troque quando quiser pelo botão Região, no topo da Carreira. Concluir o Pro Net libera o Campeonato Regional dela, com {career_regional_stages} times inteiros. O prêmio de cada desafio do Pro Net e do Campeonato Regional sai uma vez por conta, não uma por região. As contas antigas entram com o Pro Net dispensado.",
        "Das Eliminatórias Abertas em diante, os adversários são os times que estavam lá em {career_season}. WEU e EEU disputam as mesmas eliminatórias europeias. Depois vêm o Road to TI ({career_road_stages} times) e o The International ({career_ti_stages}), que termina na campeã de {career_season}.",
        "No Pro Net os pros sobem de nível e os itens entram um por etapa; das Eliminatórias Abertas em diante tudo está no nível máximo, e a quantidade de itens cresce.",
        "Na primeira vitória de cada etapa há Pontos e Fragmentos; fechar uma competição garante uma carta ainda não coletada do roster, quando houver carta elegível. Do Campeonato Regional em diante os adversários usam carta de time.",
        "O Campeonato Regional não gasta durabilidade.",
      ] },
      { h: "Pedir personagem" },
      "Falta um pro-player, herói, item ou time no catálogo? Na aba Pedir personagem, em Comunidade, você faz o pedido, e os outros jogadores dão o apoio deles. Só o dono decide: o pedido aprovado entra na próxima temporada do catálogo, não na hora. Vale {request_limits.new_per_day} pedidos novos por dia, {request_limits.open_max} abertos ao mesmo tempo e {request_limits.votes_per_day} apoios por dia, iguais para o gratuito e para o Dotinha+. A busca avisa antes se a carta já existe ou se alguém já pediu. Pedir não custa nada e não paga nada; ter um pedido aprovado dá só o título Olheiro.",
      { h: "Conquistas e títulos" },
      "Conquistas saem do que você faz no jogo e nunca se perdem. Cada uma dá um título para mostrar junto do seu nome. O Modo Carreira abre quando você salva o primeiro deck, com um pro-player e um herói em cada uma das cinco posições, em qualquer combinação; itens não são exigidos. Depois de aberto, não tranca de novo, e o Pro Net continua oferecendo cartas emprestadas. A conquista Pronto para o Competitivo abre o Competitivo.",
    ],
  },
  {
    id: "arena", title: "Competitivo", screen: "pvp",
    words: "pvp arena defesa ranking patente índice força oponente lista desafio",
    blocks: [
      "No Competitivo você desafia a defesa de outros jogadores: um retrato congelado do deck deles. Sua defesa também fica congelada e não gasta durabilidade.",
      "O Competitivo só abre com uma defesa ativa. Enquanto defendem, as cartas dela não lutam em outro lugar, nem podem ser desmontadas, fundidas, queimadas, vendidas ou trocadas; reparar e treinar continuam valendo. Para atacar, use um deck com outras cartas. O botão Tirar defesa libera tudo na hora, e você pode definir outra quando quiser.",
      { list: [
        "A lista de oponentes traz gente com índice de força perto do seu e troca no máximo a cada {pvp_offer_hours} hora. Bots completam a lista quando falta gente.",
        "Ranking só conta contra jogadores, até {pvp_ranked_per_defender} vezes por dia contra a mesma pessoa.",
        "Defesa vencida numa partida que vale ranking rende {pvp_defense_win_points} Pontos, até {pvp_defense_daily} por dia.",
        "Quem não joga há {pvp_idle_days} dias sai da busca.",
        "A partida do Competitivo paga como a do Modo Carreira e divide o mesmo limite diário de recompensa cheia.",
      ] },
    ],
  },
  {
    id: "dotaplus", title: "Dotinha+ e Marizetes", screen: "marizetes",
    words: "vip assinatura marizetes gemas gema diamantes carteira pacote cortesia skin",
    blocks: [
      "Dotinha+ é a assinatura do jogo. Ela muda só a progressão; a conta do combate é a mesma para todos.",
      { list: [
        "Recompensa das partidas {vip_reward_mult|delta} (Pontos, Fragmentos e XP do pro-player) e 1ª vitória nas etapas {vip_first_clear_mult|delta}.",
        "Limites do dia maiores (veja Moedas e lojas).",
        "Fechar o Campeonato Regional dá {vip_trial_days} dias de cortesia, uma vez por conta.",
        "Quando a aba VIP da Loja está disponível, ela mostra os planos e os preços em Gemas. Os dias somam ao que restar e não há renovação automática.",
      ] },
      "Na aba VIP da Loja, eles também compram skins e melhorias elegíveis da Oficina. Marizetes ficam na carteira Marizverso. Cotações antigas mantêm o valor e a moeda da confirmação original.",
    ],
  },
];

// --- Partida por lutas (SPEC-DOTA86-030) -------------------------------------------------------------------------
// Textos que valem só com o motor novo ligado (`fights_on`); com ele desligado, o Manual é o de cima.
const FIGHTS = {
  partida: {
    words: "fase early mid late rota luta abate torre trono loja ouro farm fim vitória derrota passos começar início jogo",
    swap: [["Duelos e barra", "Ouro e lojas da partida", [
      { h: "Lutas e torres" },
      "A partida corre no relógio e tem três fases. As lutas acontecem em três trilhas e são resolvidas abate a abate.",
      { list: [
        "Early, até o minuto {fight_early_end}: rota contra rota, {fight_early_rounds} rodadas.",
        "Mid, até o minuto {fight_mid_end}: lutas sorteadas, de um contra um a cinco contra cinco.",
        "Late: lutas maiores ficam mais comuns, até um trono cair.",
      ] },
      "Quem tem mais poder vivo tende a matar. Depois da luta, o lado com mais heróis vivos avança e danifica as torres; com o time inimigo inteiro morto, avança mais rápido. O dano nas estruturas não se recupera.",
      { h: "Como termina" },
      "Vence quem derrubar o trono do adversário. Para chegar a ele é preciso derrubar antes as torres de uma trilha.",
      { h: "Chance estimada de vitória" },
      "A faixa colorida no alto da batalha mostra a chance estimada de cada time vencer, e as duas percentagens sempre somam cem. Ela usa só o que já aconteceu até aquele instante: torres e trono, heróis vivos, abates, itens comprados e a fase. No começo fica perto de meio a meio, porque o fim da partida pesa mais do que a largada. É uma estimativa e não uma garantia: só o fim da batalha mostra o resultado. Replays antigos, feitos antes dessa estimativa, mostram apenas a vantagem em dano nas torres.",
      { h: "Fechar a batalha no meio" },
      "Depois que a partida começa, ela já está registrada: o resultado, as recompensas e o desgaste valem desde o primeiro instante. Fechar a janela não cancela nada nem encurta a espera. A tela fica travada com um contador até acabar o tempo do combate, e então o botão Resultado da Partida libera. Quem tem a Melhoria Batalha rápida pode pular a espera e ir direto ao resultado. A partida de ensaio com Gemas de teste, entre dois jogadores, funciona igual: ao iniciar, o resultado já está decidido e a batalha abre; fechar a janela trava a tela até o fim do combate, e a lista dessas partidas tem o botão Ver batalha para rever sem trava.",
      "Se a aba fechar ou a conexão cair antes de a batalha terminar, a partida continua contada. Na próxima vez aparece o aviso de batalha não vista, com Ver resultado, Assistir e Dispensar. Ver o resultado de uma partida também limpa o aviso das anteriores. O aviso não adianta quem venceu e vale para as partidas do último dia.",
      { h: "Batalha rápida" },
      "Assista {perks.replay_fast.need} batalhas até o fim e use {perks.replay_fast.fragments} Fragmentos na Bancada para liberar a velocidade dobrada e Ir para o resultado nas batalhas novas. Rever pelo histórico tem os controles livres. Ao repetir uma etapa vencida da Carreira, a primeira exibição é resumida.",
    ]], ["Ouro e lojas da partida", null, [
      { h: "Ouro e lojas da partida" },
      "Cada herói começa com {starting_gold} de ouro. No early e no mid entra ouro de farm (mais para o carry, na posição 1, e menos para o suporte, na posição 5) e de cada abate. O lado que termina a fase com mais dano nas torres sofrido recebe {comeback_gold_mult|delta} de farm.",
      "O ouro compra os itens do deck pela prioridade de cada fila. A loja inicial abre antes do Early, a do Mid no fim do Early e a do Late no fim do Mid. A fila do Mid tem prioridade sobre os itens iniciais pendentes. Cada herói carrega até {max_items} itens.",
    ]]],
  },
  duelo: {
    title: "O poder, passo a passo",
    replace: {
      "O poder do lado no duelo é a soma dos heróis daquela lane, com a variação de ±{duel_variance|pct}.":
        "Numa luta, o poder de cada lado é a soma dos heróis vivos que estão nela. Mais poder dá mais chance de matar, sem garantir.",
      "Quer ver a conta de verdade de uma partida? Abra o replay: cada duelo mostra o poder dos dois lados.":
        "Para rever uma partida, abra a lista de confrontos: cada um mostra quem lutou e quem caiu.",
    },
  },
  deck: {
    replace: {
      "de ouro por duelo vencido a cada herói": "de ouro por torre derrubada a cada herói",
      "o duelo do mid empurra": "no meio, o avanço nas torres rende",
    },
  },
};

const FIGHT_TERMS = {
  Barra: ["Torres", "partida", "Cada lado tem torres nas três trilhas e um trono; o dano nelas não se recupera."],
  "High ground": null,
  Trono: ["Trono", "partida", "Derrubar o trono do adversário vence a partida."],
};

const replaceText = (text, map) => map[text]
  ?? Object.entries(map).reduce((t, [from, to]) => t.replace(from, to), text);

function fightSection(s) {
  const f = FIGHTS[s.id];
  if (!f) return s;
  let blocks = [...s.blocks];
  for (const [from, to, put] of f.swap ?? []) {
    const i = blocks.findIndex((b) => b.h === from);
    const j = to == null ? blocks.length : blocks.findIndex((b) => b.h === to);
    blocks.splice(i, j - i, ...put);
  }
  if (f.replace) {
    blocks = blocks.map((b) => (typeof b === "string" ? replaceText(b, f.replace)
      : b.h ? b : { list: b.list.map((x) => replaceText(x, f.replace)) }));
  }
  return { ...s, title: f.title ?? s.title, words: f.words ?? s.words, blocks };
}

/** Seções e glossário que valem para o motor ligado no servidor. */
// Pacote Fundador (PLAN-DOTA86-033): o parágrafo só existe com o anúncio aberto no servidor.
const FOUNDER_TEXT = "Pacote Fundador: compra única por Pix, com selo e título permanentes, Dotinha+ por {founder_days} dias e as Melhorias da Bancada, sem vantagem de combate. A liberação é manual, depois do recibo.";
const founderSection = (s) => (s.id === "dotaplus" ? { ...s, blocks: [...s.blocks, FOUNDER_TEXT] } : s);
// --- Roleta (SPEC-DOTA86-047) ------------------------------------------------------------------------------------
// A seção só existe com a Roleta ligada (`wheel_on`).
const WHEEL_SECTION = {
  id: "roleta", title: "Roleta",
  words: "roleta giro girar prêmio chance pool semana pacote baú dotinha",
  blocks: [
    "Giros grátis: {wheel.spins} a cada {wheel.window_hours} horas, contadas a partir da meia-noite de Brasília, guardando até {wheel.cap}. Giro não se compra, e a assinatura não dá giro a mais. A Roleta abre depois do pacote inicial.",
    { h: "Chances por giro" },
    { list: [
      "Fragmentos: {wheel.fragments.fragments_10} com {wheel.odds.fragments_10|chance}, {wheel.fragments.fragments_25} com {wheel.odds.fragments_25|chance} e {wheel.fragments.fragments_50} com {wheel.odds.fragments_50|chance}.",
      "Pacote de um tema: Pro-players {wheel.odds.pack_pros|chance}, Heróis {wheel.odds.pack_heroes|chance}, Itens {wheel.odds.pack_items|chance}, Posição {wheel.odds.pack_position|chance}. A posição do pacote é sorteada.",
      "Carta do pool da semana: {wheel.odds.weekly|chance}.",
      "Um baú: {wheel.odds.chest_1|chance}. Dois baús: {wheel.odds.chest_2|chance}.",
      "Um mês de Dotinha+: {wheel.odds.vip|chance}.",
    ] },
    "A Melhoria Motor da roleta, na aba Bancada da Oficina, libera \"Girar todas\", que gasta de uma vez os giros guardados e mostra o resumo, com as mesmas chances. Pede {perks.wheel_multi.need} giros feitos e custa {perks.wheel_multi.fragments} Fragmentos.",
    "Baús e pacotes da Roleta abrem na hora, não gastam o limite diário de baús e não contam na sorte acumulada.",
    { h: "Pool da semana" },
    "São {wheel.pool_cards} cartas, trocadas toda segunda. A carta ganha sai Rara ({wheel.weekly.rare|pct}), Épica ({wheel.weekly.epic|pct}) ou Lendária ({wheel.weekly.legendary|pct}); item sai sempre Rara.",
    { h: "Dotinha+ na Roleta" },
    "Só para quem fechou o Campeonato Regional. São {wheel.vip_days} dias, somados ao que restar, no máximo uma vez a cada {wheel.vip_cooldown_days} dias. Quando o prêmio fica indisponível, a chance dele é dividida entre os pacotes, os baús e a Carta da Semana.",
  ],
};

// --- Patrocínio (PLAN-DOTA86-064) --------------------------------------------------------------------------------
// A seção só existe com o Patrocínio ligado (`sponsorship_on`). Só Pontos; nada de Fragmentos, Gemas ou Marizetes.
const SPONSORSHIP_SECTION = {
  id: "patrocinio", title: "Patrocínio", screen: "elenco",
  words: "patrocinio renda passiva janela resgatar pontos time pro-player carta faixa",
  blocks: [
    "Suas cartas de time e de pro-player rendem Pontos sozinhas, sem você jogar. Heróis e itens não rendem. Cada cópia conta, mesmo repetida.",
    { h: "Quanto cada carta rende" },
    { list: [
      "Pro-player, em Pontos por dia: Comum {sponsorship.pro.common|pts}, Rara {sponsorship.pro.rare|pts}, Épica {sponsorship.pro.epic|pts} e Lendária {sponsorship.pro.legendary|pts}.",
      "Time: {sponsorship.team_factor|x} o valor do pro-player da mesma raridade (Comum {sponsorship.team.common|pts}, Rara {sponsorship.team.rare|pts}, Épica {sponsorship.team.epic|pts}, Lendária {sponsorship.team.legendary|pts}).",
    ] },
    { h: "Janelas e resgate" },
    "A renda cai em {sponsorship.windows_per_day} janelas por dia, às {sponsorship.hours.0}, {sponsorship.hours.1}, {sponsorship.hours.2} e {sponsorship.hours.3} horas (Brasília). Toque em Resgatar no Elenco; o botão Agora avisa quando há janela pronta. Uma janela que passar sem resgate vem junto no próximo resgate, mas só uma fica guardada: ficam no máximo {sponsorship.max_pending} janelas esperando.",
    { h: "Por que coleção grande rende menos por carta" },
    "A soma do que suas cartas rendem passa por faixas, como no imposto de renda: os primeiros {sponsorship.ruler} Pontos por dia rendem {sponsorship.band_first|pct}, e as faixas seguintes rendem menos, até {sponsorship.band_last|pct}. Carta nova sempre rende alguma coisa. As faixas valem para todos, inclusive para quem tem Dotinha+.",
    "Carta comprada, fundida ou ganha antes do resgate só conta a partir do resgate seguinte; carta vendida ou trocada já reduz o resgate que vem. Carta anunciada em Trocas ou no Leilão continua rendendo até sair.",
  ],
};

// --- Comunidade (PLAN-DOTA86-068) --------------------------------------------------------------------------------
// A seção só existe com a Comunidade ligada (`community_on`).
const COMMUNITY_SECTION = {
  id: "comunidade", title: "Comunidade", screen: "comunidade",
  words: "comunidade aviso votacao votar voto enquete resultado decisao arte design carta fixado",
  blocks: [
    "A Comunidade, no grupo Social do menu, reúne os avisos fixados, as votações abertas, os demais avisos e as votações encerradas, com abas para Amigos, Conquistas, Pedir personagem e Log. O número no menu mostra quantas votações esperam o seu voto.",
    { h: "Como votar" },
    "Cada conta com nick tem um voto por votação e pode trocar até o encerramento. A parcial aparece depois do seu voto; quando a votação encerra, o resultado fica visível para todos. Só aparecem os totais: ninguém vê o seu voto.",
    "Nas votações de arte, toque na imagem para ampliar. Dotinha+ e Pacote Fundador não dão peso extra, e votar não dá prêmio.",
    { h: "O que o resultado decide" },
    "A votação orienta a equipe; a decisão final é da equipe Marizverso. Quando houver, a decisão aparece junto da votação encerrada.",
  ],
};

// --- Mural da comunidade (PLAN-DOTA86-071) -----------------------------------------------------------------------
// A seção só existe com o Mural ligado (`posts_on`).
const WALL_SECTION = {
  id: "mural", title: "Mural da comunidade", screen: "comunidade",
  words: "mural comunidade post postar publicar dica ideia sugestao imagem print curtir curtida denunciar denuncia regras resposta equipe",
  blocks: [
    "Na página Comunidade, a aba Mural reúne as dicas e as ideias dos jogadores; a aba Equipe traz as votações e os avisos.",
    { h: "Como publicar" },
    "Publicam contas com nick e {posts_age_days} dias ou mais. Cada post é uma Dica ou uma Ideia para o jogo, com título, texto e, se quiser, uma imagem com descrição. São até {posts_per_day} envios por dia e {posts_pending} aguardando análise.",
    "A equipe aprova antes de aparecer. O post não pode ser editado: apague e envie outro. Apagar não devolve o envio do dia.",
    { h: "Regras do Mural" },
    "Sem ofensa, assédio, spam, links ou imagem imprópria. Sem dados pessoais seus ou de outras pessoas, inclusive nicks e conversas em capturas de tela. Só conteúdo seu ou que você tem direito de usar. A equipe pode recusar, remover ou suspender quem publica, e o autor vê o motivo.",
    { h: "Curtidas e ordem" },
    "Uma curtida por conta em cada post, que dá para desfazer. Em alta mostra os mais curtidos publicados nos últimos {posts_hot_days} dias; Novos segue a data; De sempre não tem limite de tempo. Curtida não dá prêmio.",
    { h: "Resposta e denúncia" },
    "A equipe pode marcar um post como Vista pela equipe, Em análise, Entrou no jogo ou Não vai entrar, e escrever uma resposta. Use Denunciar no que quebrar as regras: com {posts_hold} contas diferentes, o post sai do ar até a revisão.",
  ],
};

// --- Feed de drops do Mercado (PLAN-DOTA86-080) ------------------------------------------------------------------
// A seção só existe com o Feed ligado (`feed_on`).
const FEED_SECTION = {
  id: "feed-de-drops", title: "Feed de drops do Mercado", screen: "trocas",
  words: "feed drops mercado trocas troca proposta vitrine perfil publico privacidade rara epica lendaria baú bau anunciar",
  blocks: [
    "No Mercado, a aba Feed de drops mostra as cartas Raras, Épicas e Lendárias que jogadores de perfil público tiraram de baús da Loja e da Carreira nos últimos {feed_days} dias. O pacote inicial não entra.",
    { h: "Propor troca" },
    "Propor troca só aparece quando o dono colocou a carta na vitrine e aceita propostas suas. A proposta segue as regras de sempre: vale ao menos o que você pede, expira em {feed_proposal_hours} horas e o dono pode recusar. Cartas que já mudaram de dono, estão em deck ou quebraram ficam sem o botão.",
    { h: "Privacidade" },
    "Quem tem o perfil público aparece no Feed com nick, carta e hora do drop. Com o perfil só para amigos ou privado, seus drops não aparecem e os que já estavam somem do Feed. Em Quem pode propor você escolhe quem pode te enviar propostas, e a opção de colocar na vitrine as cartas Raras ou melhores automaticamente fica desligada até você ligar.",
  ],
};

// Roleta pagando Gemas (PLAN-DOTA86-073): muda só o prêmio que antes era o mês de Dotinha+ (`wheel_diamonds`).
const diamondBlock = (b) => {
  if (b?.list) return { ...b, list: b.list.map((line) => (line.startsWith("Um mês de Dotinha+")
    ? "{wheel.diamonds} Gemas: {wheel.odds.vip|chance}." : line)) };
  if (b?.h === "Dotinha+ na Roleta") return { h: "Gemas na Roleta" };
  if (typeof b === "string" && b.startsWith("Só para quem fechou o Campeonato Regional. São {wheel.vip_days}"))
    return "Só para quem fechou o Campeonato Regional. São {wheel.diamonds} Gemas, usadas na aba VIP da Loja, no máximo uma vez a cada {wheel.vip_cooldown_days} dias. Quando o prêmio fica indisponível, a chance dele é dividida entre os pacotes, os baús e a Carta da Semana.";
  return b;
};
const wheelSection = (n) => (n.wheel_diamonds ? { ...WHEEL_SECTION, blocks: WHEEL_SECTION.blocks.map(diamondBlock) } : WHEEL_SECTION);

// Porta das Gemas aberta (PLAN-DOTA86-073, L4): nada mais é vendido em Marizetes (`diamonds_only`).
const DIAMOND_TEXT = [
  ["Com conta Marizverso e a venda ligada, há um segundo caminho: um Marizete libera na hora, sem o uso e sem Fragmentos (cada vaga de deck também).",
    "Há um segundo caminho: na aba VIP da Loja, uma Gema libera na hora, sem o uso e sem Fragmentos (cada vaga de deck também)."],
  ["queimar carta que não é da Forja e Marizetes sempre confirmam.", "queimar carta que não é da Forja e gastar Gemas sempre confirmam."],
  ["Quando a aba VIP da Loja está disponível, ela mostra os planos e os preços em Gemas.", "O Dotinha+ é comprado com Gemas, na aba VIP da Loja."],
  ["Marizetes ficam na carteira Marizverso. Cotações antigas mantêm o valor e a moeda da confirmação original.",
    "Marizetes servem só para virar Gemas, um por um, na tela Dotinha+, sem volta. Compras antigas mantêm o valor e a moeda da confirmação original."],
];
const diamondText = (text) => DIAMOND_TEXT.reduce((out, [from, to]) => out.replace(from, to), text);
const diamondsOnly = (s) => ({
  ...s,
  ...(s.id === "dotaplus" ? { title: "Dotinha+" } : {}),
  blocks: s.blocks.map((b) => (typeof b === "string" ? diamondText(b) : b.list ? { ...b, list: b.list.map(diamondText) } : b)),
});

// --- Combate novo (PLAN-DOTA86-075) ------------------------------------------------------------------------------
// A seção e os termos só existem com a chave ligada no servidor (`combat_v2_on`).
export const COMBAT_SECTION = {
  id: "combate-novo", title: "Barracas, ancient e vantagens", screen: "pve",
  words: "barraca ancient high-ground mega creeps super creeps farm last hit vantagem counter herói torre tiro log abate sequência item luta",
  blocks: [
    { h: "Barracas e creeps" },
    "Cada trilha tem uma barraca entre a terceira torre e o trono. Derrubar uma barraca libera os super creeps naquela trilha. Derrubando as três, os mega creeps ficam liberados e empurram com {mega_push_mult|x} de força.",
    { h: "Ancient e high-ground" },
    "Atrás das barracas ficam as duas torres do ancient. Elas atiram em quem luta perto delas. Enquanto o defensor tiver uma barraca em pé, o ancient dele tem high-ground: as torres levam só {ancient_hg_tower_mult|pct} do dano. Com as três barracas caídas, o high-ground some.",
    "O high-ground também vale na barraca: com o defensor vivo na trilha, o dano na barraca cai para {barracks_hg_damage|pct}, e o poder de quem defende pesa {barracks_hg_fight|x} na luta. Para vencer rápido, leve as três barracas.",
    { h: "Farm e log da batalha" },
    "A batalha mostra os last hits, o ouro e o nível de cada herói enquanto acontece. Quem farma melhor chega mais forte às fases seguintes.",
    "Cada luta no log traz os abates, na ordem. Logo abaixo do abate que os causou aparecem os anúncios: primeiro abate, multi-abates (de Duplo abate a Massacre) e sequências, como Sequência e Dominando.",
    { h: "Vantagens entre heróis" },
    "Alguns heróis têm vantagem sobre outros, como o Anti-Mage contra a Medusa, que perde a mana do escudo. Cada herói com vantagem sobre quem enfrenta soma {counter.light|pct} de poder (leve) ou {counter.strong|pct} (forte). A soma de cada lado fica em no máximo {counter.cap|pct}, e o ajuste final é a diferença entre os dois lados.",
    "Ao preparar o desafio, o painel Vantagens entre heróis mostra os pares dos dois times, o motivo e o ajuste. As marcas ▲ e ▼ ao lado de cada posição dizem quem tem vantagem ou desvantagem.",
    { h: "Itens na luta" },
    "Alguns itens mudam a luta: salvam da morte, controlam o alvo, iniciam, curam ou ajudam o time a empurrar. O log da luta diz quando isso acontece.",
  ],
};
const COMBAT_TERMS = [
  ["Ancient", "combate-novo", "As duas torres atrás das barracas, que protegem o trono e atiram em quem luta perto."],
  ["Barraca", "combate-novo", "Uma por trilha; derrubada, libera os super creeps naquela trilha."],
  ["High-ground", "combate-novo", "Vantagem de quem defende: o ancient com barraca em pé leva menos dano."],
  ["Mega creeps", "combate-novo", "Liberados quando as três barracas caem; empurram com {mega_push_mult|x} de força."],
  ["Vantagem entre heróis", "combate-novo", "Herói que leva vantagem sobre outro: soma poder, leve ou forte, até {counter.cap|pct} por lado."],
];

export const sectionsFor = (n) => {
  const fights = n?.fights_on ? SECTIONS.map(fightSection) : SECTIONS;
  const at = fights.findIndex((s) => s.id === "partida") + 1;
  const base = n?.combat_v2_on ? [...fights.slice(0, at), COMBAT_SECTION, ...fights.slice(at)] : fights;
  const founders = n?.founder_on ? base.map(founderSection) : base;
  const sections = n?.diamonds_only ? founders.map(diamondsOnly) : founders;
  const withWheel = n?.wheel_on ? [...sections, wheelSection(n)] : sections;
  const withSponsorship = n?.sponsorship_on ? [...withWheel, SPONSORSHIP_SECTION] : withWheel;
  const withCommunity = n?.community_on ? [...withSponsorship, COMMUNITY_SECTION] : withSponsorship;
  const withPosts = n?.posts_on ? [...withCommunity, WALL_SECTION] : withCommunity;
  return n?.feed_on ? [...withPosts, FEED_SECTION] : withPosts;
};
export const glossaryFor = (n) => {
  const base = n?.fights_on ? GLOSSARY.map((g) => (g[0] in FIGHT_TERMS ? FIGHT_TERMS[g[0]] : g)).filter(Boolean) : GLOSSARY;
  return n?.combat_v2_on ? [...base, ...COMBAT_TERMS].sort((a, b) => a[0].localeCompare(b[0], "pt-BR")) : (n?.fights_on
    ? base.sort((a, b) => a[0].localeCompare(b[0], "pt-BR")) : base);
};

/** Glossário: [termo, seção, definição curta]. */
export const GLOSSARY = [
  ["Assinatura", "duelo", "Herói do pool do pro-player: rende {syn_signature|delta} de sinergia."],
  ["Barra", "partida", "Mostra quem está empurrando; vai de −{push_limit} a +{push_limit}."],
  ["Baú grátis", "moedas", "Um baú por dia sem custo ({limits.vip.free_chests} no Dotinha+)."],
  ["Baú temático", "moedas", "Baú de um tipo só: pro-players, heróis, itens ou de uma posição."],
  ["Coleção completa", "cartas", "Conjunto do álbum com uma carta de cada membro; o prêmio, em Pontos e Fragmentos, vale uma vez."],
  ["Defesa", "arena", "O deck que outros jogadores desafiam no Competitivo, congelado."],
  ["Desmontar", "oficina", "Transformar a carta em Fragmentos."],
  ["Durabilidade", "cartas", "Quantas partidas o item ainda aguenta. O máximo de cada carta é sorteado numa faixa da raridade."],
  ["Forja", "oficina", "Cópia Comum grátis de um item de raridade-base Rara da sua coleção."],
  ["Fragmentos", "moedas", "Moeda da Oficina."],
  ["Fusão", "oficina", "Duas cópias iguais viram uma da raridade seguinte."],
  ["Fusão em lote", "oficina", "Vários pares de uma vez, até {fuse_batch_max}, com uma só cobrança."],
  ["High ground", "partida", "Barra além de {high_ground_threshold}: empurrar ali rende menos."],
  ["Índice de força", "arena", "Número que resume o deck para achar oponentes parecidos."],
  ["Limite diário", "moedas", "Quanto cada coisa rende ou pode ser comprada por dia."],
  ["Pacote avulso", "moedas", "Cópia Comum de uma carta que você escolhe."],
  ["Pedido", "progressao", "Pedido de uma carta que falta no catálogo: os jogadores apoiam e só o dono decide."],
  ["Pontos", "moedas", "Moeda das cartas (baús e pacotes avulsos)."],
  ["Potencial", "cartas", "Quanto a carta rende pela raridade da sua cópia."],
  ["Queimar", "oficina", "Um item doa a durabilidade a outro."],
  ["Recompensa cheia", "moedas", "As primeiras partidas do dia, que pagam tudo."],
  ["Requisito", "cartas", "Raridade mínima para a carta render tudo."],
  ["Resistente", "cartas", "Item com a durabilidade máxima no topo da faixa da raridade."],
  ["Sinergia", "duelo", "Encaixe entre pro-player, herói e posição."],
  ["Sorte acumulada", "moedas", "Garantia de Épica e de Lendária: vem na 1ª carta do próximo baú depois de {pity.epic} e {pity.legendary} cartas de baú sem elas."],
  ["Tática", "deck", "Plano do deck: muda o poder e o push por fase."],
  ["Trava", "oficina", "Carta travada não desmonta, não funde e não é queimada; continua valendo no deck."],
  ["Trono", "partida", "Barra em {push_limit}: a partida acaba na hora."],
];

const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const nf = (v, max = 2) => v.toLocaleString("pt-BR", { maximumFractionDigits: max });

/** Formata um número do motor conforme o filtro do marcador. */
export function fmt(v, filter) {
  if (filter === "pct") return `${nf(v * 100, 1)}%`;
  if (filter === "chance") return `${nf(v * 100, 2)}%`;       // chances pequenas da Roleta
  if (filter === "delta") { const d = (v - 1) * 100; return `${d >= 0 ? "+" : "−"}${nf(Math.abs(d), 1)}%`; }
  if (filter === "x") return `×${nf(v)}`;
  if (filter === "pts") return v.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });   // Pontos com centésimos
  return nf(v);
}

export const MARK = /\{([a-z0-9_.]+)(?:\|(pct|chance|delta|x|pts))?\}/g;

/** Números derivados para o exemplo do duelo (contas feitas aqui a partir dos números do motor). */
export function withExample(n) {
  const base = 40, items = 12, level = 10;
  const levelMult = 1 + level * n.pro_level_bonus;
  const raw = base + items;
  const pw = raw * n.syn_signature * levelMult * n["tactic.balanced.mult.early"];
  return { ...n, "example.base": base, "example.items": items, "example.raw": raw, "example.level": level,
    "example.level_mult": levelMult, "example.pw": Math.round(pw * 10) / 10,
    "example.two_below": Math.max(0, 1 - 2 * n.potential_step) };
}

/** Troca os marcadores pelo texto. Marcador sem número vira "?" (o test:manual garante que não acontece). */
export function fill(text, n) {
  return text.replace(MARK, (_, key, filter) => (n[key] == null ? "?" : fmt(n[key], filter)));
}

/** Todo texto de uma seção (para a busca e para a checagem). */
export function sectionText(s) {
  return [s.title, s.words ?? "", ...s.blocks.flatMap((b) => (typeof b === "string" ? [b] : b.h ? [b.h] : b.list))];
}

/** Busca sem acento: seções cujo texto (já com números) contém todos os termos. */
export function search(q, n) {
  const terms = norm(q).split(/\s+/).filter(Boolean);
  const sections = sectionsFor(n);
  if (!terms.length) return sections.map((s) => s.id);
  return sections.filter((s) => {
    const hay = norm(sectionText(s).map((t) => fill(t, n)).join(" ")
      + " " + glossaryFor(n).filter((g) => g[1] === s.id).map((g) => g[0]).join(" "));
    return terms.every((t) => hay.includes(t));
  }).map((s) => s.id);
}

// --- Ligações (MAN2, MN6) ----------------------------------------------------------------------------------------
/** Onde fica o "?" em cada tela → seção do Manual que ele abre. */
export const HELP_PLACES = {
  replay: "partida", partidas: "partida", decks: "deck", colecao: "cartas", loja: "moedas", combate: "oficina",
  pve: "progressao", pvp: "arena", marizetes: "dotaplus", "loja-vip": "dotaplus", pedidos: "progressao", conquistas: "progressao",
};

/** Tarefa do Guia → seção do "Saiba mais". Tarefa fora daqui não mostra o link. */
export const TASK_SECTION = {
  "open-starter": "moedas", "know-cards": "cartas", "draft-deck": "deck", "fill-deck": "deck", "save-deck": "deck",
  "first-battle": "partida", amateur: "progressao", arena: "arena", "free-chest": "moedas", forge: "oficina",
  fuse: "oficina", economy: "moedas", repair: "oficina", train: "oficina", themed: "moedas",
  sets: "cartas", requests: "progressao", sponsorship: "patrocinio", "combat-v2": "combate-novo",
};

export const sectionTitle = (id) => SECTIONS.find((s) => s.id === id)?.title ?? id;
