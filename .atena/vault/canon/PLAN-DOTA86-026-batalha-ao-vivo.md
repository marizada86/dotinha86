---
id: PLAN-DOTA86-026
title: Batalha ao vivo (janela da partida, minimapa com as trilhas, cadência e "Pular a batalha" como Melhoria)
status: APROVADO r1 (2026-12-02, "Aprovo por lote": Q1 a Q8 como recomendado; Q9 = por lote). Nada implementado. Cada lote (B-001 a B-004) pede aprovação antes de começar.
  REVISADO em 2026-12-02 pelo DESIGN-DOTA86-027: valem as Q1 a Q3 e a ordem de lotes de lá (motor por lutas, depois janela com
  cadência e minimapa juntos, Melhorias, playtest; partida de ~60 s em 1×).
base: PLAN-DOTA86-001 §5 (partida e replay), PLAN-DOTA86-002 (farm e lojas), PLAN-DOTA86-024 §1.11 (catálogo de Melhorias,
  canon), VISUAL-DOTA86-001 §1.2, §8 e §10
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena (plano), Miyazaki (design de jogo)
origem: pedido do dono em 2026-12-02 (modal ao desafiar, cadência, minimapa com avanços das trilhas, rever mecânica e vencedor,
  pular animação desbloqueável na loja por Marizete ou Fragmentos)
---

# PLAN-DOTA86-026 — Batalha ao vivo

## 1. Como a batalha acontece hoje

**Motor** (`engine/dota86/match.py`): o servidor resolve a partida inteira no clique, em uma chamada.

| Fase | Duelos (peso de empurrão) | Depois |
|---|---|---|
| (antes) | — | loja inicial |
| Early | Safe × Off (35), Mid × Mid (35), Off × Safe (35) | farm e loja de iniciais |
| Mid | as três rotas (25 cada) e Luta 3v3 (40) | farm e loja de completos |
| Late | Teamfight 5v5 (65) | resultado |

- Cada duelo compara o **poder** dos dois lados (herói por fase, itens comprados, pro, sinergia, tática, time), com **±10% de sorte**
  por lado, reproduzível pela seed.
- O vencedor empurra **uma barra única** (−100 a +100); além de ±50 o empurrão rende ×0,6 (high ground).
- **Vence** quem levar a barra a 100 (trono, a qualquer momento); senão, o lado em que ela está no fim; depois, o maior poder somado.

**Tela** (`Replay.jsx`, `ReplayBoard.jsx`):

- O resultado aparece **no corpo da página**, abaixo do confronto, com rolagem automática (PvE e Ranked).
- Um duelo a cada 900 ms (420 ms em 2×): a partida inteira passa em **cerca de 7 s**. O PLAN-001 §8 previa **20 a 40 s**.
- "Pular" e "2×" são livres.
- O "mapa" é uma barra horizontal. Não há rotas, torres nem posição dos heróis.
- **Entrega o resultado antes da hora**: `Pve.jsx` recarrega o circuito e o topo (Pontos, Fragmentos, etapa "vencida") assim que o
  servidor responde, e a Ranked faz o mesmo com o ranking, antes de o replay terminar. Só os baús do circuito esperam.
- Nada explica **por que** um lado venceu o duelo (o motor calcula, mas só o console do playtester mostra).

## 2. O que a medição mostrou

Medição de leitura em 2026-12-02, sem alterar o motor, na árvore atual: 4.000 partidas por cenário (3.800 no terceiro) e 300 duplas em
40 seeds cada. O script está na pasta temporária da sessão; vira `tools/drama_sim.py` se for preciso repetir como evidência.

| Medida | Decks aleatórios | Times montados com critério | Bot da etapa anterior × etapa seguinte |
|---|---|---|---|
| Vai até o late | 80% | 91% | 82% |
| Vencedor **esteve atrás** em algum momento | 62% | **68%** | 57% |
| Pelo menos uma troca de liderança | 62% | 68% | 57% |
| Teamfight final **vira** o placar | 45% | 42% | 31% |
| Líder ao fim do mid vence (nas que vão ao late) | 55% | 58% | 69% |
| Duelos apertados (diferença < 10%) | 43% | 52% | 46% |

