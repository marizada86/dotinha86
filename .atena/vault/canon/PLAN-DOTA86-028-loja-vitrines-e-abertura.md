---
id: PLAN-DOTA86-028
title: Loja em vitrines (quantidade de 1 a 8, baús temáticos, pacote avulso) e abertura com botão no mesmo lugar
status: APROVADO r1 (2026-12-02, "Aprovo por lote": Q1 a Q7 como recomendado; Q8 = por lote). Nada implementado. Cada lote (B-001 a B-003)
  pede liberação antes de começar.
base: PLAN-DOTA86-024 (§1.6 Loja, §1.11 Melhorias, canon), PLAN-DOTA86-026 (§5, base das Melhorias), PLAN-DOTA86-022 U2
  (abertura), PLAN-DOTA86-025 (pacote avulso), VISUAL-DOTA86-001 (bíblia)
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena (plano), Miyazaki (loja e
  progressão), Indiano (API e Melhorias), Prometeus (arte necessária)
origem: pedido do dono em 2026-12-02 (quantidade de baús, abrir um por vez, abrir todos como melhoria, "Pular" e "Continuar"
  no mesmo lugar; loja "muito simples", recomendar como UI/UX)
---

# PLAN-DOTA86-028 — Loja em vitrines e abertura de baús

## 1. O que existe hoje (código na árvore atual e tela em 127.0.0.1:5173, 1440 × 900 e 375 × 812)

**Compra e abertura**
- Dá para abrir o grátis, comprar **1** ou comprar **o máximo possível**. Não há 2, 3 ou 4.
- Comprar N faz **N pedidos separados** (`Shop.jsx` → `open()`); se um falhar no meio, a compra fica pela metade.
- Limite diário de baús pagos: **5** gratuito, **8** DOTA86+. Os temáticos contam no mesmo limite.
- A fila "um baú por vez" já existe, com "Pular tudo" e "Ver resumo" **grátis**. `Esc` e o clique fora também pulam para o resumo.

**"Pular" e "Continuar"** (medido a 1440 px)

| Botão | Posição (x, y) |
|---|---|
| Pular (durante a abertura) | 1031, 300 (canto superior direito) |
| Próximo baú (baú aberto) | 246, 828 (inferior esquerdo) |
| Continuar (fim) | 239, 846 (inferior esquerdo) |

A janela também muda de altura (332 → 864 → 2081 px), então tudo salta. No resumo de 35 cartas, "Continuar" cobre cartas.

**Tela da loja**
1. Três painéis cinza iguais; nada mostra qual é o produto principal.
2. Comum e temático usam **a mesma imagem** de baú, pequena, no canto.
3. Chances em um parágrafo corrido.
4. Botões são frases ("Baú de Pro-players · 80 Pontos"), sem ícone de moeda, com o preço repetido quatro vezes.
5. Esgotado o limite, os botões ficam apagados **sem dizer o motivo**.
6. A compra temática pede confirmação; a do baú comum não.
7. No celular, o pacote avulso começa a ~1.080 px do topo.
8. No seletor do avulso, os pros **bloqueados aparecem primeiro** e ocupam o topo da lista.
9. Sobra um buraco na grade de 2 colunas no computador.

## 2. Quantidade de baús

- Seletor **1 · 2 · 3 · 4 · 5 · 6 · 7 · 8** (no celular, duas linhas de 4; alvo ≥ 40 px).
- O botão mostra tudo: **"Comprar 3 baús · 180 Pontos"**. Um só botão de compra.
- 6 a 8 aparecem travados para o gratuito com "DOTA86+" (**os limites e os preços não mudam**).
- Número acima do saldo ou do que resta no dia: travado, com o motivo em texto ("faltam 20 Pontos", "restam 2 hoje").
- O **grátis** fica separado, no topo; depois de aberto, mostra quando volta.
- Sem desconto por quantidade (seria mudança de economia, que exige simulação).
- **Servidor**: `POST /api/shop/chest` ganha `count` (1–8), **tudo ou nada** numa transação; um lançamento por baú (métricas,
  conquistas e sorte acumulada continuam iguais). Sem `count`, a resposta é a de hoje.
- Temáticos: o mesmo, com **− 1 +**.

## 3. Redesenho da loja (recomendação de UI/UX)

Três **vitrines** de largura total, empilhadas. A ordem é a frequência de uso.

