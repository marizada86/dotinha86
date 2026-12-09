#!/usr/bin/env bash
# B-D4: ATUALIZA o dota86-dev para um novo pacote da frente Dota86 (a primeira instalação é dota86-dev-instalar.sh).
# Passos: 0) conferências (pacote, contrato, stack atual saudável, sem .env/arte oficial);
# 1) imagens novas (tag = commit; as anteriores ficam para o rollback);
# 2) BACKUP do banco (dota86-dev-backup, com Drive) — precisa terminar PASS, senão nada muda;
# 3) migrações com a imagem nova (contêiner avulso); 4) troca api + web; 5) sondas públicas.
# Falha depois do passo 3 => rollback: volta o commit anterior e, se houve migração, restaura o banco do backup feito no passo 2.
# Com a carteira ligada (DOTA86_WALLET_ENABLED=1 no .env) o worker é parado antes das migrações e recriado com a imagem nova; as flags da carteira NÃO mudam aqui.
# Os segredos (/opt/dota86-dev/secrets) NÃO mudam aqui. O compose.yaml é reinstalado a partir do kit (conferido pelo SHA256SUMS);
# a arte (DOTA86_ART) vem do .env: "official" só com o pacote de arte (3º e 4º argumentos), senão "procedural".
# Uso: sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-<commit>.tar <sha256> [~/Dota86-art-<data>.tar <sha256 da arte>]
set -Eeuo pipefail
[ "$(id -u)" = 0 ] || { echo "Rode com sudo"; exit 1; }
PKG=${1:?caminho do pacote}; SUM=${2:?sha256 do pacote}; ART=${3:-}; ARTSUM=${4:-}
[ -z "$ART" ] || [ -n "$ARTSUM" ] || { echo "FAIL informe o sha256 do pacote de arte (4º argumento)"; exit 1; }
H=/home/samanta-admin; TS=$(date -u +%Y%m%dT%H%M%SZ); LOG=$H/atena-ops/dota86-dev-atualizar-$TS.log
exec > >(tee "$LOG") 2>&1
step(){ echo; echo "== $(date -u +%H:%M:%S) $*"; }
OPT=/opt/dota86-dev; HOST=dota86-dev.marizverso.com; SRC=$H/atena-ops/dota86-dev
code(){ curl -s -o /dev/null -m 15 -w '%{http_code}' "$@"; }
dc(){ docker compose --project-directory $OPT -f $OPT/compose.yaml --env-file $OPT/.env "$@"; }

step "0. conferências"
echo "$SUM  $PKG" | sha256sum -c -
[ -z "$ART" ] || echo "$ARTSUM  $ART" | sha256sum -c -
[ -f $SRC/compose.yaml ] || { echo "FAIL falta $SRC/compose.yaml (kit do site)"; exit 1; }
(cd $SRC && sha256sum -c SHA256SUMS --ignore-missing --quiet) && echo "PASS arquivos do kit conferidos"
[ -s $OPT/.env ] && [ -s $OPT/secrets/api.env ] || { echo "FAIL o dota86-dev ainda não foi instalado (use dota86-dev-instalar.sh)"; exit 1; }
OLD=$(sed -n 's/^DOTA86_COMMIT=//p' $OPT/.env); [ -n "$OLD" ] || { echo "FAIL .env sem DOTA86_COMMIT"; exit 1; }
for s in db api web; do
  ST=$(docker inspect -f '{{.State.Health.Status}}' "$(dc ps -q $s)" 2>/dev/null || echo ausente)
  [ "$ST" = healthy ] || { echo "FAIL $s não está saudável ($ST): corrija antes de atualizar"; exit 1; }
done
echo "no ar agora: commit $OLD"
WALLET_ON=$(sed -n 's/^DOTA86_WALLET_ENABLED=//p' $OPT/.env | tail -n 1); echo "carteira no .env: ${WALLET_ON:-0}"
W=$(mktemp -d); tar -xf "$PKG" -C "$W"
for f in Dockerfile.api Dockerfile.web MANIFEST.txt; do [ -f "$W/$f" ] || { echo "FAIL pacote sem $f (contrato B-D0 §8)"; exit 1; }; done
COMMIT=$(sed -n 's/^commit=\([0-9a-f]\{7,40\}\)$/\1/p' "$W/MANIFEST.txt" | head -n 1 | cut -c1-12); [ -n "$COMMIT" ] || { echo "FAIL MANIFEST sem commit="; exit 1; }
[ "$COMMIT" != "$OLD" ] || { echo "FAIL o commit $COMMIT já está no ar"; exit 1; }
echo "pacote: commit $COMMIT"; grep -E '^(ultima_migracao|arte|python=gunicorn)' "$W/MANIFEST.txt" | sed 's/^/  /'
# o filtro de proibidos vale só para o tar do commit: roda ANTES de extrair a arte
BAD=$(find "$W" \( -name '.env*' -o -path '*/art/official*' -o -name node_modules \)); [ -z "$BAD" ] || { echo "FAIL pacote contém .env, node_modules ou arte oficial"; exit 1; }
if [ -n "$ART" ]; then
  grep -q '^arte=DOTA86_ART=official' "$W/MANIFEST.txt" || { echo "FAIL o MANIFEST não declara DOTA86_ART=official (o tar de arte só vale com ele)"; exit 1; }
  tar -xf "$ART" -C "$W"
  [ -f "$W/web/public/art/official/art_manifest.json" ] || { echo "FAIL o tar de arte não traz web/public/art/official/art_manifest.json"; exit 1; }
  OUT=$(tar -tf "$ART" | grep -vE '^web/public/art/official/' || true); [ -z "$OUT" ] || { echo "FAIL o tar de arte tem caminhos fora de web/public/art/official/"; exit 1; }
  ARTMODE=official; echo "arte: official ($(find "$W/web/public/art/official" -type f | wc -l) arquivos)"
