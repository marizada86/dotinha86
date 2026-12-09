# PLAN-DOTA86-081 · Onda 1: pacote da `main` com tudo desligado (2026-12-09)

Plano: `vault/drafts/PLAN-DOTA86-081-subir-tudo-pendente-r1.md`. Autorizações do dono: "Sim, seguir", "Sim, commitar" (nota `2026-12-09.2`), "Sim, preparar" (este registro).

## Pacote
- Commit `6736bb4` (`main`, já em `origin/main` até `faadca5`; a nota `2026-12-09.2` é o único commit a mais, ainda sem push).
- Gerado numa worktree limpa do HEAD, com build das imagens e arte oficial (`package_prod.py` sem `--no-build`).
- `Dota86-6736bb4076a2.tar` (6,9 MB) sha256 `282f6d9c8fd25d34e5e30f3a5213c6d161e6678bc73fc0a4555c344d2441b75f`.
- `Dota86-art-20261209.tar` (22,8 MB) sha256 `36f3f826383e676e280ac249f7a29395b3c8985333dab57c801e2a7561a38169`
  (a VPS tem a de `20261202`; esta traz as imagens da entrega visual PLAN-079).
- Arquivos em `.atena/generated/pacotes/`, com `MANIFEST-6736bb4076a2.txt`. Última migração `0060_drop_feed` (aditiva).
- Substitui o `Dota86-31ff563ff6d3` (lote C, ramo `publicacao/074-lote-c`), que fica descartado: o lote C já está na `main`.

## O que muda para o jogador (sem chave)
Loja em fileiras e avulso após vencer (074 C), "Gema" no lugar de "Diamante" no texto (078), entrega visual (079), nota `2026-12-09.2`.

## Desligado no pacote
`DOTA86_COMBAT_V2` (padrão 0: combate novo, mapa, farm, Guia, nota `2026-12-09.1`), `DOTA86_MARKET_FEED_ON` (padrão 0: Feed de drops).

## Testes antes do pacote
Teste de batalha, build do front, `test_patch_notes`, `test_guide_combat`, `test_sponsorship` (chave desligada). A suíte completa
não foi rodada na cópia (diferente do lote C).

## Conferir no ar depois da publicação (sem chave)
1. Atualizador termina com `PASS dota86-dev atualizado: e67083ae97d3 -> 6736bb4076a2`.
2. Loja nova; "Gema" no texto; Roleta, baús e mapa da Carreira com arte; nota `2026-12-09.2` na janela de novidades.
3. Sem aba "Feed de drops" no Mercado; sem seção de combate novo no Manual; sem tarefa "Entender o combate novo".
4. Migração `0060` aplicada; API saudável.

## Reversão
Voltar ao pacote `e67083ae97d3`. A `0060` só cria tabela, então não bloqueia a volta; confirmar com o backup do atualizador.

## Antes de publicar
Colar o aviso `AVISO-para-o-site-gema-20261209-r1.md` na conversa do site (só troca de nome exibido).

## Publicação (pelo dono, 2026-12-09)
- 19:43:20 UTC: `PASS dota86-dev atualizado: e67083ae97d3 -> 6736bb4076a2`. Log na VPS: `~/atena-ops/dota86-dev-atualizar-20261209T193903Z.log`.
- Conferências do kit e dos dois `.tar`: OK. Arte oficial (273 arquivos). API sem root. Carteira no `.env`: 1.
- Backup antes da migração: `dota86_dev-20261209T193951Z.dump` (989.785 bytes; restaurado: auth_user=10, django_migrations=77; offsite ok, 48 no Drive).
- Migração aplicada: `game.0060_drop_feed` (única). `DEBUG=False`; `manage.py check` sem problemas.
- API, web e worker saudáveis com a imagem `6736bb4076a2`; Central alcançada; sondas públicas ok (200, noindex, `/api/health` 200, login de desenvolvimento recusado, arte oficial).
- Reversão registrada pelo kit: `DOTA86_COMMIT=e67083ae97d3` no `.env` e `up -d --wait api web`; com migração, restaurar o dump acima.
- **Ainda não conferido em tela (jogador):** Loja nova, "Gema" no texto, arte nova, nota `2026-12-09.2`, ausência de Feed e de combate novo.

