---
id: SPEC-DOTA86-045
title: Sobra do B-007 · Melhorias da batalha (2× e Ir para o resultado) e versão curta
status: ACCEPTED (aceite local no navegador e migração validada em PostgreSQL isolado)
base: PLAN-DOTA86-032 §5 (B-007), PLAN-DOTA86-026 §5, Q4 a Q6 (aprovadas em 2026-12-02), PLAN-DOTA86-031 B-004
---

# O que sobrou do B-007

## 1. Conferido no código (1fefb64)
| Item do plano | Situação |
|---|---|
| Revelação na fusão (031 B-004) | **feita** e aprovada pelo dono (OFICINA-CONQ-r3) |
| `replay_2x` (Rounds em 2×) | **não existe**: o botão 2× é de todos |
| `replay_skip` (Pular a batalha) | **não existe**: "Ir para o resultado" é de todos |
| Versão curta (~15 s) para etapa já vencida | **não existe** |
O catálogo de Melhorias tem 16; nenhuma é da batalha.

## 2. O que mudou desde que o plano foi aprovado (2026-12-02)
- A batalha em 1× passou a durar **35 s em média** (meta sua), e não ~40 s.
- **Há gente jogando com os dois botões livres.** Travar agora tira algo que já usam.
- O tutorial da Missão 1 segura a batalha e depende dos controles.
- Em telas baixas, com o balão aberto, os controles já somem.

## 3. Proposta do plano
| Melhoria | Libera jogando | Fragmentos | Efeito |
|---|---|---|---|
| `replay_2x` | assistir 20 batalhas | ~100 | botão 2× |
| `replay_skip` | assistir 20 batalhas até o fim | 300 | "Ir para o resultado" na batalha nova |

Rever uma batalha antiga continua com 2× e pular livres. Fechar a janela sempre funciona e mostra o resultado depois.
Versão curta: etapa já vencida repetida na Carreira toca ~15 s (fases resumidas, lutas grandes e resultado).
Marizetes: só quando o site tiver os produtos; até lá escondido.

## 4. Construção, se liberada
"Batalha assistida até o fim" precisa ser registrada no servidor (hoje não é): migração pequena. Motor (`perks.py`), API,
`BattlePlayer`, Bancada, Manual, Guia, nota de patch. Contas playtester já têm todas as Melhorias; o Pacote Fundador
passaria a incluir as duas.
**Aceite:** sem a Melhoria não há o botão na 1ª exibição; com ela há; rever é livre; o tutorial termina; compra checada no
servidor; telas a 1440 e 390 px.

## 5. Decisões do dono
| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| F1 | Travar 2× e pular, que hoje são livres | **não travar**: encerrar o B-007 sem essas duas Melhorias | travar como no plano; travar só o "Ir para o resultado" |
| F2 | Se travar: quem já joga | quem tem 20 partidas ou mais recebe as duas de graça | todos começam do zero |
| F3 | Versão curta | **construir**, sem travar nada | não construir |
| F4 | Preços | os do canon, simular depois | simular antes |

F1 contraria o que foi aprovado em Q4 e Q5: a recomendação mudou porque agora há jogadores e a batalha ficou mais curta.
Não há medição de que a duração incomode: o playtest ainda não foi feito.

## 6. Correção do dono (2026-12-03)
"a mlehoria do 2x e do ir para o resultado é a mesma": **uma só Melhoria** libera os dois botões. Substitui as duas
linhas da §3. Aguarda: preço, quem já joga, versão curta e liberação.

Proposta: `replay_fast` ("Batalha rápida"), libera 2× e "Ir para o resultado"; assistir 20 batalhas até o fim e 300
Fragmentos; quem já tem 20 partidas ou mais recebe de graça.

## 7. Decisões do dono (2026-12-03)
"Quem já joga: vai ter que desbloquear a melhoria do mesmo jeito. Antes de ter: mostrar botão de pular/2x bloqueados
para o jogador saber que existe a melhoria."
- Ninguém ganha de graça.
- Sem a Melhoria, os botões 2× e "Ir para o resultado" **aparecem bloqueados**, com o caminho para desbloquear.
- Falta: confirmar preço e condição, se partidas antigas contam, a versão curta e a liberação.

## 8. Reconciliação com o código (03/12/2026)

O PLAN-DOTA86-036 r3 autorizou concluir o lote localmente. Foram mantidos os valores que já estavam no código: 20 batalhas assistidas até o fim, 300 Fragmentos e uma única Melhoria. Assume-se que partidas anteriores à migração começam sem registro de exibição, pois o jogo não tinha esse dado. A primeira exibição de uma etapa vencida que o jogador repete usa o resumo; o replay pelo histórico tem controles livres. Contas de playtester seguem com as Melhorias liberadas conforme a regra de teste existente.

A migração `0033_match_watched` cria o campo com padrão falso para dados antigos e novos. A API só aceita a confirmação do dono de uma partida normal, PvE ou PvP, com replay versão 2. Repetir a confirmação não aumenta o contador. A conclusão é sinalizada pelo cliente; o servidor confere elegibilidade e titularidade.

As decisões e testes da versão candidata estão na [evidência de execução](../../evidence/CONCLUSAO-r3.md).
