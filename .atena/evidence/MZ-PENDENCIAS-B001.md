# PLAN-MZ-PENDENCIAS-20261203 · B-001 (cópia de segurança), 2026-12-03

Aprovação do dono no chat: "Aprovo por lote e B-001".

## Branches da Central no `origin` privado (`marizada86/marizverso.com`)

Antes: só `main` no remoto. Visibilidade conferida: PRIVATE. Sem workflows nas branches e sem webhooks.

| Branch | Commit (local = remoto, conferido por `ls-remote`) |
|---|---|
| `marizverso-2.0` | `464f2b076d9e24d7d64b8e108d4cf959dc156311` |
| `release/rc6e` (em produção) | `710387790cc79aca70ac3429035cb70528ef8e78` |
| `release/rc6f` | `3d9cc79cab3fde1a69b9953cbbf9ffef6703317b` |
| `feat/discord-dotinha` | `257720864211a00663d406dd3a92a784db464f1d` |
| `feat/deposito-pix` | `8e4534f1a8aa106445e020f55f35c388d72a8fcb` |

Push `--atomic`, sem force, sem merge. `main` remota continua em `819fc2c`. Os commits dos pacotes rc6a a rc6f estão
contidos nas branches enviadas.

**Varredura de segredos antes do push:** 34 commits novos, 291 blobs de texto, nenhum nome de arquivo suspeito. Cinco
arquivos `verify-*.mjs` tiveram achados do padrão "atribuição de segredo"; as linhas foram lidas com o valor mascarado e
são valores de teste ou respostas simuladas. A varredura é por padrões, não garante ausência.

## Scripts de publicação

`D:/dev/marizverso/backup-kit-20261203/kit-publicacao-B-D-20261203.zip`: 73 arquivos das pastas `B-D*`,
sha256 `3d6d0e0ccd95f46971e1af70a6c4e1cfd8ca5d98fad69040c68fdac9926771fd`.
Fora: 6 `.tar` (conteúdo coberto pelas branches), 1 `.log` e a cópia de `verify-discord-link.mjs` (achado de teste;
o arquivo está na branch).

**Pendente (dono): copiar o zip para fora desta máquina.** Enquanto isso não for feito, os scripts continuam só neste PC.

## Não coberto

- `main` local do site (2 commits à frente) e as mudanças sem commit na raiz (761 linhas de `git status`), onde está o
  painel de métricas.
- Pastas `B-C*`, `B-QA*`, `B-R*` e `Marizverso-2.0-*` do `workspace/`.
- Repositório da Ruth: tem remoto configurado; não conferi se está em dia.
