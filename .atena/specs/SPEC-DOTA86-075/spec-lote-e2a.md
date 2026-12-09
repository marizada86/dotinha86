# SPEC-DOTA86-075 · Lote E2-a: ancient (2 torres) e pressão em várias trilhas

Plano: `PLAN-DOTA86-075-ancient-e-multitrilha-r1.md` (D1 a D8 aprovadas). Liberação: "Libera o lote E2-a" (2026-12-08).
Tudo atrás de `COMBAT_V2`; números provisórios, sem calibrar. O high-ground do ancient e o tiro das torres são do E2-b.

| # | Regra | Como se confere |
|---|---|---|
| A1 | Duas torres do ancient por lado, 6 de vida cada, compartilhadas pelas três trilhas (`A1`, `A2`, nessa ordem) | teste |
| A2 | Depois da T3 e da barraca de uma trilha, o dano segue para as torres do ancient e só depois para o trono. O trono exige as duas caídas | teste |
| A3 | M1: o dano no ancient (torres e trono) pelo push é multiplicado por n/3, n = barracas inimigas caídas | teste |
| A4 | M2: com alguma barraca inimiga caída e outra de pé, o push grande (vantagem ≥ 3 ou ace) vai sempre a uma trilha com barraca de pé, a de menos vida. O sorteio de 50% sai | teste |
| A5 | M3: as três barracas caídas: o push vai a qualquer trilha, com o +25% que já existia | teste |
| A6 | M4: super creeps (1 ou 2 barracas) batem nas torres do ancient, e só no trono depois que as duas caírem; só se o atacante não tem menos vivos. Mega creeps batem sem condição. A onda não leva o n/3 (já cresce com as trilhas abertas) | teste |
| A7 | Replay: `structures.ancient`, `hp[lado].ancient`, estruturas `A1`/`A2` em `fell` (sem trilha), `swap_sides` troca os lados; replay antigo abre | teste |
| A8 | `bar` e a barra de estruturas incluem as torres do ancient | teste |
| A9 | Toda partida termina com o trono derrubado; chave desligada: nada muda | teste e medição |

Fora do lote: high-ground, tiro das torres, mega tirando o high-ground (E2-b); telas (E2-c).
