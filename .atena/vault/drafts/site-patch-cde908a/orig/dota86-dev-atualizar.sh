#!/usr/bin/env bash
# B-D4: ATUALIZA o dota86-dev para um novo pacote da frente Dota86 (a primeira instalação é dota86-dev-instalar.sh).
# Passos: 0) conferências (pacote, contrato, stack atual saudável, sem .env/arte oficial);
# 1) imagens novas (tag = commit; as anteriores ficam para o rollback);
# 2) BACKUP do banco (dota86-dev-backup, com Drive) — precisa terminar PASS, senão nada muda;
# 3) migrações com a imagem nova (contêiner avulso); 4) troca api + web; 5) sondas públicas.
# Falha depois do passo 3 => rollback: volta o commit anterior e, se houve migração, restaura o banco do backup feito no passo 2.
# Os segredos (/opt/dota86-dev/secrets) e os valores do compose NÃO mudam aqui.
# Uso: sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-<commit>.tar <sha256 do pacote>
set -Eeuo pipefail
[ "$(id -u)" = 0 ] || { echo "Rode com sudo"; exit 1; }
PKG=${1:?caminho do pacote}; SUM=${2:?sha256 do pacote}
H=/home/samanta-admin; TS=$(date -u +%Y%m%dT%H%M%SZ); LOG=$H/atena-ops/dota86-dev-atualizar-$TS.log
exec > >(tee "$LOG") 2>&1
step(){ echo; echo "== $(date -u +%H:%M:%S) $*"; }
OPT=/opt/dota86-dev; HOST=dota86-dev.marizverso.com
code(){ curl -s -o /dev/null -m 15 -w '%{http_code}' "$@"; }
dc(){ docker compose --project-directory $OPT -f $OPT/compose.yaml --env-file $OPT/.env "$@"; }

step "0. conferências"
echo "$SUM  $PKG" | sha256sum -c -
[ -s $OPT/.env ] && [ -s $OPT/secrets/api.env ] || { echo "FAIL o dota86-dev ainda não foi instalado (use dota86-dev-instalar.sh)"; exit 1; }
OLD=$(sed -n 's/^DOTA86_COMMIT=//p' $OPT/.env); [ -n "$OLD" ] || { echo "FAIL .env sem DOTA86_COMMIT"; exit 1; }
for s in db api web; do
  ST=$(docker inspect -f '{{.State.Health.Status}}' "$(dc ps -q $s)" 2>/dev/null || echo ausente)
  [ "$ST" = healthy ] || { echo "FAIL $s não está saudável ($ST): corrija antes de atualizar"; exit 1; }
done
echo "no ar agora: commit $OLD"
W=$(mktemp -d); tar -xf "$PKG" -C "$W"
for f in Dockerfile.api Dockerfile.web MANIFEST.txt; do [ -f "$W/$f" ] || { echo "FAIL pacote sem $f (contrato B-D0 §8)"; exit 1; }; done
COMMIT=$(sed -n 's/^commit=\([0-9a-f]\{7,40\}\)$/\1/p' "$W/MANIFEST.txt" | head -n 1 | cut -c1-12); [ -n "$COMMIT" ] || { echo "FAIL MANIFEST sem commit="; exit 1; }
[ "$COMMIT" != "$OLD" ] || { echo "FAIL o commit $COMMIT já está no ar"; exit 1; }
echo "pacote: commit $COMMIT"; grep -E '^(ultima_migracao|arte|python=gunicorn)' "$W/MANIFEST.txt" | sed 's/^/  /'
grep -q '^arte=DOTA86_ART=procedural' "$W/MANIFEST.txt" || { echo "FAIL o MANIFEST não declara DOTA86_ART=procedural"; exit 1; }
BAD=$(find "$W" \( -name '.env*' -o -path '*/art/official*' -o -name node_modules \)); [ -z "$BAD" ] || { echo "FAIL pacote contém .env, node_modules ou arte oficial"; exit 1; }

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
  if [ "$MIGRATED" = 1 ]; then echo "restaurando o banco do backup do passo 2"
    docker exec -i "$(dc ps -q db)" pg_restore -U dota86 -d dota86 --clean --if-exists --no-owner --exit-on-error < "$DUMP" && echo "banco restaurado" || echo "ATENÇÃO: restauração do banco falhou; o dump está em $DUMP"; fi
  sed -i "s/^DOTA86_COMMIT=.*/DOTA86_COMMIT=$OLD/" $OPT/.env
  dc up -d --wait api web || true
  for s in db api web; do docker inspect -f '{{.Name}} {{.Config.Image}} {{.State.Health.Status}}' "$(dc ps -q $s)" || true; done
  echo "dota86-dev $(code https://$HOST/) | Central $(code https://marizverso.com/)"
  echo "ROLLBACK concluído. Log: $LOG"; chown samanta-admin:samanta-admin "$LOG"; }
