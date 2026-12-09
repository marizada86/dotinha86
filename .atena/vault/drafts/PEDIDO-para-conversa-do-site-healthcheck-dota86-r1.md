# Pedido do Dotinha86 para a conversa do site (Central) · 2026-12-09 · prazo do healthcheck da API

DRAFT. Para o dono colar na conversa do site. Não autoriza publicação, chave nem mudança na VPS.

```text
Pedido do Dotinha86 (2026-12-09). Muda o kit do dota86-dev; nenhuma chave de negócio muda.

O que aconteceu: com o combate novo ligado (DOTA86_COMBAT_V2=1, ligado hoje 19:58 UTC por decisão do dono), a API roda `manage.py warm_index`
antes do gunicorn e leva de 10 a 12 minutos para calcular o índice dos 25 bots (um núcleo; o cache fica em /tmp, que é tmpfs e some a cada recriação).
O compose.yaml do kit tem, na API, `start_period: 60s, interval: 30s, retries: 3`: a API vira `unhealthy` em ~150 s. O dota86-dev-atualizar.sh usa
`up --wait`, desiste e faz rollback. Hoje (20:28 UTC) a publicação de um pacote só com uma nota de patch falhou assim; o site ficou ~13 min fora
do ar (a API do rollback também ficou unhealthy, e o web, que depende dela, não subiu).

Pedido (r2: o draft pronto está em games/dota86/.atena/vault/drafts/kit-healthcheck-r1/, sobre o kit r4 de 04/12):
1. compose.yaml do kit, na `api`: `start_period: 60s` -> `start_period: 900s`. Nenhum outro campo muda
   (o repositório do jogo passa a usar 900 s no docker-compose.prod.yml).
2. dota86-dev-atualizar.sh: o rollback hoje restaura o banco sempre (MIGRATED=1 é setado antes do `migrate`, mesmo com "No migrations to apply";
   foi o que perdeu ~5 min de gravações). No draft, MIGRATED=1 só vale se o migrate aplicou algo ("Applying ") ou falhou no meio;
   sem migração nova, o rollback volta commit/compose e NÃO restaura o banco.
3. SHA256SUMS atualizado para compose.yaml e dota86-dev-atualizar.sh (conferido com sha256sum -c).
4. O `up --wait` não tem --wait-timeout (confirmado no kit r4), então espera o healthcheck: 900 s cobre a subida. Nada a mudar aí.
5. Se o kit instalado na VPS for mais novo que o r4, rebasear os dois arquivos nele antes de usar (o diff é pequeno: kit-healthcheck-r1.diff).

O que NÃO muda: chaves MZ_DOTA86_*, produtos, ordem do dia, segredos, imagens.

Confirmado por leitura do kit r4 (sem mudar nada): não há --wait-timeout; o rollback restaurava o banco mesmo sem migração (corrigido no draft).
Peço só que confira se o kit na VPS é o r4 ou mais novo e aplique/rebaseie o draft.
```
