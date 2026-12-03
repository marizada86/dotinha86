---
id: SPEC-DOTA86-007 r3 (roteiro)
status: DRAFT (aguarda o dono; ajusta o roteiro r2 ao que está no ar em 2026-12-03, 17f650d)
base: SPEC-DOTA86-007 r2
---

# Playtest do Dota86

**Quem:** 3 a 5 pessoas, pelo menos 2 que nunca viram o jogo. **Onde:** `dota86-dev.marizverso.com`, cada uma com a sua
conta Marizverso; ao menos uma no celular. **Quanto:** cerca de 45 minutos por pessoa.

**Antes:** use contas **sem** a permissão de playtester. Essa permissão libera tudo e as partidas não contam: a pessoa
não veria o jogo que um jogador vê. O Pacote Fundador só aparece para playtester, então ele fica fora deste roteiro.

## Convite (copie e mande)
> Quer testar o Dotinha86? É um jogo de cartas de Dota, no navegador. Leva uns 45 minutos. Entre em
> dota86-dev.marizverso.com com a sua conta Marizverso. Não vou explicar nada antes: quero ver onde o jogo se explica
> sozinho. Pense alto enquanto joga. É um ambiente de teste e os dados podem ser zerados.

## Regra do observador
Não ajude. Anote. Se a pessoa travar por mais de 2 minutos, ajude e marque na ficha.

## Tarefas (diga uma por vez)
| # | Diga à pessoa | Observe | Meta |
|---|---|---|---|
| T1 | "Entre e comece a jogar." | tempo até o Início; leu o quadro de Avisos? | < 1 min |
| T2 | "Abra o que o jogo te deu." | entendeu as cartas? | — |
| T3 | "Monte o seu time e salve." | tempo; seguiu as dicas; usou "Preencher com a coleção"? | T1–T3 < 15 min |
| T4 | "Vença o Circuito Amador." | nº de partidas; pulou a batalha? | T1–T4 < 25 min |
| T5 | "Olhe o que você ganhou." | achou o baú grátis e os baús do circuito? | — |
| T6 | "Fortaleça o seu time." | achou Oficina, forja e reparo sozinho? | < 3 min |
| T7 | "Tente a próxima etapa." | ganhou? entendeu por que perdeu? | — |
| T8 | "Descubra quais cartas suas são as melhores para a posição 1." | achou o modo Combate? | < 2 min |
| T9 | "Mude o seu nome no jogo." | achou o Perfil pelo nick no menu? | < 1 min |

## Ficha (uma por pessoa)
```
Pessoa (apelido, sem e-mail):          Data:          Computador ou celular:
Já joga Dota?  s / n          Já viu o Dota86?  s / n

Tempos:  T1 ___  T3 ___  T4 ___  T6 ___  T8 ___  T9 ___
Partidas no Amador: ___      Até que etapa chegou: ___

Onde travou (tarefa, quanto tempo, o que disse):

Erros na tela:

Dificuldade:      fácil demais / na medida / difícil demais. Onde virou muro?
Viradas de circuito (10→11, 15→16, 20→21): notou o adversário mais fraco?  s / n / não chegou
Batalha:          longa / boa / curta. Entendeu o que estava acontecendo?
```

## Três perguntas no fim
1. "O que decide quem ganha uma partida?"
2. "O que você faria amanhã no jogo?"
3. "O que mais te confundiu?"

## Aprovado se
| ID | Critério |
|---|---|
| PT1′ | todo novato completa o deck em menos de 15 min |
| PT1′b | todo novato vence o Amador em menos de 25 min, contando da entrada |
| PT2 | do deck completo ao deck salvo em menos de 3 min |
| PT3 | pelo menos 2 de 3 novatos explicam em uma frase o que decide a partida |
| PT4 | nenhum erro que trave o jogo |
| PT5 | nada quebrado no computador nem no celular |

**Depois:** guarde as fichas em `.atena/evidence/PLAYTEST-M14-<data>.md`, sem e-mail nem nome completo. O servidor já
registra cada partida, então tempos e vitórias podem ser conferidos depois.

**Mudou em relação à r2:** ambiente no ar em vez do local; sai a compra com Marizetes (T8 antigo); entram o modo
Combate, o Perfil e as perguntas sobre dificuldade, viradas de circuito e batalha.
