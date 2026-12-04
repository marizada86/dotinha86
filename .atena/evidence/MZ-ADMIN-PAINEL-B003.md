# PLAN-MZ-ADMIN-PAINEL-20261203 · B-003 (pacotes), 2026-12-03

Aprovação do dono no chat: "Autorizo os dois" (commit local do B-002; início do B-003 com a suíte, os dois pacotes e o
push da `release/rc6i`). **Janelas na VPS pendentes (dono).** Jogo sem push.

## Commits
Jogo `03a71ba` (sobre `94b795c`, o que está no ar). Central `490db1d6` e `03e1e5ea`; `origin/release/rc6i` = `03e1e5ea`.

## Testes (cópia limpa do commit do jogo)
Motor: 217 OK. API: 439, 1 pulado, 2 falhas em `test_founder` por variáveis do `docker-compose.override.yml` local;
sem elas `test_founder` passa (10/10).

## Pacote do jogo (`.atena/generated/pacotes/`), migração nova `0036`
- `Dota86-03a71ba518bf.tar` · `cbf09ef1b803587657f4500c6d3c6b280954cb35559a05abf9d80cd3cf06f3e2`
- `Dota86-art-20261204.tar` · `d535a896f463c55ea1b70ffd4c1c87b567ae78dba70cb5d94d3228eba1fb081a` (regerado; substituiu o arquivo local de mesmo nome)

## Pacote da Central (`workspace/marizverso-2.0/B-D1-Central-rc6i/`)
`Central-rc6i-03e1e5ea.tar`, `central-rc6i.sh`, `central-rc6i-rollback.sh`, `central-rc6i-flags.sh`, `SHA256SUMS.rc6i`.
Sem migração, variável ou segredo novo. Conferido: `sha256sum -c`, `bash -n`. **Não executado:** imagem Docker (não há a
base `rc6h` neste PC), janela e rollback.

## Ordem
1. Jogo. 2. Central. Voltar a Central não retira admins já concedidos.

## Publicado pelo dono (2026-12-04 UTC, log colado na conversa)
Substitui o "Janelas pendentes" e o "Não executado" para imagem e janela. Rollback não executado.
- Jogo: `PASS dota86-dev atualizado: 94b795cfddae -> 03a71ba518bf` (01:14:01), migração `0036` aplicada. Backup
  `dota86_dev-20261204T011223Z.dump`. Log `dota86-dev-atualizar-20261204T011218Z.log`.
- Central: `PASS rc6i em produção` (01:16:14); 9 verificadores na imagem (`verify-admin-role` 30, `verify-metrics` 45);
  backup `central-20261204T011545Z.tar` (Drive ok); 10 contas preservadas; 0 vínculos do Discord; 1 papel no banco;
  consulta de métricas ao dota86-dev: 200. Anterior `compose.yaml.rc6h`. Log `central-rc6i-20261204T011416Z.log`.
- O `scp` do PC foi rodado dentro da VPS e falhou sem efeito; o pacote já estava lá e o hash conferiu.

Pendente (dono): ver os dois cartões; conceder e remover um admin de teste; conferir o e-mail.

Conferência no uso: o dono confirmou ("Sim, tudo certo", 2026-12-03). **B-003 concluído; plano concluído.**
