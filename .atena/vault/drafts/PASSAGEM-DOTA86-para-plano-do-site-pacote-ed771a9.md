> **SUBSTITUÍDA** por `PASSAGEM-DOTA86-para-plano-do-site-pacote-30cc81c.md`. Não usar.

# Passagem para o plano do marizverso: publicar o Dota86 `ed771a973d31` junto do novo painel admin

Rascunho para o dono colar na conversa do site. **Nada foi enviado nem publicado.** Pedido do dono (2026-12-02): a publicação do
Dota86 entra num plano do marizverso, na mesma janela do novo painel admin. Evidência: `.atena/evidence/DEV-r6.md`.

## O que entra
- No ar hoje: `bce42e6b7dc0`, migrações até `0024`, `DOTA86_ART=official`, carteira 1.
- Novo: `ed771a973d31` (pasta `D:\dev\marizverso\games\dota86\.atena\generated\pacotes\`).
  - `Dota86-ed771a973d31.tar` · sha256 `efdf4990fe3261f6c4ffa47086d362476987771da3c50fb67ce2443bf6ef70e6`
  - `Dota86-art-20261203.tar` · sha256 `d1827e8cef6b6fe1c633be882598bff99c47027c3cc63947cce2acd643cf92cb`
- Uma migração: `0025_player_perks` (aditiva). Sem dependência, segredo ou variável obrigatória nova.

## Estatísticas no painel admin (opcional na mesma janela)
O endpoint `metrics/v1` fica em 503 sem `DOTA86_METRICS_TOKEN`. Para ligar, seguir `PEDIDO-para-conversa-do-site-metricas-dota86-dev.md`
§1 e §2 (token igual nos dois lados; decisão sobre supressão de totais). Os avisos de "sem commit e sem pacote" daquele texto estão
vencidos. Conferir na VPS se o token já foi configurado: daqui não dá para saber. Pode subir o pacote sem token e ligar depois.

## Janela (do dono)
No PC (PowerShell):

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-ed771a973d31.tar marizada-vps:~/
```

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261203.tar marizada-vps:~/
```

Na VPS:

```
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-ed771a973d31.tar efdf4990fe3261f6c4ffa47086d362476987771da3c50fb67ce2443bf6ef70e6 ~/Dota86-art-20261203.tar d1827e8cef6b6fe1c633be882598bff99c47027c3cc63947cce2acd643cf92cb
```

O script faz o backup antes das migrações. O primeiro passo mostra o commit no ar: se não for `bce42e6b7dc0`, parar e conferir.

## Depois da janela
1. O log mostra `0025_player_perks` aplicada e o Início mostra o patch 2026-12-02.3.
2. Menu em grupos, com DP no Modo Carreira e MMR na Ranked.
3. Loja em três vitrines; abrir um baú (também no celular).
4. Oficina: aba Bancada aparece. Ranked: medalhas.
5. A partida continua por duelos (a partida por lutas está desligada).

## Voltar
Trocar só as imagens para as do `bce42e6b7dc0` (comando no log do script). Testado: a imagem antiga cria conta no banco migrado.
Não restaurar o dump, salvo dano aos dados.
