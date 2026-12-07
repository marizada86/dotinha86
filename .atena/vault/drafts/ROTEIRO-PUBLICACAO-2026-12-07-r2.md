# Roteiro de publicação no dota86-dev · r2 (2026-12-07)

Substitui a r1. Pacote gerado, **sem o Mural** (decisão do dono). **Executado em 07/12** (`evidence/PUBLICACAO-070-3191fc4.md`).

## Pacote

Em `.atena/generated/pacotes/` (fora do git):

| Arquivo | sha256 |
|---|---|
| `Dota86-3191fc42278c.tar` | `5aee905f101c075b1a56335bac31e2b1d435f514bb3a616597b9c270384151c2` |
| `Dota86-art-20261207.tar` | `c9bd05e09095246cb2cf67844fb7387eb5a9cde689eb6f3c7dd87c2858dcdc5f` |

Commit `3191fc42278c`, última migração `0057`. Gerado de um clone limpo, porque a árvore de trabalho tem o Mural sem commit. Código conferido antes do commit: motor 262, API 675 (1 pulado), `test:*` do front e build.

## Situação do que está no ar

Conferido pelo dono na VPS em 07/12: `643e3e05579d` na web, API, worker e `pilot-operations`. Migrações até `0047` pelo registro anterior.

Lido na VPS em 07/12: `compose.yaml` igual ao do kit; os dois tar com sha256 conferido; o atualizador da VPS já para e recria o worker da carteira, mas usa só o `compose.yaml`. Reaplicar depois `compose.pilot-dev.yml` e `compose.wheel-dev.yml`, com `.env.pilot-social`. **Não** reaplicar `compose.b004-wallet-pause.yml`: é a pausa de compras do B-004, já retirada da web.

## Muda para o jogador

- Carreira nova até o TI. **Todas as contas que já existem entram com o Pro Net dispensado** e começam no Campeonato Regional, depois de escolher a região. Quem já tinha fechado o Circuito Amador não recebe de novo o baú de fechamento.
- Itens quebrados saem dos decks e ganham 24 h (`0052`); durabilidade reescalada (`0053`).
- Ranked só abre com defesa ativa.
- O saldo de Marizetes sai do cabeçalho; com a Loja VIP desligada, o cabeçalho fica sem esse saldo.
- Notas `2026-12-07.5` e `2026-12-05.1` (texto aprovado).
- A Carreira está difícil nas Eliminatórias (calibração adiada pelo dono).

## Ensaio do banco (PostgreSQL 17 descartável, 2026-12-07)

Banco criado com a imagem do que está no ar (`0047`), 3 contas, 183 cartas, 3 decks e 1 defesa; migrado com a imagem do pacote.

- `0048` a `0057` aplicam sem erro; contas, cartas, decks e defesa preservados; `makemigrations --check` sem mudanças.
- Durabilidade máxima: Comum 3→4, Rara 4→7, Épica 5→9, Lendária 6→11. Os 3 itens quebrados ganharam prazo e saíram dos decks.
- `me`, `collection`, `decks`, `pve/circuits`, `patch-notes`, `health`, `pvp/defense`, `matches/unseen`, `guide` e `achievements` responderam 200.
- Conta sem avanço salvo e conta antiga: escolhem a região e começam no Regional.
- Uma conta inventada no meio do Pro Net voltou ao desafio 1. Não ocorre no ar: a versão publicada não tem o Pro Net nem grava esse avanço.
- `broken_expire` roda.

Não cobre: o volume e os dados reais, as telas no navegador sobre o banco migrado, o atualizador, o kit do site e o `janitor` na VPS.

## Interruptores (ficam desligados)

`DOTA86_VIP_SHOP_ENABLED`, `DOTA86_VIP_SHOP_SANDBOX`, `DOTA86_PVP_DIAMONDS_SANDBOX`, `DOTA86_SPONSORSHIP_ON`,
`DOTA86_COMMUNITY_ON`, `DOTA86_FOUNDER_ON`, `DOTA86_MISSIONS_CYCLE_START` (vazio).
Preservar o que já está ligado na VPS: Roleta (`DOTA86_WHEEL_ON`) e Mercado (`DOTA86_MARKET_ENABLED=1`, `DOTA86_MARKET_PILOT_IDS=*`).

## Publicação

PC, em `.atena/generated/pacotes` (a sobreposição é a de dentro do pacote; sha256 `1511963827d2f263e415014797fe7a7ad5eab7d866e9abbdc0b89853b63fcd46`):

```powershell
scp compose.pilot-dev.yml marizada-vps:~/
```

VPS, atualização:

```sh
sudo docker stop dota86-dev-pilot-operations-1
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-3191fc42278c.tar 5aee905f101c075b1a56335bac31e2b1d435f514bb3a616597b9c270384151c2 ~/Dota86-art-20261207.tar c9bd05e09095246cb2cf67844fb7387eb5a9cde689eb6f3c7dd87c2858dcdc5f
```

VPS, só se terminar em `PASS dota86-dev atualizado`:

```sh
sudo cp -p /opt/dota86-dev/compose.pilot-dev.yml /opt/dota86-dev/compose.pilot-dev.yml.pre-3191fc42278c
echo "1511963827d2f263e415014797fe7a7ad5eab7d866e9abbdc0b89853b63fcd46  $HOME/compose.pilot-dev.yml" | sha256sum -c - && sudo cp ~/compose.pilot-dev.yml /opt/dota86-dev/compose.pilot-dev.yml
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml -f /opt/dota86-dev/compose.pilot-dev.yml -f /opt/dota86-dev/compose.wheel-dev.yml --env-file /opt/dota86-dev/.env --env-file /opt/dota86-dev/.env.pilot-social --profile pilot-social up -d --wait api web pilot-operations janitor
```

Se o atualizador falhar (ele volta sozinho para `643e3e05579d`): reaplicar com a sobreposição antiga, sem `janitor`.

```sh
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml -f /opt/dota86-dev/compose.pilot-dev.yml -f /opt/dota86-dev/compose.wheel-dev.yml --env-file /opt/dota86-dev/.env --env-file /opt/dota86-dev/.env.pilot-social --profile pilot-social up -d --wait api web pilot-operations
```

Ensaio local (07/12): a sobreposição nova sobre uma base mínima, em `DEBUG=0`, subiu `api`, `pilot-operations` e `janitor`.

## Conferir depois

- Log termina em `PASS dota86-dev atualizado`; `/api/health` 200.
- Roleta, Trocas e Leilão continuam visíveis.
- Entrar com uma conta: Carreira (escolher região), Decks, Ranked (defesa), Elenco.
- `sudo docker logs --tail 5 dota86-dev-janitor-1` sem erro.

## Volta

O atualizador mantém as imagens anteriores e restaura o banco se a falha vier depois da migração. Guardar o nome do dump do log.

## Em separado

- `git push` para o GitHub: autorização própria; a publicação por tar não depende dele.
- Reset das contas: só quando o dono pedir.
