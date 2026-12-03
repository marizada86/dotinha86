# Passagem para o plano do marizverso: publicar o Dota86 `9a8b0335d3de`

Rascunho para o dono colar na conversa do site. **Nada foi enviado nem publicado.** Substitui a passagem do `30cc81c`.
Evidência: `.atena/evidence/DEV-r8.md`.

## O que entra
Partida por lutas, janela da batalha, Carreira de 25 etapas calibrada, índice da Ranked novo, 10 times sul-americanos,
nota de patch 2026-12-03.1 e Pacote Fundador (só playtesters).

- Pasta: `D:\dev\marizverso\games\dota86\.atena\generated\pacotes\`
  - `Dota86-9a8b0335d3de.tar` · sha256 `3359dd2bfc598dbb964f18a71cbad370b8a8b4579435779554df3d3c0a45a08c`
  - `Dota86-art-20261203.tar` · sha256 `e246c4b39d5982cb2019cfcf1f7482abb9699bfe65738d14ba8326c193fc1810`
- Migrações até `0031`. A `0029` muda o avanço na Carreira; `0027` e `0031` recalculam defesas (cerca de 1,4 s cada na
  máquina de desenvolvimento). **Fazer backup antes.**
- **Conferir o que está no ar antes** (último registro: `bce42e6`, migrações `0024`; o `30cc81c` pode ter entrado depois).

## Variáveis novas (arquivo de ambiente da api no servidor)
```
DOTA86_FOUNDER_ON=1
DOTA86_FOUNDER_UNTIL=2027-01-02
```
- Se publicar depois de 03/12/2026, usar a data do dia + 30.
- `DOTA86_FOUNDER_AUDIENCE` fica de fora (padrão: só playtesters).
- `DOTA86_FOUNDER_TOKEN` (segredo, ≥ 32 bytes, diferente do das métricas): só quando o painel for ler os avisos
  (`PEDIDO-para-conversa-do-site-avisos-fundador.md`). Sem ele a rota fica desligada.
- Conferir se o compose do servidor repassa essas variáveis à api.

## Janela (do dono)
No PC (PowerShell):

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-9a8b0335d3de.tar marizada-vps:~/
```

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261203.tar marizada-vps:~/
```

Na VPS:

```
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-9a8b0335d3de.tar 3359dd2bfc598dbb964f18a71cbad370b8a8b4579435779554df3d3c0a45a08c ~/Dota86-art-20261203.tar e246c4b39d5982cb2019cfcf1f7482abb9699bfe65738d14ba8326c193fc1810
```

## Depois da janela
1. Log: migrações até `0031`; Início mostra o patch 2026-12-03.1.
2. Carreira com 25 etapas; batalha em janela; conta playtester vê a faixa do Fundador com o QR e o aviso de que não
   recebe o pacote; conta comum não vê a faixa.
3. Pagamento se confere no extrato do banco. **Não** rodar `grant_founder` para conta playtester (usar `--dismiss`).

## Voltar
**Não basta trocar a imagem:** a `0029` renumera o avanço na Carreira. Antes de voltar a imagem, com a imagem **nova**:
`python manage.py migrate game NNNN`, onde `NNNN` é a última migração da versão que vai voltar (`0024` ou `0026`).
Desfazer e reaplicar até a `0024` foi testado só em banco vazio; o avanço da `0029`, em banco de teste (MIGRACAO-0029-r1).
A imagem antiga contra o banco desfeito **não foi testada**.
