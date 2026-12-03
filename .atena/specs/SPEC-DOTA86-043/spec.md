---
id: SPEC-DOTA86-043
title: B-013 (parte 1) · Perfil completo e Amigos
status: APPROVED (2026-12-03, "Sim, aprovo as cinco": A1 a A5 como recomendado; construção não liberada, depois do playtest)
base: PLAN-DOTA86-032 §5 (B-013), PLAN-DOTA86-024 r9 §1.8, §1.9, F6 e Q12; SPEC-DOTA86-039 (Perfil básico, no ar)
---

# Perfil completo e Amigos

Não muda número de jogo, economia nem motor. **Chat fica fora** (parte 2, spec própria).

## 1. Já existe
Perfil só do próprio (`#/perfil`): nick, título, selo, plano, e-mail mascarado, sair. Nicks únicos, com lista de bloqueio.

## 2. B-013a · Perfil público (`#/perfil/<nick>`)
- Mostra: nick, título, selo Fundador, pontuação e patente da Ranked, vitórias e derrotas, até 6 conquistas.
- Vitrine: até 3 cartas e 1 deck favorito (5 posições e poder, a partir de um retrato congelado; não expõe a coleção).
- Privacidade: **público**, **só amigos** ou **privado**. Privado responde como se não existisse.
- Nunca sai: e-mail, plano, saldos, coleção, datas de acesso.
- O nome no ranking passa a abrir o perfil.

## 3. B-013b · Amigos
- Lista **dentro do jogo**, por nick (sem depender do site): pedir, aceitar, recusar, remover, **bloquear**.
- Até 100 amigos; limite de pedidos pendentes e por dia contra insistência.
- Bloqueio: nenhum dos dois vê o perfil do outro nem recebe pedido; quem foi bloqueado **não é avisado**.
- Sem feed, sem "visto por último", sem mensagem.

## 4. Dados, privacidade e abuso
- Tabelas novas (preferências do perfil, pedidos/amizades, bloqueios), migração aditiva.
- Apagar a conta apaga amizades, pedidos, bloqueios e preferências. **Não conferido** se hoje há como apagar a conta.
- Nick ofensivo já registrado: sem botão de denúncia nesta parte; o dono corrige pelo admin local ou por comando. Em
  produção o admin não é exposto: prever `manage.py rename_nick`.
- Contas playtester: fora do ranking; podem ter amigos.

## 5. Aceite
Perfil privado não é visível por nenhuma rota; "só amigos" respeita; bloqueio impede pedido e visita; nenhum e-mail em
resposta da API (teste); telas a 1440 e 390 px, alvos ≥ 40 px.

## 6. Quando
É o **último** da fila e depende de haver gente: com poucas contas, Amigos não tem uso. Antes: playtest e correções.

## 7. Decisões do dono
| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| A1 | Privacidade padrão (Q12 aprovou "público") | manter público, com aviso no primeiro acesso ao Perfil | privado por padrão |
| A2 | Ordem | perfil público (a) antes de Amigos (b) | juntos |
| A3 | Vitrine e deck favorito na parte 1 | **deixar para depois**; começar só com os dados do §2 | incluir já |
| A4 | Capacidades pagas (`showcase`, `friends_cap`) | fora até haver uso | incluir com a parte 1 |
| A5 | Quando construir | depois do playtest, sem data | liberar já |