E **76%** das duplas continuam em aberto (nenhum lado vence 75% das seeds).

**Conclusão:** a mecânica **já produz** virada, final apertado e suspense. O jogador não vê porque tudo passa em 7 segundos, numa
lista, com o resultado vazando no topo da tela.

**Ressalva de design:** a teamfight final pesa muito; em decks parelhos, liderar ao fim do mid vale pouco mais que cara ou coroa.
Isso dá drama, mas pode fazer as rotas parecerem sem importância. É um ponto para o playtest, não para mudar agora.

## 3. Recomendação sobre mecânica e vencedor

**Manter a regra de quem vence; mudar o que o jogador vê.** Mexer na regra obriga a recalibrar os bots do Modo Carreira, o índice de
força e o MMR (frente aberta na SPEC-DOTA86-019), a economia, as conquistas, o Manual e os testes.

| Opção | O que é | Custo | Recomendação |
|---|---|---|---|
| A. Só apresentação | janela, cadência, minimapa; regra igual | médio | **adotar** |
| B. "Momentos" explicados | o motor passa a devolver o porquê de cada duelo e os marcos (virada, torre, sorte); **não muda o vencedor** | pequeno a médio | **adotar** |
| C. Rotas de verdade | três rotas com torres próprias; vence quem derruba o Ancião | grande: rebalancear tudo | adiar; reavaliar depois do playtest |
| D. Eventos que mudam o jogo | Roshan/Aegis, buyback | grande, e mais sorte | adiar |
| E. Decisão durante a batalha | o jogador escolhe algo no intervalo (ex.: lutar ou farmar) | grande: o servidor deixa de resolver num clique | não agora |

## 4. A experiência proposta

### 4.1 Janela da partida
Ao clicar em **Desafiar** (Modo Carreira e Ranked) abre uma janela por cima da página: grande no computador, tela inteira no celular.

```
┌──────────────────────────────────────────────────────────────┐
│ VOCÊ · Meu deck            MID · 18:00          Bot · Etapa 7 │
│ ◄██████████████░░░░░░░░░░░░ barra de avanço ░░░░░░░░░░░░░░░► │
├────────────────────────┬─────────────────────────────────────┤
│        MINIMAPA        │  Mid × Mid                          │
│  ┌──────────────────┐  │  [herói + pro]        [herói + pro] │
│  │ ▲ topo      ◆ele │  │      812      ×          774        │
│  │      meio ╱      │  │  Você vence · avança 6,2            │
│  │         ╱        │  │  Por quê: Blink chegou; sinergia    │
│  │ ◆você   base ▼   │  ├─────────────────────────────────────┤
│  └──────────────────┘  │  ▸ Torre T1 do meio caiu            │
│  torres e frentes      │  ▸ Você comprou Power Treads        │
└────────────────────────┴─────────────────────────────────────┘
```

Ao fim, a mesma janela mostra: vitória ou derrota, recompensas, até 3 **momentos da partida**, os baús do circuito e os botões
(próxima etapa, jogar de novo, ajustar o deck, **ver duelo a duelo**, que é o placar de hoje).

### 4.2 Cadência (cerca de 40 s numa partida completa)

| Momento | Tempo | O que acontece |
|---|---|---|
| Confronto | 4 s | os dois times, tática e poder; "a batalha vai começar" |
| Loja inicial | 2 s | itens chegam aos heróis |
| Early | 3 × 3,5 s | heróis vão à rota, os números sobem, veredito, a frente anda |
| Intervalo | 2,5 s | quem lidera, ouro, compras |
| Mid | 3 × 3 s + 4 s na luta 3v3 | idem; a luta junta os heróis no meio do mapa |
| Intervalo do late | 3 s | **"os itens fortes chegaram"** (a compra que mais muda o jogo) |
| Teamfight 5v5 | 6 s | pausa antes de revelar os números |
| Resultado | 3 s | trono cai ou placar final |

Trono derrubado cedo encurta a partida. O relógio (00:00 a 40:00) é só ambientação e não muda regra. **2×** reduz para ~20 s.

