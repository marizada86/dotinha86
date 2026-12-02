---
id: PEDIDO-SITE-DOTA86-DEV-CDE908A
status: DRAFT (o dono cola o texto da §0 na conversa do site; nada aqui altera o repositório do site)
date: 2026-12-01
from: frente Dota86 (D:/dev/marizverso/games/dota86)
to: conversa do site (D:/dev/marizverso.com, kit workspace/marizverso-2.0/B-D4-dota86-dev/)
contexto: PASSAGEM-DOTA86-para-site-pacote-cde908a-arte-oficial.md (mesma pasta), evidência .atena/evidence/DEV-r2.md
---
# Pedido ao site: aceitar o pacote cde908a com arte oficial no dota86-dev

## 0. Texto para colar na conversa do site

> Atena, a frente Dota86 entregou o pacote `cde908a` para o dota86-dev (migrações 0016–0019, aditivas; sem variável, segredo
> ou dependência nova) **com arte oficial**, por decisão do dono em 2026-12-01 (emenda à D4 do plano e ao §4 da B-D0).
> O `dota86-dev-atualizar.sh` do kit B-D4 recusa esse pacote (exige `arte=DOTA86_ART=procedural`, só extrai um tar, não
> troca o compose, que fixa `DOTA86_ART: procedural`). A frente Dota86 deixou um patch **pronto e testado em parte** em
> `D:\dev\marizverso\games\dota86\.atena\vault\drafts\site-patch-cde908a\` (`novo/dota86-dev-atualizar.sh`,
> `novo/compose.yaml`, os `.patch` e `orig/` para conferência). Revise e, se aprovar, aplique no kit; **não** altere
> segredos, Central nem a VPS por conta disso. Em ordem:
> 1. Conferir que `orig/` é idêntico ao kit atual (sha256 na §3 do pedido) e revisar os `.patch`.
> 2. Aplicar no kit (`workspace/marizverso-2.0/B-D4-dota86-dev/`), atualizar o `SHA256SUMS` e rodar `bash -n` e `shellcheck`
>    (a frente Dota86 não tem shellcheck: só `bash -n`).
> 3. Ensaiar o script de ponta a ponta o mais perto possível da VPS (ao menos os passos 0–1 com os dois tar reais), já que
>    ele **nunca rodou na VPS**.
> 4. Registrar a emenda da arte (D4/§4 B-D0) no plano e na evidência do dota86-dev; atualizar o
>    `PROMPT-NOVA-VERSAO-DOTA86-DEV.md` (hoje diz "procedural, nunca arte oficial").
> 5. Devolver ao dono os comandos finais (scp + `sudo bash …`) e o `SHA256SUMS` novo. Checkpoint do dono antes da janela.

## 1. O que o patch muda (e por quê)

| Ponto | Hoje | Patch |
|---|---|---|
| Argumentos | `<tar> <sha>` | `<tar> <sha> [<tar-arte> <sha-arte>]`; sem os dois últimos, comportamento de antes (procedural) |
| Regra do MANIFEST | exige `arte=DOTA86_ART=procedural` | com tar de arte: exige `arte=DOTA86_ART=official`; sem: exige `procedural` (mensagem diz que faltou o tar de arte) |
| Filtro de proibidos (`.env*`, `art/official`, `node_modules`) | depois de extrair o tar | continua só no tar do commit, **antes** de extrair a arte |
| Tar de arte | não existe | sha256 conferido; todos os caminhos precisam estar em `web/public/art/official/`; precisa ter `art_manifest.json`; extraído em `$W` antes do `docker build` |
| Kit | não relê | passo 0: `$SRC/compose.yaml` presente e `SHA256SUMS` conferido (como no instalar) |
| `.env` | só `DOTA86_COMMIT` | passo 3 grava `DOTA86_ART=official\|procedural`; cópias `.env.pre-<commit>` **e** `compose.yaml.pre-<commit>` |
| Compose | `DOTA86_ART: procedural` | `${DOTA86_ART:-procedural}` (padrão seguro); reinstalado a partir do kit no passo 3 |
| Rollback | volta só o commit (sed) | restaura `.env` e `compose.yaml` das cópias (commit **e** arte), depois sobe a imagem anterior |
| Passo 4 | API alcança a Central | + confere `settings.DOTA86_ART` dentro da API |
| Passo 5 | sondas gerais | + com `official`: `/art/official/art_manifest.json` e 1 herói, 1 item, 1 time e 1 pro devolvem 200 com `image/png` ou `image/jpeg` |

Testado pela frente Dota86 com os tar reais: o filtro de proibidos passa antes da arte, o MANIFEST `official` é aceito, o tar
de arte tem 202 arquivos todos sob `web/public/art/official/`, e o sorteio da amostra de sondas devolve os quatro caminhos
(`heroes/abyssal_underlord.png`, `items/abyssal_blade.png`, `teams/111474.png`, `pros/33.png`). Não testado: tudo o que
precisa de Docker na VPS, sudo, backup e Central.

## 2. Pontos que o site deve decidir

1. **Compose reinstalado a cada atualização** (o patch reinstala o do kit). Alternativa: só na primeira vez com arte.
2. **Padrão do compose = procedural**: se alguém rodar o script sem o tar de arte, a arte volta a procedural (e a web sem
   arte). É o comportamento seguro, mas rebaixa a arte sem avisar; o script imprime `arte: procedural`.
3. **Amostra de sondas = 4 arquivos.** Se quiserem varrer todos (201), é um loop sobre o manifesto.
4. O rollback restaura o compose anterior; se o kit mudar outras coisas no compose no futuro, rever.

## 3. Hashes

| Arquivo | sha256 |
|---|---|
| `orig/dota86-dev-atualizar.sh` (cópia do kit em 2026-12-01 22:11) | `fd3f80d3500b76461acdef20d1cc8ecb322df7d1f3b5849880835adb7e924640` |
| `orig/compose.yaml` | `61c828ef62d16d1146b2ea5075db29206ce401b07d223db8dcffe49f3ca627e2` |
| `novo/dota86-dev-atualizar.sh` | `988767f40d7b8c1ad1a7711b49f0a752ff73cbead3fe0bbb459def7e87136291` |
| `novo/compose.yaml` | `7089a37f514bc0a9461fc2d8806eecf8f3d52c7fd47bd4592b2c371d6bcf950e` |
| `Dota86-cde908a2def4.tar` | `886912cd97ae165756c5330b6a571bca3a9048dc49b61a9be0cce802a77b41da` |
| `Dota86-art-20261202.tar` | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` |