```
LOJA  (?)                                                    400 Pontos
[ ABRIR O BAÚ GRÁTIS DE HOJE ]                    (ou: volta à meia-noite)
┌ BAÚ DOTA86 · 7 cartas ──────────────────────────────────────────────┐
│  ┌─────────┐   Heróis, pros e times  ●70 ◆22 ⬢7 ★1                  │
│  │  baú    │   Itens                 ●90 ◆8,5 ⬢1,3 ★0,2            │
│  │ grande  │   Sorte acumulada: Épica em 14 · Lendária no próximo   │
│  └─────────┘   [1][2][3][4][5] [6][7][8] DOTA86+                    │
│                [ Comprar 3 baús · 180 Pontos ]      Hoje 0 de 5     │
└─────────────────────────────────────────────────────────────────────┘
┌ BAÚS TEMÁTICOS · 5 cartas · 80 Pontos ──────────────────────────────┐
│  [Pro-players]  [Heróis]  [Itens]  [Posição ①②③④⑤]                 │
│  Quantos?  − 1 +           [ Comprar 1 baú de Heróis · 80 Pontos ]  │
└─────────────────────────────────────────────────────────────────────┘
┌ PACOTE AVULSO · você escolhe a carta · 30 Pontos ───────────────────┐
│  [pacote]  [Pro-player] [Herói] [Time] [Item]     2 de 2 · 16:00    │
│  Falta no seu deck: [carta] [carta] [carta]                         │
└─────────────────────────────────────────────────────────────────────┘
```

| Item | Recomendação |
|---|---|
| Hierarquia | baú comum é a vitrine principal, com arte de ~180 px; os outros são menores |
| Chances | fichas com a gema de cada raridade (bíblia §2.4), continuam **sempre visíveis** (canon) |
| Sorte acumulada | junto do botão de compra; garantia pronta ganha destaque em ouro |
| Temáticos | quatro blocos selecionáveis com glifo próprio; Posição usa o mini mapa de lanes de 1 a 5 |
| Avulso | quatro categorias com glifo; atalhos "falta no seu deck" com as dicas que o motor já calcula (`collector`) |
| Seletor do avulso | disponíveis primeiro, bloqueados no fim; filtro "Só as que não tenho" |
| Esgotado | a vitrine diz o motivo e quando volta, no lugar de botões mudos |
| Confirmação | compra de 2 ou mais baús, temático e avulso confirmam; 1 baú comum e o grátis, não |
| Celular | mesma ordem, vitrines compactas, atalhos no topo (Baús · Temáticos · Avulso) |
| Pacote inicial | continua acima de tudo para a conta nova, no mesmo estilo |

**Arte**: o lote B-002 usa o que existe (baú, pacote, cenário Altar, ícones SVG). Quatro baús temáticos desenhados seriam
arte nova: pedido separado ao dono, que gera as imagens; a tela não depende disso.

**Relação com a F4 do PLAN-024 (canon)**: lá os temáticos viram **Pacote de 3 cartas por 48 Pontos**, com simulação antes.
Este plano **não muda economia**: a vitrine é construída para receber o Pacote depois, trocando textos e números.

## 4. Abertura: um por vez, com o botão sempre no mesmo lugar

- Janela em três faixas fixas: **título** no topo, **cartas** no meio (só esta rola), **barra de ação** no rodapé.
- A barra de ação fica presa à base da tela e tem **um lugar principal**, central (no celular, largura total):
  **Pular → Próximo baú · 2 de 3 → Continuar**. Mesmo lugar, mesmo tamanho.
- **Guarda contra clique duplo**: depois de trocar de rótulo, o botão ignora cliques por ~0,4 s. Sem isso, dois toques em
  "Pular" avançariam sem o jogador ver as cartas.
- "Abrir todos" fica ao lado, secundário, sem empurrar o principal.
- Vale para pacote inicial, baú grátis, comprados, temáticos e avulso.
- Um **✕** fecha a qualquer momento, com o aviso "As cartas já estão na sua Coleção".
- `Esc` e clique fora: pulam só a animação do baú atual; não saltam mais para o resumo.
- O resumo no fim, depois de abrir um por um, continua grátis.

## 5. Melhoria "Mãos extras" (abrir todos de uma vez)

Já está no catálogo aprovado (PLAN-024 §1.11, id `open_all`):

| Como libera | Requisito |
|---|---|
| Jogando | ter aberto **20 baús** + **~200 Fragmentos** |
| Marizetes | **1**, na hora (escondido até a carteira e o produto `dota86_perk_open_all` existirem) |

