---
id: PVP-r4
spec: SPEC-DOTA86-008 §13 (MM6, ponto de atenção: primeira lista de oponentes depois que o servidor sobe)
date: 2026-12-01
tools: testes do motor e da API, medição no contêiner
---

# PVP-r4: cache do índice de força dos bots

## Problema

A primeira lista de oponentes depois que a API sobe calculava o índice dos 20 bots do circuito: 6,9 s medidos no
contêiner (6,3 s no M2.2). O `lru_cache` guardava o resultado só na memória do processo, e em desenvolvimento a API
recarrega a cada mudança de código.

## Peças

| Peça | Arquivo |
|---|---|
| Impressão digital do motor e do catálogo (hash do código do motor e dos JSON de `data/seed`, que incluem os bots), agora no motor; o pacote de reprodução do playtester usa a mesma | `engine/dota86/fingerprint.py`, `api/game/sandbox.py` (`versions`) |
| `bot_indexes()`: memória do processo + arquivo `dota86-bot-index-<motor>-<catálogo>.json` no diretório temporário; arquivo ausente, estragado ou incompleto → refaz a conta; gravação atômica (arquivo temporário + `os.replace`); sem disco, fica só na memória | `api/game/pvp.py` |
| Aquecimento em segundo plano quando o servidor sobe (filho do `runserver`, ou `DOTA86_WARM_CACHES=1` em produção); nunca em testes, migrações, shell ou no worker da carteira | `api/game/apps.py` |

## Resultado

| Medida | Antes | Depois |
|---|---|---|
| `bot_indexes()` num processo novo | 6,9 s | 0,22 s (lê o arquivo) |
| Arquivo gravado pelo aquecimento | — | `/tmp/dota86-bot-index-9d21c3d8e324-754c3ff995cc.json` (230 bytes), escrito quando a API recarregou |

| Teste | Resultado |
|---|---|
| `api/game/test_bot_index.py` | grava o arquivo com o nome da impressão digital e o relê sem refazer a conta; arquivo estragado ou incompleto é refeito; arquivo de outra impressão digital não é usado |
| `tests/test_fingerprint.py` | dois hashes de 12 dígitos hexadecimais, estáveis |
| Suítes | API 142; motor ok |

## Decisão

O SPEC-008 sugeria gravar os índices no `pve_bots.json`. O arquivo por impressão digital foi preferido: invalida
sozinho quando o motor ou os bots mudam (um índice gravado no seed ficaria velho em silêncio a cada ajuste de regra)
e não mexe em `data/seed`. Em produção, ligar `DOTA86_WARM_CACHES=1` no processo do servidor web.
