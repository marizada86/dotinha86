Atena, preciso juntar no pacote do Dota86 que está esperando para subir o trabalho de outra conversa: o Guia com as mecânicas novas do caminho do colecionador (PLAN-DOTA86-020). Siga ADD (.atena/, aprovações explícitas) e leia este contexto antes de agir.

## 1. Projeto e regra do empacotamento
- Pasta: `d:\dev\marizverso\games\dota86` (git local, branch `main`, sem remote). Política em `.atena/add.yaml`: commit, merge e publicação exigem minha aprovação explícita; sem push; sem dependência nova sem aprovação.
- Um pacote é o `git archive` de UM commit (`tools/package_prod.py`, árvore rastreada limpa). Não existe "juntar dois tar": se o seu pacote foi gerado de um commit que não contém o que está abaixo, ele fica obsoleto e deve ser gerado de novo a partir do commit que reúne os dois trabalhos.

## 2. O que a outra conversa entregou (já commitado em `main`)
- `ab56a91` — PLAN-DOTA86-020 aprovado (canon): `.atena/vault/canon/PLAN-DOTA86-020-guia-caminho-colecionador-completo.md`.
- `8c27f2d` — implementação (G6-A a G6-E) e a evidência `.atena/evidence/GUIDE-r6.md` (leia primeiro).
- O que muda para o jogador: o Guia passa a ensinar aba Coleções, Filtros, Travar carta, Fundir em lote e Sorte acumulada; duas tarefas novas (`sets`, `requests`); 15 → 17 tarefas. Sem migração, sem variável de ambiente, sem dependência nova.
- Arquivos tocados (conflito provável só se você mexeu neles): `web/src/guide/tasks.js`, `web/src/guide/anchors.js`, `web/src/guide/Guide.jsx` (rolagem até alvo fora da tela), `web/src/guide/manual.js` (TASK_SECTION), `web/src/pages/Collection.jsx`, `web/src/pages/CombatShop.jsx`, `web/src/pages/Requests.jsx` (só atributos `data-guide`), `web/scripts/check_guide.mjs`, `api/game/guide.py`, `api/game/tests.py`, `tools/guide_shots.py`.
- Verificado lá: motor 159, API 205 (DEBUG=1), seis `npm run test:*`, percurso `tools/guide_shots.py` a 1440 e 390 px sem falhas. NÃO verificado: API sob DEBUG=0 na imagem de produção e `package_prod.py`.

## 3. O que está no ar
- dota86-dev (https://dota86-dev.marizverso.com) roda o commit `cde908a2def4` (migrações 0001–0019, arte oficial via pacote de arte `Dota86-art-20261202.tar`). O `dota86-dev-atualizar.sh` do site já aceita o tar de arte (3º e 4º argumentos) e faz backup, migração, troca e rollback automático.

## 4. O que você faz
1. Leia `.atena/HANDOFF.md`, `GUIDE-r6.md` e o PLAN-020. Não reverta nem refaça o Guia.
2. Veja onde está o seu trabalho: `git status` e `git log --oneline -8`. Se ele está em outro branch ou worktree, me diga o nome e peça minha aprovação antes de qualquer merge/cherry-pick (o merge precisa da minha aprovação). Se tem mudanças soltas, mostre-as e compare com a lista de arquivos da §2.
3. Junte os dois trabalhos em `main` resolvendo conflitos à mão. Se você acrescentou tarefas ao Guia, mantenha a paridade de ids entre `web/src/guide/tasks.js` e `api/game/guide.py` (o `npm run test:guide` confere) e atualize `TASK_SECTION`. Se acrescentou migrações, numere depois da `0019` e confirme que são aditivas.
4. Rode tudo no resultado combinado: motor (`python -B -m unittest discover -s tests`), API completa e API sob `DJANGO_DEBUG=0` na imagem de produção (use um Postgres descartável; nunca duas suítes ao mesmo tempo no mesmo `test_dota86`), `npm run test:guide`, `test:manual`, `test:cards`, `test:sandbox`, `test:trace`, `test:report`, e `python -B tools/guide_shots.py --out .atena/generated/<pasta> --user <novo>` (use `-B`, não `-I`).
5. Peça minha aprovação para o commit local de congelamento do resultado combinado. Depois rode `python -I tools/package_prod.py` (sai o tar do commit, o pacote de arte e os sha256 em `.atena/generated/pacotes/`) e confira: sem `.env*`, sem `art/official` no tar do commit, MANIFEST com `arte=DOTA86_ART=official`, imagens web com a arte (202 arquivos).
6. Me entregue: commit, sha256 dos dois tar, migrações novas, o que muda para o jogador e os comandos da janela já preenchidos, em PowerShell, assim:
   - `cd D:\dev\marizverso.com\workspace\marizverso-2.0\B-D4-dota86-dev`
   - `scp` dos dois tar para `marizada-vps:~/` (o script `dota86-dev-atualizar.sh`, `compose.yaml` e `SHA256SUMS` do kit já estão na VPS; só reenvie se o site os tiver mudado)
   - na VPS: `sha256sum` dos tar e `sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-<commit12>.tar <sha256> ~/Dota86-art-<AAAAMMDD>.tar <sha256 da arte>`
7. Registre a evidência em `.atena/evidence/` (commit, sha256, testes, o que não foi coberto) e atualize o `HANDOFF.md`.

## 5. Regras
Nada de push, merge ou publicação sem minha aprovação. Segredos, tokens e o conteúdo de `dota86-client.json` nunca no chat nem em arquivos versionados. Não mexa no repositório do site nem na Central: se precisar de algo deles, faça uma passagem. Arte oficial só no pacote de arte, nunca no tar do commit. Se algo falhar na VPS, não mexa no servidor: peça o texto da tela e o log do script. Feche com recomendações claras, marcando a recomendada.
