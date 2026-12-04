# PLAN-MZ-PENDENCIAS-20261203 · B-007, preparação para retirar o site antigo, 2026-12-04

Aprovação do dono no chat: "Aprovo essa parte" (inventário e cópia neste PC, sem segredos, sem apagar o site, sem VPS;
zip dos scripts atualizado). Os demais itens do B-007 continuam sem aprovação.

## Inventário de `D:/dev/marizverso.com` (raiz, branch `main`)
761 linhas de `git status`: 54 modificados, 706 não rastreados (pastas), 1 apagado (`public/rpg-worlds-hero.png`).
Dois commits locais à frente do `origin/main` (`7567a67a`, `997c25b6`).
Contando arquivo a arquivo e sem `workspace/`: cerca de 1,8 GB, a maior parte `public/hqs` (1,1 GB).

## Cópias em `D:/dev/marizverso/backup-kit-20261203/` (hashes em `SHA256SUMS-20261204.txt`)
| Arquivo | Conteúdo |
|---|---|
| `site-antigo-sem-commit-codigo-docs-20261204.zip` | código, specs, evidências e vault sem commit; diff dos rastreados; status (1821 entradas) |
| `site-antigo-sem-commit-imagens-e-modelos-20261204.zip` | `public/` e `output/` sem commit (3616 arquivos, 1,2 GB) |
| `site-main-local-20261204.bundle` | os 2 commits locais; precisa de `819fc2c` (já no GitHub) |
| `painel-metricas-site-antigo-20261204.zip` | o painel (B-006b) |
| `kit-publicacao-B-D-20261204-r4.zip` | scripts `B-D*`, inclui rc6g, rc6h e métricas; substitui r1 a r3 |

Integridade dos zips conferida; restauração completa **não** ensaiada.

## Fora das cópias (continua só neste PC)
- `.atena/generated/` e `artifacts/` (gerados; cerca de 520 MB).
- Arquivos compactados: `publication.tar.gz` e `public-preparation-sources.zip` (SPEC-RUTH-ACCOUNT-CAMPAIGNS-WALLET),
  `output/Lucas-e-Pampas-Piloto-B-LP-01.zip`.
- `rtk/history.db`, `tsconfig.tsbuildinfo`, um `.pyc`.
- `output/hqs/.../Lucas-e-Pampas-...-Piloto.pdf`: a varredura acusou o padrão `sk-` em conteúdo binário; não conferi.
- Ignorados pelo git (bancos, `.env`, dependências).
- `workspace/` além dos scripts: worktrees e pastas de lotes antigos.

## Varredura de segredos
Por padrões; não garante ausência. Arquivos acusados ou excluídos pelo nome foram lidos com valores mascarados; os que eram
teste ou identificadores entraram. No bundle, nenhum achado.

## Limpeza
Removi `B-D4-dota86-dev/mtest/`, sobra de um teste meu do B-006a (dados e token falsos).

## Item "dota86-wallet.json em Downloads"
O dono informou em 2026-12-04: "esse arquivo foi excluido". Não procurei o arquivo. Item fechado pela palavra do dono.

## Item "pedido de exclusão de conta"
Aprovação: "Sim, prepare". É um pedido da conversa do Dota86 ao site (5 perguntas), não de um usuário. Rascunho em
`vault/drafts/RESPOSTA-do-site-exclusao-de-conta-dota86.md`; nada enviado, nenhuma conta tocada.
