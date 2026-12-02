# DEV-r3 — Pacote 8c27f2d (Guia do PLAN-DOTA86-020) para o dota86-dev (2026-12-02)

Plano: `vault/drafts/PLANO-DEV-r3-pacote-com-guia-20261202.md` (aprovado pelo dono em chat em 2026-12-02). **Nada foi publicado.**
Papéis consultados: Atena e Indiano (execução sequencial no mesmo assistente, sem revisão independente).

## Por que um pacote novo
O pacote `Dota86-cde908a2def4.tar` não contém o Guia (`ab56a91`, `8c27f2d`). `main` é uma linha reta (`cde908a` → `eee861c` → `ab56a91` → `8c27f2d`), sem branch,
worktree ou mudança rastreada solta: não houve mesclagem. De `cde908a` a `8c27f2d` o código muda em 11 arquivos (+91/−11), só do Guia; sem migração, variável ou dependência.

## Pacotes (`.atena/generated/pacotes/`, fora do git)

| Arquivo | sha256 |
|---|---|
| `Dota86-8c27f2dcb285.tar` | `54f1ef1a24c966e9efab6bdc6320b1d30a58559226252075f08776ea4dc64626` |
| `Dota86-art-20261202.tar` | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` (**igual ao do DEV-r2**: a arte não mudou) |

Gerados por `python -I tools/package_prod.py` com a árvore rastreada limpa em `8c27f2d` (sem commit de congelamento novo: o Guia já estava commitado).
MANIFEST: migrações 0001–0019 (última `0019_character_requests.py`), versões iguais às da `cde908a`, `arte=DOTA86_ART=official`.

## Conferências

| Conferência | Resultado |
|---|---|
| Árvore rastreada | limpa (`git status --untracked-files=no`) |
| Motor (`unittest discover`) | 159 OK |
| API completa, imagem `dota86-api:8c27f2dcb285`, `DJANGO_DEBUG=0`, raiz somente leitura, `DOTA86_ART=official`, Postgres descartável em rede própria (stack de dev não tocado) | **205 OK** |
| `npm run test:guide` | 84 marcas, 17 tarefas, 75 passos, 0 pendentes |
| `npm run test:manual` | 9 seções, 28 termos, 152 números do motor, 17 "Saiba mais" |
| Tar do commit: `.env*`, `art/`, `art/official`, `node_modules`, `web/dist`, `.atena/`, `data/raw` | nenhum (234 entradas) |
| Guia no tar | `api/game/guide.py`, `web/src/guide/{Guide.jsx,anchors.js,tasks.js}` |
| Tar de arte | 202 arquivos em `web/public/art/official` |
| Build da web (hashes no MANIFEST) | 202 arquivos de arte, inclui `art_manifest.json` |

Não repetidos de propósito (mesmo código já testado no outro chat, GUIDE-r6): API em DEBUG=1, os demais `npm run test:*` e `tools/guide_shots.py`.

## Estado do dota86-dev (leitura pública, só GET, 2026-12-02)
`/api/health` → `{"ok": true}` e `/art/official/art_manifest.json` → JSON de 6 274 B: a arte oficial **já está no ar**. O HANDOFF (que dizia "não publicados") estava desatualizado.
O commit exato que roda não foi conferido (sem acesso à VPS): o dono confirma no CP-0.

## Não coberto
- Login real e aparência no navegador (só na VPS, com conta Marizverso); celular das telas novas (Coleção, Coleções, Pedidos).
- O `dota86-dev-atualizar.sh` do kit na VPS: é preciso conferir que é o mesmo do `B-D4-dota86-dev` local (SHA256SUMS do kit).
- Veteranos com as 15 tarefas antigas feitas passam a ver 15/17 (D3 do PLAN-020, aceito).

## Janela no dota86-dev (2026-12-02 01:57–01:59 UTC) — publicado pelo dono
- Antes: `no ar agora: commit cde908a2def4` (confirma o CP-0). Pacote: `8c27f2dcb285`, arte oficial (202 arquivos).
- Passo 0: sha256 dos dois tar e arquivos do kit conferidos. Passo 1: imagens novas, "api sem root". Passo 2: backup do banco PASS (`dota86_dev-20261202T015754Z.dump`, 108 663 bytes, restaurado: auth_user=2, django_migrations=37; offsite ok).
- Passo 3: migrações com a imagem nova: "No migrations to apply"; `DEBUG=False`; system check sem problemas.
- Passo 4: troca api + web; `dota86-api:8c27f2dcb285` e `dota86-web:8c27f2dcb285` healthy; "API alcança a Central"; `DOTA86_ART=official`.
- Passo 5 (sondas públicas): home 200, noindex (cabeçalho e meta), `/api/health` 200, login de desenvolvimento recusado (403), Central e Ruth no ar, arte oficial (manifesto 200 e imagem de herói, item, time e pro).
- A linha final `PASS ...` do script não veio na saída colada (provável corte); as sondas terminaram todas `ok`.
- Pendente: o dono ver o Guia com 17 tarefas numa conta nova e as telas no celular.
