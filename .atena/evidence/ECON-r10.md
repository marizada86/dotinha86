# Economia — simulação r10: Patrocínio, Coringa e Girar (candidatas)

PLAN-DOTA86-019 B-004 (S-011 e S-012), SPEC-DOTA86-016, 2026-12-01. **Só simulação: nada disto está no jogo.** Os três cenários
vivem em `tools/economy_sim.py` atrás de opções (`--patro`, `--joker`, `--spin`) e usam geradores próprios, então a sequência
principal (baús, vitórias, uso) é a mesma com o cenário ligado ou desligado. A base de comparação é o **ECON-r9**: sorte acumulada
40/150 e prêmios de coleção (tabela 7/2 a 53/13) ligados. Dados brutos em `.atena/generated/econ-r10/` (fora do git).
Mesma seed (86), 100 jogadores por perfil, 180 dias. As frases "do cartinha" abaixo são só a origem da ideia; os números são do Dota86.

## O que cada cenário simula

- **Patrocínio** (a "janela" do cartinha): 4 patrocínios por dia (00, 08, 14 e 20 h) e 1 atrasado guardado. Quem joga muito
  resgata 3 vezes ao dia e leva os 4; o casual resgata 1 vez e leva 2. Cada patrocínio paga Pontos pelo **valor da coleção**
  (soma do valor de desmontar de cada carta, D4) em faixas fixas e decrescentes (sem mediana de jogadores), igual para gratuito e
  VIP. Tabela-base do simulador: 2 Pontos fixos + 2,5% de 0–400, 1,25% de 400–1.200, 0,5% de 1.200–3.000 e 0,15% acima; a escala
  (`--patro`) multiplica tudo. Os valores da coleção no simulador ficam em ~5.000 (dia 30) a ~8.000 (dia 90).
- **Coringa**: junto de cada carta de baú pode vir uma Coringa Comum (0,9%) ou Rara (0,3%), sem tirar o lugar de nenhuma; ela vale
  **uma das duas cópias** numa fusão da mesma raridade (`--joker` multiplica as chances).
- **Girar**: 3 sobras da mesma raridade e do mesmo tipo (Comum ou Rara) viram 1 carta sorteada do mesmo tipo, 1 raridade acima, por
  um custo igual ao da fusão para essa raridade (`--spin` multiplica o custo). O que não gira continua sendo desmontado.

## Resultado

| Cenário | E2 (dias) | E3 | E5 (ganho) | E6 gratuito / VIP | Pontos extras até o dia 90 (ativo / VIP / casual) | Passa E2–E6? |
|---|---|---|---|---|---|---|
| **ECON-r9 (base)** | 49,0 | 1,531 | +0,051 | −12,2% / −3,1% | — | sim |
| Patrocínio **×0,13** | **46,5** | 1,500 | +0,057 | −14,0% / 0% | **8,8% / 6,2% / 8,1%** dos Pontos de partidas | **sim** |
| Patrocínio ×0,27 | 44,0 | **1,419** | +0,045 | −19,3% / 0% | 18,5% / 12,8% / 16,9% | não (E5; E3 e E6 no limite) |
| Coringa ×1 (0,9% e 0,3%) | 47,0 | 1,492 | +0,053 | −17,0% / +1,6% | ~61 coringas por ativo (todas usadas), 101 VIP, 33 casual | **sim** |
| Coringa ×3 | 44,0 | 1,544 | +0,043 | −18,2% / −1,8% | ~183 por ativo | não (E5) |
| Girar ×1 (custo da fusão) | 47,5 | **1,583** | +0,044 | −14,7% / −6,7% | ~459 giros por ativo | não (E5; E3 perto do teto de 1,6) |
| Girar ×0,5 (metade do custo) | 47,0 | 1,541 | +0,043 | −21,3% / −1,6% | ~459 giros por ativo | não (E5) |

Perfil casual (5 partidas/dia): a mediana de dias até o 1º deck foi 90 na base e entre 80 e 90 nos cenários (Patrocínio ×0,27: 82;
Coringa ×3: 80,5). E4 (Pontos parados) ficou estável em todos.