- Com ela, aparece **"Abrir todos"** na fila: abre o que falta e mostra o resumo ordenado por raridade.
- Sem ela, a fila é um por vez. O botão travado mostra o motivo e o caminho.
- **Isto tira algo que hoje é grátis** ("Pular tudo" e "Ver resumo" no meio da fila). Por isso só sai no mesmo lote que
  entrega a Melhoria.
- Contas antigas contam os baús já abertos. Dev, playtester e contas de teste recebem a Melhoria (PLAN-024 Q21).
- **Trava de conforto, não de segurança**: as cartas já foram sorteadas no servidor. É uma exceção declarada à regra
  "`require_perk` por endpoint"; o servidor guarda e valida a posse.
- **Base das Melhorias** (`engine/dota86/perks.py`, `Player.perks`, compra, aba "Bancada" na Oficina): ainda não existe.
  O PLAN-026 B-003 também precisa dela; **quem executar primeiro constrói, o outro só acrescenta**.
- A parte "resgatar todas as coleções" da mesma Melhoria fica para a F2.

## 6. Lotes

| Lote | Entrega | Arquivos principais | Verificação |
|---|---|---|---|
| **B-001** Abertura | três faixas, botão fixo, guarda de clique duplo, ✕ | `OpeningOverlay.jsx`, `opening.css` | posição do botão idêntica nos três estados a 1440 e 390 px; teclado; movimento reduzido; Guia (`loja.opening*`) |
| **B-002** Loja | `count` na API, seletor, vitrines, motivos de esgotado, ordem do seletor | `services.py`, `views.py`, `Shop.jsx`, CSS, Manual, Guia | testes de `count` (limite, saldo, tudo ou nada); contraste; capturas; `ui_checks` e `guide_shots` |
| **B-003** Mãos extras | base das Melhorias, `open_all`, "Abrir todos", Bancada, nota de patch | `engine/dota86`, `api/game` (migração), `web` | compra, requisito, posse; conta nova sem o botão |

**Riscos**
- Há trabalho **sem commit** de outra frente (MMR: `economy.py`, `strength.py`, SPEC-019). B-003 mexe em `economy.py` e cria
  migração: combinar a ordem antes.
- Outra conversa conduz o PLAN-026 / DESIGN-027 (batalha). Não toca na Loja; o ponto comum é a base das Melhorias.
- A bíblia visual precisa de uma revisão (seletor de quantidade, vitrine de produto, barra de ação da abertura).

## 7. Critérios de aceite
- **L1** Comprar de 1 a 8 respeita saldo e limite; falha não cobra nada.
- **L2** O botão principal não muda de posição nem de tamanho entre Pular, Próximo baú e Continuar.
- **L3** Dois cliques rápidos nunca avançam dois estados.
- **L4** Sem `open_all` os baús abrem um por vez; com ela, "Abrir todos" funciona.
- **L5** Todo botão indisponível diz o motivo; chances e preço visíveis antes da compra.
- **L6** Contraste ≥ 4,5:1, alvos ≥ 40 px, foco e leitor de tela.
- **L7** (humano) O dono diz se a loja ficou clara e atraente e se a abertura tem bom ritmo.

## 8. Perguntas (a recomendada vem marcada)
- **Q1** Limites de hoje (5 gratuito, 8 DOTA86+), com 6 a 8 travados para o gratuito? **(recomendado)** Ou 8 para todos
  (muda a economia e exige simulação).
- **Q2** Três vitrines empilhadas? **(recomendado)** Ou abas Baús · Temáticos · Avulso.
- **Q3** "Abrir todos" como a Melhoria `open_all`, retirando o "Pular tudo" grátis no mesmo lote? **(recomendado)** Ou
  grátis para todos.
- **Q4** Confirmar só a partir de 2 baús (e temático e avulso)? **(recomendado)** Ou nunca confirmar baú comum.
- **Q5** Redesenhar os temáticos agora e deixar o Pacote de 3 para a F4? **(recomendado)** Ou fazer a F4 junto.
- **Q6** Atalhos "falta no seu deck" no avulso? **(recomendado)**
- **Q7** Construir a base das Melhorias no B-003? **(recomendado)** Ou esperar a F2.
- **Q8** Nível de aprovação: por plano, **por lote (recomendado)** ou por etapa.
