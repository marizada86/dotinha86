# PLAN-DOTA86-075 · Lote E (barracas) · evidência (2026-12-08)

Spec: `.atena/specs/SPEC-DOTA86-075/spec-lote-e.md`. Liberação: "Libera o lote E". Sem commit, push ou publicação.
Playtest do dono: pendente.

## O que mudou (só com `COMBAT_V2` ligada)

- Uma barraca por trilha e por lado (5 de vida), entre a T3 e o trono; o trono exige a barraca da trilha no chão.
- Super creeps batem no trono do late em diante (0,2 por trilha aberta), 50% mais forte no super-late.
- Mega creeps (três barracas): 0,8 por confronto sem condição e +25% de push.
- Quem perde a barraca ganha menos ouro e XP naquela trilha. A derrubada paga 225 por herói e mais 100 a quem bate.
- Minimapa, frase do confronto, avisos, resumo e log mostram barracas e ondas.

## Verificação

| Item | Resultado |
|---|---|
| Motor (`pytest tests`) | 348 passaram, 12 novos |
| API (`manage.py test game`) | 742 testes, OK, 1 pulado |
| Front (`npm run test:*`) e build | todos passaram; `test:battle` confere barraca, aviso e onda |
| Chave desligada | mesma impressão (hash) que o commit anterior |
| Tela, partida de teste do `pt075` | barracas no minimapa, aviso "Super creeps do seu time na rota de cima", ondas de 0,2 e 0,3, resumo "barracas (1)" |
| Tela, não conferida | mega creeps (só em teste) |

## Medição (1.500 partidas do montador com critério, sem calibrar)

| Medida | Antes | Com barracas |
|---|---|---|
| Termina no super-late | 66% | 80% |
| Termina no late | 33% | 20% |
| Mediana (minutos) | 43,2 | 45,4 |
| Máximo (minutos) | 56,4 | 60,8 |
| Alguma barraca caiu | não existia | 100% |
| Os dois lados perderam barraca | não existia | 11% |
| A onda deu o golpe final | não existia | 6% |
| Tempo por partida (ms) | 28 | 35 |

## Achado importante: mega creeps quase não existem

Em 4.000 partidas, nenhum lado perdeu as três barracas e só uma vez perdeu duas. Depois da primeira barraca, o motor
manda as vantagens grandes para a trilha já aberta (a de menos vida), e ela leva direto ao trono. A regra dos mega
creeps está testada, mas na prática não aparece. Precisa de decisão do dono.

## Outras notas

- Ouro da barraca: leitura da tabela do plano registrada na spec (225 por herói e mais 100 a quem bate).
- A chance estimada de vitória ainda não considera barracas (lote J).
- O **Copiar bot** do Sandbox segue com o defeito antigo; o dono adiou a correção (2026-12-08).

## Roteiro do seu playtest (uns 10 minutos)

Ambiente: **http://localhost:5195**, usuário `pt075`.
Subir (se estiver parado): `docker compose -p dota86-075 -f docker-compose.yml -f .atena/generated/combate-075.yml up -d`.

1. **Modo playtester → Partida de teste**, lado A no deck salvo, e **Jogar partida de teste**.
2. No minimapa, conferir os losangos entre a T3 e a base.
3. Quando cair uma barraca, ver o aviso de super creeps e, depois, as ondas na frase dos confrontos.
4. No fim, abrir **Torres caídas · barracas** no resumo.

Responder: a barraca é fácil de ver? Os avisos são claros? O ritmo da partida com barracas agrada?

## Adendo (2026-12-08): high-ground na barraca

Regras E11 a E13 da spec (dano 0,75 com defensor vivo; peso 1,15 na luta de quem defende). 6 testes novos; motor: 356 passaram.
Medição, 600 partidas, sem calibrar: mediana 45,4 min nos dois casos; p95 52,0 → 54,2; máximo 65,2 → 71,8;
termina no super-late 86% → 87%. Toda partida terminou com trono derrubado. API e front não foram rodados de novo
(o formato do replay não mudou). Mega creeps: decisão A (manter como está) segue pendente de confirmação do dono.
E14 (aviso de high-ground nas telas) não foi feito.