## 4. Comandos do dono depois que o site aprovar e atualizar o kit (PowerShell do PC)

Onde cada arquivo cai na VPS (como em `instalar.sh`: `SRC=~/atena-ops/dota86-dev`): o script vai em `~/atena-ops/`;
`compose.yaml` e `SHA256SUMS` vão em `~/atena-ops/dota86-dev/`.

```
cd D:\dev\marizverso.com\workspace\marizverso-2.0\B-D4-dota86-dev
scp dota86-dev-atualizar.sh marizada-vps:~/atena-ops/
scp compose.yaml SHA256SUMS marizada-vps:~/atena-ops/dota86-dev/
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-cde908a2def4.tar marizada-vps:~/
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261202.tar marizada-vps:~/
ssh marizada-vps
```

Na VPS:

```
sha256sum ~/Dota86-cde908a2def4.tar ~/Dota86-art-20261202.tar ~/atena-ops/dota86-dev-atualizar.sh
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-cde908a2def4.tar 886912cd97ae165756c5330b6a571bca3a9048dc49b61a9be0cce802a77b41da ~/Dota86-art-20261202.tar a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604
```

Se o kit do site mudar o script depois do patch, o hash de `dota86-dev-atualizar.sh` acima deixa de valer: usar o do site.

## 5. Antes da janela (do dono)

Login de teste no que está no ar (`69e35fe`), conta comum, PC e celular; "versão corrigida do Marizverso" (Central) primeiro,
se for trocada; não juntar com o reinício pendente da VPS. Aceite: ver §7 da passagem.
