# PLAN-MZ-PENDENCIAS-20261203 · B-007, limpeza da VPS (F.1 e F.5), 2026-12-07

Aprovação do dono no chat: "Aprovo 1 a 5". O dono rodou na VPS e colou o log; a prova é esse log
(`~/atena-ops/mz-limpeza-f1-f5-<data>.log`, execução `20261207T184754Z`, `PASS`).
Scripts: `tools/vps/mz-limpeza-inventario.sh` (só leitura) e `tools/vps/mz-limpeza-f1-f5.sh`
(sha256 `9e9f33ee3311c00d…`, antes testado com Docker e curl simulados).

## Feito
- Parados: `nottgard-survivor-staging`, `rsc-site-guard-rsc-f8b5ea2d29a4d7ad`, `rsc-central-rsc-f8b5ea2d29a4d7ad`.
- Removidos 12 contêineres parados, inclusive `ruth-fichas-api` e `marizverso-ruth-privacy`; `inspect` de cada um em
  `/root/marizverso-backups/limpeza-20261207T184754Z/` (só root).
- Removida a imagem `marizversocom-app:latest`.
- `docker builder prune -f`: 10,53 GB informados.

## Resultado
| | Antes | Depois |
|---|---|---|
| Disco usado | 79 GB (83%) | 65 GB (68%) |
| Livre | 18 GB | 32 GB |
| Contêineres | 55 | 43 |

Rotas iguais antes e depois (site 200, www 301, privacidade 200, OIDC 200, Ruth 200 e `me` 401, dota86-dev 200).
`/staging/nottgard-survivor/`: 410 antes (respondido pelo site antigo), 404 depois.

## Conferido pelo dono (2026-12-07, depois da limpeza)
Login na Ruth: "login ruth acontecendo normalmente".
Depois do pedido de conferir a entrada no marizverso.com: "tudo certo".

## Não conferido
Próximos backups diários. Bot `marizversocom-playtest-bot-1`, configurado para o site antigo.

## Pendente
- Alguns dias depois (sugestão: a partir de 10/12): remover os dois contêineres `rsc-site-guard`/`rsc-central` e a imagem
  `localhost/account-backend-prep-…-base` (listada com 14,4 GB).
- F.2 (QA e DNS): só depois do M3 da Ruth em produção (hoje produção `final-96426b0`, QA com `43dd8ce`).
- F.4 (fixar o Traefik) e reinício pendente da VPS: janela própria. Os contêineres de QA têm `restart=no`.
- Volumes sem uso (3,7 GB): revisar um a um antes de qualquer remoção.
- Até 31/12: apagar `pre-2.0-*` e `ruth-pre-limpeza-2.0-*`.
- Não usar `docker system prune` nem `docker image prune -a` (`mz-keep-*`, `mz-rclone-keep`, `ruth-staging-backup`).
