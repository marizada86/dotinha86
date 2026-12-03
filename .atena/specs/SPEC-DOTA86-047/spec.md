---
id: SPEC-DOTA86-047
title: Roleta (página nova no menu) com Fragmentos, baús, pacotes temáticos, carta do pool da semana e 1 mês de Dotinha+
status: APPROVED r3 (2026-12-03; aprovação por plano; 1 baú, 2 baús e um pacote de cada tema)
base: PLAN-DOTA86-024 §1.7 e F5 (canon), PLAN-DOTA86-032 §4 e B-012, PLAN-DOTA86-036 (SPEC-046), ECON-r10
papéis consultados (sequencial, mesmo assistente): Atena (plano), Miyazaki (prêmios e ritmo), Indiano (API e dados)
origem: pedido do dono em 2026-12-03; "deve ser uma nova página no menu"; "pode adicionar um baú e 2 baús como recompensa na roleta. o resto está aprovado de acordo com suas recomendações. aprovo por plano"
---

# Roleta

## 1. Hoje
- Não há roleta no jogo. O PLAN-024 §1.7 previa 5 giros por janela de 8 h, 6 no DOTA86+, prêmios com Pontos, baú e carta
  Comum; esta spec substitui essa lista de prêmios e os 6 giros.
- Já existem: janela de 8 h (`singles_window`), baú comum, baús temáticos, `Player.subscriber_until`, `Ledger`.
- O PLAN-032 §4 reservou o lugar da Roleta no grupo **Loja** do menu.

## 2. Aprovado

### 2.1 Página e menu
Página **Roleta** (`#/roleta`) no grupo Loja, entre Loja e Dotinha+, com marca de giros disponíveis. Mostra: roda em
SVG, botão Girar, giros restantes e hora da próxima janela, tabela de chances, pool da semana com o prazo e o último
prêmio. Botão Pular, movimento reduzido, 360, 390 e 1440 px.

### 2.2 Giros
- 5 por janela (00h, 08h, 16h de Brasília); acumula no máximo uma janela (teto 10).
- Só grátis: nem Pontos, nem Fragmentos, nem Marizetes compram giro.
- Iguais para todos: o Dotinha+ não dá giro extra nem multiplica prêmio.
- Abre depois do pacote inicial.

### 2.3 Prêmios (chances por giro; ponto de partida, sem calibração)
| Prêmio | Chance | 15 giros/dia | 5 giros/dia |
|---|---|---|---|
| 1 Fragmento | 59,63% | | |
| 3 Fragmentos | 28% | ~36 Fragmentos/dia no total | ~12/dia |
| 10 Fragmentos | 9,78% | | |
| Pacote de Pro-players | 0,30% | ~1,4 por mês | ~0,5 por mês |
| Pacote de Heróis | 0,30% | ~1,4 por mês | ~0,5 por mês |
| Pacote de Itens | 0,30% | ~1,4 por mês | ~0,5 por mês |
| Pacote de Posição | 0,30% | ~1,4 por mês | ~0,5 por mês |
| Carta do pool da semana | 1,0% | ~1 por semana | ~1,5 por mês |
| 1 baú | 0,30% | ~1,4 por mês | ~0,5 por mês |
| 2 baús | 0,07% | ~1 a cada 3 meses | ~1 a cada 10 meses |
| 1 mês de Dotinha+ | 0,02% | 8,6% de chance no mês | 3,0% no mês |

As chances dos dois baús foram escolhidas pelo assistente (o dono pediu os prêmios, sem números). Baús e pacotes
somam o equivalente a ~18 Pontos/dia no máximo (~9% do que um ativo ganha em partidas, estimado da ECON-r10, o teto do
PLAN-024) e ~6 no casual. Isto não conta as cartas desmontadas dos prêmios.

### 2.4 Regras de cada prêmio
- **Baú**: o baú comum da Loja, com as regras vigentes dele (inclusive a carta extra). Abre na hora. Não gasta o limite
  diário e não mexe na sorte acumulada.