## Leitura do E5: o critério mede ruído (achado do estudo de 24 seeds)

O E5 oscilou de +0,043 a +0,057 entre os cenários, **sem relação com o que o cenário faz** (o Girar e o Coringa quase não mexem no
dia 7). Medi o E5 em **24 seeds seguidas** (86 a 109, 100 jogadores, 14 dias) em três configurações do jogo:

| Configuração | Ganho médio da Forja no dia 7 | Desvio por seed | Seeds com ganho ≥ +0,05 | Média de 3 seeds: mínimo–máximo |
|---|---|---|---|---|
| Antes do plano (sem garantia e sem prêmios; = ECON-r7) | **+0,047** | 0,009 | 9/24 | — |
| Com a sorte acumulada (= ECON-r8) | **+0,049** | 0,009 | 13/24 | — |
| Com sorte acumulada e prêmios (= ECON-r9, o jogo hoje) | **+0,048** | 0,005 | 11/24 | 0,042–0,053 |

Conclusões: (1) o efeito real da Forja é de **cerca de +4,8 pontos percentuais**, ligeiramente **abaixo** do piso de +0,05, desde
antes deste plano; (2) a sorte acumulada e os prêmios **não mexem** no E5 (a diferença entre as três linhas é menor que o ruído);
(3) as seeds 86–88, usadas no critério, calham de ser favoráveis (+0,050 a +0,052 hoje; a média de todas as 24 é +0,048), por isso o E5 "passava"; com outras três
seeds seguidas a média cai a +0,042. **Passar ou falhar no E5 hoje é, na prática, sorte da seed.** Mudar o critério é decisão do
dono; as opções estão nas recomendações. Esta rodada **não mudou o E5**.

## Recomendações por candidata (S-012)

1. **Patrocínio — seguir, em escala pequena.** A escala **0,13** passa em E2–E6, encurta o E2 em ~2,5 dias, mantém o E3 em 1,50 e
   paga ~9% dos Pontos de partidas (≈ 18 Pontos por dia para quem resgata os 4; ≈ 5 por patrocínio com uma coleção de ~6.000
   pontos, ≈ 1 com a coleção inicial). A escala 0,27 (~18%) deixa o E3 e o E6 no limite e **não é recomendada**. Pontos para
   todos, **sem multiplicador VIP** (o D6 já dizia "VIP igual"); patrocinadores **fictícios**. É mudança de economia com tela nova
   (Início), então entra como **plano próprio depois do playtest M1.4**.
2. **Coringa — seguir, nas chances do cartinha (×1).** Passa em E2–E6 e encurta o E2 em ~2 dias; ×3 já falha. É conveniência: a
   fusão deixa de exigir duas cópias idênticas em ~1 de cada 3 dias de jogo ativo. Pede um tipo de carta novo (UI, migração,
   Manual), então também depois do M1.4. Dúvida de design para o dono: o Coringa vale para **qualquer carta do mesmo tipo** ou só
   para a mesma carta? O simulador assumiu qualquer carta da mesma raridade.
3. **Girar — não adotar agora.** Há de fato sobra acumulada: um jogador ativo desmonta ~2.700 cartas em 180 dias e giraria ~459
   vezes, mas o ganho é de ~1,5 dia no E2 e ele empurra o **E3 para 1,58** (o VIP acumula mais sobras). O desmontar já é o
   escoadouro. Reavaliar se o playtest mostrar acúmulo de cartas paradas.
4. **E5 — decidir uma regra mais robusta** (decisão do dono). Opções: **(a, recomendada)** média de **12 seeds** com piso de
   **+0,04** (o efeito real é +0,048, desvio da média ~0,003); (b) manter 3 seeds e baixar o piso para +0,04; (c) manter como está
   e aceitar que ele passa ou falha ao acaso.

## Para reproduzir

```powershell
python -B tools/economy_sim.py --patro 0.13 --json patro.json     # idem --joker 1, --spin 1
python -B tools/economy_sim.py --e5-study 24                      # ruído do E5 (aceita --pity off --no-sets)
```
