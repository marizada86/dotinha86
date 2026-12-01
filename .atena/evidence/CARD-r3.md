---
id: CARD-r3
spec: SPEC-DOTA86-010 (fase C3)
date: 2026-11-30
tool: captura por seção (Playwright + Microsoft Edge), conta de teste e2e159567
images: .atena/generated/card-r3-on (chave ligada), card-r3-off (DOTA86_ART=procedural), card-r3-missing (chave ligada, antimage.png removido). Fora do git.
---

# CARD-r3: arte oficial de herói e item com a chave DOTA86_ART

## O que entrou

| Peça | Arquivo |
|---|---|
| `art_key` (nome interno no Dota 2) nos 60 heróis e 76 itens do seed; só acrescenta o campo | `tools/opendota_import.py art-keys` (alias explícito: Eul's Scepter → `cyclone`), `data/seed/*.json` |
| `art_key` no modelo, no carregador e no `GET /api/catalog` (pro e time não têm) | `engine/dota86/model.py`, `catalog.py`, `export.py` |
| Baixador: OpenDota `/constants` → CDN público da Steam → `web/public/art/official/{heroes,items}/<art_key>.png` + `art_manifest.json`; idempotente; só PNG (assinatura conferida) ≤ 2 MB, nome vindo do seed, caminho no padrão esperado | `tools/art_fetch.py` (só stdlib) |
| Pasta das imagens fora do git | `.gitignore` |
| Chave `DOTA86_ART` (`procedural` padrão; valor inválido derruba a API) e `art` no catálogo; **ligada no `docker-compose.yml` de desenvolvimento** | `api/dota86_api/settings.py`, `api/game/views.py`, `docker-compose.yml` |
| Resolvedor devolve imagem só com chave ligada + arquivo no manifesto; a arte procedural fica por baixo; erro ao carregar → procedural | `web/src/art.js`, `web/src/CardArt.jsx`, `web/src/main.jsx` |
| Tratamento: herói preenche a faixa (levemente dessaturado, vinheta na cor do atributo); item como ícone em moldura de pedra no tamanho real | `web/src/styles.css` |
| Aviso "Imagens de heróis e itens © Valve Corporation." no rodapé só com a chave ligada | `web/src/main.jsx` |

Resultado do baixador: heróis 60/60, itens 76/76, faltando 0 (herói 256 × 144, item 88 × 64).

## Critérios

| Critério | Resultado |
|---|---|
| **K1** números batem com o motor | 9/9; fixture regenerado (o teste de fixture velho pegou o `art_key` novo, como deveria) |
| **K3** sem imagem, nunca quebra | `card-r3-off`: tudo procedural com a chave desligada. `card-r3-missing`: Anti-Mage sem arquivo cai no monograma; os outros seguem com imagem |
| **K4** sem foto de pro nem logo de time | pro e time não têm `art_key` (teste da API `CardArtTests`); continuam silhueta e brasão |
| Aviso de IP | com a chave: "… Imagens de heróis e itens © Valve Corporation."; sem a chave: só o aviso fixo |
| Suítes | motor 73 OK (inclui `tests/test_art.py`), API 69 OK, build OK |

## Observações

- Item no tamanho L fica um pouco suave: a imagem pública tem só 88 × 64. No M fica nítido.
- Item quebrado continua em cinza (mesmo com imagem), como na C2.
- **Antes do beta aberto:** subir com `DOTA86_ART=procedural` (padrão do `settings.py`) até a revisão de IP.
- Se o seed for regenerado do zero, `python -B tools/opendota_import.py art-keys` grava as chaves de novo.
