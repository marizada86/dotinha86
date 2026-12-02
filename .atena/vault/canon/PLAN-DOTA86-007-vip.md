# PLAN-DOTA86-007 — VIP: o jogo voltado para o assinante

Status: **APROVADO r1** (2026-11-30: Q1–Q6 aprovadas pelo dono conforme as recomendações: 1,5×, só progressão, alavancas calibradas pelo simulador, nome VIP, 3 dias de cortesia, calibração junto com o catálogo).
Emenda: PLAN-DOTA86-023 (2026-12-02): DOTA86+ a 5 Marizetes por mês; pacotes de 1, 3 e 6 meses sem desconto; sem pacote de 12 meses. Preços e descontos citados abaixo (10, 27, 51, 96; 10/15/20%) estão SUPERADOS.
Emenda: PLAN-DOTA86-024 (2026-12-02, Q20): além do DOTA86+, passam a existir **Melhorias de conveniência** compráveis com Marizetes ou jogando; a regra "única forma de pay-to-win" passa a ser "**DOTA86+ (progressão) e Melhorias de conveniência (sem poder)**".
Pedido: "quero refazer a lógica para que o usuário vip tenha 0,5 de vantagem sobre o não vip. O vip será barato e a única
forma de 'pay to win', então vou influenciar isso. o VIP será 10 Marizetes por mes. Elabore um plano com suas
recomendações para voltar o jogo para o VIP, não para o free."

## 1. O que muda em relação ao que foi aprovado

| Decisão atual | Passa a ser |
|---|---|
| PLAN-001 §6: assinatura sem vantagem de combate nem de preço | **VIP é a única forma de pay-to-win**, com vantagem de 0,5 |
| PLAN-003 §3.4 e critério **E3**: assinante no máximo 20% mais rápido | **E3 novo**: VIP progride ~1,5× o gratuito (§2) |
| PLAN-004: DOTA86+ por 10 Marizetes a cada 30 dias | Mantém o preço (**10 Marizetes por mês**); o produto vira o VIP |
| PLAN-005 (Forja): mesmo limite para todos | VIP com mais forjas (§3) |
| PLAN-003 §4.4: Marizetes nunca compram Pontos, Fragmentos ou cartas | **Mantém**: o VIP compra *ritmo*, não itens avulsos |

Continua valendo: Marizetes vêm de doações; o VIP é o único produto que mexe no jogo.

## 2. O que é "0,5 de vantagem" (recomendação)

**Recomendado: o VIP progride 1,5× mais rápido que o gratuito.** Tudo o que se ganha jogando rende +50%, e os limites
diários sobem na mesma proporção. Na prática, o gratuito ativo chega ao 1º deck a 100% em ~45 dias (ECON-r3) e o VIP em
~30 dias.

