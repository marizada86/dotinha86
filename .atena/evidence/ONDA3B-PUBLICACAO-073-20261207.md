# Onda 3-B · Publicar a trava da Carreira (PLAN-DOTA86-073) · 2026-12-07

Autorização do dono: "Autorizo a onda 3-B". Commit `a9d907763ddc` (código do L0: `43ffdaf`). Sem push.

## Verificado no computador, no commit exato

- API: `makemigrations --check` sem mudanças; 698 testes, OK, 1 pulado.
- Motor: 269 passaram. Web: 21 `npm run test:*` sem falhas e build OK.
- Desde `06da496`: sem migração nova, sem mudança em Dockerfiles, compose, deploy ou dependências.

## Pacote (`.atena/generated/pacotes/`)

- `Dota86-a9d907763ddc.tar` · `9c79ef39b8186fa8232c65cf69f33e83f6543c207ac4229172707ced6bbfdd53`
- `Dota86-art-20261207.tar` · `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9`
- `sobrepor-dota86-dev.sh` · `b6bb1c61c2fd215c80c4699eea8b77852d3e527763de003dc35c935aa2e5c112` (agora exige o Mural
  ligado; só sintaxe conferida nesta versão).

## Publicação

Executada pelo dono; saída colada por ele.

- `PASS dota86-dev atualizado: 06da49667a8c -> a9d907763ddc` às 21:08:51 UTC; sem migrações; sondas OK.
  Backup `dota86_dev-20261207T210702Z.dump` (restauração com `auth_user=2`), cópia no Drive.
- `PASS sobreposições reaplicadas` às 21:10:47 UTC: os cinco serviços em `a9d907763ddc`; Comunidade, Mural, Mercado,
  Roleta, Fundador e carteira ligados.
- Logs: `dota86-dev-atualizar-20261207T210628Z.log`, `dota86-dev-sobrepor-20261207T211002Z.log`.
- Voltar atrás: imagens `06da49667a8c`.

## Aceite das telas

Aprovado pelo dono em 2026-12-07: "o reset funcionou. playtest feito e aprovado".

## Pedido: resetar a conta `Marizada86` ("resete a conta Marizada86", 2026-12-07)

Script `resetar-conta-dota86-dev.sh` (sha256 `10451ee7a5184a3bc49e34b068e573557bbf5bb5c45e33f3835bbb7125201327`): usa
`sandbox.reset_account`, com backup e confirmação. Ensaiada a parte Python numa conta de teste local (35 cartas e 1 deck
para 0; Carreira de aberta para trancada). Execução na VPS: o dono informou que funcionou
(saída não colada).
