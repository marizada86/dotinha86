// Roteiros do Guia (PLAN-DOTA86-010 r2, SPEC-DOTA86-011; capítulos r3 do PLAN-DOTA86-013 D4–D5). Só dados:
// capítulos → tarefas → passos.
//
// Passo: { target, within?, title?, text, figure?, advance, placement? }
//   target   marca `data-guide` do alvo (convenção pagina.elemento; catálogo em anchors.js). Sem target: balão no centro.
//   within   seletor CSS: usa o 1º elemento visível dentro do alvo (ex.: a 1ª lane).
//   advance  "next" (só leitura) · { click: true } (o jogador clica no alvo; a ação acontece de verdade)
//            · { route: "decks" } (chegou à página). Passos de rota já satisfeitos são pulados.
//   figure   ilustração no balão feita com componentes reais (ver FIGURES em Guide.jsx).
// Texto do balão: no máximo 160 caracteres (voz da bíblia §9); conferido por scripts/check_guide.mjs.
//
// `done(progress)` lê o progresso calculado no servidor (GET /api/guide; ids iguais aos de api/game/guide.py).
// Ação com custo avisa o custo antes; ação destrutiva para no modal: o tutorial nunca confirma pelo jogador (GT5).

const doneBy = (id) => (p) => Boolean(p?.done?.[id]);

const OFICINA = { target: "nav.combate", advance: { route: "combate" },
  text: "Forja, Fusão, Reparo e Treino ficam na Oficina, no grupo Meu time do menu. Clique para abrir." };
const LOJA = { target: "nav.loja", advance: { route: "loja" },
  text: "A Loja fica no grupo Gastar do menu. Clique para abrir." };
const PVE = { target: "nav.pve", advance: { route: "pve" },
  text: "As partidas contra os bots ficam em Carreira, no grupo Jogar do menu. Clique para abrir." };
const FUSE_STEPS = [
  OFICINA,
  { target: "combate.tabs.fusao", advance: { click: true },
    text: "Abra a aba Fusão." },
  { target: "combate.fuse-batch", advance: "next", title: "Fundir em lote",
    text: "Com 2 ou mais pares, Fundir em lote faz vários de uma vez, pelo mesmo custo de cada um. O jogo mostra o total e pede confirmação. Pede a Prensa." },
  { target: "combate.fuse-action", advance: { click: true },
    text: "Duas cópias iguais e Fragmentos viram uma carta da raridade acima. O custo está no botão. Clique para fundir." },
  { advance: "next", title: "Fusão",
    text: "Sem par ou sem Fragmentos, o botão fica desativado. Repetidas saem dos baús, e os Fragmentos vêm das vitórias." },
];

const COLECAO = { target: "nav.colecao", advance: { route: "colecao" },
  text: "A Coleção fica no grupo Meu time do menu. Clique para abrir." };

const DECKS = { target: "nav.decks", advance: { route: "decks" },
  text: "Os times ficam em Decks, no grupo Meu time do menu. Clique para abrir." };

// Dica do colecionador (servidor, D5) → tarefa cujo roteiro ensina a ferramenta.
export const TIP_TASK = {
  forge: "forge", single: "economy", themed_position: "themed", free_chest: "free-chest", pve: "first-battle",
  fuse: "fuse", dismantle: "economy",
};
export const TIP_TOOL_LABEL = {
  forge: "Forja", single: "Pacote avulso", themed_position: "Baú de Posição", free_chest: "Baú grátis",
  pve: "Campeonato Regional", fuse: "Fusão", dismantle: "Desmontar", wait: "Aguardar",
};
// "Completar o deck" abre o roteiro da ferramenta da 1ª dica; as outras tarefas abrem o próprio roteiro.
export const startIdFor = (id, progress) =>
  (id === "fill-deck" && TIP_TASK[progress?.deck?.tips?.[0]?.tool]) || id;

