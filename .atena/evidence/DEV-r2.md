# DEV-r2 — pacote cde908a para o dota86-dev, com arte oficial (2026-12-01)

Pedido do dono: "subir o dota86 para dota86-dev com a versão mais atualizada e todas as imagens oficiais aparecendo".
Plano aprovado em chat; **nada foi publicado**: só testes, pacotes e a passagem para o site.

## Pacotes (`.atena/generated/pacotes/`)

| Arquivo | sha256 |
|---|---|
| `Dota86-cde908a2def4.tar` | `886912cd97ae165756c5330b6a571bca3a9048dc49b61a9be0cce802a77b41da` |
| `Dota86-art-20261202.tar` | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` |

Gerados por `python -I tools/package_prod.py` (árvore rastreada limpa, HEAD `cde908a`). MANIFEST: migrações 0001–0019,
versões fixadas iguais às de `69e35fe`, `arte=DOTA86_ART=official`.

## Conferências

| Conferência | Resultado |
|---|---|
| Motor (`unittest discover`) | 159 OK |
| API com `DJANGO_DEBUG=0`, imagem `dota86-api:cde908a2def4`, raiz somente leitura, `DOTA86_ART=official`, Postgres descartável | 204 OK |
| `npm run test:guide/cards/sandbox/trace/report/manual` | todos ok |
| `art_fetch.py --check` | heróis 60/60, itens 76/76, times 9/9, fotos de pros 56/56 |
| Tar do commit: `.env*`, `art/`, `art/official`, `node_modules`, `web/dist`, `.atena/` | nenhum |
| Tar de arte | 60 heróis, 76 itens, 56 pros, 9 logos, 1 manifesto |
| Imagem web construída do pacote | 202 arquivos de arte no build (inclui `art_manifest.json`); noindex e faixa "Ambiente de teste" presentes |
| nginx da imagem web (raiz somente leitura): todos os arquivos do manifesto | 201 de 201 com 200 (151 PNG, 50 JPEG) |
| Migrações 0016–0019 | aditivas (AddField, CreateModel, AddConstraint) |

## Não coberto

- Login real e a aparência das imagens no navegador: só na VPS, com conta Marizverso (o login de dev é recusado em produção).
- `dota86-dev-atualizar.sh` do site: não aceita este pacote como está (ver a passagem); nunca rodou na VPS.
- Conferência no celular das telas novas (Coleção, Coleções, Pedidos): pendente desde o PLAN-019.
- Dono ainda não confirmou o login em `69e35fe`.

Passagem: `vault/drafts/PASSAGEM-DOTA86-para-site-pacote-cde908a-arte-oficial.md`.
