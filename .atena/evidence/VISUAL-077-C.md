# VISUAL-077-C · Lote C: lote 01 do autor portado

Plano: `vault/drafts/PLAN-DOTA86-077-entrega-visual-2026-12-09-r1.md`. Aprovação do dono em 2026-12-09: "Libero o C".
Branch `visual-077`, sobre os Lotes [A](VISUAL-077-A.md) e [B](VISUAL-077-B.md). Sem commit.

## Método

Mesmo merge de 3 vias por arquivo do Lote B: base `59c1405`, nosso = worktree depois do Lote B, autor = `fontes/` do
lote 01. Resultado: 10 arquivos limpos, 18 com conflito (49 trechos), resolvidos um a um pela regra D4 (tela refeita
depois de 03/12: fica o leiaute atual, entram arte e acessibilidade).

## O que entrou

| Tela | Do autor |
| --- | --- |
| Início | Arena ao entardecer (`CareerArt`) e emblema do circuito no próximo desafio; ilustrações do baú do pacote inicial e das cartas do primeiro deck no "Próximo passo" (o componente `Step` ganhou `art`) |
| Carreira | Emblemas nos títulos dos circuitos; botões de jogar com o estilo `career-action` |
| Competitivo | Botão Desafiar com `career-action`; "Procurar oponentes" vira botão secundário (a trava `!deck` atual fica) |
| Coleção | Estado vazio com o expositor; abas de tipo agrupadas; texto "Você ainda não recebeu cartas" |
| Forja | Estado vazio com a bigorna e "Ir para a Loja"; filtro só aparece quando há item forjável |
| Decks | Dica de salvar ligada ao botão (`aria-describedby`); Salvar some com o deck vazio; Excluir dentro de "Gerenciar deck" |
| Abertura de baú | Verso de pedra nas cartas comuns ainda viradas; foco volta a quem abriu (Loja: botão que abriu → baú grátis → título) |
| Perfil e Conquistas | Ícone no título (`journey-heading`) |
| Ícones, CSS | Emblemas `career-*` em `icons.svg`; `career-art.css`, `home.css`, `play.css` e estilos de Decks/Coleção |

Ajustes meus na integração:
- `CircuitEmblem` aceita a fase atual da rota (`pro_net`, `regional`, `open`, `closed`, `road`, `ti`); o autor usava
  os números 1 a 5 da escada antiga, que no HEAD daria o trono em todos.
- O verso de pedra vale só para a carta comum: as Raras ou melhores mantêm o verso colorido atual, que avisa a raridade.
  Contorno de foco próprio para o verso com imagem.
- O foco volta no quadro seguinte ao fechar: ao desmontar, o botão da Loja ainda está desativado e o foco caía no
  título (visto em tela e corrigido).
- Decks: a dica de salvar fala só a contagem ("faltam N cartas"), porque o painel "Revisar formação" já lista as cartas;
  a condição da tela sem cartas segue a atual (`me.has_cards`).
- `MatchOutcome`: tolera `worn_cards` ausente, como o autor queria, no texto atual.

## O que ficou de fora (para o autor)

- **Batalha** (`BattlePlayer.jsx`, `MatchStats.jsx`, `battle.css`): destaque "Rever este confronto", estatísticas
  recolhidas, foco no mapa e movimento reduzido no replay. Outra conversa está editando esses arquivos na árvore
  principal (PLAN-076, não commitado); portar agora daria conflito com trabalho em andamento.
- **Leiautes antigos substituídos depois de 03/12:** Início em duas colunas com "Tarefas do dia" (hoje é Agora + Sua
  trilha), Loja com o baú grátis em faixa larga e atalhos de seção (hoje é a Loja em fileiras), Decks em trilhas com o
  atalho de posições (hoje é Formação + editor de posição), cabeçalho da Carreira com a arena (hoje é o confronto
  Você × bot), estado vazio "ilustrado" do `EmptyState` (fica a versão do lote 02).
- Textos do autor que o HEAD já trocou: "Ranked" (hoje Competitivo), "Preencher com a coleção" (hoje Sugerir time).

## Testes

- `vite build` passa; os 23 `npm run test:*` passam (rodados de novo depois do último ajuste).

## Conferência em tela (API real local, contas descartáveis `atena_visual077` e `atena_visual077b`)

- Início com desafio: arena, emblema e botão novo no leiaute atual. Início de conta nova: ilustração do baú do pacote
  inicial.
- Coleção vazia com o expositor; Forja vazia com a bigorna; Decks sem cartas igual ao atual.
- Abertura: verso de pedra nas cartas comuns; Enter vira a carta focada; ao fechar, o foco foi para "Abrir o baú 3"
  (antes da correção ia para o título).

## Não conferido

- Contorno de foco no verso de pedra: a sessão do navegador caiu duas vezes (o cookie de login é por host e outra
  conversa usa `localhost` em outra porta). Pela ordem de pintura do CSS, o contorno fica acima da imagem.
- Celular; ilustração de "Montar o time" no Início; emblemas de Eliminatórias, Road to TI e TI (contas sem progresso).
