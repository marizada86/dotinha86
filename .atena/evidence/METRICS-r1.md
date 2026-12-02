# METRICS-r1 · Endpoint de métricas agregadas para o painel do site (2026-12-02)

Pedido da conversa do site (`D:/dev/marizverso.com/.atena/vault/drafts/PEDIDO-para-conversa-do-dota86-metricas.md`, r2, e o
prompt `PROMPT-conversa-dota86-metricas.MD`). Contrato: `D:/dev/marizverso.com/.atena/specs/SPEC-DASHBOARD-ESTATISTICAS-20261202/`
(`contract.md`, `catalog.md`). Execução **por lote**, aprovada pelo dono (Lotes A, B e C). **Nada foi commitado, mergeado nem
publicado.** Decisões do dono: D1–D4 do pedido, mais a **extensão da D1** (`sessions` e `active_seconds`) e a **D5** (estado
congelado por dia).

## O que existe

| Peça | Arquivo |
|---|---|
| Rota `GET /api/internal/metrics/v1`, só leitura, Bearer, 503 sem token | `api/game/metrics_views.py`, `api/game/urls.py` |
| Cálculo das métricas e envelope | `api/game/metrics.py` |
| Atividade diária (D1) por middleware | `api/game/activity.py`, `settings.MIDDLEWARE` |
| Guia só leitura (`done_batch`, `_done_map`) | `api/game/guide.py` |
| Migrações `0022` (`Deck.created`, `DailyActivity`) e `0023` (`StateSnapshot`) | `api/game/migrations/` |
| Variáveis `DOTA86_METRICS_TOKEN`, `DOTA86_METRICS_ENV`, `DOTA86_BUILD_ID` | `api/dota86_api/settings.py`, `DEPLOY.md`, `.env.central.example` |
| Fixtures do site (idênticas às originais) | `api/game/testdata/metrics-v1/` |
| Testes (71 novos) | `test_metrics_endpoint.py`, `test_metrics_values.py`, `test_metrics_contract.py`, `test_activity.py` |

## Critérios de aceite do pedido

| # | Critério | Resultado |
|---|---|---|
| 1 | 401 / 503 / 400 corretos; teste que falha se aparecer `nick`, `email` ou id | OK. Também `bad_env` (400) e 405 para outros métodos; token na URL é recusado; sessão de jogador não vale. Teste de PII com nick, e-mail e username reais |
| 2 | Fixtures do site passam nas mesmas regras | OK: `valid`, `epoch-changed` passam; `pii`, `future-version` e `suppressed` são rejeitadas ou marcadas como no coletor. O que o Dota86 emite (hoje, ontem e dia sem foto) passa no mesmo validador |
| 3 | Dia fechado determinístico | OK nos bytes das `metrics` (3 chamadas, incluindo a que congela o estado) e na prática: duas consultas ao servidor local deram o mesmo hash sem `generated_at`. O `payload_hash` do site muda a cada consulta porque inclui `generated_at` |
| 4 | Banco recriado muda `data_epoch` | OK (teste move o `applied` mais antigo e a época muda) |
| 5 | Migrações D1/D3 aditivas e reversíveis, dados preservados | OK no banco local com dados reais: `migrate 0023` → `0021` → `0023`; 82 decks (todos com `created = updated`) e 216 contas intactos; `makemigrations --check` sem mudanças |
| 6 | Suíte da API, motor e web | API **349 OK** (1 pulado: a cópia das fixtures contra o repositório do site só roda onde ele existe; conferi por `cmp`, as 5 são idênticas); motor **172 OK**; a web não foi tocada |
| 7 | Desligado por padrão; token só em variável | OK: sem token a rota dá 503 (conferido no servidor local); token com menos de 32 bytes derruba a subida; nada versionado |

## Coletor real do site contra o Dota86 local

Servidor avulso na porta 8001 (mesmo banco local, token gerado na hora e descartado) e banco SQLite descartável do site:
`npm run metrics:pull -- --database <db> --game dota86 --env dev --backfill 7`. O coletor validou e guardou os **8 dias**
(D-7 a hoje). Tamanho do envelope: 1,7 a 2,9 KB (limite 64 KiB); 160 folhas (limite 256); o cálculo de hoje levou ~3,5 s com
216 contas. Exemplo: [METRICS-r1-exemplo-2026-12-01.json](METRICS-r1-exemplo-2026-12-01.json) (dados do **banco local de
desenvolvimento**, `build_id` de exemplo).

## Achados

1. **O coletor do site suprime todos os mapas, não só os de segmento.** `validateEnvelope` reaplica "1–4 → null" a qualquer mapa
   de um nível. No dia 2026-12-01 isso virou `funnel.arena_first_match = null`, `matches.pvp = null` e `vip_active.trial = null`. O Dota86
   emite esses totais sem suprimir (decisão 2 do Lote B); a supressão que vale no painel é a do site. Em escala de dev (poucas contas por
   dia) o funil do dia fica com passos escondidos. **Decisão do site/dono**: isentar `funnel`, `matches`, `chests_opened`, `wallet` e `vip_active`
   (o `contract.md` diz que "totais do dia não são suprimidos") ou aceitar.
2. **Estado de dia fechado só existe se alguém consulta até 36 h depois da meia-noite.** Na 1ª instalação, os dias anteriores saem com estados
   `null` (não há foto). Com o pull manual (D4), consultar logo depois da meia-noite, ou ao menos no dia seguinte.
3. **`guide_done` pode ficar uma visita atrás da tela do Guia**: só lê as conquistas gravadas, não avalia novas (a rota é só leitura).
   Carta fora do catálogo deixa a conta de fora, com aviso no log.
4. **`deck_saved` conta contas com algum `Deck`** (decks apagados reduzem o número). A coluna `Deck.created` existe, mas nenhuma métrica a usa ainda.
5. **Chaves e nomes fora do catálogo do site** (guardados e ignorados pelo painel até entrarem): `ledger_actions` (contagem por ação; o baú grátis não tem
   custo e não aparece em `economy_by_action_*`), `time_to_first_pve_win_active_p50` (aproximação: dias anteriores + parte proporcional do dia da vitória) e
   as faixas `rating_buckets` (`lt900`, `900_999`, `1000_1099`, `1100_1199`, `gte1200`).
6. `sessions` e `session_minutes_p50` ficam `null` nos dias anteriores ao 1º registro da `DailyActivity`; o DAU desses dias usa partidas e Ledger
   (sem `Deck.updated`, que só guarda a última edição).
7. `errors` segue `null` (DEFERRED: respostas 5xx ficam no nginx).

## Não feito (fica para o dono)

- Commit, pacote e janela do dota86-dev (migrações 0022–0023 e `DOTA86_METRICS_TOKEN` no `env_file`). Nenhuma publicação.
- O site cadastrar `METRICS_URL_DOTA86` e `METRICS_TOKEN_DOTA86` e decidir o item 1 dos achados. Pedido pronto em
  `vault/drafts/PEDIDO-para-conversa-do-site-metricas-dota86-dev.md`.
- Não testei contra o Dota86 de verdade na VPS nem pelo HTTPS do Traefik (só localhost).
- Os arquivos `api/game/tests.py` e `api/game/test_sets.py` aparecem modificados no checkout por outro trabalho (regra de cobertura do PLAN-025); não entram nesta mudança.
