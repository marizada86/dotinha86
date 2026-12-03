# Discord do Dotinha86

Estrutura do servidor como código (PLAN-DOTA86-034 r2). A ferramenta é a do site: `D:\dev\marizverso.com\services\discord`.

## Antes (B-002, passos do dono)

1. Criar o servidor com o nome **Dotinha86** (a ferramenta recusa outro nome) e ativar o modo **Comunidade**.
2. Convidar a aplicação do Marizverso (OAuth2 > URL Generator: `bot` e `applications.commands`, Administrator).
3. Copiar o ID do servidor e acrescentá-lo a `DISCORD_ALLOWED_GUILD_IDS` no `.env` da ferramenta.

Depois do primeiro `--apply`, à mão: apagar os canais que o Discord cria sozinho em servidor novo e dar o cargo **Admin** a si.

## Aplicar (rodar na pasta da ferramenta)

```powershell
npm run apply -- --config D:\dev\marizverso\games\dota86\discord --guild <id>
```

Isso só mostra o plano. Depois de conferir, o mesmo comando com `--apply` no fim altera o servidor. Não usar `--prune`.

## Entrada

Sem cargo, aparecem só `ajuda86` e `dotinha86`. O cargo `Membro` abre `comunidade86` e `chats86`. Enquanto a página de
vínculo do site não existe (B-C), a equipe dá o cargo à mão, e só a quem **já aceitou as regras**: dar cargo antes
disso pula o aceite. Não peça o e-mail em canal.

A primeira migração da estrutura antiga usa `--prune` para apagar o que sobra: a ferramenta lista tudo e pede para
digitar `apagar`.

## Editar

Mude `discord.yaml` ou `messages/` e rode de novo. O Discord não é fonte de verdade de contas, pedidos ou compras.
Sem arte da Valve, fotos de pros ou logos de times em ícone, emojis e anúncios.
