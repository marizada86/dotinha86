# SPEC-DOTA86-007 — M1.4: playtest interno

Status: **DRAFT r2** (2026-12-01; r2: PT1 → PT1′ e PT1′b, PLAN-DOTA86-013 aprovado: o 1º objetivo passou a ser o deck
completo e o Amador ficou depois dele. r1 2026-11-30), escrita conforme a recomendação aprovada; o roteiro roda quando a integração local
com o central passar (SPEC-DOTA86-006). Critério de saída do M1 (PLAN-DOTA86-001 §7): **jogador novo monta o time e
vence o 1º circuito em menos de 15 minutos**; desde a r2 lido como PT1′ e PT1′b (§4), porque o caminho do
colecionador vem antes do circuito.

## 1. Participantes e ambiente

- 3 a 5 pessoas do Marizverso, pelo menos 2 que **nunca viram o Dota86** (o dono conta como jogador experiente).
- Site local (Docker Compose) com conta Marizverso ligada (`--profile central`) e o central local; sem VPS.
- Navegador no computador; uma rodada extra no celular (o layout tem modo estreito).
- Cada pessoa joga sozinha; o observador **não ajuda**, só anota (quando travar mais de 2 min, ajuda e marca).

## 2. Roteiro (tarefas, nesta ordem, sem explicar o jogo antes)

| # | Tarefa | Medida | Meta |
|---|---|---|---|
| T1 | Entrar com a conta Marizverso | tempo até o Início | < 1 min |
| T2 | Abrir os 5 baús iniciais e ver as cartas | — | — |
| T3 | Completar o deck seguindo as dicas do colecionador e salvar | tempo; dicas seguidas; usou "Preencher com a coleção"? | **T1–T3 < 15 min** |
| T4 | Jogar o Circuito Amador até vencer a etapa 5 | tempo total e nº de partidas; pulou o replay? | **T1–T4 < 25 min** |
| T5 | Abrir o baú grátis e os baús do circuito | entendeu o que ganhou? | — |
| T6 | Forjar 1 item e reparar 1 item | achou sozinho? | < 3 min |
| T7 | Tentar a etapa 6 (Regional) | ganhou? entendeu por que perdeu? | — |
| T8 | Comprar DOTA86+ com Marizetes (de doação/teste) | completou? confiou no fluxo? | < 2 min |

## 3. Registro

Por pessoa, em `.atena/evidence/PLAYTEST-M14-<data>.md`: tempos de T1–T8; nº de partidas no Amador; travamentos
(onde, quanto tempo, o que a pessoa disse); erros na tela; 3 perguntas ao fim:
1. "O que decide quem ganha uma partida?" (legibilidade do trunfo em 3 fases)
2. "O que você faria amanhã no jogo?" (gancho: baús, Forja, Regional, coleção)
3. "O que mais confundiu?"

Também: o servidor registra cada partida (`Match`) e cada movimento de moeda (`Ledger`), então tempos e partidas
podem ser conferidos depois pelo banco.

## 4. Critérios

| ID | Critério | Meta |
|---|---|---|
| PT1′ | Novato completa o deck pelo caminho do colecionador (pacote + dicas do guia) | < 15 min, em todos os novatos |
| PT1′b | Novato vence o Amador (T1–T4), contando desde a entrada | < 25 min, em todos os novatos |
| PT2 | Do deck completo ao deck salvo (fim da T3) | < 3 min |
| PT3 | Novato explica em uma frase o que decide a partida | ≥ 2 de 3 novatos |
| PT4 | Nenhum erro bloqueante (tela quebrada, erro 500, compra presa) | 0 |
| PT5 | Visual conferido no navegador (computador e celular) | sem quebra de layout |

## 5. Depois

Achados viram ajustes (texto, tela, balanceamento) com nova evidência; o M1 fecha quando PT1′, PT1′b e PT2–PT5 passarem.
Pontos de observação herdados: vantagem do assinante com a Forja (E3 0,17–0,22) e repetição de Push cedo nos bots.
