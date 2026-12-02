---
status: draft
date: 2026-12-02
mode: guided
papeis: Atena (coordenação e integração), Indiano (empacotamento e verificação)
origem: PROMPT-juntar-guia-no-pacote-pendente.md
---

# PLANO DEV-r3 — Subir o Guia (PLAN-DOTA86-020) no dota86-dev

> Papéis consultados: **Atena** (delimitar, integrar, gaps) e **Indiano** (código, pacote, checks). Participação real: li os dois
> procedimentos em `.atena/methodology/0.6.0/agents/` e os apliquei em sequência, no mesmo assistente. Não houve revisão
> independente. Miyazaki e Prometeus não foram consultados: nenhuma decisão de design de jogo nem de arte está em jogo.
> Este plano é DRAFT. Nada foi executado: nenhum teste novo, nenhum pacote gerado, nenhum commit.

## 1. O que o pedido é, em uma frase

Levar para o dota86-dev o Guia novo (PLAN-020, commits `ab56a91` e `8c27f2d`) num pacote só, gerado do commit que contém tudo.

## 2. Evidência (o que eu conferi, e como)

| Fato | Fonte |
|---|---|
| `main` é uma linha reta: `cde908a` (pacote anterior) → `eee861c` (docs) → `ab56a91` (PLAN-020) → `8c27f2d` (Guia). Um só branch, um só worktree, **nenhuma mudança rastreada solta**. | `git branch -a`, `git worktree list`, `git status --untracked-files=no` |
| **Não há nada para mesclar.** Os dois trabalhos já estão juntos em `main`. | log acima |
| De `cde908a` a `8c27f2d` o código muda em **11 arquivos (+91/−11)**, todos do Guia. Sem migração, sem variável, sem dependência. | `git diff --stat cde908a 8c27f2d -- . ':!.atena'` |
| `.atena/`, `art/`, `web/public/art/official` e `data/raw` ficam fora do `git archive`. Logo, commits que só tocam `.atena/` não mudam o conteúdo do tar. | `.gitattributes` |
| O pacote `Dota86-cde908a2def4.tar` (22:07) **não contém o Guia**. Se for subir um tar, tem de ser um novo. | `generated/pacotes/` e `GUIDE-r6.md` |
| **A arte oficial já está no ar** em `dota86-dev`: `/art/official/art_manifest.json` responde com o JSON de 6 274 B e `/api/health` responde `{"ok": true}`. O HANDOFF (que diz "NÃO publicados") está **desatualizado**. | leitura pública, só GET |
| O kit do site (`dota86-dev-atualizar.sh`, `compose.yaml`) foi atualizado às 22:20, depois do patch que eu preparei. O prompt diz que ele aceita o tar de arte. | `B-D4-dota86-dev/` |
| Docker Desktop está ligado (29.8.2) e existem as imagens `dota86-*:cde908a2def4`. | `docker info`, `docker images` |
| Verificado no outro chat sobre este código: motor 159, API 205 (DEBUG=1), seis `npm run test:*`, `guide_shots` a 1440 e 390 px sem falhas. **Não verificado:** API sob `DEBUG=0` na imagem de produção e `package_prod.py`. | `GUIDE-r6.md` |

## 3. Decisões de desenho e recomendação

**D1 — Qual commit é congelado?**
- **A (recomendada):** empacotar o `HEAD` atual, `8c27f2d`, sem commit novo. A árvore rastreada está limpa e o Guia já está commitado, então o "commit de congelamento" que o prompt prevê **já existe**. O tar sai como `Dota86-8c27f2d…tar`. Não há aprovação de commit a pedir antes do pacote.
- B: criar antes um commit de congelamento. Não muda o conteúdo do tar; só adianta documentação. Não recomendo.
- C: esperar juntar mais trabalho. Não há mais nada pendente de outra frente que toque o pacote.

**D2 — Arte oficial:** passar **sempre** o tar de arte (3º e 4º argumentos do script). Sem ele, a web sobe só com arte procedural e o dev **perde a arte que hoje funciona**. `package_prod.py` regenera o tar de arte com a data do dia; vou conferir que o manifesto de arte é idêntico ao do `20261202` (60 heróis, 76 itens, 9 logos, 56 fotos) para afirmar que a arte não mudou.

