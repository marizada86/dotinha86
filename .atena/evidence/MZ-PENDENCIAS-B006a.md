# PLAN-MZ-PENDENCIAS-20261203 · B-006a (token e coleta diária das métricas), 2026-12-03

Aprovação do dono no chat: "Aprovo o B-006a". Feito só neste PC; a VPS ainda não foi tocada.

## Arquivos novos no kit (`D:/dev/marizverso.com/workspace/marizverso-2.0/B-D4-dota86-dev/`)
- `dota86-dev-metricas.sh` (on|off|status): token gerado no servidor, sem impressão; recria api e web; instala o
  coletor em `/usr/local/sbin/` e o timer `dota86-dev-metrics.timer` (03:20 UTC); rollback do `api.env` em falha.
- `dota86-dev-metrics-collect`: guarda D-7 … D-1 em `/root/marizverso-backups/dota86-metrics/<data_epoch>/<dia>.json`
  (root, 600) e escreve `LAST_STATUS`.
- `SHA256SUMS` com os dois; `sha256sum -c` OK (9 arquivos), sem CR. `compose.yaml` não mudou.

## Verificação
- `bash -n` OK.
- Coletor contra um servidor falso local: 7/7 dias; repetir não duplica; `data_epoch` novo vai para outra pasta; token
  errado, redirecionamento e token curto dão FAIL; token válido não aparece na saída.
- Não testado: o instalador (systemd, docker), a rota real, o caminho de rollback.

## Limites
- Os JSON ficam só na VPS, fora do Drive. O retrato diário também fica no banco do jogo, que tem backup no Drive.
- Não há aviso automático de falha: conferir com `status`.
- O zip de cópia de segurança r3 não inclui estes arquivos.

## Publicado pelo dono (2026-12-04 00:05 UTC, log colado na conversa) — B-006a concluído
Substitui o "VPS ainda não foi tocada". Rota 503 -> 401; token gerado sem impressão; dota86-dev no ar; duas coletas
(manual e pelo systemd) `7/7 dias guardados | retrato de ontem: ok`; timer ativado.
Log: `dota86-dev-metricas-on-20261204T000413Z.log`.
Não conferido: a primeira execução automática pelo timer (04/12 03:20 UTC).

`status` colado em 2026-12-04 (00:07 UTC): token presente, rota 401, timer agendado para 03:20 UTC, 7 JSON (26/11 a 02/12). O timer ainda não tinha disparado.
