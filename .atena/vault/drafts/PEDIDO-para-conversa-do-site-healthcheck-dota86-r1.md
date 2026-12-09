# Pedido do Dotinha86 para a conversa do site (Central) · 2026-12-09 · prazo do healthcheck da API

DRAFT. Para o dono colar na conversa do site. Não autoriza publicação, chave nem mudança na VPS.

```text
Pedido do Dotinha86 (2026-12-09). Muda o kit do dota86-dev; nenhuma chave de negócio muda.

O que aconteceu: com o combate novo ligado (DOTA86_COMBAT_V2=1, ligado hoje 19:58 UTC por decisão do dono), a API roda `manage.py warm_index`
antes do gunicorn e leva de 10 a 12 minutos para calcular o índice dos 25 bots (um núcleo; o cache fica em /tmp, que é tmpfs e some a cada recriação).
O compose.yaml do kit tem, na API, `start_period: 60s, interval: 30s, retries: 3`: a API vira `unhealthy` em ~150 s. O dota86-dev-atualizar.sh usa
`up --wait`, desiste e faz rollback. Hoje (20:28 UTC) a publicação de um pacote só com uma nota de patch falhou assim; o site ficou ~13 min fora
do ar (a API do rollback também ficou unhealthy, e o web, que depende dela, não subiu).

Pedido (qualquer uma, a mais simples primeiro):
1. No compose.yaml do kit, na `api`, trocar `start_period: 60s` por `start_period: 900s` (o repositório do jogo passa a usar 900 s no docker-compose.prod.yml).
   Atualizar o SHA256SUMS. Nenhum outro campo muda.
2. Se o `up --wait` do atualizador tiver timeout próprio (--wait-timeout), conferir que cobre 900 s + a subida do web.
3. Opcional: o rollback restaurou o banco do backup e perdeu ~5 min de gravações. Se for possível, o rollback só deveria restaurar o banco
   quando houve migração aplicada (hoje a migração era "No migrations to apply").

O que NÃO muda: chaves MZ_DOTA86_*, produtos, ordem do dia, segredos, imagens.

Peço que confirme, sem mudar nada, o `--wait-timeout` atual (se houver) e se o rollback restaura o banco mesmo sem migração.
```
