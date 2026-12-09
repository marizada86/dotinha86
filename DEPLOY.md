# Dota86 — perfil de produção (dota86-dev)

Responde à passagem do site **B-D0** (`SPEC-MZ-FECHAMENTO-20261201/handoff-site-para-dota86-B-D0.md`, §2–§8).
Ambiente de teste aberto a qualquer conta Marizverso, com a carteira desligada (rc6a: só login).

## Pacote

`Dota86-<commit>.tar` = `git archive` do commit congelado + `MANIFEST.txt` (linha `commit=<hash>`, migrações, versões
fixadas, imagens base e os hashes do build da web). sha256 à parte. Gerado por `python -I tools/package_prod.py`.

Fora do pacote (`.gitattributes` export-ignore e fora do git): `art/`, `web/public/art/official/`, `.atena/`,
`data/raw/`, `.env*`, `node_modules`, `dist`. Fotos dos pros e imagens oficiais **não** vão neste tar: vão no pacote de arte.

## Pacote de arte (arte oficial em testes)

Decisão do dono (2026-12-01): enquanto o jogo estiver em testes, o dota86-dev usa a arte oficial (heróis, itens, logos
e fotos dos pros; emenda ao §8 do PLAN-DOTA86-015). `package_prod.py` gera, além do tar do commit,
`Dota86-art-<AAAAMMDD>.tar` (+ `.sha256`) com `web/public/art/official/` (fora do git; baixada por `tools/art_fetch.py`).

**Instalador:** extrair os **dois** tar na mesma pasta (o de arte cai em `web/public/art/official/`) e só então rodar
`docker build -f Dockerfile.web .`. Sem o tar de arte a web sobe só com a arte procedural. `DOTA86_ART=official` já é o
padrão do `docker-compose.prod.yml`; para voltar ao procedural (beta aberto): `DOTA86_ART=procedural` e não enviar o
pacote de arte (`package_prod.py --no-art`). Manter `noindex` e a faixa "Ambiente de teste".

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
| Avisos do Início | `python manage.py notice add "Título" "Texto" [--kind novidade\|manutencao\|evento\|aviso] [--days N] [--pin] [--vip] [--link "#/…" ou "https://marizverso.com/…" --link-label "Texto"]` · `notice list` · `notice end <id>` (`--pin` fica no Início até encerrar ou vencer; o jogador não dispensa) |
| Moderar nick | `python manage.py rename_nick <atual> <novo>` ou `rename_nick <atual> --clear` (a pessoa escolhe outro) `--note "motivo"` |
| Bloquear conta (tem volta) | `python manage.py ban_account <nick>` (ou `--id N`) `--note "motivo"`; `--unban` desfaz |
| Excluir conta (não tem volta; só a pedido da própria pessoa) | `python manage.py delete_account <nick>` mostra; `--confirm <nick>` apaga. Fazer backup antes e repetir a exclusão se restaurar um backup antigo |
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
| `DOTA86_WALLET_PERKS_ENABLED` | | `0` | `0` | Melhorias por 1 Marizete; só depois dos produtos `dota86_perk_*` na Central |
| `DOTA86_VIP_SHOP_ENABLED` | | `0` | `0` | Loja VIP em Diamantes; não desligar depois que existir Diamante |
| `DOTA86_DIAMOND_SOURCE` | | vazio | vazio | porta de entrada dos Diamantes; `marizetes` = conversão 1:1 e fim da venda em Marizetes; exige a Loja VIP |
| `DOTA86_DIAMOND_ACCEPT_TEST` | | `0` | `0` | `1` só em ambiente de testes: aceita saldo de teste; a API e o worker precisam do mesmo valor |
| `DOTA86_WHEEL_DIAMONDS` | | `0` | `0` | Roleta paga Diamantes no lugar do mês de Dotinha+; exige a Loja VIP |
| `DOTA86_WALLET_PROJECTOR_SECRET` | **sim** | — | gerada (rc6b) | ≥ 32 caracteres; obrigatória com a carteira ligada |
| `DOTA86_ART` | | `procedural` | `official` | `official` liga imagens oficiais e fotos dos pros (vêm do pacote de arte); no beta aberto volta a `procedural` |
| `DOTA86_COMBAT_V2` | | `0` | `0` | `1` liga o combate novo (PLAN-DOTA86-075: fases, itens, barracas, high-ground). Ligar antes do primeiro `warm_index` e, com defesas salvas, rodar `warm_index --reindex`; ver abaixo |
| `DOTA86_WARM_CACHES` | | `0` | `1` | aquece o índice dos bots ao subir (grava em `/tmp`) |

