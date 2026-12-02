---
id: PASSAGEM-DOTA86-SITE-CDE908A
status: DRAFT (aguarda o dono levar à conversa do site; nada aqui altera o repositório do site)
date: 2026-12-01
from: frente Dota86 (D:/dev/marizverso/games/dota86)
to: conversa do site (D:/dev/marizverso.com, kit `workspace/marizverso-2.0/B-D4-dota86-dev/`)
responde_a: PROMPT-NOVA-VERSAO-DOTA86-DEV.md; handoff B-D0 §4 (arte)
---
# Passagem: nova versão do dota86-dev (cde908a) com arte oficial

## 1. Emenda ao §4 da B-D0 e à D4 do plano do site (decisão do dono, 2026-12-01)

Enquanto o jogo estiver em testes, o dota86-dev usa **arte oficial** (heróis, itens, logos dos times e fotos dos pros).
Vale `DOTA86_ART=official`. A arte **nunca** vai no tar do commit: vai num segundo pacote, extraído por cima antes do
`docker build`. Para voltar ao procedural: `DOTA86_ART=procedural` **e** reconstruir a web sem o pacote de arte
(`package_prod.py --no-art`); mudar só a variável não tira os arquivos de `/art/official/`.
Mantêm-se `noindex`, a faixa "Ambiente de teste" e o aviso de © no rodapé do app. O site precisa registrar a emenda.

## 2. Pacotes (em `D:\dev\marizverso\games\dota86\.atena\generated\pacotes\`)

| Arquivo | sha256 |
|---|---|
| `Dota86-cde908a2def4.tar` (1,7 MB, commit `cde908a2def4f2ac9c22a054d67f45f67cead420`) | `886912cd97ae165756c5330b6a571bca3a9048dc49b61a9be0cce802a77b41da` |
| `Dota86-art-20261202.tar` (10,4 MB; 60 heróis, 76 itens, 9 logos, 56 fotos + `art_manifest.json`) | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` |

(A data do tar de arte é UTC.) `MANIFEST-cde908a2def4.txt` traz `arte=DOTA86_ART=official; imagens no pacote de arte …`.

## 3. O que mudou para o servidor

- **Migrações novas: 0016–0019**, todas aditivas (`AddField` com padrão, `CreateModel`, `AddConstraint`). Nada destrutivo.
- **Sem** dependência, variável de ambiente ou segredo novos. `requirements.txt`, `settings.py` e `deploy/nginx.conf` iguais aos de `69e35fe`.
- Para o jogador: coleção com filtros e fundir em lote, trava de cartas, sorte acumulada, 28 coleções completas, "Pedir
  personagem" (`#/pedidos`; o dono decide no Django admin), arte oficial nas cartas.
- Aviso da renovação semanal de Marizetes **ainda não implementado** (a carteira está desligada); vem no pacote da carteira.
- A Aurora não tem logo oficial (decisão do PLAN-015): aparece o brasão. É esperado.

> **Atualização:** o patch completo e testado em parte (script, compose, `.patch` e o texto para colar na conversa do site) está em
> `site-patch-cde908a/` e no `PEDIDO-para-conversa-do-site-dota86-dev-cde908a.md`. O diff abaixo é o resumo; vale o patch.
> Os destinos de `scp` do §5 mudaram: ver §4 do pedido (script em `~/atena-ops/`, compose e SHA256SUMS em `~/atena-ops/dota86-dev/`).

## 4. O que o kit do site precisa mudar (hoje o `atualizar.sh` recusa este pacote)

Três travas atuais do `dota86-dev-atualizar.sh` + o compose:

1. `grep -q '^arte=DOTA86_ART=procedural'` falha com `arte=DOTA86_ART=official`.
2. O script só extrai um tar: sem o de arte a web sobe sem imagens e, com `official`, as cartas caem na arte procedural.
3. O `find ... -path '*/art/official*'` do passo 0 reprovaria o conteúdo do tar de arte se rodasse depois da extração.
4. `compose.yaml` fixa `DOTA86_ART: procedural` e o script não troca o compose.

Proposta (a conversa do site decide a forma):

