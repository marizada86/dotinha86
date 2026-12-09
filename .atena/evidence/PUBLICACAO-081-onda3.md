# PLAN-DOTA86-081 · Onda 3: combate novo ligado no dota86-dev (2026-12-09)

Roteiro: `vault/drafts/ROTEIRO-ONDA3-ligar-combate-novo-r1.md`. Autorização do dono: "tudo certo, pode prosseguir" (depois de conferir a Onda 1 em tela).

## Antes
- Pacote no ar `6736bb4076a2` (Onda 1), conferido em tela pelo dono ("tudo certo").
- `start_period` do healthcheck da API no `compose.yaml` da VPS: **60 s** (intervalo 30 s, 3 tentativas), menor que os 600 s do repositório. Usada a opção B (`up -d` sem `--wait`).

## Feito pelo dono na VPS (log colado)
1. `DOTA86_COMBAT_V2=1` em `/opt/dota86-dev/secrets/api.env`, com cópia `api.env.pre-combate-v2-<data>`.
2. `docker compose up -d api worker`: db saudável, API e worker iniciados em ~12 s.
3. Log da API: `Índice dos bots: 25 etapas, de 1.10 a 22.00`; gunicorn escutando às 19:58:20 UTC (~10 s depois do `up`); `/api/health` 200 em todas as sondagens seguintes.
4. `warm_index --reindex`: "Defesas recalculadas: 0" (não havia defesa salva).
5. `printenv DOTA86_COMBAT_V2` na API: `1`. **Worker não conferido.**

## Observações
- `Control server error: Read-only file system: '/nonexistent'` no gunicorn 27 (home somente leitura no contêiner); a API serve normalmente. Candidato a ajuste de `HOME` no `Dockerfile.api`, sem urgência.
- O aquecimento foi rápido (~10 s), bem abaixo dos "alguns minutos" estimados; o índice dos bots ficou em cache.

## Falta conferir em tela (dono)
Manual com a seção "Barracas, ancient e vantagens"; nota `2026-12-09.1` no Início; tarefa "Entender o combate novo" no Guia; preparação do desafio com as marcas ▲/▼ e o painel de vantagens, sem quebrar no celular;
uma partida de Carreira com o mapa novo (escada → T3 → barraca → ancient) e o log da luta; preços novos na Loja e na Oficina; Competitivo (defesa e lista de oponentes) sem lentidão.

## Reversão
`DOTA86_COMBAT_V2=0` em `secrets/api.env` e `up -d --wait api worker`. Sem migração.

## Aceite (dono, 2026-12-09)
Conferência em tela com o combate novo ligado: "tudo certo" (ver `PUBLICACAO-081-onda1.md`, seção Aceite). Onda 3 **aceita**.
