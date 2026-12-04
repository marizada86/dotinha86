# PLAN-MZ-PENDENCIAS-20261203 · B-002 (Roleta no ar), 2026-12-03

Aprovação do dono no chat: "Aprovo o B-002". Feito só neste PC; **a VPS ainda não foi tocada**.

## Mudança no kit (`D:/dev/marizverso.com/workspace/marizverso-2.0/B-D4-dota86-dev/`)
- `compose.yaml`: `DOTA86_WHEEL_ON: "${DOTA86_WHEEL_ON:-0}"` no ambiente da `api` (o `worker` herda pela âncora).
- `SHA256SUMS`: hash novo do `compose.yaml`.
- Conferido: `sha256sum -c` (7 OK), sem CR, `bash -n` do atualizador, `docker compose config` com segredos falsos:
  sem a variável dá `"0"`, com `1` dá `"1"`.
- Cópia nova do kit: `D:/dev/marizverso/backup-kit-20261203/kit-publicacao-B-D-20261203-r2.zip`
  (sha256 `7447a6d98a0b0b05e5caad55214b0f3e85c78565c8cce3d86aa7ff118416a3d5`). Substitui a do B-001.

## Pacote (hashes conferidos neste PC)
- `Dota86-6e91f2339bb4.tar` · `25b50c4ab5352826d7c2865bad9e6355c02e62936f693a3d8626337852b7a2f7`
- `Dota86-art-20261203.tar` · `74bb40ef8ef997d6ee37c87db616e9a17d2cf2e434219342d6ada64529478c09`

## Passos do dono

PC (PowerShell):

```powershell
cd D:\dev\marizverso.com\workspace\marizverso-2.0\B-D4-dota86-dev
```
```powershell
scp compose.yaml SHA256SUMS dota86-dev-atualizar.sh dota86-dev-backup dota86-dev-instalar.sh dota86-dev-remover.sh dota86-dev-segredos.sh dota86-dev-carteira.sh marizada-vps:atena-ops/dota86-dev/
```
```powershell
scp dota86-dev-atualizar.sh marizada-vps:atena-ops/
```
```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-6e91f2339bb4.tar D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261203.tar marizada-vps:
```
```powershell
ssh marizada-vps
```

VPS:

```text
cd ~/atena-ops/dota86-dev && sha256sum -c SHA256SUMS
```
```text
sudo sh -c 'f=/opt/dota86-dev/.env; if grep -q "^DOTA86_WHEEL_ON=" $f; then sed -i "s/^DOTA86_WHEEL_ON=.*/DOTA86_WHEEL_ON=1/" $f; else echo DOTA86_WHEEL_ON=1 >> $f; fi; grep "^DOTA86_WHEEL_ON=" $f'
```
```text
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-6e91f2339bb4.tar 25b50c4ab5352826d7c2865bad9e6355c02e62936f693a3d8626337852b7a2f7 ~/Dota86-art-20261203.tar 74bb40ef8ef997d6ee37c87db616e9a17d2cf2e434219342d6ada64529478c09
```
```text
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env exec -T api printenv DOTA86_WHEEL_ON
```

Esperado: os arquivos `OK`; `DOTA86_WHEEL_ON=1`; `PASS dota86-dev atualizado: b12c1b9ab9ac -> 6e91f2339bb4`; `1`.

Desligar só a Roleta:

```text
sudo sed -i 's/^DOTA86_WHEEL_ON=.*/DOTA86_WHEEL_ON=0/' /opt/dota86-dev/.env && sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env up -d --wait api
```

## Aceite (pendente)
Roleta no grupo Loja e um giro funcionando, com conta comum que já abriu o pacote inicial. Conferir a nota de patch.

## Não testado
Atualização `0033` → `0034` sobre a versão no ar (o script faz backup antes de migrar e restaura se falhar); nada foi
rodado na VPS.

## Publicado pelo dono (2026-12-03, log colado na conversa) — B-002 aceito
Substitui o "VPS ainda não foi tocada" e o "Não testado" acima.
- `b12c1b9ab9ac` -> `6e91f2339bb4`, 23:18 a 23:20 UTC. Kit e pacotes conferidos.
- Backup restaurado em teste e enviado ao Drive; dump `dota86_dev-20261203T231850Z.dump` (9 usuários).
- `game.0034_wheel` aplicada; `DEBUG=False`; api, web e db saudáveis; worker da carteira no ar com a imagem nova.
- Sondas públicas OK; `DOTA86_WHEEL_ON=1` dentro da api.
- Dono: "giro funcionou". Não foi relatada conferência da nota de patch nem de celular.
- Log: `/home/samanta-admin/atena-ops/dota86-dev-atualizar-20261203T231834Z.log`.