- **Pacotes por tema**: quatro prêmios separados na roda (Pro-players, Heróis, Itens e Posição), cada um o baú
  temático atual daquele tema (5 cartas). No de Posição, a posição (1 a 5) é sorteada. Abrem na hora, com as mesmas
  exceções do baú. Revisão do dono em 2026-12-03 ("coloque um pacote de cada tema, especifico"); substitui a D4.
- **Pool da semana**: 6 cartas (2 pros, 2 heróis, 1 time, 1 item completo), troca segunda 00h, escolhido pela semana,
  com troca manual pelo admin. Raridade da cópia: Rara 85 · Épica 13 · Lendária 2; item sempre Rara (PLAN-024 §1.1).
- **Dotinha+**: 30 dias somados ao que restar. Só para quem fechou o Amador, no máximo 1 a cada 90 dias por conta.
  Fora disso a fatia vira 10 Fragmentos, e a tabela da tela mostra isso.

### 2.5 Dados e API
- Motor: `engine/dota86/wheel.py` (tabela, números, sorteio, janela, pool). Os números ficam nele, não em `economy.py`.
- API: `GET /api/wheel` e `POST /api/wheel/spin`. O servidor sorteia; a animação só mostra o resultado. Linha do
  jogador travada no giro, chave de requisição contra repetição, `Ledger` com `wheel_spin`.
- Migração (0034, depois da 0033): giros, janela, data do último Dotinha+ ganho, troca manual do pool.
- Interruptor `DOTA86_WHEEL_ON`, desligado por padrão: sem menu, e a API responde como inexistente.

## 3. Fora
Pontos e carta Comum avulsa como prêmios; giro pago; "girar tudo" e Motor da roleta (`wheel_multi`); eventos.

## 4. Pontos de atenção
- **Lei 15.211/2025, art. 2º IV e art. 20**: a definição de caixa de recompensa exige pagamento (lido em parte no
  Planalto em 2026-12-03; leitura, não parecer). Giro só grátis e igual para todos fica fora da redação literal.
  Regulamentos não lidos. Levar à revisão jurídica já pendente, junto com o fato de o Dotinha+ hoje dar mais baús
  (conteúdo aleatório) a quem assina.
- **Dotinha+ de graça** vale 5 Marizetes e pode reduzir compra. Com 100 contas no máximo de giros, a média esperada
  é de ~9 meses dados por mês.
- **Fragmentos**: o excedente do assinante já era alto (ECON-r12); não foi medido de novo depois das Melhorias.
- **Medição** (D7): construir desligada; medir antes de ligar, quando o dono mandar. Substitui o "simulação primeiro" do
  PLAN-024 F5 e a ordem sugerida na SPEC-046.
- **Árvore suja**: há mudanças sem commit de outra conversa (`services.py`, `views.py`, `main.jsx`, `manual.py` e
  outros, mais a migração 0033). B-001 usa só arquivos novos; B-002 e B-003 esperam o commit delas.

## 5. Lotes
| Lote | Entrega | Aceite |
|---|---|---|
| B-001 | Motor e números | chances somam 100%; pool estável na semana; item nunca Épico+; testes do motor |
| B-002 | API, migração e interruptor | janela e acúmulo; giro repetido não paga duas vezes; teto de 90 dias; desligada não aparece; suíte da API |
| B-003 | Página, menu, Manual, Guia e nota de patch | chances visíveis; movimento reduzido; 360, 390, 1440 px; `test:*` |
| B-004 | Ligar: medição (quando o dono mandar), aviso e pacote | decisão do dono; publicação à parte |

## 6. Decisões (aprovadas em 2026-12-03)
D1 prêmios pedidos **mais 1 baú e 2 baús**; D2 5 giros por 8 h iguais para todos; D3 Dotinha+ a 0,02%, Amador fechado,
1 a cada 90 dias; D4 (revista) um prêmio por tema; D5 pool automático com troca no admin; D6 grupo Loja; D7 medir antes de
ligar; D8 aprovação **por plano** (cobre B-001 a B-003; ligar, commitar e publicar continuam à parte).
