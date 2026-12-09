// Catálogo das marcas `data-guide` que o tutorial pode apontar (PLAN-DOTA86-010 §3.1, fase G0).
// Convenção: pagina.elemento (id da rota). Conferido por scripts/check_guide.mjs: cada marca precisa existir
// em algum .jsx e todo `target` de tasks.js precisa estar aqui.
// Marcas dinâmicas: `nav.<id>` (um por item do menu) e `<guide>.<aba>` das Abas (ui.jsx, prop `guide`).
export const ANCHORS = {
  // menu
  "nav.menu": "botão do menu no celular",
  "nav.inicio": "menu: Início", "nav.pve": "menu: Carreira",
  "nav.colecao": "menu: Coleção", "nav.decks": "menu: Decks", "nav.elenco": "menu: Elenco", "nav.guia": "topo: botão Guia (abre e fecha a lateral direita)", "pve.lock": "Modo Carreira trancado: conquista Primeiro deck e o que falta", "nav.pvp": "menu: Competitivo", "nav.comunidade": "menu: Comunidade",
  "nav.loja": "menu: Loja", "nav.combate": "menu: Oficina", "nav.trocas": "menu: Mercado",
  // abas das seções (PLAN-DOTA86-074): aba.<rota>
  "aba.conquistas": "aba Conquistas (em Comunidade)", "aba.pedidos": "aba Pedir personagem (em Comunidade)",
  // topo
  "topo.hoje": "topo: botão Agora",
  // Início
  "inicio.next": "cartão Próximo desafio",
  "inicio.challenge": "botão Desafiar do Próximo desafio",
  "inicio.first-deck": "próximo passo: Montar meu time",
  "inicio.tasks": "lista Agora",
  "elenco.sponsorship": "painel Patrocínio no Elenco (só com o Patrocínio ligado)",
  "inicio.invite": "convite do guia no 1º acesso, dentro do próximo passo",
  "inicio.starter": "próximo passo: Abrir o pacote inicial (PLAN-DOTA86-012)",
  // Decks
  "decks.head": "cabeçalho do deck (nome, tática, carta de time)",
  "decks.tactic": "campo Tática",
  "decks.power": "Poder do deck",
  "decks.autofill": "Preencher com a coleção / Montar meu time em 1 clique",
  "decks.save": "botão Salvar",
  "decks.lanes": "as 5 lanes",
  "decks.rail": "filas de itens da posição selecionada",
  "decks.no-cards": "estado vazio sem cartas: Ir para a Loja",
  "decks.gaps": "o que falta para o deck completo, com as dicas do colecionador (PLAN-DOTA86-013 D5)",
  // Jogar PvE
  "pve.region": "região da Carreira: escolher na primeira vez ou trocar",
  "pve.matchup": "painel de confronto Você × Bot",
  "pve.challenge": "botão Desafiar do confronto",
  "pve.start": "botão Iniciar partida na preparação",
  "challenge.counters": "painel Vantagens entre heróis na preparação (só com o combate novo)",
  "challenge.marks": "marca ▲ ou ▼ de vantagem ao lado de uma posição (só com o combate novo)",
  "pve.rules": "recompensas do circuito",
  "pve.trail": "trilha de etapas do circuito",
  "pve.result": "fim de partida + replay",
  "pve.chests": "baús do circuito revelados",
  // Replay (placar de trunfo)
  "replay.map": "barra de push como mapa",
  "replay.log": "painel de log da batalha: abates, ouro e anúncios (combate novo)",
  "replay.skip": "botão Pular do replay",
  "replay.phase": "bloco de uma fase (Early, Mid, Late)",
  "replay.duels": "duelos por lane de uma fase",
  // Coleção
  "colecao.progress": "progresso do álbum (descobertas)",
  "colecao.tabs": "abas por tipo de carta",
  "colecao.tabs.hero": "aba Heróis", "colecao.tabs.pro": "aba Pro-players", "colecao.tabs.item": "aba Itens", "colecao.tabs.team": "aba Times",
  "colecao.tabs.sets": "aba Coleções (conjuntos do álbum)",
  "colecao.filters": "botão Filtros (abre raridade, atributo, posição e estado)",
  "colecao.sets": "painel das coleções completas (progresso e prêmio único)",
  "colecao.lock": "botão Travar/Destravar de uma cópia, no detalhe da carta",
  "colecao.cards": "grade do álbum",
  "colecao.starter": "aviso do pacote inicial ainda fechado",
  "colecao.detail": "detalhe da carta (gaveta)",
  // Loja
  "loja.chests": "cartão do Baú Dotinha86",
  "loja.free-chest": "botão do cartão Baú grátis",
  "loja.opening": "abertura do baú (revelação)",
  "loja.starter": "pacote inicial (5 baús grátis e aleatórios; PLAN-DOTA86-013)",
  "loja.starter-open": "botão Abrir o próximo baú do pacote inicial",
  "loja.themed": "baús temáticos (Pro-players, Heróis, Itens, Posição)",
  // Oficina
  "combate.tabs": "abas da Oficina",
  "combate.tabs.forja": "aba Forja", "combate.tabs.fusao": "aba Fusão", "combate.tabs.reparo": "aba Reparo", "combate.tabs.bancada": "aba Bancada",
  "combate.forge-action": "botão Forjar (1º item forjável)",
  "combate.fuse-action": "botão Fundir (1º par)",
  "combate.fuse-batch": "botão Fundir em lote (só com 2 pares ou mais)",
  "combate.repair-bar": "barra de durabilidade (1º item desgastado)",
  "combate.repair-action": "botão Reparar (1º item desgastado)",
  "combate.repair-more": "botão Mais (1º item desgastado): Forja grátis e Queimar outra carta",
  "combate.burn-action": "botão Queimar outra carta (abre o seletor; não queima sozinho)",
  "elenco.card": "carta de pro-player no Elenco",
  // Arena PvP (M2.3)
  "pvp.rating": "patente e posição", "pvp.defense": "deck de defesa", "pvp.opponents": "desafiar: lista de oponentes",
  "pvp.result": "fim de partida do Competitivo", "pvp.ranking": "tabela do ranking",
  "pvp.lock": "Competitivo trancado: conquista Pronto para o Competitivo e o progresso (PLAN-DOTA86-013 D7)",
  // Pedir personagem (PLAN-DOTA86-019 B-007)
  "pedidos.form": "formulário Novo pedido",
  // Conquistas (PLAN-DOTA86-013 K3)
  "conquistas.list": "lista de conquistas por categoria", "conquistas.title": "título em uso",
  // Guia (página)
  "guia.count": "contagem de tarefas feitas",
  "guia.deck-tips": "dicas do colecionador para completar o deck",
  // Guia vivo
  "biblia.guide-a": "guia vivo: alvo de leitura do exemplo",
  "biblia.guide-b": "guia vivo: alvo de clique do exemplo",
};

// Marcas previstas que ainda não têm elemento no código (a checagem recusa se alguma também estiver no catálogo).
export const PENDING_ANCHORS = [];
