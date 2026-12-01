# BD0-r1 — pacote de produção do dota86-dev (resposta à passagem do site B-D0)

Data: 2026-12-01 · pedido e aprovações do dono: "congele o que estiver pronto, perfil DEBUG=0 com gunicorn, arte
procedural, faixa de ambiente de teste, Dockerfile.api/Dockerfile.web/MANIFEST.txt na raiz… Aprovo o gunicorn como
dependência nova e o commit local necessário para congelar."

## Entrega (§7 da passagem)

| Item | Onde |
|---|---|
| Pacote | `.atena/generated/pacotes/Dota86-69e35fe69d85.tar` (1,7 MB) |
| sha256 | `b64727d663e0150fed769e0bae2b58ba944eb53bd13b35a907213a01fbe6eb10` (`…tar.sha256` ao lado) |
| Commit congelado | `69e35fe69d85…` (`main`); antes dele, `3142927` congelou os documentos soltos de outra frente |
| MANIFEST.txt | raiz do tar e cópia em `.atena/generated/pacotes/MANIFEST-69e35fe69d85.txt`: commit, migrações 0001–**0015**, versões fixadas, imagens base, sha256 de cada arquivo do build da web |
| Compose sem segredos | `docker-compose.prod.yml` |
| Variáveis | `DEPLOY.md` (tabela com padrão, valor no dota86-dev e descrição) |
| Dependência nova | `gunicorn==27.0.1`, aprovada pelo dono em 2026-12-01. Também fixadas (eram faixas): `Django==6.0.10`, `psycopg[binary]==3.3.9`, as mesmas da imagem de dev |

## Conferências feitas

| Conferência | Resultado |
|---|---|
| Passos do `dota86-dev-instalar.sh` sobre o tar (sha256, 3 arquivos na raiz, `commit=` no MANIFEST, sem `.env*` nem `art/official`) | ok |
| Imagens construídas **a partir do tar extraído** (`tools/package_prod.py`) | ok; api uid 10086, web uid 101 |
| Pilha local com as imagens do pacote (`docker-compose.prod.yml`: `read_only`, `cap_drop: ALL`, tmpfs `/tmp`) | db, api e web saudáveis |
| `migrate --noinput` num contêiner avulso | 0001–0015 aplicadas |
| `settings.DEBUG` | `False` |
| `check --deploy` | sem avisos (W004/W008 silenciados: HSTS e https no Traefik) |
| `GET /` e `GET /api/health` pela web (Host dota86-dev, `X-Forwarded-Proto: https`) | 200 e 200 |
| `/api/health` com `Host: api` dentro da API (healthcheck do site) | 200, sem consulta ao banco (teste) |
| `<meta name="robots" content="noindex,nofollow">` no HTML | ok |
| Faixa "Ambiente de teste: os dados podem ser zerados." | no build; entrada a 360 e 1440 sem rolagem (`generated/bd0/entrada-*.png`); com o app aberto a faixa ocupa 24 px e o resto cabe na tela (`generated/bd0/app-faixa-*.png`) |
| `/api/auth/mode` | `{"central": true, "dev": false, "wallet": false}` |
| `POST /api/auth/dev-login` com DEBUG=0 | 403 "login de desenvolvimento desativado", sem criar conta |
| Cookies | `csrftoken` com `Secure; SameSite=Lax` |
| `X-Frame-Options` | `DENY` |
| Raiz somente leitura | api não escreve em `/app`, web não escreve em `/etc/nginx`; cache do índice dos bots criado em `/tmp` |
| Processo da API | gunicorn (gthread, 2 × 4) |
| `/admin/` pela web | devolve o app (o nginx só repassa `/api/`) |
| `POST /api/auth/federation/begin` contra a Central de produção | descoberta ok; autorização em `marizverso.com/api/account-auth/oauth2/authorize` com `redirect_uri=https://dota86-dev.marizverso.com/api/auth/federation/callback`, escopo `openid profile email wallet:read dota86:purchase` e `resource` da carteira |

## Testes

| Suíte | Resultado |
|---|---|
| API com **DJANGO_DEBUG=0**, dentro da imagem de produção (raiz só leitura) | **151 OK** (inclui `test_prod.py`: perfil, segredos obrigatórios, login de dev recusado, health) |
| API no ambiente local (DEBUG=1) | 151 OK |
| Motor | 136 passed |
| `npm run test:guide`, `test:cards`, `test:sandbox`, `test:trace`, `test:report`, `test:manual` | ok |

Ajustes de teste para rodar com DEBUG=0: `ApiSmokeTests` fixa as configurações de dev que testa (login de dev e origem
do Vite); `test_disabled_by_default` só cobra a federação desligada quando o ambiente não a liga.

## Achado para o site (bloqueia o login no dota86-dev)

No `compose.yaml` do B-D4 a API está só nas redes `db` e `app`, as duas `internal: true`. O login OIDC do Dota86 fala
com a Central **do lado do servidor**: descoberta, troca do código pelo token, introspecção e userinfo em
`https://marizverso.com`. Sem saída, a descoberta falha e `POST /api/auth/federation/begin` cai no `except` que devolve
503 `federation_unavailable` (leitura de `views.federation_begin`; não reproduzido aqui), e ninguém entra. A API precisa de uma rede com saída (no `docker-compose.prod.yml` de referência: rede `out`); o banco pode
seguir isolado.

## Fora deste pacote

- Aviso da renovação semanal de Marizetes (§6): é da rc6b; a rota ainda não existe na Central. Fica para o próximo pacote.
- `art/` (prompts de imagem do PLAN-018, outra frente) segue fora do git e fora do pacote (`.gitattributes`).