### 4.3 Minimapa
- Desenho **próprio** em SVG: três rotas em diagonal, rio, bases, torres e Anciões. A bíblia §1.2 **proíbe o minimapa oficial** e os
  nomes e emblemas "Radiant/Dire".
- Você embaixo à esquerda (verde), adversário em cima à direita (vermelho). A rota safe de um lado é a off do outro, como no jogo.
- Marcadores dos heróis: a miniatura quando a chave de arte estiver ligada; senão, o ícone da posição.
- **Frente de cada rota**: anda conforme os duelos daquela rota. As lutas puxam o meio.
- **Torres**: caem como **marcos da barra de avanço** (±20 T1, ±40 T2, ±60 T3, ±100 Ancião), na rota do duelo que cruzou o marco.
  Assim o mapa **nunca contradiz** a regra: a barra continua sendo o placar, e o trono cai exatamente quando ela chega a 100.
  A torre é ilustração; não dá ouro nem bônus.
- Movimento só com CSS/SVG, **sem dependência nova**; sem som nesta versão.

### 4.4 Momentos e "por quê"
Calculados no motor, deterministas, a partir da conta que ele já faz:
- **Por quê** (1 ou 2 motivos por duelo): item que pesou, sinergia do pro, tática da fase, bônus de time, desvantagem de raridade.
- **Virou na sorte**: quando a rolagem de ±10% inverteu quem tinha mais poder.
- **Marcos**: 1ª torre, virada de liderança, high ground rompido, trono.

### 4.5 Sem entregar o resultado
- O topo (moedas, título, avisos de conquista), a escada do circuito e o ranking só atualizam **quando a batalha termina** (ou é pulada).
- Seed e log do motor só aparecem no fim.

## 5. "Pular a batalha" como Melhoria

Entra no **catálogo de Melhorias** já aprovado (PLAN-024 §1.11), com o mesmo modelo: jogando (pré-requisito + Fragmentos) ou 1 Marizete.

| Id | Melhoria | O que libera | Pré-requisito | Fragmentos | Marizetes |
|---|---|---|---|---|---|
| `replay_skip` (**novo**) | Pular a batalha | botão **Ir para o resultado** na batalha nova | assistiu 20 batalhas até o fim | **300** | 1 |
| `replay_2x` (já no canon) | Rounds em 2x | velocidade 2× | o mesmo do canon: assistiu 20 replays | ~100 | 1 |

Hoje as duas funções são **grátis**. Travá-las tira algo de quem joga: está previsto no canon para o 2× e é decisão nova para o pular.

