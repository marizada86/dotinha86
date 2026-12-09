# Incidente · publicação do `376a1158a600` falhou e fez rollback (2026-12-09)

## O que aconteceu
- 20:28 UTC: o dono rodou o atualizador com `Dota86-376a1158a600.tar` (só a nota `2026-12-09.3` do Feed; sem migração). No ar: `6736bb4076a2`, com `DOTA86_COMBAT_V2=1` (Onda 3, 19:58 UTC).
- Backup `dota86_dev-20261209T202904Z.dump` ok; migração "No migrations to apply"; troca de api e web: **API `unhealthy`**, o `up --wait` desistiu.
- Rollback automático para `6736bb4076a2` com **restauração do banco do backup das 20:29**; a API do rollback também ficou `unhealthy` e o web não subiu. Site fora do ar (Traefik 404) entre ~20:32 e ~20:45 UTC.
- A API ficou saudável por conta própria depois de ~12 minutos de contêiner; o dono subiu o web (`up -d web`); `/api/health` 200 às 20:45.

## Causa
Com a chave ligada, o `CMD` do `Dockerfile.api` roda `warm_index` antes do gunicorn. Cache do índice dos bots em `/tmp` (tmpfs) some a cada recriação, então cada subida recalcula os 25 bots:
**~10 a 12 minutos na VPS** (um núcleo inteiro; medi ~4 min no meu computador). O `compose.yaml` da VPS (kit do site) tem `start_period: 60s`, intervalo de 30 s e 3 tentativas: o contêiner vira `unhealthy` por volta de 150 s.
O atualizador usa `up --wait`, que desiste, e dispara rollback. Na Onda 3 funcionou porque usei `up -d` sem `--wait` e o dono esperou o aquecimento.

## Dano
- O pacote `376a1158a600` **não está no ar**; a nota do Feed ainda não foi publicada.
- Banco restaurado do backup das 20:29: perdeu o que foi gravado entre 20:29 e ~20:34 UTC (janela de minutos; ambiente de teste).
- Site fora do ar ~13 min.

## O que muda
- **Toda publicação com `DOTA86_COMBAT_V2=1` vai falhar e voltar atrás** enquanto o prazo do healthcheck for 60 s ou o cache não persistir.
- Plano de correção (recomendação, a decidir pelo dono): (1) subir o `start_period` da API no `compose.yaml` do kit do site para ~900 s (o aquecimento leva ~12 min), com `SHA256SUMS` atualizado; ou (2) guardar o cache do índice num volume que sobreviva à recriação; ou (3) desligar a chave antes de cada publicação (e religar depois, como na Onda 3).
- O `docker-compose.prod.yml` do repositório já usa 600 s, que também é curto para a VPS: ajustar para 900 s.
- Só republicar o `376a1158a600` depois de uma dessas correções.