Com o combate novo (`DOTA86_COMBAT_V2`) o índice de força leva ~10 s por deck e alguns minutos para os 25 bots. Antes de subir o servidor, rode
`python manage.py warm_index` (grava o cache dos bots em `/tmp`) e, ao ligar a chave com defesas já salvas, `python manage.py warm_index --reindex`.
O `Dockerfile.api` já roda `warm_index` antes do gunicorn (com falha, a API sobe do mesmo jeito) e o healthcheck da API espera até 900 s
(`start_period`) por causa da primeira subida com o combate novo (medido na VPS do dota86-dev em 2026-12-09: 10 a 12 min, um núcleo; o cache fica em `/tmp`
e some a cada recriação do contêiner). O atualizador usa `up --wait`: com prazo menor que o aquecimento ele faz rollback. O índice de cada deck fica guardado por motor e retrato (`pvp.deck_index`), então salvar defesa e batalhar não recalculam o que já foi medido.
| `DOTA86_METRICS_TOKEN` | **sim** | vazio = **desligado** | gerado (ver "Métricas agregadas") | liga `GET /api/internal/metrics/v1`; ≥ 32 bytes, só por variável de ambiente |
| `DOTA86_METRICS_ENV` | | `dev` | `dev` | ambiente que esta instância é (`dev`, `staging` ou `prod`); a consulta com outro `env` leva 400 `bad_env` |
| `DOTA86_BUILD_ID` | | vazio | commit curto do pacote | opcional; sai como `build_id` no envelope (só `A-Z a-z 0-9 . _ -`, até 40 caracteres) |
| `DOTA86_FOUNDER_ON` | | `0` | `0` | Pacote Fundador: `1` mostra o anúncio (exige também a data final). Não ligar antes dos portões G1 a G4 do PLAN-DOTA86-033 |
| `DOTA86_FOUNDER_UNTIL` | | vazio | vazio | último dia da oferta, `AAAA-MM-DD` (horário de Brasília) |
| `DOTA86_FOUNDER_AUDIENCE` | | `playtesters` | padrão | quem vê o anúncio: só contas playtester; `all` = qualquer conta logada. Na fase de teste, ao ligar, pôr `UNTIL` = dia da ativação + 30 |
| `DOTA86_FOUNDER_PIX` | | Pix do dono, no código | padrão | código "copia e cola"; trocar aqui exige trocar também o QR `web/public/founder/pix-fundador.png` |
| `DOTA86_FOUNDER_EMAIL` / `DOTA86_FOUNDER_RECEIVER` | | os do dono | padrão | e-mail do recibo e nome do recebedor mostrados na modal |
| `DOTA86_FOUNDER_TOKEN` | **sim** | vazio = **desligado** | gerado, diferente do das métricas | liga `GET /api/internal/founder/v1` (avisos de "Informar pagamento": id, nick, data, playtester); ≥ 32 bytes; só `Authorization: Bearer`. A liberação continua em `grant_founder` (`--dismiss` tira o aviso sem liberar). Migração `0030`, aditiva |
| `DOTA86_WHEEL_ON` | | `0` | `0` | Roleta (SPEC-DOTA86-047): `1` mostra a página e liga a API. Antes de ligar: medir a economia, avisar nas notas de patch e decidir (B-004). Migração `0034`, aditiva |
| `DOTA86_COMMUNITY_ON` | | `0` | `0` | Comunidade (PLAN-DOTA86-068): `1` mostra a página, o painel e liga a API. Migração `0057`, aditiva. A imagem da API ganhou Pillow: reconstruir antes de subir. Quem cria votações: grupo `Dotinha86 · Admin` (painel de Contas). Imagens das votações ficam no banco e vão no mesmo backup |
| `DOTA86_POSTS_ON` | | `0` | `0` | Mural da comunidade (PLAN-DOTA86-071): só vale com `DOTA86_COMMUNITY_ON=1`. Migração `0058`, aditiva. Quem modera: grupos `Dotinha86 · Admin` e `Moderador`; resposta oficial, só Admin. Imagens dos posts (migração `0059`) ficam no banco e vão no mesmo backup. **Antes de abrir ao público: análise jurídica das imagens** |
| `DOTA86_MARKET_FEED_ON` | | `0` | `0` | Feed de drops do Mercado (PLAN-DOTA86-080): só vale com `DOTA86_MARKET_ENABLED=1`. Migração `0060`, aditiva (`DropFeedEntry` e `feed_autolist`). Mostra nick e carta de quem tem perfil público; o texto de privacidade do Manual precisa estar publicado junto |

