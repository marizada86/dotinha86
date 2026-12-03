---
id: SPEC-DOTA86-044
title: Exclusão de conta no Dota86
status: APPROVED em parte (2026-12-03): o comando existe só como reserva, a pedido da própria pessoa; o dono prefere bloquear (`ban_account`). Sem linha no Perfil.
base: api/game/models.py em 6e47425; PLAN-DOTA86-024 §1.10 e SPEC-DOTA86-043 §4
---

# Exclusão de conta

**Hoje não existe.** Nenhuma rota nem comando apaga uma conta. A conta Marizverso é do site; aqui trata-se só dos dados
do Dota86. O assistente não é consultor jurídico: o que a lei exige guardar ou apagar precisa de confirmação.

## 1. O que o jogo guarda de uma conta
| Dado | Onde | Ao apagar o jogador hoje |
|---|---|---|
| usuário e e-mail | `auth.User` | apagado se apagar o usuário |
| vínculo Marizverso e sessões | `FederatedIdentity`, `FederatedSession` | em cascata |
| nick e histórico de nicks, saldos, plano, Fundador | `Player` | apagado |
| cartas, decks, defesa, partidas, conquistas, pedidos, votos, avisos lidos, atividade, Ledger | tabelas ligadas | em cascata |
| compras com Marizetes | `WalletIntent`, `WalletDelivery` | a entrega **trava** a exclusão (`PROTECT`) |
| **o nick dela nas partidas dos outros** | `Match.opponent`, replays, listas em `Rating.offer` | **fica** |
| id dela em registros dos outros | detalhes do `Ledger` e dos replays | fica (sem nome) |
| cópias de segurança | dumps na VPS e no Drive | ficam até expirarem |

## 2. Proposta
- Comando `manage.py delete_account <nick>`: mostra o que vai apagar e só apaga com `--confirm <nick>`. Um por vez.
- Antes de apagar: trocar o nick dela por "Jogador removido" nas partidas e listas dos outros.
- Se houver compra ou Fundador: **não apagar o registro financeiro**; anonimizar a conta (sem nick, e-mail, nome de
  usuário e vínculo) e manter os lançamentos.
- Registrar só a data e o id interno do que foi apagado, sem dado pessoal.
- Sem botão no jogo nesta fase: a pessoa pede, o dono roda.
- Os dumps não são reescritos; ao restaurar um, **repetir as exclusões** feitas depois dele.

## 3. Aceite
Testes: nada da pessoa resta nas tabelas (salvo o previsto para compra); o nick some das partidas alheias; outras contas
não mudam; sem `--confirm` nada é apagado; rodar duas vezes não quebra. Ensaio num banco descartável antes de produção.

## 4. Decisões do dono
| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| E1 | Conta com compra ou Fundador | anonimizar e guardar os lançamentos (confirmar o prazo com contador ou advogado) | apagar tudo |
| E2 | Quem pede | por e-mail ao dono, conferindo que é a própria pessoa | botão no jogo |
| E3 | Prazo para atender | 15 dias | outro, conforme orientação |
| E4 | Como avisar | uma linha no Perfil: "Para apagar a sua conta, escreva para …" | não avisar na tela |
| E5 | Site | combinar com a conversa do site: excluir a conta Marizverso não avisa o jogo (não conferido) | tratar só aqui |

E4 expõe um e-mail na tela: qual usar é escolha sua.