Alternativas (para o dono escolher):
- (b) **VIP em metade do tempo** (2× mais rápido: ~23 dias). Vantagem mais forte; o gratuito sente mais a diferença.
- (c) **Vantagem de combate direta** (+X% de PW nas partidas). **Não recomendado**: a partida deixa de ser legível ("perdi
  porque ele paga"), quebra o matchmaking por poder do M2 e afeta o PvE de forma invisível.

Por que pela progressão: o Dota86 compara cartas. Quem tem cartas melhores (raridade, nível, itens) já vence mais; o VIP
chega lá antes. A vantagem fica visível na coleção, não num número escondido na partida.

## 3. Alavancas recomendadas (todas de progressão)

| Alavanca | Gratuito | VIP | Efeito |
|---|---|---|---|
| Recompensa por partida (Pontos, Fragmentos, XP do pro) | ×1,0 | **×1,5** | núcleo dos +50% |
| Partidas com recompensa cheia por dia | 10 | **15** | o VIP pode jogar mais sem perder rendimento |
| Baús grátis por dia | 1 | **2** (já existe) | coleção |
| Baús comprados por dia (limite) | 5 | **8** | coleção mais rápida |
| Forja por dia | 1 | **2** | itens para batalhar |
| Carta avulsa por dia | 4 | **6** | fechar o deck |
| Treino de XP por pro, por dia | 500 | **750** | nível do pro |
| 1ª vitória no circuito PvE | ×1,0 | **×1,5** | progressão PvE |

O valor exato de cada linha sai do simulador de economia, com a meta do §2: **E3 novo = dias do gratuito ÷ dias do VIP
≈ 1,5 (entre 1,4 e 1,6)**, mantendo **E2 do gratuito entre 30 e 60 dias** (o gratuito continua jogável) e **E4** (sem
inflação de Pontos). Se as primeiras linhas já derem 1,5×, as outras ficam de fora (menos regra para explicar).

## 4. "Voltar o jogo para o VIP"

| Onde | Recomendação |
|---|---|
| Nome | "VIP" no lugar de "DOTA86+" na interface (o PLAN-001 Q6 nunca fechou o nome) |
| Topo da tela | selo VIP; para o gratuito, os limites mostram o valor VIP ao lado ("10/10 · VIP: 15") |
| Lojas e Forja | cada limite atingido oferece "com VIP: +N hoje" |
| Fim de partida | "com VIP: +50% desta recompensa" (mostra o que deixou de ganhar) |
| Início | quadro comparando gratuito × VIP |
| Jogador novo | **3 dias de VIP de cortesia** ao fechar o Circuito Amador (sente a diferença e decide) |
| Cosmético | moldura de carta e selo VIP (sem efeito no jogo) |
| PvE | etapas e recompensas iguais; o VIP só avança mais rápido |
| PvP (M2) | matchmaking por poder efetivo continua: o VIP sobe no ranking mais rápido porque fica forte antes, mas enfrenta oponentes de poder parecido |

## 5. Como implementar

1. `economy.py`: cada limite e multiplicador vira `{"free": x, "vip": y}`; um só ponto de verdade.
2. `services.py`: todas as recompensas e limites passam por `p.is_subscriber` (já existe).
3. `economy_sim.py`: perfis gratuito e VIP com as alavancas; critério E3 novo; nova evidência **ECON-r4**.
4. Front: textos da §4; troca de "DOTA86+" para "VIP".
5. Testes: cada alavanca com gratuito × VIP.
6. Passagem para o site: o produto da carteira vira `dota86_vip` (10 Marizetes, 30 dias); só muda o nome.

## 6. Riscos

- **Percepção da comunidade**: pay-to-win explícito pode afastar quem não paga. Mitigação: o gratuito mantém E2 (30–60
  dias), a vantagem é de ritmo e não de combate, e o VIP é barato e vem de doações.
- **Diluição dos baús com o catálogo de 208 cartas** soma com isso: calibrar os dois juntos (ECON-r4).
- **Forja e E3**: a Forja já empurrava o E3 para cima; agora isso vira parte da vantagem, não um problema.

## 7. Perguntas

- **Q1**: "0,5 de vantagem" = VIP progride **1,5×** o gratuito (recomendado), ou 2× (metade do tempo)?
- **Q2**: Vantagem só de progressão, sem bônus de combate (recomendado)?
- **Q3**: Alavancas da §3, calibradas pelo simulador até E3 ≈ 1,5 com E2 do gratuito em 30–60 dias?
- **Q4**: Trocar o nome "DOTA86+" por "VIP"?
- **Q5**: 3 dias de VIP de cortesia ao fechar o Circuito Amador?
- **Q6**: Ordem: VIP (economia) junto com a expansão do catálogo, numa só rodada de calibração (ECON-r4), antes do
  playtest M1.4?

## 8. Implementação e calibração (2026-11-30)

- `economy.py`: `DAILY_LIMITS` por nível (gratuito × VIP), `VIP_REWARD_MULT` 1,5, `VIP_FIRST_CLEAR_MULT` 1,5,
  `VIP_TRIAL_DAYS` 3; helpers `limits(vip)` e `reward_mult(vip)`. Produto da carteira: `dota86_vip` (10 Marizetes, 30 dias).
- API: todas as recompensas e limites pelo nível; `vip_would_get` no fim da partida do gratuito; cortesia de 3 dias
  ao fechar o Amador (`Player.vip_trial_used`, migração 0006); `GET /api/me` com `vip` e `vip_offer`.
- Front: "VIP e Marizetes" (quadro gratuito × VIP), selo/botão "Seja VIP: +50%" no topo, limites com "· VIP: N",
  "com VIP esta partida rendia…" e aviso da cortesia no replay.
- Calibração ([ECON-r4](../../evidence/ECON-r4.md), junto com o catálogo beta): baú passa de 5 para **7 cartas**
  (diluição do catálogo de 208 cartas); VIP com 8 baús comprados, 2 grátis, 2 forjas, **5** cartas avulsas (6 deixava o
  VIP rápido demais), 15 partidas cheias, 750 XP de treino. **E3 = 1,55 / 1,56 / 1,50** (três seeds; alvo 1,4–1,6);
  E2 gratuito 52 dias; E4 estável.
- **E5 falha** (ganho da Forja no dia 7: +6,6 p.p.; alvo +8): com 7 cartas por baú o gratuito já tem mais itens
  utilizáveis sem forjar (62% → 69% com a Forja, contra 57% → 65% antes). Decisão do dono (2026-11-30): E5 passa a ser "itens utilizáveis no dia 7 com a Forja ≥ 65% e ganho ≥ +5 p.p."; baú com 7 cartas aprovado.
- Testes: API 64 (5 do VIP), motor 64.