export const CHAPTERS = [
  {
    id: "colecionavel",
    title: "Caminho do colecionador: monte seu deck",
    tasks: [
      {
        id: "open-starter",
        title: "Abrir o pacote inicial",
        why: "Sua conta começa sem cartas. Os 5 baús do pacote são grátis e aleatórios: eles trazem a base do seu time.",
        done: doneBy("open-starter"),
        steps: [
          LOJA,
          { target: "loja.starter", advance: "next",
            text: "Pacote inicial: 5 baús grátis, cada um com cartas aleatórias de qualquer tipo." },
          { target: "loja.starter-open", advance: { click: true },
            text: "Clique para abrir o primeiro baú." },
          { target: "loja.opening", advance: "next",
              text: "Depois da animação, vire cada carta com um clique ou toque. A cor do brilho indica a raridade, e o selo NOVA marca o que entrou no álbum." },
          { advance: "next", title: "Pacote inicial",
            text: "Abra os outros baús do mesmo jeito. Depois, conheça suas cartas na Coleção." },
        ],
      },
      {
        id: "know-cards",
        title: "Conhecer suas cartas",
        why: "Cada carta tem raridade, números por fase e um potencial. Entender isso ajuda a montar o time.",
        done: doneBy("know-cards"),
        steps: [
          { target: "nav.colecao", advance: { route: "colecao" },
            text: "A Coleção fica no grupo Meu time do menu. Clique para abrir." },
          { target: "colecao.progress", advance: "next",
            text: "O álbum conta as cartas que você já descobriu. Baús, pacote avulso e recompensas completam o álbum." },
          { target: "colecao.tabs", advance: "next",
            text: "As abas separam Heróis, Pro-players, Itens e Times. A aba Coleções reúne os conjuntos do álbum." },
          { target: "colecao.cards", within: ".card", advance: "next", placement: "right", figure: "phases",
            text: "A carta mostra a raridade e os números de early, mid e late. Clique numa carta para ver o detalhe." },
          { target: "colecao.filters", advance: "next",
            text: "Filtros: raridade, atributo, posição e estado. Dá para fundir, Repetidos e Travadas mostram o que fazer com as cópias." },
          { advance: "next", title: "Travar uma carta",
            text: "No detalhe da carta, Travar protege a cópia: ela não desmonta, não funde nem é queimada, e continua valendo no deck." },
          { advance: "next", title: "Raridade e repetidas",
            text: "Carta abaixo da raridade pedida rende menos (potencial). Repetidas servem para fundir ou desmontar." },
        ],
      },
      {
        id: "draft-deck",
        title: "Ver o que falta no deck",
        why: "O jogo monta o melhor time com as suas cartas e mostra o que ainda falta para o deck completo.",
        done: doneBy("draft-deck"),
        steps: [
          DECKS,
          { target: "decks.autofill", advance: { click: true },
            text: "O jogo escolhe pro-players, heróis e itens que combinam com as suas cartas. Clique para preencher." },
          { target: "decks.lanes", advance: "next", placement: "bottom",
            text: "Selecione uma posição para trocar o pro-player ou o herói e editar os itens daquela rota." },
          { target: "decks.gaps", advance: "next",
            text: "Deck completo: em cada lane, pro-player da posição, herói apto e um item. Aqui aparece o que falta e como achar." },
          { advance: "next", title: "Caminho do colecionador",
            text: "Cada buraco tem uma dica: Forja, pacote avulso ou Baú de Posição. O Guia mostra como usar cada uma." },
        ],
      },
      {
        id: "fill-deck",
        title: "Completar o deck",
        why: "Siga as dicas do colecionador: cada buraco do deck tem uma ferramenta que resolve.",
        done: doneBy("fill-deck"),
        steps: [
          { target: "nav.guia", advance: { click: true },
            text: "As dicas ficam no Guia: o botão Guia, no topo da tela, abre e fecha a lateral. Clique para abrir." },
          { target: "guia.deck-tips", advance: "next",
            text: "Uma dica por buraco, com a ferramenta mais barata. Use Mostrar como em cada uma; a decisão é sua." },
        ],
      },
      {
        id: "save-deck",
        title: "Salvar o deck completo",
        why: "Com o deck completo salvo, você ganha a conquista Deck completo e está pronto para a Missão 1.",
        done: doneBy("save-deck"),
        steps: [
          DECKS,
          { target: "decks.autofill", advance: { click: true },
            text: "Preencha de novo com a coleção: agora as cartas novas entram no time. Clique para preencher." },
          { target: "decks.lanes", advance: "next", placement: "bottom",
            text: "Confira as posições: pro-player da função, herói apto e pelo menos um item. Selecione a posição que quer ajustar." },
          { target: "decks.rail", advance: "next",
            text: "Os itens estão separados em Início, Mid e Late. Confira os avisos de compra no Mid, item quebrado e falta de ouro." },
          { target: "decks.power", advance: "next", figure: "phases",
            text: "Poder soma as 5 lanes nas três fases. É o número que você compara com o do bot antes de desafiar." },
          { target: "decks.save", advance: { click: true },
            text: "Salve o deck para usá-lo nas partidas. Você pode voltar e ajustar quando quiser." },
          { advance: "next", title: "Deck completo",
            text: "Deck salvo. Próximo passo: a Missão 1, desafiar a 1ª etapa do Modo Carreira." },
        ],
      },
    ],
  },
  {
    id: "missao-1",
    title: "Missão 1: primeiro combate",
    tasks: [
      {
        id: "first-battle",
        title: "Desafiar a 1ª etapa",
        why: "A partida tem três fases. Em cada uma, as lanes se comparam como num super trunfo.",
        whyFights: "A partida é uma disputa em três fases, com lutas e torres, até um trono cair.",
        done: doneBy("first-battle"),
        steps: [
          PVE,
          { target: "pve.region", advance: "next",
            text: "Na primeira vez, escolha a região da sua Carreira. O Pro Net usa os times dela, e dá para trocar depois por este botão." },
          { target: "pve.matchup", advance: "next",
            text: "Você contra o bot da etapa. Compare o poder dos dois antes de desafiar." },
          { target: "pve.challenge", advance: { click: true },
            text: "No Pro Net há uma formação sorteada, com cartas emprestadas. Abra a preparação para conferir." },
          { target: "pve.start", advance: { click: true },
            text: "Confira seu deck e a ordem dos itens. Quando estiver pronto, inicie a partida." },
          // `fights`: texto da partida por lutas (SPEC-DOTA86-023), usado quando a janela da batalha está na tela
          { target: "replay.phase", advance: "next",
            text: "Early, Mid e Late. Em cada fase as 5 lanes se enfrentam: o número maior vence o duelo.",
            fights: { text: "Early, Mid e Late. No começo é rota contra rota; depois vêm lutas de um contra um até cinco contra cinco." } },
          { target: "replay.map", advance: "next",
            text: "Cada duelo empurra a barra. Quem chega ao trono adversário vence; se ninguém chegar, vence quem empurrou mais.",
            fights: { text: "Quem fica com mais heróis vivos avança e danifica as torres. Vence quem derrubar o trono do adversário." } },
          { advance: "next", title: "Placar de trunfo",
            text: "Na derrota, o replay mostra a fase e a lane onde a partida virou. Ajuste o deck e tente de novo.",
            fights: { title: "A batalha", text: "Assista até o fim para avançar na Melhoria Batalha rápida, que libera 2× e Ir para o resultado. No fim, abra a lista de confrontos para rever o mapa." } },
        ],
      },
      {
        id: "amateur",
        title: "Vencer o Campeonato Regional",
        why: "Abre depois do Pro Net. Cinco etapas: a 1ª vitória em cada uma dá prêmio, e fechar o campeonato abre baús.",
        done: doneBy("amateur"),
        steps: [
          PVE,
          { target: "pve.trail", advance: "next",
            text: "A trilha mostra as etapas vencidas, a próxima e as bloqueadas. Vença uma para abrir a seguinte." },
          { target: "pve.rules", advance: "next",
            text: "Primeira vitória em cada etapa dá Pontos e Fragmentos. Fechar o circuito dá baús." },
          { advance: "next", title: "Campeonato Regional",
            text: "Fechar o campeonato com o deck completo dá a conquista Pronto para o Competitivo, que abre o Competitivo." },
        ],
      },
      {
        id: "arena",
        title: "Pronto para o Competitivo",
        why: "O Competitivo abre com a conquista Pronto para o Competitivo: deck completo e Campeonato Regional vencido.",
        done: doneBy("arena"),
        steps: [
          { target: "nav.comunidade", advance: { route: "comunidade" },
            text: "As conquistas ficam em Comunidade, no grupo Social do menu. Clique para abrir." },
          { target: "aba.conquistas", advance: { route: "conquistas" },
            text: "Abra a aba Conquistas." },
          { target: "conquistas.list", advance: "next",
            text: "Cada conquista mostra a condição e o progresso. Conquistas dão títulos e nunca se perdem." },
          { target: "nav.pvp", advance: { route: "pvp" },
            text: "O Competitivo fica no grupo Jogar do menu. Clique para abrir." },
          { target: "pvp.lock", advance: "next",
            text: "Enquanto o Competitivo estiver trancado, este painel mostra o que falta para a conquista." },
        ],
      },
    ],
  },
  {
    id: "rotina",
    title: "Manter e evoluir",
    tasks: [
      {
        id: "free-chest",
        title: "Abrir o baú grátis do dia",
        why: "Um baú grátis por dia (dois com Dotinha+). É a fonte mais barata de cartas.",
        done: doneBy("free-chest"),
        steps: [
          LOJA,
          { target: "loja.free-chest", advance: { click: true },
            text: "O baú grátis volta todo dia. Clique para abrir." },
          { target: "loja.opening", advance: "next",
            text: "O resumo embaixo conta as cartas novas no álbum e os itens que você passou a poder forjar." },
        ],
      },
      {
        id: "forge",
        title: "Forjar um item",
        why: "Item que você tem na coleção pode ser forjado: uma cópia Comum, grátis, uma vez por dia.",
        done: doneBy("forge"),
        steps: [
          OFICINA,
          { target: "combate.tabs.forja", advance: { click: true },
            text: "Abra a aba Forja." },
          { target: "combate.forge-action", advance: { click: true },
            text: "Forjar é grátis e usa a Forja de hoje (1 por dia). A cópia forjada não funde nem desmonta. Clique para forjar." },
          { advance: "next", title: "Forja",
            text: "Pronto. A cópia forjada está na sua coleção e serve no deck como qualquer item." },
        ],
      },
      {
        id: "fuse",
        title: "Fundir cartas",
        why: "Duas cópias iguais viram uma carta mais rara. É assim que uma carta chega ao potencial cheio.",
        done: doneBy("fuse"),
        steps: FUSE_STEPS,
      },
      {
        id: "economy",
        title: "Desmontar, pacote avulso e baús temáticos",
        why: "Três caminhos para buscar a carta que falta. O guia mostra onde ficam e quanto custam; a decisão é sua.",
        done: doneBy("economy"),
        steps: [
          LOJA,
          { target: "loja.chests", advance: "next",
            text: "Baú Dotinha86: passe o mouse em Chances para ver as raridades. O comum e o grátis podem dar uma carta bônus Rara ou melhor. O grátis fica ao lado." },
          { target: "loja.themed", advance: "next",
            text: "Baú temático: só Pro-players, só Heróis, só Itens ou uma posição. Custa mais que o comum e conta no limite de baús." },
          { advance: "next", title: "Pacote avulso",
            text: "Escolher uma carta, também na Loja, compra uma cópia Comum. Pro-player e time que jogam na Carreira: só depois de você vencer." },
          { advance: "next", title: "Desmontar",
            text: "Na Coleção, o modo Desmontar troca repetidas por Fragmentos. O jogo sempre pede confirmação antes." },
          { advance: "next", title: "Sorte acumulada",
            text: "Se muitas cartas de baú passam sem Épica ou Lendária, a próxima vem garantida, na 1ª carta do baú seguinte. Os limites estão no Manual." },
        ],
      },
      {
        id: "sets",
        title: "Completar coleções",
        why: "Cada conjunto completo do álbum (um time, os campeões do TI, uma posição) paga um prêmio único em Pontos e Fragmentos.",
        done: doneBy("sets"),
        steps: [
          COLECAO,
          { target: "colecao.tabs.sets", advance: { click: true },
            text: "Abra a aba Coleções." },
          { target: "colecao.sets", advance: "next", placement: "top",
            text: "Cada conjunto pede uma carta de cada membro, em qualquer raridade. A barra mostra quanto falta e o prêmio." },
          { advance: "next", title: "Prêmio único",
            text: "Quando um conjunto fecha, aparece Resgatar. O prêmio vale uma vez por conjunto e você resgata à mão: o guia não resgata por você." },
        ],
      },
      {
        id: "repair",
        title: "Reparar um item",
        why: "Fora do Campeonato Regional, itens perdem durabilidade a cada partida. Item quebrado não entra na partida.",
        done: doneBy("repair"),
        steps: [
          OFICINA,
          { target: "combate.tabs.reparo", advance: { click: true },
            text: "Abra a aba Reparo." },
          { target: "combate.repair-bar", advance: "next",
            text: "Cada segmento é um ponto de durabilidade. Com a engrenagem quebrada, o item está perto de quebrar." },
          { target: "combate.repair-action", advance: "next",
            text: "Reparar custa Fragmentos por ponto; o preço está no botão. Clique quando quiser: a decisão é sua." },
          { target: "combate.repair-more", advance: "next",
            text: "Em Mais ficam a Forja grátis e Queimar outra carta, o reparo barato: a carta doa durabilidade e some, com confirmação." },
        ],
      },
      {
        id: "train",
        title: "Treinar um pro-player",
        why: "Pro-player com mais nível rende mais. Só Rara ou melhor treina: sem nenhum, funda duas Comuns iguais.",
        done: doneBy("train"),
        steps: [
          { target: "nav.elenco", advance: { route: "elenco" },
            text: "O treino fica no Elenco, no grupo Meu time do menu. Clique para abrir." },
          { target: "elenco.card", advance: "next",
            text: "Toque na carta e depois em Evoluir: ali ficam o treino e a fusão. Comum não sobe: funda duas iguais. A decisão é sua." },
        ],
      },
      {
        id: "themed",
        title: "Comprar um baú temático",
        why: "Quando falta um tipo de carta ou uma posição, o baú temático traz só aquilo.",
        done: doneBy("themed"),
        steps: [
          LOJA,
          { target: "loja.themed", advance: "next",
            text: "Escolha quantos baús e toque no preço do tema (ou da posição). O jogo pede confirmação; o guia não compra por você." },
        ],
      },
      {
        id: "requests",
        title: "Pedir um personagem",
        why: "Falta um pro-player, herói, item ou time no catálogo? Peça: os outros jogadores apoiam e o dono decide.",
        done: doneBy("requests"),
        steps: [
          { target: "nav.comunidade", advance: { route: "comunidade" },
            text: "Pedir personagem fica em Comunidade, no grupo Social do menu. Clique para abrir." },
          { target: "aba.pedidos", advance: { route: "pedidos" },
            text: "Abra a aba Pedir personagem." },
          { target: "pedidos.form", advance: "next",
            text: "Escolha o tipo, escreva o nome e envie. Há limites por dia, e outros jogadores podem dar +1 no seu pedido." },
          { advance: "next", title: "Só o dono decide",
            text: "O pedido aprovado entra na próxima temporada do catálogo, não na hora. Pedir não custa moeda." },
        ],
      },
      {
        // PLAN-DOTA86-064 B-005: só existe com o Patrocínio ligado (o servidor manda `hidden` em /api/guide)
        id: "sponsorship",
        title: "Resgatar o Patrocínio",
        why: "Suas cartas de time e de pro-player rendem Pontos sozinhas, em 4 janelas por dia. Você só precisa resgatar.",
        done: doneBy("sponsorship"),
        steps: [
          { target: "nav.elenco", advance: { route: "elenco" },
            text: "O Patrocínio fica no Elenco, no grupo Meu time do menu. Clique para abrir." },
          { target: "elenco.sponsorship", advance: "next", placement: "top",
            text: "Aqui estão as janelas prontas e o botão Resgatar. Pode guardar no máximo 2 janelas; o guia não resgata por você." },
          { advance: "next", title: "Só time e pro-player",
            text: "Cada cópia de carta de time ou de pro-player rende por dia. Heróis e itens não rendem, e carta nova conta a partir do resgate seguinte." },
        ],
      },
      {
        // PLAN-DOTA86-075: só existe com o combate novo ligado (o servidor manda `hidden` em /api/guide)
        id: "combat-v2",
        title: "Entender o combate novo",
        why: "Barracas, ancient, vantagens entre heróis e o log da luta: o que muda na partida.",
        done: doneBy("combat-v2"),
        steps: [
          PVE,
          { target: "pve.challenge", advance: { click: true },
            text: "Abra a preparação de uma etapa. Ela mostra seu time e o do adversário lado a lado." },
          { target: "challenge.counters", advance: "next",
            text: "Alguns heróis levam vantagem sobre outros. Aqui estão os pares, o motivo e quanto isso muda o poder de cada lado." },
          { target: "challenge.marks", advance: "next",
            text: "A marca ▲ ou ▼ ao lado da posição diz quem tem vantagem ou desvantagem naquele confronto." },
          { target: "pve.start", advance: { click: true },
            text: "Confira o deck e inicie a partida. Se preferir, volte e jogue depois: o guia espera." },
          { target: "replay.log", advance: "next",
            text: "Cada luta mostra os abates, o ouro de cada um e os anúncios: primeiro abate, multi-abates e sequências." },
          { target: "replay.map", advance: "next",
            text: "Cada trilha tem uma barraca. Derrubá-la libera super creeps; as três liberam mega creeps e tiram o high-ground do ancient." },
          { advance: "next", title: "Manual",
            text: "O Manual tem a seção Barracas, ancient e vantagens, com os números. Abra pelo ? da tela de Carreira." },
        ],
      },
    ],
  },
];

// Roteiro de demonstração do guia vivo (#/biblia): não aparece no Guia.
export const DEMO_TASK = {
  id: "demo",
  title: "Holofote e balão (exemplo)",
  steps: [
    { target: "biblia.guide-a", advance: "next", figure: "phases",
      text: "O holofote recorta o alvo e o balão explica. Este passo só pede leitura: use Próximo ou a seta →." },
    { target: "biblia.guide-b", advance: { click: true },
      text: "Este passo espera a ação: clique no botão destacado. O resto da tela fica bloqueado." },
    { advance: "next", title: "Sem alvo", text: "Sem alvo, o balão aparece no centro. Esc ou Sair fecham a qualquer momento." },
  ],
};

export const TASKS = CHAPTERS.flatMap((c) => c.tasks);
export const taskById = (id) => (id === DEMO_TASK.id ? DEMO_TASK : TASKS.find((t) => t.id === id));
export const chapterOf = (id) => CHAPTERS.find((c) => c.tasks.some((t) => t.id === id));
