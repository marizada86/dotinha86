# MURAL-071-A · Lote A (servidor, só texto) · 2026-12-07

Plano: `vault/drafts/PLAN-DOTA86-071-mural-da-comunidade-r1.md` (M1 a M11 aprovadas, aprovação por lote, o dono modera).
Sem commit, push ou publicação.

## Entregue
- `api/game/posts.py`, `post_views.py`, `test_posts.py`; migração `0058_posts` (aditiva; dá `moderate_posts` aos grupos
  `Dotinha86 · Admin` e `Moderador`).
- Alterados: `models.py`, `urls.py`, `community.py` (`me.community.posts`), `account_delete.py`, `settings.py`, os dois
  compose e `DEPLOY.md`.
- Interruptor `DOTA86_POSTS_ON`, desligado; só vale com `DOTA86_COMMUNITY_ON`.

## Verificado
- `HEAD dc2e7bb` + só o Mural, em cópia fora do repositório: `makemigrations --check` sem mudanças; suíte da API com
  681 testes, OK, 1 pulado.
- Na árvore de trabalho: `test_posts`, `test_community` e `test_moderation`, 32 testes, OK.
- Aceite do lote nos testes: curtida única com pedido repetido, pendente invisível a terceiros, limites, 403 sem
  permissão, 404 desligado.

## Na árvore de trabalho
A suíte completa deu 688 testes com 3 falhas e 10 erros. Há trabalho não commitado de outra conversa (Carreira) mudando
durante a execução; as 3 falhas exibidas são de `test_career`. Os 10 erros não foram lidos um a um. A mesma suíte sem
esse trabalho passa.

## Decisões de implementação (dentro do plano)
- Post recusado, removido ou apagado perde título, texto, resposta e curtidas; a linha fica para o limite diário não
  ser contornado apagando e reenviando.
- "3 aguardando análise" e "2 por dia" (24 h corridas) valem juntos.
- Bloqueio entre jogadores esconde só para quem bloqueou.
- Suspender impede novos envios; o que já foi aprovado continua no ar.
- Resposta oficial usa a permissão `manage_community` (só Admin).

## Limites
- Nada visto em tela; não há telas ainda (Lote B). Imagem é o Lote C (pede nova migração).
- Pedidos simultâneos não foram testados em paralelo; a proteção é trava de linha mais restrição única.
- O banco de desenvolvimento não recebeu a `0058`; ela aplica quando a API reiniciar.
- Para moderar, a conta do dono precisa estar no grupo `Admin` ou `Moderador` (não conferido na VPS).