## Pacote seguinte (Onda 4, gerado 2026-12-09, não publicado)
- `Dota86-b986327e93ba.tar` sha256 `5458de20e73949df39f87e1b639bfc1c71dcefccbb5cfe42dd446cb0d7f573f7` (6,9 MB), commit `b986327`, última migração `0060`.
- Traz a nota `2026-12-09.3` (Feed, só com o Feed ligado) e o `start_period` de 900 s no `docker-compose.prod.yml`. Substitui o `376a1158a600`, descartado
  depois do incidente (`evidence/INCIDENTE-081-publicacao-com-combate-novo.md`).
- Arte: usar a da VPS (`Dota86-art-20261209.tar`, sha `36f3f826383e676e280ac249f7a29395b3c8985333dab57c801e2a7561a38169`); o `.tar` de arte local foi regerado com hash diferente (só metadados) e não é o da VPS.
- Condição para publicar: o site confirmar o novo `start_period` do kit (pedido no vault). Com a chave `DOTA86_COMBAT_V2=1` ligada e o prazo de 60 s, o atualizador falha e faz rollback.

## Publicação do `b986327e93ba` (pelo dono, 2026-12-09)
- 21:36:19 UTC: `PASS dota86-dev atualizado: 6736bb4076a2 -> b986327e93ba`. Log na VPS: `~/atena-ops/dota86-dev-atualizar-20261209T212659Z.log`.
- Kit da VPS já com `start_period: 900s` e rollback que só restaura o banco se houve migração (aplicados pela conversa do site sobre os arquivos da VPS; cópias `*.pre-healthcheck-r1`).
- Backup `dota86_dev-20261209T212711Z.dump` (1.039.090 bytes; restaurado: auth_user=10, django_migrations=78; offsite ok, 50 no Drive). Migração: "No migrations to apply".
- Troca de api e web de 21:28:09 a ~21:36:04 (~8 min, o aquecimento do `warm_index`), sem rollback. API, web e worker saudáveis; sondas públicas ok.
- Reversão: `DOTA86_COMMIT=6736bb4076a2` no `.env` e `up -d --wait api web`; sem migração, não restaurar o dump.
- No ar: nota `2026-12-09.3` do Feed (só aparece com o Feed ligado). Feed desligado; combate novo ligado.
- O site fica fora do ar enquanto a API aquece (~8 a 12 min): avisar jogadores antes de publicar com a chave ligada.

## Aceite (dono, 2026-12-09)
Conferência em tela do dota86-dev com o `b986327e93ba` no ar: "tudo certo". Cobriu a Onda 1 (nota `2026-12-09.2`, Gema no texto, Loja, Roleta, mapa da Carreira, telas vazias),
o combate novo (Manual, Guia, preparação do desafio, mapa com escada/T3/barraca/ancient, log da luta, preços, Competitivo) e a ausência do Feed (aba, nota e seção do Manual).
Ondas 1 e 3 do PLAN-DOTA86-081 **aceitas**. Fica para o próximo pacote: ajuste da área do time na preparação (`181b241`) e a nota `2026-12-09.2` sem "Diamante".

## Publicação do `32c4db817065` com o Mercado e o Feed ligados (pelo dono, 2026-12-09)
- 22:54:27 UTC: `PASS dota86-dev atualizado: b986327e93ba -> 32c4db817065`. Log: `~/atena-ops/dota86-dev-atualizar-20261209T224531Z.log`.
- Pacote do commit `32c4db8`: área do time na preparação menor e sem contorno amarelo (`181b241`), nota `2026-12-09.2` sem "Diamante", nota `2026-12-09.3` do Feed.
- Antes (passo 1 do roteiro): `DOTA86_MARKET_ENABLED=1`, `DOTA86_MARKET_PILOT_IDS=*` e `DOTA86_MARKET_FEED_ON=1` em `secrets/api.env`, com cópia. No dota86-dev elas estavam sem valor (Mercado desligado).
  Decisão do dono: liberar para **todos com conta logada**. Abre Trocas, vitrine, Leilão e o Feed de drops.
- `printenv` na API depois da publicação: `1`, `*`, `1`.
- Backup `dota86_dev-20261209T224614Z.dump` (1.117.642 bytes; restaurado: auth_user=10, django_migrations=78; offsite ok, 51 no Drive). "No migrations to apply"; rollback não restauraria o banco.
- Troca de api e web de 22:47:10 a ~22:54:13 (~7 min, aquecimento do `warm_index`), sem rollback. API, web e worker saudáveis; sondas públicas ok.
- Reversão: as três chaves em `0` e recriar a API (e, para voltar a imagem, `DOTA86_COMMIT=b986327e93ba`; sem migração, não restaurar o dump).
- Falta: retorno dos playtesters; conferir em tela, logado, a área do time menor e o Feed.