trap rollback ERR

step "3. migrações com a imagem nova"
cp -p $OPT/.env $OPT/.env.pre-$COMMIT
sed -i "s/^DOTA86_COMMIT=.*/DOTA86_COMMIT=$COMMIT/" $OPT/.env
dc config -q && echo "PASS compose"
MIGRATED=1
dc run --rm --no-deps -T api python manage.py migrate --noinput | tail -n 6
[ "$(dc run --rm --no-deps -T api python manage.py shell -c 'from django.conf import settings;print(settings.DEBUG)' | tail -n 1 | tr -d '\r')" = False ] && echo "PASS DEBUG=False" || { echo "FAIL DEBUG não é False"; false; }
dc run --rm --no-deps -T api python manage.py check --deploy 2>&1 | tail -n 4 || true

step "4. troca api e web"
dc up -d --wait api web
for s in db api web; do docker inspect -f '{{.Name}} {{.Config.Image}} {{.State.Health.Status}}' "$(dc ps -q $s)"; done
FM=$(dc exec -T api python manage.py shell -c "from game import federation as F; m=F.configured().metadata(); print('ISSUER', m['issuer'])" 2>&1 | tail -n 1 | tr -d '\r')
[ "$FM" = "ISSUER https://marizverso.com/api/account-auth" ] && echo "PASS API alcança a Central" || { echo "FAIL a API não alcança a Central"; false; }

step "5. sondas públicas"
[ "$(code https://$HOST/)" = 200 ] && echo "ok   https://$HOST/ 200" || { echo "FAIL home do dota86-dev"; false; }
HD=$(curl -sI -m 15 https://$HOST/); grep -qi '^x-robots-tag: noindex' <<<"$HD" && echo "ok   X-Robots-Tag noindex" || { echo "FAIL X-Robots-Tag"; false; }
[ "$(code https://$HOST/api/health)" = 200 ] && echo "ok   /api/health 200" || { echo "FAIL /api/health"; false; }
[ "$(curl -s -o /dev/null -m 15 -w '%{http_code}' -X POST -H 'content-type: application/json' -d '{"username":"sonda"}' https://$HOST/api/auth/dev-login)" = 403 ] && echo "ok   login de desenvolvimento recusado (403)" || { echo "FAIL login de desenvolvimento não foi recusado"; false; }
PAGE=$(curl -s -m 15 https://$HOST/); grep -qi 'noindex' <<<"$PAGE" && echo "ok   meta noindex no HTML" || echo "AVISO meta noindex não encontrada no HTML (o cabeçalho já cobre)"
[ "$(code https://marizverso.com/)" = 200 ] && [ "$(code https://ruth.marizverso.com/health/)" = 200 ] && echo "ok   Central e Ruth seguem no ar" || echo "AVISO conferir Central/Ruth"
trap - ERR
rm -rf "$W"; chown samanta-admin:samanta-admin "$LOG"
step "PASS dota86-dev atualizado: $OLD -> $COMMIT. Imagens anteriores mantidas. Log: $LOG"
echo "Voltar manualmente: sed -i 's/^DOTA86_COMMIT=.*/DOTA86_COMMIT=$OLD/' $OPT/.env && docker compose --project-directory $OPT -f $OPT/compose.yaml --env-file $OPT/.env up -d --wait api web  (se houve migração, restaurar o dump $DUMP)"
