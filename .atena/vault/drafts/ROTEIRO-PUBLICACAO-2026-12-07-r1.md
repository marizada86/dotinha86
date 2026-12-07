# Roteiro de publicação no dota86-dev · rascunho r1 (2026-12-07)

Nada foi enviado, publicado nem alterado na VPS. Faltam o commit, o pacote e o push (ver "Falta antes de publicar").

## Situação

- No ar, pelo último registro (06/12): `643e3e05579d`, migrações até `0047`. Conferir na VPS antes de tudo.
- A publicar: `main` em `dc2e7bb`, 15 commits à frente do remoto. Migrações `0048` a `0057`.
- A versão no ar saiu de uma linha de release separada, fora do histórico da `main`. Comparei os arquivos.

## O que a comparação achou

- Nenhuma rota nem comando do que está no ar some.
- **Perda real (corrigida, sem commit):** a nota `2026-12-05.1` ("Coleções, Oficina e Roleta") não estava na `main`; foi devolvida.
- **Muda para o jogador:** o saldo de Marizetes sai do cabeçalho (pedido do dono no B-012). Com a Loja VIP desligada, o cabeçalho fica sem saldo nenhum.
- Entram no site muitos lotes de uma vez (Carreira regional, Pro Net, Diárias, item quebrado, durabilidade nova, defesa reservada, Elenco, Decks). A nota `2026-12-07.5` ("Carreira, Ranked e Decks") cobre o que não tinha nota; texto a aprovar.
- A diferença foi conferida por amostragem nas telas; não é uma revisão linha a linha.

## Migrações que mexem em dados

- `0052`: itens quebrados saem dos decks e ganham 24 h.
- `0053`: durabilidade dos itens é reescalada.

## Interruptores (ficam desligados)

`DOTA86_VIP_SHOP_ENABLED`, `DOTA86_VIP_SHOP_SANDBOX`, `DOTA86_PVP_DIAMONDS_SANDBOX`, `DOTA86_SPONSORSHIP_ON`,
`DOTA86_COMMUNITY_ON`, `DOTA86_FOUNDER_ON`, `DOTA86_MISSIONS_CYCLE_START` (vazio).
Preservar o que já está ligado na VPS: Roleta (`DOTA86_WHEEL_ON`) e Mercado (`DOTA86_MARKET_ENABLED=1`, `DOTA86_MARKET_PILOT_IDS=*`).

## Feito para a publicação (sem commit)

- `data/patch_notes.json`: notas `2026-12-07.5` e `2026-12-05.1`. 6 testes de notas e `test:manual` passam.
- `deploy/compose.pilot-dev.yml`: serviço `janitor` (perfil `pilot-social`). Validado só com `compose config` sobre uma base de mentira; não foi executado como serviço.

## Ensaio do banco (PostgreSQL 17 descartável, 2026-12-07)

Banco criado com a imagem do que está no ar (até `0047`), com 4 contas, 244 cartas, 4 decks e 1 defesa, e migrado com a imagem de `dc2e7bb`.

- `0048` a `0057` aplicam sem erro; contas, cartas, decks e defesa preservados.
- Durabilidade máxima: Comum 3→4, Rara 4→7, Épica 5→9, Lendária 6→11.
- Os 4 itens quebrados ganharam prazo e saíram dos decks.
- A defesa antiga continua reservando as cartas, e o deck dela sai das opções de ataque.
- `me`, `collection`, `decks`, `pvp/defense`, `matches/unseen`, `pve/circuits`, `patch-notes` e `health` responderam 200.
- `broken_expire` roda (0 itens apagados, dentro das 24 h). `check --deploy` só reclamou da chave curta de teste.

Não cobre: o volume e os dados reais, as telas no navegador sobre o banco migrado, o atualizador, o kit do site e a arte.

## Falta antes de publicar

1. Aprovar o texto das notas.
2. Commit, com o bloco do Elenco no `HANDOFF.md` resolvido (o pacote pede árvore limpa), e `python -I tools/package_prod.py`.
3. `git push` (autorização própria).

## Publicação (depois do item 4)

PowerShell no PC, na pasta dos pacotes (trocar `<commit>` e `<data>`):

```powershell
scp Dota86-<commit>.tar Dota86-art-<data>.tar marizada-vps:~/
```

Entrar na VPS. Primeiro, só leitura (commit no ar e arquivos de sobreposição em uso):

```sh
sudo grep '^DOTA86_COMMIT=' /opt/dota86-dev/.env
sudo docker ps --format '{{.Names}} {{.Image}} {{.Status}}'
sudo docker inspect -f '{{.Name}} {{index .Config.Labels "com.docker.compose.project.config_files"}}' $(sudo docker ps -q --filter label=com.docker.compose.project=dota86-dev)
```

Depois, parar o `pilot-operations` e rodar o atualizador (faz backup, migra, troca e volta atrás se falhar):

```sh
sudo docker stop dota86-dev-pilot-operations-1
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-<commit>.tar <sha256> ~/Dota86-art-<data>.tar <sha256 da arte>
```

Em seguida: levar o novo `deploy/compose.pilot-dev.yml` para onde a sobreposição atual está (a leitura acima mostra o caminho),
guardando uma cópia da antiga, e subir `pilot-operations` e `janitor` com o perfil `pilot-social`. O comando exato depende dessa leitura.

## Conferir depois

- Log termina em `PASS dota86-dev atualizado`; `/api/health` 200.
- Roleta, Trocas e Leilão continuam visíveis.
- Entrar com uma conta: Carreira, Decks, Ranked (defesa), Elenco.
- `sudo docker logs --tail 5 <janitor>` sem erro.

## Volta

O atualizador mantém as imagens anteriores e restaura o banco se a falha vier depois da migração. Guardar o nome do dump do log.

## Depois, em separado

Reset das contas: só quando o dono pedir.
