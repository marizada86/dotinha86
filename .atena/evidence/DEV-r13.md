# Pacote `871b85ad1092` (2026-12-03)

`653d81d62338` mais `ban_account`, `rename_nick`, `delete_account` (reserva) e o filtro de contas bloqueadas no
ranking e no sorteio. Sem migração, variável, dependência ou nota de patch. **Não publicado.**

- `Dota86-871b85ad1092.tar` · `8acb8511cb9095e395b24487a56b124b04817dac056205cde2e1db82f078c72b` (confere)
- `Dota86-art-20261203.tar` · `f341c82d285e093da56835cffc45b5eee766d3c5b09494ac07605ed6c169fa97` (confere; refeito)
- Imagens construídas pelo `package_prod.py`; `help ban_account` roda na imagem. API 409 OK (1 pulado) antes do commit.

Voltar: trocar as imagens para `653d81d62338`. Uma conta bloqueada continua bloqueada na imagem antiga (campo do
Django), mas voltaria a aparecer no ranking.

## Publicado pelo dono (2026-12-03, log colado na conversa)
`653d81d62338` → `871b85ad1092` (o "Não publicado" acima é de antes): backup restaurado em teste, nenhuma migração a
aplicar, contêineres saudáveis, sondas OK. Backup: `/root/marizverso-backups/dota86-dev-daily/dota86_dev-20261203T193551Z.dump`.
Bloqueio não exercitado no servidor. Número de defesas ativas ainda não informado.

## Defesas ativas (2026-12-03, saída colada pelo dono)
**2** (sem playtesters, atividade nos últimos 14 dias). O B-009 pede 5 ou mais (revisão r2, R3): não construir ainda.