else
  grep -q '^arte=DOTA86_ART=procedural' "$W/MANIFEST.txt" || { echo "FAIL o MANIFEST declara arte oficial e faltou o tar de arte (3º e 4º argumentos)"; exit 1; }
  ARTMODE=procedural; echo "arte: procedural"
fi

step "1. imagens novas"
docker build -q -t dota86-api:$COMMIT -f "$W/Dockerfile.api" "$W"
docker build -q -t dota86-web:$COMMIT -f "$W/Dockerfile.web" "$W"
[ "$(docker run --rm --network none --entrypoint sh dota86-api:$COMMIT -c 'id -u')" != 0 ] && echo "PASS api sem root" || { echo "FAIL a imagem da api roda como root"; exit 1; }

step "2. backup do banco (precisa passar)"
/usr/local/sbin/dota86-dev-backup
grep -q '^PASS ' /root/marizverso-backups/dota86-dev-daily/LAST_STATUS || { echo "FAIL backup não passou: nada foi alterado"; exit 1; }
cat /root/marizverso-backups/dota86-dev-daily/LAST_STATUS
DUMP=$(ls -1t /root/marizverso-backups/dota86-dev-daily/dota86_dev-*.dump | head -n 1); echo "dump de segurança: $DUMP"

MIGRATED=0
rollback(){ echo; echo "!! FALHA — rollback para o commit $OLD"
  dc stop web api >/dev/null 2>&1 || true
  [ "${WALLET_ON:-0}" != 1 ] || dc --profile wallet stop worker >/dev/null 2>&1 || true
  if [ "$MIGRATED" = 1 ]; then echo "restaurando o banco do backup do passo 2"
    docker exec -i "$(dc ps -q db)" pg_restore -U dota86 -d dota86 --clean --if-exists --no-owner --exit-on-error < "$DUMP" && echo "banco restaurado" || echo "ATENÇÃO: restauração do banco falhou; o dump está em $DUMP"; fi
  # volta commit, arte e compose do estado anterior (cópias feitas no passo 3); sem cópia, só o commit
  if [ -f $OPT/.env.pre-$COMMIT ]; then cp -p $OPT/.env.pre-$COMMIT $OPT/.env; else sed -i "s/^DOTA86_COMMIT=.*/DOTA86_COMMIT=$OLD/" $OPT/.env; fi
  [ ! -f $OPT/compose.yaml.pre-$COMMIT ] || cp -p $OPT/compose.yaml.pre-$COMMIT $OPT/compose.yaml
  dc up -d --wait api web || true
  [ "${WALLET_ON:-0}" != 1 ] || dc --profile wallet up -d worker || true
  for s in db api web; do docker inspect -f '{{.Name}} {{.Config.Image}} {{.State.Health.Status}}' "$(dc ps -q $s)" || true; done
  echo "dota86-dev $(code https://$HOST/) | Central $(code https://marizverso.com/)"
  echo "ROLLBACK concluído. Log: $LOG"; chown samanta-admin:samanta-admin "$LOG"; }
trap rollback ERR

step "3. migrações com a imagem nova"
cp -p $OPT/.env $OPT/.env.pre-$COMMIT; cp -p $OPT/compose.yaml $OPT/compose.yaml.pre-$COMMIT
sed -i "s/^DOTA86_COMMIT=.*/DOTA86_COMMIT=$COMMIT/" $OPT/.env
if grep -q '^DOTA86_ART=' $OPT/.env; then sed -i "s/^DOTA86_ART=.*/DOTA86_ART=$ARTMODE/" $OPT/.env; else echo "DOTA86_ART=$ARTMODE" >> $OPT/.env; fi
install -o root -g root -m 640 $SRC/compose.yaml $OPT/compose.yaml
dc config -q && echo "PASS compose"
[ "${WALLET_ON:-0}" != 1 ] || { dc --profile wallet stop worker && echo "worker parado para a migração"; }
# MIGRATED=1 só se o migrate aplicou algo (ou falhou no meio): sem migração, o rollback NÃO restaura o banco (preserva gravações)
MIG=$(mktemp); MRC=0
dc run --rm --no-deps -T api python manage.py migrate --noinput >"$MIG" 2>&1 || MRC=$?
tail -n 6 "$MIG"
if grep -q 'Applying ' "$MIG" || [ "$MRC" != 0 ]; then MIGRATED=1; echo "migrações aplicadas: rollback restaurará o banco"; else echo "sem migrações novas: rollback não restaura o banco"; fi
rm -f "$MIG"; [ "$MRC" = 0 ] || false
[ "$(dc run --rm --no-deps -T api python manage.py shell -c 'from django.conf import settings;print(settings.DEBUG)' | tail -n 1 | tr -d '\r')" = False ] && echo "PASS DEBUG=False" || { echo "FAIL DEBUG não é False"; false; }
dc run --rm --no-deps -T api python manage.py check --deploy 2>&1 | tail -n 4 || true

