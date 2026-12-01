// Roteiros do Guia (PLAN-DOTA86-010 §2, SPEC-DOTA86-011). Só dados: capítulos → tarefas → passos.
//
// Passo: { target, within?, title?, text, figure?, advance, placement? }
//   target   marca `data-guide` do alvo (convenção pagina.elemento; catálogo em anchors.js). Sem target: balão no centro.
//   within   seletor CSS: usa o 1º elemento visível dentro do alvo (ex.: a 1ª lane).
//   advance  "next" (só leitura) · { click: true } (o jogador clica no alvo; a ação acontece de verdade)
//            · { route: "decks" } (chegou à página). Passos de rota já satisfeitos são pulados.
//   figure   ilustração no balão feita com componentes reais (ver FIGURES em Coachmark.jsx).
// Texto do balão: no máximo 160 caracteres (voz da bíblia §9); conferido por scripts/check_guide.mjs.
//
// `done(progress)` recebe o progresso do servidor (GET /api/guide, fase G2 da spec); até lá devolve false.

export const CHAPTERS = [
  {
    id: "primeiros-passos",
    title: "Primeiros passos",
    tasks: [
      {
        id: "first-deck",
        title: "Montar o primeiro time",
        why: "Sem deck não há partida. O jogo monta um time com as suas cartas e você confere.",
        done: (p) => Boolean(p?.decks_complete),
        steps: [
          { target: "nav.decks", advance: { route: "decks" },
            text: "Os times ficam em Decks, no grupo Cartas do menu. Clique para abrir." },
          { target: "decks.autofill", advance: { click: true },
            text: "O jogo escolhe 5 pros, 5 heróis e os itens que combinam com as suas cartas. Clique para preencher." },
          { target: "decks.lanes", within: ".lane", advance: "next", placement: "right",
            text: "Cada coluna é uma lane, da Pos 1 à Pos 5: o pro em cima, o herói embaixo. Clique numa carta para trocar." },
          { target: "decks.rail", advance: "next",
            text: "A linha do tempo mostra em que loja cada item chega: inicial, fim do early ou late. Em vermelho: não chega." },
          { target: "decks.power", advance: "next", figure: "phases",
            text: "Poder soma as 5 lanes nas três fases. É o número que você compara com o do bot antes de desafiar." },
          { target: "decks.save", advance: { click: true },
            text: "Salve o deck para usá-lo nas partidas. Você pode voltar e ajustar quando quiser." },
          { advance: "next", title: "Time pronto",
            text: "Seu primeiro time está salvo. Próximo passo: desafiar a 1ª etapa do Circuito Amador." },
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
