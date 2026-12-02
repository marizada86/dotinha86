# Pedido para a conversa do site: ligar o painel de estatísticas ao Dota86 (dota86-dev)

Rascunho para o dono colar na conversa do site. **Nada foi enviado nem publicado.** O lado do Dota86 está pronto e testado, mas **sem commit**
e **sem pacote**: o endpoint só existe no `dota86-dev` depois de uma janela do dono (ver §4). Evidência: `.atena/evidence/METRICS-r1.md`.

> ## O que o Dota86 entrega
>
> `GET https://dota86-dev.marizverso.com/api/internal/metrics/v1?day=AAAA-MM-DD&env=dev`, contrato `metrics/v1` r1, `Authorization: Bearer <token>`.
> Só GET, sem redirecionamento, `Cache-Control: no-store`, `X-Robots-Tag: noindex`, resposta ≤ 64 KiB. Códigos de erro (corpo `{"ok":false,"code":…}`):
> `401 unauthorized`, `400 bad_day`, `400 bad_env` (o `env` pedido difere do da instância), `503 disabled` (sem token configurado; é o padrão).
> O coletor real do site (`npm run metrics:pull -- --database <db> --game dota86 --env dev --backfill 7`) aceitou os 8 dias contra um Dota86 local.
> O nginx do dota86-dev já repassa `/api/` inteiro; nada a mudar nele.
>
> ## 1. O que o site precisa fazer
>
> 1. **Token:** gerar um valor de ≥ 32 bytes (`python -c "import secrets; print(secrets.token_urlsafe(48))"`). O **mesmo** valor vai em dois lugares:
>    `DOTA86_METRICS_TOKEN` no `env_file` do `dota86-dev` na VPS (`/opt/dota86-dev/secrets/api.env`, root 600) e `METRICS_TOKEN_DOTA86` no ambiente do site.
>    Nunca em URL, log ou repositório.
> 2. **Kit do dota86-dev** (`compose.yaml` e `dota86-dev-atualizar.sh`, que são da conversa do site): se o `compose.yaml` enumera as variáveis da `api`,
>    acrescentar `DOTA86_METRICS_ENV: "dev"` e `DOTA86_BUILD_ID` (opcional, commit curto do pacote; a API aceita só `A-Z a-z 0-9 . _ -`, até 40 caracteres);
>    o token chega pelo `env_file`. Sem token a rota fica em 503, então dá para subir o pacote antes e ligar depois.
> 3. **Site:** `METRICS_URL_DOTA86=https://dota86-dev.marizverso.com` e `METRICS_TOKEN_DOTA86=<o mesmo token>`; consulta manual (D4 do dono).
> 4. **Catálogo:** hoje o painel ignora o que não conhece. Chaves do Dota86 sem entrada no `catalog.md`: `ledger_actions` (mapa: contagem por ação do Ledger),
>    `time_to_first_pve_win_active_p50` (minutos de jogo **ativo** até a 1ª vitória PvE, aproximação) e as faixas de `rating_buckets`
>    (`lt900`, `900_999`, `1000_1099`, `1100_1199`, `gte1200`). `chests_opened` traz só `starter` e `paid`; o baú grátis e o temático aparecem em `ledger_actions`.
>
> ## 2. Decisão pedida ao site: supressão de totais
>
> `lib/metrics/envelope.ts` reaplica "1–4 vira `null`" a **todo** mapa de um nível, inclusive `funnel`, `matches`, `chests_opened`, `wallet` e `vip_active`.
> O `contract.md` §2.3 diz que totais do dia não são suprimidos. O Dota86 emite esses mapas **sem** suprimir; só suprime mapas por segmento
> (`pve_stage_*`, `matches_ended_phase`, `matches_reason`, `decks_by_tactic`, `cards_by_rarity`, `rating_buckets`, `guide_done`, `ledger_actions`), com `"_suppressed": [chaves]`.
> No dia 2026-12-01 local o coletor gravou `funnel.arena_first_match = null`, `matches.pvp = null` e `vip_active.trial = null` por causa dessa regra. Como o ambiente
> de dev tem poucas contas por dia, o funil do dia fica cheio de buracos. Sugestão: isentar `funnel`, `matches`, `chests_opened`, `wallet` e `vip_active`. A decisão é do site e do dono.
>
> ## 3. Como o dado se comporta
>
> - Dia civil `America/Sao_Paulo`; dia corrente com `partial: true`. `data_epoch` = menor `django_migrations.applied` (muda se o banco for recriado).
> - Séries (partidas, economia, funil, pedidos, conquistas) vêm das datas dos registros e podem ser consultadas de qualquer dia. O funil é "contas criadas no dia D que **já chegaram**
>   ao passo", então amadurece: reenviar D-1…D-7 está certo. As **métricas de estado** (coleção, ranking, guia, VIP, decks) de um dia fechado são **congeladas na 1ª consulta feita até 36 h depois
>   da meia-noite**; depois disso a resposta daquele dia é sempre a mesma. Sem foto e fora do prazo, esses estados saem `null`. **Peça a 1ª consulta de cada dia logo depois da meia-noite**
>   (ou, no mínimo, no dia seguinte); na primeira instalação os dias antigos ficam sem estado.
> - `sessions` e `session_minutes_p50` só existem a partir do dia em que a atividade diária começa a ser registrada (depois do deploy): antes saem `null`. O DAU desses dias usa partidas e Ledger.
> - `errors` = `null` (sem fonte). `wallet` = `null` enquanto `DOTA86_WALLET_ENABLED=0`.
> - Contas com o claim `marizverso_playtester`, partidas de teste e ações `playtest_*`/`marizetes_*` ficam **fora** das métricas de produto e aparecem só em `playtest_*` e `playtester_players`.
> - `guide_done` conta as **17** tarefas do Guia (não 13) e pode ficar uma visita atrás da tela do jogo.
>
> ## 4. O que ainda falta para ver o Dota86 no painel (tudo do dono)
>
> 1. Commit do Dota86 e pacote novo (migrações `0022` e `0023`, só aditivas e reversíveis; nenhuma dependência nova) e a janela do dono no `dota86-dev`.
> 2. `DOTA86_METRICS_TOKEN` no `env_file` (§1.1). Para desligar de novo: apagar a variável e subir a API (volta a `503`).
> 3. Depois: `npm run metrics:pull -- --database <db> --game dota86 --env dev --backfill 7`.
>
> ## Exemplo real de resposta (2026-12-01, banco **local** de desenvolvimento; `build_id` fictício)
>
> ```json
> {"build_id":"cde908a","data_epoch":"2026-11-30T18:17:33Z","env":"dev","game_id":"dota86","generated_at":"2026-12-02T15:41:02Z","metrics":{"achievements_unlocked":166,"cards_by_rarity":{"common":2918,"epic":157,"legendary":32,"rare":517},"char_request_decision_hours_p50":null,"char_request_votes":0,"char_requests_decided":0,"char_requests_new":0,"chests_opened":{"paid":0,"starter":261},"dau":57,"decks_by_tactic":{"balanced":70,"early_push":0,"farm_late":0,"gank_mid":0,"other":0},"defense_decks":4,"durability_ratio_avg":0.8951,"economy_by_action_fragments":{"fuse":-170,"match_reward":116,"pve_first_clear":130,"starter_kit":690},"economy_by_action_points":{"match_reward":820,"pve_first_clear":520,"pvp_defense_reward":10,"pvp_reward":20,"single_card":-1920,"starter_kit":11040},"errors":null,"forges":27,"fragments_created":936,"fragments_spent":170,"funnel":{"amateur_closed":0,"arena_first_match":1,"cohort":100,"deck_saved":45,"first_battle":31,"first_pve_win":26,"starter_opened":53},"fusions":15,"guide_done":{"_suppressed":["sets","repair","requests"],"amateur":25,"arena":9,"draft-deck":75,"economy":26,"fill-deck":90,"first-battle":47,"forge":29,"free-chest":50,"fuse":32,"know-cards":30,"open-starter":101,"repair":null,"requests":null,"save-deck":36,"sets":null,"themed":0,"train":0},"ledger_actions":{"_suppressed":["pvp_defense_reward","pvp_defense_set","pvp_reward","starter_chests"],"chest_free":35,"chest_starter":261,"forge":27,"fuse":15,"match_reward":30,"pve_first_clear":26,"pvp_defense_reward":null,"pvp_defense_set":null,"pvp_reward":null,"single_card":48,"starter_chests":null,"starter_kit":69,"starter_pack":97},"matches":{"pve":30,"pvp":2},"matches_ended_phase":{"early":0,"late":22,"mid":10},"matches_reason":{"bar":17,"other":0,"pw":0,"throne":15,"tie_default":0},"mau":95,"new_accounts":100,"players_with_deck":70,"playtest_batches":17,"playtest_matches":104,"playtester_players":69,"points_created":12410,"points_spent":1920,"pve_stage_matches":{"1":30,"10":0,"11":0,"12":0,"13":0,"14":0,"15":0,"16":0,"17":0,"18":0,"19":0,"2":0,"20":0,"3":0,"4":0,"5":0,"6":0,"7":0,"8":0,"9":0},"pve_stage_wins":{"1":26,"10":0,"11":0,"12":0,"13":0,"14":0,"15":0,"16":0,"17":0,"18":0,"19":0,"2":0,"20":0,"3":0,"4":0,"5":0,"6":0,"7":0,"8":0,"9":0},"pve_win_rate":0.8667,"pvp_defense_losses":0,"pvp_defense_wins":2,"rating_buckets":{"1000_1099":null,"1100_1199":0,"900_999":null,"_suppressed":["900_999","1000_1099"],"gte1200":0,"lt900":0},"repairs":0,"session_minutes_p50":null,"sessions":null,"time_to_first_pve_win_active_p50":null,"time_to_first_pve_win_p50":0.9,"vip_active":{"admin":0,"paid":0,"trial":1},"wallet":{"delivered":null,"intents":null,"void":null},"wau":95},"period":{"day":"2026-12-01","tz":"America/Sao_Paulo"},"schema_version":1}
> ```
