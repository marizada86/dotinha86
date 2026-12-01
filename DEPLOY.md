# Dota86 — perfil de produção (dota86-dev)

Responde à passagem do site **B-D0** (`SPEC-MZ-FECHAMENTO-20261201/handoff-site-para-dota86-B-D0.md`, §2–§8).
Ambiente de teste aberto a qualquer conta Marizverso, com a carteira desligada (rc6a: só login).

## Pacote

`Dota86-<commit>.tar` = `git archive` do commit congelado + `MANIFEST.txt` (linha `commit=<hash>`, migrações, versões
fixadas, imagens base e os hashes do build da web). sha256 à parte. Gerado por `python -I tools/package_prod.py`.

Fora do pacote (`.gitattributes` export-ignore e fora do git): `art/`, `web/public/art/official/`, `.atena/`,
`data/raw/`, `.env*`, `node_modules`, `dist`. Fotos dos pros e imagens oficiais nunca entram.

## Imagens (contexto de build = raiz do pacote)

| Imagem | Arquivo | O que é |
|---|---|---|
| `dota86-api` | `Dockerfile.api` | Python 3.13 slim, gunicorn 27.0.1 em `0.0.0.0:8000` (2 processos × 4 threads), usuário `dota86` (uid 10086), raiz somente leitura; só `/tmp` gravável (cache do índice dos bots, `TMPDIR=/tmp`) |
| `dota86-web` | `Dockerfile.web` | `vite build` com a faixa "Ambiente de teste: os dados podem ser zerados." (`VITE_DOTA86_ENV=test`), servido por nginx 1.29 não root (uid 101) em `0.0.0.0:8080`; repassa `/api/` para `http://api:8000` na mesma origem; `<meta name="robots" content="noindex,nofollow">`; tem `wget` |

```sh
docker build -t dota86-api:<commit> -f Dockerfile.api .
docker build -t dota86-web:<commit> -f Dockerfile.web .
```

## Comandos

| O quê | Comando |
|---|---|
| Migrações (contêiner avulso, antes de subir a API) | `python manage.py migrate --noinput` |
| Conferência | `python manage.py check --deploy` (sem avisos; W004/W008 silenciados: HSTS e https ficam no Traefik) |
| Saúde | `GET /api/health` → `200 {"ok": true}`, sem login e sem banco; aceita `Host: api` |
| Worker da carteira | `python manage.py reconcile_wallet --every 5` — **só** com `DOTA86_WALLET_ENABLED=1` (rc6b) |

Referência de compose sem segredos: `docker-compose.prod.yml` (também sobe o pacote localmente para conferir).

## Variáveis de ambiente

Segredos chegam por `env_file` do servidor (root 600). Com `DJANGO_DEBUG=0` a API **não sobe** se faltar segredo, se
ele for um valor de desenvolvimento ou se `DOTA86_PUBLIC_URL` não for `https://`.

| Variável | Segredo | Padrão | dota86-dev | Descrição |
|---|---|---|---|---|
| `DJANGO_DEBUG` | | `0` (qualquer valor ≠ `1`) | `0` | `1` só no desenvolvimento local |
| `DJANGO_SECRET_KEY` | **sim** | — (obrigatória) | gerada | ≥ 32 caracteres com DEBUG=0 |
| `DJANGO_ALLOWED_HOSTS` | | `localhost,127.0.0.1,api` | `dota86-dev.marizverso.com,api` | `api` é o Host do healthcheck interno |
| `POSTGRES_HOST` / `POSTGRES_DB` / `POSTGRES_USER` | | `db` / `dota86` / `dota86` | iguais | |
| `POSTGRES_PASSWORD` | **sim** | — | gerada | ≥ 16 caracteres com DEBUG=0 |
| `DOTA86_PUBLIC_URL` | | `http://127.0.0.1:5173` | `https://dota86-dev.marizverso.com` | origem confiável do CSRF e base do retorno OIDC; https obrigatório com DEBUG=0 |
| `DOTA86_FEDERATION_ENABLED` | | `0` | `1` | login com a conta Marizverso |
| `DOTA86_OIDC_ISSUER` | | — | `https://marizverso.com/api/account-auth` | obrigatória com a federação ligada |
| `DOTA86_OIDC_CLIENT_ID` | | — | do arquivo do cliente | obrigatória com a federação ligada |
| `DOTA86_OIDC_CLIENT_SECRET` | **sim** | — | do arquivo do cliente | obrigatória com a federação ligada |
| `DOTA86_OIDC_CALLBACK` | | `<PUBLIC_URL>/api/auth/federation/callback` | igual | |
| `DOTA86_OIDC_WALLET_RESOURCE` | | — | `https://marizverso.com/api/internal/dota86-wallet/v1` | `resource` pedido no login |
| `DOTA86_FEDERATION_TOKEN_KEY` | **sim** | — | Fernet gerada | cifra o token guardado na sessão; obrigatória com a federação ligada |
| `DOTA86_WALLET_ENABLED` | | `0` | `0` | carteira (rc6b); exige a federação |
| `DOTA86_WALLET_BUNDLES_ENABLED` | | `0` | `0` | pacotes de 3/6/12 meses |
| `DOTA86_WALLET_PROJECTOR_SECRET` | **sim** | — | gerada (rc6b) | ≥ 32 caracteres; obrigatória com a carteira ligada |
| `DOTA86_ART` | | `procedural` | `procedural` | `official` liga imagens oficiais e fotos dos pros: **nunca** no dota86-dev (PLAN-DOTA86-015 §8) |
| `DOTA86_WARM_CACHES` | | `0` | `1` | aquece o índice dos bots ao subir (grava em `/tmp`) |

## Rede

O login OIDC fala com a Central **do lado do servidor** (descoberta, troca do código pelo token, introspecção e
userinfo em `https://marizverso.com`). A API precisa de saída para a internet; só o banco pode ficar numa rede interna.

## Segurança com DJANGO_DEBUG=0

- Login de desenvolvimento desligado (`/api/auth/dev-login` → 403, sem criar conta; `test_prod.py`).
- Cookies de sessão e CSRF `Secure`; `CSRF_TRUSTED_ORIGINS` só a `DOTA86_PUBLIC_URL`; `SECURE_PROXY_SSL_HEADER`
  confia em `X-Forwarded-Proto` (TLS no Traefik); `X-Frame-Options: DENY`; nosniff; `Referrer-Policy: same-origin`.
- O nginx só repassa `/api/`: o admin do Django não fica exposto.
- Logs no stdout (gunicorn e erros do Django).
