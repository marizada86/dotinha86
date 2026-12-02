# Economia: r12 · preço do reparo 5 → 4 aplicado e o Treino simulado (E1c)

PLAN-DOTA86-022, 2026-12-02. **Decisão do dono ("Sim, aplicar"): `REPAIR_FRAGMENTS_PER_POINT` passa de 5 para 4** em
`engine/dota86/economy.py` (comentário com a origem). Não foram mexidos: a Forja (sem banco de cargas e sem 2 por dia, como recomendado no
[ECON-r11](ECON-r11.md)) e a regra do E5 (segue pendente de decisão). Dados: [ECON-r12.json](ECON-r12.json). Mesma seed (86), 100 jogadores, 180 dias.

## O que mudou no código
| Item | Mudança |
|---|---|
| `engine/dota86/economy.py` | `REPAIR_FRAGMENTS_PER_POINT = 4` (era 5), com a justificativa |
| `tests/fixtures/manual_numbers.json` | regenerado por `tools/manual_fixture.py` (só `repair_fragments_per_point` mudou); o Manual, o botão de reparo e a Oficina leem o número do servidor, nada de texto fixo |
| `.atena/vault/canon/PLAN-DOTA86-017-durabilidade-aleatoria.md` | linha do reparo com a nota "× 4 desde 2026-12-02" |
| `tools/economy_sim.py` | opção `--train` (e `--train-reserve`): o que sobra de Fragmentos vira Treino dos 5 pros do deck, o de menos XP primeiro, respeitando o limite diário por pro e o teto de nível da carta (20 − 5 por degrau); os pros também ganham o XP de partida |

## E1c · O Treino absorve a sobra de Fragmentos?

Com o Treino ligado no simulador (reserva de 200 Fragmentos para o reparo do dia seguinte), o preço do reparo em 5, 4 e 3:

| Reparo por ponto | E2 | E3 | E4 | E5 (3 seeds) | E6 | Reparo por partida (gratuito / VIP / casual) | Treino (Fragmentos, gratuito ativo) | Fragmentos parados nos dias 30/60/90 (gratuito ativo) |
|---|---|---|---|---|---|---|---|---|
| 5 (antes) | 49,0 | 1,531 | passa | +0,052 | passa | 32,5 / 21,3 / 30,8 | 4.099 | 153 / 640 / 709 |
| **4 (aplicado)** | 50,0 | 1,515 | passa | +0,056 | passa | **29,4 / 17,6 / 29,9** | 4.333 | 255 / 923 / **2.292** |
| 3 | 49,0 | 1,531 | passa | +0,050 (arredondado; cai no limite e o critério acusa falha) | passa | 23,1 / 13,2 / 24,7 | 4.572 | 361 / 1.537 / **5.530** |
| 4 + Forja de reparo | 50,0 | 1,515 | passa | +0,043 (ruído) | passa | 29,2 / 16,0 / 29,1 | 4.364 | 348 / 975 / 2.453 |

- **A 4, E2 a E6 passam com o Treino ligado.** E2 e E3 ficam como estavam (50 contra 49 dias é a resolução de 1 dia da mediana).
- O Treino absorve só **~4,3 mil Fragmentos em 180 dias** (os pros já sobem de nível pelo XP das partidas e esbarram no teto da raridade da carta). Por isso a sobra **existe**:
  a 4, o gratuito ativo termina o dia 90 com ~2,3 mil Fragmentos parados (hoje, a 5, ~700); a 3 seriam ~5,5 mil. Cresce devagar (~1,4 mil por 30 dias a 4).
- O alívio no reparo, com o Treino disputando Fragmentos, é de **10% (gratuito), 17% (VIP) e 3% (casual)** por partida na comparação 5 → 4.

**Achado que já existia e o preço não causa**: o **VIP acumula Fragmentos de forma enorme em qualquer preço**: 26,7 mil parados no dia 90 a 5 (com Treino) e 29,4 mil a 4. A renda 1,5× e
os limites maiores do VIP não têm sumidouro. Não é efeito desta mudança (já aparecia no ECON-r7: ~26,8 mil), mas vale um plano de sumidouro de Fragmentos.

## Conferências
- `python -B -m unittest discover -s tests`: motor **159 OK**. API: **261 OK** (preço dinâmico nos testes). `test:manual` (152 números do motor), `test:guide`, `test:cards` OK.
- `tools/pve_sim.py` com o preço 4: **P1–P4 passam** (jogador novo fecha o Amador em 5 partidas, P90 6; recompensas únicas = 6,5% dos Pontos de 90 dias).
- E5 em 12 seeds com o preço 4: média **+0,048** (mín. 0,036, máx. 0,058; 6 de 12 seeds ≥ 0,05), igual à base: o preço do reparo não mexe no E5.
- Regressão do simulador: o preço 4 sem Treino reproduz o `L_price4` do ECON-r11 (E2 49,0; E3 1,531; reparo 31,7 / 17,7 / 33,9).

## Pendências e riscos
1. **Regra do E5** (média de 12 seeds, piso +0,04, recomendada): segue sem decisão; com a regra de hoje o E5 oscila em qualquer cenário.
2. **Fragmentos parados** crescem a 4 (2,3 mil no dia 90 do gratuito ativo). Se virar problema na prática, o caminho é um sumidouro novo (para o VIP, urgente; para o gratuito, depois), não voltar ao preço 5.
3. O simulador repara só o que quebra e usa uma política de Treino simples; o jogador real (com "Reparar tudo") repara antes e escolhe o que treinar.
4. Nada foi publicado nem commitado. Para ir ao dota86-dev, o pacote precisa ser refeito (muda `economy.py`).
