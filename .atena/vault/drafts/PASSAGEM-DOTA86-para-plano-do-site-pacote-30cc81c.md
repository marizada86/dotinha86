# Passagem para o plano do marizverso: publicar o Dota86 `30cc81c6a6df` junto do novo painel admin

Rascunho para o dono colar na conversa do site. **Nada foi enviado nem publicado.** Substitui a passagem do `ed771a9`.
Evidência: `.atena/evidence/DEV-r7.md`.

## O que entra
- No ar: `bce42e6b7dc0`, migrações até `0024`, `DOTA86_ART=official`, carteira 1.
- Pasta: `D:\dev\marizverso\games\dota86\.atena\generated\pacotes\`
  - `Dota86-30cc81c6a6df.tar` · sha256 `92d86b950915b840dfa7b8bddaf20a6969562286f75fe270b50aa09eff4b284b`
  - `Dota86-art-20261203.tar` · sha256 `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9`
- Migrações `0025` e `0026` (aditivas). Sem dependência, segredo ou variável obrigatória nova.

## Estatísticas no painel admin (opcional na mesma janela)
Sem `DOTA86_METRICS_TOKEN` a rota fica em 503. Para ligar: `PEDIDO-para-conversa-do-site-metricas-dota86-dev.md` §1 e §2
(os avisos de "sem commit e sem pacote" daquele texto estão vencidos). Conferir na VPS se o token já foi configurado.

## Janela (do dono)
No PC (PowerShell):

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-30cc81c6a6df.tar marizada-vps:~/
```

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261203.tar marizada-vps:~/
```

Na VPS:

```
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-30cc81c6a6df.tar 92d86b950915b840dfa7b8bddaf20a6969562286f75fe270b50aa09eff4b284b ~/Dota86-art-20261203.tar 22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9
```

O script faz o backup antes das migrações. Se o commit no ar não for `bce42e6b7dc0`, parar e conferir.

## Depois da janela
1. Log: `0025` e `0026` aplicadas; Início mostra o patch 2026-12-02.3.
2. Menu em grupos; Loja em três vitrines; Oficina com a aba Bancada; Ranked com medalhas; partida ainda por duelos.
3. Contas que já têm vários decks continuam com todos.
4. **Contas de teste recebem as Melhorias** (as de playtester já têm). No contêiner da api, trocando `NOME1 NOME2` pelos
   usuários (o nome do contêiner é do kit do site):

```
for p in open_all repair_all fuse_batch triage forge_repair train_all quick_repair quick_fuse quick_sell quick_open sure dashboard card_marks deck_helper auto_repair; do python manage.py grant_perk $p NOME1 NOME2; done
```

## Voltar
Trocar só as imagens para as do `bce42e6b7dc0` (comando no log do script). Testado: a imagem antiga cria conta e deck no banco
migrado. Não restaurar o dump, salvo dano aos dados.
