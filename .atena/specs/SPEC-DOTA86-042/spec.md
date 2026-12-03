---
id: SPEC-DOTA86-042
title: B-011 · Loja: bônus do baú e Pacote de 3 cartas
status: APPROVED (baú comum com seis cartas e 20% de chance da sétima)
base: PLAN-DOTA86-032 §2.7 e §5 (B-011), PLAN-DOTA86-024 §1.6 e Q10, PLAN-DOTA86-028, ECON-r5, ECON-r16
---

# B-011 · Loja

## 1. Hoje (código em 17f650d)
| Vitrine | Cartas | Preço | Por carta | Limite |
|---|---|---|---|---|
| Baú | 7 | 60 Pontos | 8,6 | por dia; grátis à parte |
| Baús temáticos (Pros, Heróis, Itens, Posição) | 5 | 80 Pontos | 16 | no mesmo limite dos baús |
| Pacote avulso (1 Comum escolhida) | 1 | 30 Pontos | 30 | 2 por janela de 8 h (3 no DOTA86+) |

Chances: Comum 70 · Rara 22 · Épica 7 · Lendária 1; itens 90 / 8,5 / 1,3 / 0,2; sorte acumulada ligada (nunca em item).

## 2. O que o PLAN-024 pediu, e o que mudou desde então
| Pedido | Situação |
|---|---|
| Baú 7 cartas, 60, com bônus | o baú existe; falta o bônus |
| Pacote de 3 cartas de um tema, 48, **no lugar** dos temáticos | os temáticos viraram vitrine própria (PLAN-028) |
| Carta avulsa a 40 | hoje 30, com limite por janela (ECON-r13 e r16) |
| Pacote rasgando na abertura | a abertura foi redesenhada; falta o rasgo (arte) |
| Chances visíveis | já há na Loja (não reconferido nesta revisão) |

## 3. Proposta
**3.1 Bônus do baú** (uma rolagem por baú comum, chances na tela):
- ~10%: uma **8ª carta** Rara ou melhor, nunca item;
- ~8%: um punhado de Fragmentos (valor a simular);
- nunca Pontos. Vale também no grátis? Ver D3.

**3.2 Pacote de 3 cartas:** 48 Pontos, um tema (os mesmos quatro). Mesmo preço por carta do temático (16).

**3.3 Fora:** preços do baú e do avulso, limites, chances, sorte acumulada, Marizetes (nunca compram carta nem Pontos).

## 4. Pontos de atenção
- **Baús são aleatórios e há pessoas jogando.** O bônus acrescenta mais sorte. Não há venda direta em dinheiro (Pontos só
  se ganham jogando), mas a revisão jurídica já pendente (G1/G2) deveria olhar isso junto.
- O bônus aumenta cartas e Fragmentos que entram: o gratuito completa o deck mais cedo e o excedente de Fragmentos, que
  já é alto no DOTA86+, cresce (PLAN-024 §1.6 pedia o sumidouro antes dos Fragmentos extras; não conferido se bastou).
- Dois produtos temáticos (5 e 3 cartas) competem; com o avulso, são quatro tamanhos de compra.

## 5. Simulação antes de construir
`tools/economy_sim.py` (regra do E5: 12 sementes): E2 a E9a com bônus de 8%, 10% e 12% e com o Pacote ao lado e no lugar
dos temáticos. Se algum critério falhar, voltar ao dono antes de construir.

## 6. Construção (depois da simulação e de liberação)
Motor (`chests`, `economy`), API (`/api/shop/chest`, sem migração prevista), Loja e abertura, Manual, Guia, nota de patch.
**Aceite:** E2–E9a passam; chances visíveis; o bônus é decidido no servidor e registrado no `Ledger`; telas a 1440 e 390.

A [rodada local e os resultados](../../evidence/CONCLUSAO-r3.md#simulação-do-bônus) testam apenas a oitava carta no baú comum, incluindo o gratuito. O pacote temático e Fragmentos extras permanecem para outra avaliação.

**Decisão de 03/12/2026:** aprovada chance de 10% por baú comum gratuito ou comprado. A oitava carta segue a distribuição das raridades Rara, Épica e Lendária condicionada, sem itens. A carta bônus não entra na sorte acumulada. Pacote inicial, baús temáticos e baús de recompensa da Carreira permanecem com suas regras atuais.

**Revisão do dono em 03/12/2026:** baú comum gratuito ou comprado passa a dar seis cartas garantidas e 20% de chance de uma sétima. A carta extra conserva as regras de raridade e sorte acumulada acima. Pacote inicial e recompensa de baú da Carreira continuam com sete cartas. Os baús temáticos continuam com cinco.

**Simulação da revisão (03/12/2026):** 6 + 20% a 60 Pontos reprova o E2 (62,5 a 63,5 dias; alvo até 60). **Decisão do dono:** manter 6 + 20% e ampliar a meta do E2 para 30–65 dias, sem balancear agora. Aceito localmente ([evidência](../../evidence/CONCLUSAO-r3.md#revisão-do-baú-seis-cartas-e-20-de-chance-da-sétima)).

## 7. Decisões do dono
| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| D1 | Pacote de 3 | **substitui** o temático de 5 (como o PLAN-024) | vender os dois; não fazer o Pacote |
| D2 | Ordem | **só o bônus primeiro**; o Pacote depois, se ainda fizer falta | os dois juntos |
| D3 | Bônus no baú grátis | **sim** | só nos pagos |
| D4 | Fragmentos no bônus | **só a 8ª carta** até medir o excedente | os dois |
| D5 | Quando simular | quando o dono mandar (a medição está adiada) | agora |

D1 só vale se D2 mandar fazer o Pacote.
