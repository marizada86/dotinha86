# DEV-r4 · Pacote 3b43ce13bcee para o dota86-dev (2026-12-02)

Pedido do dono: "Sim, montar o pacote DEV-r4". **Nada foi publicado**: só a geração e as conferências. A janela na VPS é do dono.
Congela o commit `3b43ce13bcee2e300c42cce3815aded63fe9cc0b` (árvore rastreada limpa). Commits posteriores só tocam `.atena/` (fora do pacote por `export-ignore`).

## Pacotes (`.atena/generated/pacotes/`, fora do git)

| Arquivo | Tamanho | sha256 |
|---|---|---|
| `Dota86-3b43ce13bcee.tar` | 3.164.160 B | `3719f9f67d913f54990907ab8cc717d1e237411c4292486b2b676fea3a2e2f53` |
| `Dota86-art-20261202.tar` | 10.885.120 B | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` (**igual ao do DEV-r2 e r3**: a arte oficial não mudou) |

`MANIFEST-3b43ce13bcee.txt`: migrações 0001 a **0021** (última `0021_player_patch_seen.py`), `arte=DOTA86_ART=official`. Gerado por `python -I tools/package_prod.py` (39 s, Docker ligado).

## O que o pacote leva em relação ao que está no ar (`8c27f2dcb285`, DEV-r3)
- **Migrações novas, todas aditivas**: `0020_player_nick` (4 colunas e uma restrição única condicional) e `0021_player_patch_seen` (1 coluna). Sem variável, segredo ou dependência nova. Voltar às imagens antigas é seguro (as colunas ficam sem uso).
- O **e-mail deixa de aparecer** (nick próprio, modal no 1º acesso da conta Marizverso), a **abertura de baú nova** com a arte própria (`web/public/art/own/`, 36 WebP, login com o cenário), **excluir deck**, **Reparar tudo, Forja grátis no reparo e Queimar sugeridas**, **reparo a 4 Fragmentos**, **Forja que exige a posse**, DOTA86+ no menu, janelas que fecham ao clicar fora, ajustes de Loja, Coleção, Arena e Conquistas (U4).
- **Planos do DOTA86+ de 1, 3 e 6 meses** à vista, com "Em breve" (a carteira e os pacotes seguem **desligados**: `DOTA86_WALLET_ENABLED=0` e `DOTA86_WALLET_BUNDLES_ENABLED=0` no kit).
- **"O que mudou no último patch"** no Início, com a primeira entrada (`data/patch_notes.json`, copiado pelo `Dockerfile.api`).

## Conferências

| Conferência | Resultado |
|---|---|
| Árvore rastreada | limpa (`git status --untracked-files=no`) no commit `3b43ce13bcee` |
| Motor (`unittest discover`) | 159 OK |
| API completa, imagem `dota86-api:3b43ce13bcee`, `DJANGO_DEBUG=0`, raiz somente leitura, `DOTA86_ART=official`, segredo e senha de produção (a API **recusa subir** sem eles), Postgres descartável em rede própria (stack de dev não tocado) | **276 OK** |
| `manage.py check`, `migrate --noinput` (do zero até 0021) e `makemigrations --check` na imagem de produção | sem problemas; 0020 e 0021 aplicadas; sem mudanças pendentes |
| `npm run test:guide` / `test:manual` / `test:account` | 84 marcas, 17 tarefas; 9 seções e 152 números do motor; plano do menu OK |
| Tar do commit: `.env*`, `art/`, `art/official`, `node_modules`, `web/dist`, `.atena/`, `data/raw` | nenhum (307 entradas) |
| No tar | `api/game/patch_notes.py`, `data/patch_notes.json`, migrações 0020 e 0021, `web/public/art/own/` (36 WebP, `MANIFEST.md`, `art_own.json`), `PatchNotes.jsx` |
| Tar de arte | 202 arquivos em `web/public/art/official` |
| Imagem da web servida (nginx, porta 8080, upstream de mentira) | `/` 200 e `noindex`; `/art/own/abertura/BAU-BASE-aberto.webp` 200; `/art/own/cenarios/CENA-ENTRADA-01.webp` 200; `/art/own/art_own.json` 200; `/art/official/art_manifest.json` 200; imagem oficial de herói 200 |
| Contraste (`tools/ui_checks.py`, 1440 e 390 px, no código deste commit) | 0 abaixo da meta |

Nota: a 1ª rodada da API na imagem falhou 2 testes (`test_health_sem_login_e_sem_banco`, `test_browser_origin_passes_csrf`) por **configuração do meu teste**: `DJANGO_ALLOWED_HOSTS` sem `testserver` (400 do Django). Com o host permitido, 276 OK. Não é falha do pacote.

## Não coberto
- Login real com a conta Marizverso e a aparência no navegador na VPS (só com o ambiente real); o celular.
- O kit do site na VPS (`dota86-dev-atualizar.sh`, `compose.yaml`): **não mudou** desde o DEV-r3, então não precisa ser reenviado; confira o `SHA256SUMS` se tiver dúvida.
- Contas já existentes na VPS aparecem como "Jogador N" no ranking até entrarem de novo e escolherem o nick.
- Quem já vendeu cartas perde o direito de forjar esses itens até ganhá-los de novo (Forja com posse; sem migração).

## Janela no dota86-dev (do dono, PowerShell do PC)

```
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-3b43ce13bcee.tar marizada-vps:~/
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261202.tar marizada-vps:~/
```

Depois, entre na VPS (`marizada-vps`) e rode, **lá**:

```
sha256sum ~/Dota86-3b43ce13bcee.tar ~/Dota86-art-20261202.tar
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-3b43ce13bcee.tar 3719f9f67d913f54990907ab8cc717d1e237411c4292486b2b676fea3a2e2f53 ~/Dota86-art-20261202.tar a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604
```

O `sha256sum` tem de mostrar exatamente os dois valores da tabela. O script faz o backup do banco antes das migrações (como no DEV-r3).

## Depois da janela (conferir, com uma conta Marizverso)
1. **Nenhum e-mail na tela** (Início e rodapé do menu); o 1º acesso abre "Escolha seu nick".
2. Início com **"O que mudou no último patch"** aberto e o selo NOVO; "Entendi" recolhe.
3. **DOTA86+ e Marizetes** mostra 1, 3 e 6 meses (5, 15 e 30) com "Em breve".
4. **Loja**: o baú aparece desenhado e a abertura sai em tela cheia; **login**: o cenário de Entrada.
5. Se algo falhar, **não corrigir na VPS**: voltar com as imagens `8c27f2dcb285` (as migrações novas só acrescentam colunas) e avisar.

## Janela no dota86-dev (2026-12-02 12:52–12:54 UTC) — publicado pelo dono
- Antes: `no ar agora: commit b6ce051c32c9` (o pacote do PLAN-023, não o `8c27f2dcb285` que o DEV-r3 registrava: alguém subiu o `b6ce051` entre as duas janelas). Depois: **`3b43ce13bcee`**. `carteira no .env: 1`.
- Passo 0: sha256 dos dois tar iguais aos desta evidência (`3719f9f6…2f53` e `a5f22a36…d604`) e arquivos do kit conferidos. Passo 1: imagens novas, "api sem root".
- Passo 2: backup do banco **PASS** (`dota86_dev-20261202T125254Z.dump`, 232.206 bytes, restaurado: auth_user=7, django_migrations=37; offsite ok, 6 no Drive).
- Passo 3: o **worker foi parado** para a migração; migrações aplicadas na imagem nova: **`0020_player_nick` e `0021_player_patch_seen` OK**; `DEBUG=False`; system check sem problemas.
- Passo 4: troca api + web + worker; `dota86-api:3b43ce13bcee` e `dota86-web:3b43ce13bcee` healthy; "API alcança a Central"; `DOTA86_ART=official`.
- Passo 5 (sondas públicas): home 200, noindex (cabeçalho e meta), `/api/health` 200, login de desenvolvimento recusado (403), Central e Ruth no ar, arte oficial (manifesto 200 e herói, item, time e pro com imagem).
- Resultado: `PASS dota86-dev atualizado: b6ce051c32c9 -> 3b43ce13bcee`; imagens anteriores mantidas. Log: `~/atena-ops/dota86-dev-atualizar-20261202T125225Z.log`.
- Voltar, se precisar: `sed -i 's/^DOTA86_COMMIT=.*/DOTA86_COMMIT=b6ce051c32c9/' /opt/dota86-dev/.env` e `docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env up -d --wait api web`; se for preciso desfazer a migração, restaurar o dump `/root/marizverso-backups/dota86-dev-daily/dota86_dev-20261202T125254Z.dump`.

### Observações
- **A carteira está ligada no dev** (`carteira no .env: 1`, worker rodando), diferente do que o PLANO-021 supunha. Com `DOTA86_WALLET_BUNDLES_ENABLED` desligado, a tela mostra o plano de **1 mês** compráveis e os de **3 e 6 meses com "Em breve"**; a compra de 1 mês passa pela Central. Vale conferir esse caminho na tela.
- O dev tem 7 contas (`auth_user=7`): as que já existiam aparecem como "Jogador N" no ranking até entrarem e escolherem o nick.

### Pendente (do dono, no navegador, com uma conta Marizverso)
Os 4 itens da seção "Depois da janela" acima: nenhum e-mail na tela e o modal do nick; patch aberto com NOVO; os três planos na tela DOTA86+; baú desenhado, abertura em tela cheia e o cenário de Entrada no login.