step "4. troca api e web"
dc up -d --wait api web
if [ "${WALLET_ON:-0}" = 1 ]; then
  dc --profile wallet up -d --force-recreate worker
  sleep 8; WS=$(docker inspect -f '{{.State.Status}} {{.RestartCount}} {{.Config.Image}}' "$(dc --profile wallet ps -q worker)")
  [ "$WS" = "running 0 dota86-api:$COMMIT" ] && echo "PASS worker no ar com a imagem nova ($WS)" || { echo "FAIL worker: $WS"; false; }
fi
for s in db api web; do docker inspect -f '{{.Name}} {{.Config.Image}} {{.State.Health.Status}}' "$(dc ps -q $s)"; done
FM=$(dc exec -T api python manage.py shell -c "from game import federation as F; m=F.configured().metadata(); print('ISSUER', m['issuer'])" 2>&1 | tail -n 1 | tr -d '\r')
[ "$FM" = "ISSUER https://marizverso.com/api/account-auth" ] && echo "PASS API alcança a Central" || { echo "FAIL a API não alcança a Central"; false; }
AM=$(dc exec -T api python manage.py shell -c "from django.conf import settings;print(settings.DOTA86_ART)" 2>&1 | tail -n 1 | tr -d '\r')
[ "$AM" = "$ARTMODE" ] && echo "PASS DOTA86_ART=$AM" || { echo "FAIL DOTA86_ART é '$AM' (esperado $ARTMODE)"; false; }

step "5. sondas públicas"
[ "$(code https://$HOST/)" = 200 ] && echo "ok   https://$HOST/ 200" || { echo "FAIL home do dota86-dev"; false; }
HD=$(curl -sI -m 15 https://$HOST/); grep -qi '^x-robots-tag: noindex' <<<"$HD" && echo "ok   X-Robots-Tag noindex" || { echo "FAIL X-Robots-Tag"; false; }
[ "$(code https://$HOST/api/health)" = 200 ] && echo "ok   /api/health 200" || { echo "FAIL /api/health"; false; }
[ "$(curl -s -o /dev/null -m 15 -w '%{http_code}' -X POST -H 'content-type: application/json' -d '{"username":"sonda"}' https://$HOST/api/auth/dev-login)" = 403 ] && echo "ok   login de desenvolvimento recusado (403)" || { echo "FAIL login de desenvolvimento não foi recusado"; false; }
PAGE=$(curl -s -m 15 https://$HOST/); grep -qi 'noindex' <<<"$PAGE" && echo "ok   meta noindex no HTML" || echo "AVISO meta noindex não encontrada no HTML (o cabeçalho já cobre)"
[ "$(code https://marizverso.com/)" = 200 ] && [ "$(code https://ruth.marizverso.com/health/)" = 200 ] && echo "ok   Central e Ruth seguem no ar" || echo "AVISO conferir Central/Ruth"
if [ "$ARTMODE" = official ]; then
  AJ=$(curl -s -m 15 https://$HOST/art/official/art_manifest.json); [ -n "$AJ" ] || { echo "FAIL /art/official/art_manifest.json não respondeu"; false; }
  N=0; while read -r P; do
    CT=$(curl -s -o /dev/null -m 15 -w '%{http_code} %{content_type}' "https://$HOST$P")
    case "$CT" in "200 image/png"|"200 image/jpeg") N=$((N+1));; *) echo "FAIL $P -> $CT"; false;; esac
  done < <(python3 -I -c 'import json,sys;m=json.loads(sys.argv[1]);k=lambda d:sorted(d)[0]
print("/art/official/heroes/%s.png"%k(m["heroes"]));print("/art/official/items/%s.png"%k(m["items"]));print("/art/official/teams/%s.png"%k(m["teams"]));print("/art/official/pros/%s"%m["pros"][k(m["pros"])]["file"])' "$AJ")
  [ "$N" = 4 ] && echo "ok   arte oficial: manifesto 200 e 1 herói, 1 item, 1 time e 1 pro com imagem" || { echo "FAIL amostra de arte ($N de 4)"; false; }
fi
trap - ERR
rm -rf "$W"; chown samanta-admin:samanta-admin "$LOG"
step "PASS dota86-dev atualizado: $OLD -> $COMMIT. Imagens anteriores mantidas. Log: $LOG"
echo "Voltar manualmente: sed -i 's/^DOTA86_COMMIT=.*/DOTA86_COMMIT=$OLD/' $OPT/.env && docker compose --project-directory $OPT -f $OPT/compose.yaml --env-file $OPT/.env up -d --wait api web  (se houve migração, restaurar o dump $DUMP)"