**Guardas recomendadas**
- **Rever** uma batalha já assistida (página Partidas) tem 2× e pular livres.
- A janela **sempre pode ser fechada**. O resultado já está gravado e fica em Partidas. A trava é de conforto, não de segurança.
- Movimento reduzido: mesma sequência, sem deslocamento nem clarões (a bíblia §8 diz que "toda animação maior que 1 s pode ser
  pulada"; **precisa de revisão r10**, com esta janela como exceção declarada).
- Contas de dev, playtester e as de teste de hoje recebem as duas (PLAN-024 Q21).
- DOTA86+ **não** inclui nem dá desconto (coerente com o PLAN-024).
- **Etapa já vencida** repetida no Modo Carreira toca uma **versão curta** (~15 s: fases resumidas, teamfight e resultado), para o
  farm diário não cansar.

**Marizetes:** o caminho pago depende da carteira ligada e do produto `dota86_perk_replay_skip` na Central (passagem ao site; o
Dota86 não mexe no repositório do site). Até lá aparece só o caminho dos Fragmentos.

**Infraestrutura:** o catálogo de Melhorias ainda **não existe no código**. A B3 cria a base mínima (`engine/dota86/perks.py`,
`Player.perks`, compra, aba "Bancada" na Oficina) com só estas duas entradas; a F2 do PLAN-024 acrescenta as outras depois. Isso
**antecipa um pedaço da F2** e precisa da sua autorização.

## 6. Lotes de execução

| Lote | Entrega | Arquivos principais | Verificação |
|---|---|---|---|
| **B-001** Janela e cadência | janela, roteiro de tempo, tela de resultado, fim do vazamento de resultado | `web/src/battle/` (novo), `Pve.jsx`, `PvpPage.jsx`, `main.jsx` | teste do roteiro (`npm run test:battle`), capturas a 1440 e 390 px, teclado e movimento reduzido, Guia (âncoras `replay.*`) |
| **B-002** Minimapa e momentos | `map` e `why` a mais no replay (campos novos, versão 1 mantida), minimapa SVG, bíblia r10 | `match.py`, `web/src/battle/`, bíblia | mesmos vencedores e logs que antes para as mesmas seeds; torres coerentes com a barra em 10.000 partidas; partida antiga abre no placar atual |
| **B-003** Melhorias de replay | `perks.py`, migração, compra com Fragmentos, aba "Bancada", versão curta, Manual, Guia, nota de patch | `engine/dota86`, `api/game`, `web` | testes de compra, pré-requisito e posse; conta nova sem pular; conta de teste com tudo |
| **B-004** Playtest | o dono e testadores assistem | evidência | critérios abaixo |

Os caminhos novos são proposta; a spec de cada lote fixa os arquivos.

**Dependências e riscos**
- O hash do motor muda com a B-002 (o cache do índice dos bots é recalculado).
- Há trabalho **sem commit** de outra frente (MMR: `strength.py`, `economy.py`, SPEC-019). A B-003 toca `economy.py` e cria migração:
  combinar a ordem antes.
- **Playtest M1.4**: a meta é deck e 1º circuito vencido em menos de 15 min. Cinco batalhas de ~40 s somam ~3,5 min; medir.
- Cansaço: 10 partidas com recompensa cheia por dia dão ~7 min assistindo. A versão curta e o 2× existem para isso.

## 7. Critérios de aceite
- **C1** Desafiar abre a janela; nada na página revela o resultado antes do fim.
- **C2** Partida completa dura 35 a 45 s em 1×.
- **C3** Para as mesmas seeds, vencedor, motivo e barra são idênticos aos de hoje.
- **C4** Minimapa e barra nunca se contradizem (Ancião cai somente com a barra em 100).
- **C5** Sem `replay_skip` não há botão de ir ao resultado na 1ª exibição; fechar sempre funciona; com a Melhoria, o botão aparece.
- **C6** Teclado, foco preso na janela, leitor de tela anuncia veredito, nenhum estado só por cor, no máximo 3 clarões por segundo.
- **C7** (humano, pendente até o playtest) O dono diz se dá vontade de assistir, se entende por que ganhou ou perdeu e se 40 s é o
  tempo certo.

## 8. Fora deste plano
Rotas com torres de verdade, Roshan/buyback, decisão durante a batalha, som, narração, batalha em tempo real, cosméticos de
animação, MD3/MD5.

## 9. Perguntas (a recomendada vem marcada)
- **Q1** Manter a regra de vitória e mudar só a apresentação, com momentos e "por quê"? **(recomendado)** Ou já projetar rotas de verdade.
- **Q2** Duração de ~40 s em 1×? **(recomendado)** Ou ~25 s, ou ~60 s.
- **Q3** Torres como marcos da barra (±20, ±40, ±60, ±100)? **(recomendado)** Ou minimapa só com as frentes, sem torres.
- **Q4** `replay_skip` a **300 Fragmentos** após 20 batalhas assistidas, ou **1 Marizete** direto? **(recomendado)**
- **Q5** O 2× também passa a ser Melhoria, como diz o canon? **(recomendado)** Ou fica grátis.
- **Q6** Etapa já vencida toca a versão curta? **(recomendado)** Ou sempre a completa.
- **Q7** Janela sempre fechável, com o resultado em Partidas? **(recomendado)** Ou obrigar a assistir.
- **Q8** Construir na B-003 a base mínima das Melhorias, antecipando parte da F2? **(recomendado)** Ou esperar a F2 e deixar o pular
  grátis até lá.
- **Q9** Nível de aprovação: por plano, **por lote (recomendado)** ou por etapa.
