# SPEC-DOTA86-075 · Lote E: barracas, super creeps e mega creeps

Plano: PLAN-DOTA86-075 r4, §4.2, §4.3 e §7 (D10). Liberação: "Libera o lote E" (2026-12-08). Tudo atrás de
`COMBAT_V2`; números de partida, sem calibração.

## O que vale

| # | Regra | Como se confere |
|---|---|---|
| E1 | Uma barraca por trilha e por lado, com 5 de vida, entre a T3 e o trono | teste |
| E2 | O trono só leva golpe de herói pela trilha cujas três torres e barraca caíram | teste |
| E3 | Barraca caída em 1 ou 2 trilhas: super creeps. Do late em diante, a cada confronto em que o atacante não tem menos vivos, a onda tira 0,2 do trono por trilha | teste |
| E4 | As três caídas: mega creeps. A onda tira 0,8 por confronto, sem condição, e o push ganha 25% | teste |
| E5 | No super-late a onda é 50% mais forte | teste |
| E6 | Quem perdeu a barraca enfrenta super creeps naquela trilha: 23/22 de ouro e 25/22 de XP por creep, sem crescer | teste |
| E7 | Ouro da barraca: 225 para cada herói do time, mais 100 para quem bate | teste |
| E8 | Replay, log, minimapa, frase do confronto e resumo mostram barraca, onda, super e mega creeps | teste e tela |
| E9 | Toda partida termina com o trono derrubado | teste e medição |
| E10 | Chave desligada não muda nada; replay antigo abre | comparação com o commit anterior |

## Escolhas onde o plano não fixava

- **Ouro da barraca:** a tabela do plano diz "100 / 225". Lido pelas referências da mesma linha: 225 é de cada herói e
  100 é o extra do último golpe (quem bate recebe 325).
- A barraca é uma estrutura como as torres: pode cair no mid. O trono no mid continua exigindo o time inimigo morto.
- Com duas barracas caídas, a onda soma 0,4.
- A onda só existe quando há confronto; com um time inteiro morto, o relógio anda sem onda.
- Se os dois lados têm onda no mesmo confronto, bate primeiro quem tem mais vivos (empate: sorteio).
- Depois do early, a trilha dos creeps segue a prioridade do farm: 1º farmador na rota segura do time, 2º no meio,
  3º na rota difícil.
- O bônus de torre da tática e a XP não contam para barraca. A onda não entra no dano em torres de ninguém.
- A barra de vantagem passa a incluir a vida das barracas.

## Fora

Vantagem entre heróis (F), mecânicas de item (G, H), Manual e Guia (I), chance de vitória considerando barracas (J),
calibração de vida e dano, publicação.

## Adendo (2026-12-08): high-ground na barraca, pedido do dono

Quem defende a barraca de uma trilha luta no high-ground naquela trilha. Valores provisórios, sem calibrar.

| # | Regra | Como se confere |
|---|---|---|
| E11 | Dano na barraca com defensor vivo (ataque sem "ace") sai multiplicado por `BARRACKS_HG_DAMAGE` (0,75). Todos os defensores mortos: dano cheio | teste |
| E12 | Na luta da trilha cuja barraca está de pé e com as torres caídas, o poder de quem defende pesa `BARRACKS_HG_FIGHT` (1,15) | teste |
| E13 | Torres, trono e ondas de creeps não mudam. Chave desligada: nada muda | teste |
| E14 | **Não feito:** minimapa, log e frase do confronto ainda não dizem "high-ground" (o formato do replay não mudou) | pendente |