## Métricas agregadas (painel do site)

`GET /api/internal/metrics/v1?day=AAAA-MM-DD&env=dev` devolve um envelope JSON diário (contrato `metrics/v1` do site) só
com agregados: nada de nick, e-mail ou id de jogador ou conta. O site consulta por comando manual
(`npm run metrics:pull -- --database <db> --game dota86 --env dev`); não há agendamento na VPS.

- **Desligado por padrão:** sem `DOTA86_METRICS_TOKEN` a rota responde `503 {"ok":false,"code":"disabled"}`.
- **Gerar o token** (guardar no `env_file` do servidor, nunca no git; o mesmo valor vai para `METRICS_TOKEN_DOTA86` no site):

  ```powershell
  python -c "import secrets; print(secrets.token_urlsafe(48))"
  ```

- **Autenticação:** só `Authorization: Bearer <token>` (nunca na URL, nunca por sessão de jogador). Erros: `401 unauthorized`,
  `400 bad_day` (formato estrito, não aceita dia futuro), `400 bad_env`, `503 disabled`; só GET.
- **URL base do dota86-dev:** `https://dota86-dev.marizverso.com` (o nginx da imagem web já repassa `/api/` inteiro; nada a mudar nele).
- **Dados:** o dia é o civil de `America/Sao_Paulo`; o dia corrente sai com `partial: true`. `data_epoch` é o menor
  `django_migrations.applied` (muda quando o banco é recriado). Os **estados** (coleção, ranking, guia, VIP…) de um dia fechado
  são congelados na 1ª consulta feita até 36 h depois da meia-noite (tabela `game_statesnapshot`); sem foto e fora do prazo
  saem `null`. Por isso a **1ª consulta de cada dia** deve ser feita logo depois da meia-noite (o site reenvia D-1…D-7).
- **Migrações `0022` e `0023`:** só aditivas e reversíveis (`Deck.created`, `DailyActivity`, `StateSnapshot`). A `DailyActivity` só
  começa a registrar depois do deploy; antes disso `sessions` e `session_minutes_p50` saem `null` e o DAU usa partidas e Ledger.
- **Reverter:** apague `DOTA86_METRICS_TOKEN` e suba de novo (a rota volta a `503`). A atividade diária continua sendo registrada
  (é barata e só fica no servidor); não há dado pessoal no envelope.

## Rede

O login OIDC fala com a Central **do lado do servidor** (descoberta, troca do código pelo token, introspecção e
userinfo em `https://marizverso.com`). A API precisa de saída para a internet; só o banco pode ficar numa rede interna.

## Segurança com DJANGO_DEBUG=0

- Login de desenvolvimento desligado (`/api/auth/dev-login` → 403, sem criar conta; `test_prod.py`).
- Cookies de sessão e CSRF `Secure`; `CSRF_TRUSTED_ORIGINS` só a `DOTA86_PUBLIC_URL`; `SECURE_PROXY_SSL_HEADER`
  confia em `X-Forwarded-Proto` (TLS no Traefik); `X-Frame-Options: DENY`; nosniff; `Referrer-Policy: same-origin`.
- O nginx só repassa `/api/`: o admin do Django não fica exposto.
- Logs no stdout (gunicorn e erros do Django).