```diff
 compose.yaml (serviço api)
-      DOTA86_ART: procedural                 # D4
+      DOTA86_ART: ${DOTA86_ART:-procedural}  # D4 emendada; o .env decide (padrão seguro = procedural)

 dota86-dev-atualizar.sh
-PKG=${1:?caminho do pacote}; SUM=${2:?sha256 do pacote}
+PKG=${1:?caminho do pacote}; SUM=${2:?sha256 do pacote}; ART=${3:-}; ARTSUM=${4:-}   # arte opcional (par tar + sha256)
 ...
 echo "$SUM  $PKG" | sha256sum -c -
+[ -z "$ART" ] || echo "$ARTSUM  $ART" | sha256sum -c -
 ...
 BAD=$(find "$W" ...)   # fica ANTES de extrair a arte: só o tar do commit é conferido
-grep -q '^arte=DOTA86_ART=procedural' "$W/MANIFEST.txt" || { ...FAIL...; }
+if [ -n "$ART" ]; then
+  grep -q '^arte=DOTA86_ART=official' "$W/MANIFEST.txt" || { echo "FAIL MANIFEST não declara official"; exit 1; }
+  tar -xf "$ART" -C "$W"; [ -f "$W/web/public/art/official/art_manifest.json" ] || { echo "FAIL tar de arte sem manifesto"; exit 1; }
+  ARTMODE=official
+else
+  grep -q '^arte=DOTA86_ART=procedural' "$W/MANIFEST.txt" || { echo "FAIL MANIFEST sem arte=procedural (faltou o tar de arte?)"; exit 1; }
+  ARTMODE=procedural
+fi
 ...
 passo 3 (depois do cp .env.pre-$COMMIT):
+install -o root -g root -m 640 $SRC/compose.yaml $OPT/compose.yaml      # compose novo (scp + SHA256SUMS atualizados)
+grep -q '^DOTA86_ART=' $OPT/.env && sed -i "s/^DOTA86_ART=.*/DOTA86_ART=$ARTMODE/" $OPT/.env || echo "DOTA86_ART=$ARTMODE" >> $OPT/.env
 rollback():
+  [ -f $OPT/.env.pre-$COMMIT ] && cp -p $OPT/.env.pre-$COMMIT $OPT/.env   # volta commit E arte
 passo 4 (depois de "API alcança a Central"):
+[ "$(dc exec -T api python manage.py shell -c 'from django.conf import settings;print(settings.DOTA86_ART)' | tail -n 1 | tr -d '\r')" = "$ARTMODE" ] && echo "PASS DOTA86_ART=$ARTMODE" || { echo "FAIL DOTA86_ART"; false; }
 passo 5 (sondas), só com official:
+/art/official/art_manifest.json = 200 e, tirando um nome de cada lista do manifesto (heroes, items, teams, pros), cada
+arquivo = 200 com Content-Type image/png ou image/jpeg
```

Observações: o `atualizar.sh` **nunca rodou na VPS** (só `bash -n`): faça `shellcheck` e um ensaio antes. Os hashes do
`SHA256SUMS` do kit mudam (script e compose). Para o ensaio, o rollback com migração restaura o banco do backup do passo 2.

## 5. Comandos do dono (PowerShell do PC), depois que o site entregar o kit ajustado

```
cd D:\dev\marizverso.com\workspace\marizverso-2.0\B-D4-dota86-dev
scp dota86-dev-atualizar.sh compose.yaml SHA256SUMS marizada-vps:~/atena-ops/dota86-dev/   # confirme o destino do kit na VPS
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-cde908a2def4.tar marizada-vps:~/
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261202.tar marizada-vps:~/
ssh marizada-vps
```

Na VPS:

```
sha256sum ~/Dota86-cde908a2def4.tar ~/Dota86-art-20261202.tar
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-cde908a2def4.tar 886912cd97ae165756c5330b6a571bca3a9048dc49b61a9be0cce802a77b41da ~/Dota86-art-20261202.tar a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604
```

(O 3º e o 4º argumentos só valem depois do ajuste da §4.) Cole o final do log (`~/atena-ops/dota86-dev-atualizar-<data>.log`).

## 6. Antes da janela

- Dono faz o teste de login no que está no ar (`69e35fe`), com conta comum, PC e celular (B-D5 ainda não confirmado).
- Se a Central for trocada pela "versão corrigida do Marizverso", ela vai primeiro; conferir o cliente `dota86` e o retorno
  `https://dota86-dev.marizverso.com/api/auth/federation/callback`. O passo 4 do script já testa que a API alcança o emissor.
- Não juntar a janela com o reinício pendente da VPS (52 atualizações); disco 78% (22 GB livres) comporta as imagens novas.

## 7. Aceite (B-D5 ampliado)

Conta comum: login → pacote de 5 baús → Guia → Coleção (filtros, fundir em lote, aba Coleções, travar) → Pedir personagem →
Arena. Conferir: herói e item com imagem oficial; logo do time; foto de pro; brasão na Aurora; faixa de teste; aviso de ©.