**D3 — Repetir testes?** Só o que não foi coberto. O código a empacotar é o mesmo que o outro chat testou; repetir motor, API em DEBUG=1 e `guide_shots` sem mudança não prova nada novo. Rodo: motor (barato), a API completa **sob `DEBUG=0` na imagem de produção** (lacuna declarada) e `npm run test:guide` mais `test:manual`. Os demais `test:*` já passaram sobre este mesmo código.

**D4 — Central:** o vínculo do Google em Segurança (F3.1, QA r17) **não tem relação** com o Guia. O login do dota86-dev passa pela Central de produção (rc6d, já no ar, que libera o Dota86 no `form-action`). Recomendo **janelas separadas**, para o rollback de cada uma ficar claro.

## 4. Plano de execução (checkpoints)

| CP | O que acontece | Quem | Escreve onde | Aprovação |
|---|---|---|---|---|
| **CP-0** | Confirmar o que roda no dev: o dono roda **um comando só de leitura** na VPS (imagem e tag da web e da API). Eu confiro `git status` e `git log`. | dono + eu | nada | — |
| **CP-1** | Motor; API completa sob `DJANGO_DEBUG=0` na imagem de produção (Postgres descartável, **uma suíte por vez** no `test_dota86`); `test:guide` e `test:manual`. | eu | só scratchpad e containers descartáveis | deste plano |
| **CP-2** | `python -I tools/package_prod.py` (Docker ligado): sai o tar do commit, o tar de arte e os sha256 em `.atena/generated/pacotes/`. Conferir: sem `.env*`, sem `art/official` no tar do commit, MANIFEST com `arte=DOTA86_ART=official`, **202** arquivos de arte na imagem web, migrações 0001–0019 inalteradas. | eu | `.atena/generated/pacotes/` (fora do git) | deste plano |
| **CP-3** | Evidência `DEV-r3.md` (commit, sha256 dos dois tar, testes, o que não foi coberto) e correção do HANDOFF: a arte oficial já está no ar. | eu | `.atena/evidence/` e `HANDOFF.md` | **commit local só com aprovação explícita** |
| **CP-4** | Comandos da janela **já preenchidos**, em PowerShell: `cd D:\dev\marizverso.com\workspace\marizverso-2.0\B-D4-dota86-dev`, `scp` dos dois tar para `marizada-vps:~/`, e na VPS `sha256sum` mais `sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-<commit12>.tar <sha> ~/Dota86-art-<data>.tar <sha da arte>`. | eu entrego; **só o dono publica** | VPS (dono) | publicação = dono |
| **CP-5** | Depois da subida: `/art/official/art_manifest.json`, `/api/health`, e no navegador com **conta nova** o Guia com 17 tarefas (aba Coleções, Fundir em lote, Sorte acumulada, Pedir personagem). Se algo falhar, **não mexo no servidor**: peço o texto da tela e o log do script. | dono + eu | — | — |

O script do site já faz backup, migração, troca e rollback automático. Não há migração nova neste pacote.

## 5. Gaps

- **BLOCKING:** nenhum.
- **RESOLVABLE:** (a) o commit exato que roda hoje no dev (o prompt diz `cde908a2def4`; só confirma o CP-0); (b) o kit na VPS ser o mesmo do `B-D4-dota86-dev` local (o dono confere o `SHA256SUMS` do kit antes da janela).
- **DEFERRED:** teste de login real e conferência no celular das telas novas (Coleção, Coleções, Pedidos); veteranos que passam a ver 15/17 tarefas (D3 do PLAN-020, já aceito); fotos originais dos pros saem antes de lançamento aberto.

## 6. Riscos e o que não fica coberto

- Esquecer o tar de arte no comando faz o dev voltar à arte procedural (D2).
- O pacote só prova o que roda sob `DEBUG=0` na imagem e no nginx; o login real e a aparência só na VPS.
- O Postgres descartável não tem os dados do dev; as migrações 0016–0019 já foram revisadas como aditivas (DEV-r2).

## 7. Checkpoint e aprovação pedida

Pedido de aprovação, antes de qualquer escrita: **(1)** este plano; **(2)** executar CP-1 e CP-2 (gera só arquivos em `generated/` e containers descartáveis); **(3)** o commit de CP-3 fica para um pedido seu depois. Publicação: só o dono.
