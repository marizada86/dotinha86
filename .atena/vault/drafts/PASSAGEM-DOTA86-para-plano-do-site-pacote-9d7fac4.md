# Passagem para o plano do marizverso: publicar o Dota86 `9d7fac4fb27a`

Rascunho para o dono. **Nada foi enviado nem publicado.** Evidência: `.atena/evidence/DEV-r9.md`.

## O que entra (sobre o `9a8b0335d3de`, no ar)
Quadro de Avisos no Início com o Pacote Fundador fixado, histórico de avisos, comando `manage.py notice`, Perfil básico
e "Entendi" à direita. Migração `0032` (só cria duas tabelas). Sem variável, segredo ou dependência nova; as
`DOTA86_FOUNDER_*` que já estão em `secrets/api.env` continuam valendo.

## Janela (do dono), no PC (PowerShell)

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-9d7fac4fb27a.tar marizada-vps:~/
```

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261203.tar marizada-vps:~/
```

Na VPS (o hash da arte mudou desde a janela anterior):

```
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-9d7fac4fb27a.tar 14fe9d1d6e0d8e873bd594ee7a562279c0553df399c253286c743699d6557da3 ~/Dota86-art-20261203.tar f974c558132b6766f7543a3d5a2197e3cf8f41fe413cf71f685884a43a22341f
```

## Depois
- Início: quadro "Avisos" abaixo do nome, Fundador fixado na conta playtester; clicar no nick abre o Perfil.
- Publicar um aviso: `sudo docker exec dota86-dev-api-1 python manage.py notice add "Título" "Texto" --kind aviso --days 7`

## Voltar
A `0032` só acrescenta tabelas: trocar as imagens para `9a8b0335d3de` deve bastar, **sem** restaurar o dump (a imagem
antiga contra o banco com a `0032` não foi testada).
