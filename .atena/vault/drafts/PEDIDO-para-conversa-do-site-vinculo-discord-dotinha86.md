# Pedido para a conversa do site: vínculo Marizverso ↔ Discord do Dotinha86

2026-12-03 · Origem: PLAN-DOTA86-034 r2, lote **B-C**. O plano está aprovado, com aprovação por lote; o dono pediu esta passagem, e entregá-la à conversa do site libera a construção local.
Plano: `D:\dev\marizverso\games\dota86\.atena\vault\canon\PLAN-DOTA86-034-r2-discord-estrutura-e-vinculo.md`.

Para usar: cole na conversa do site "Execute o pedido que está em `D:\dev\marizverso\games\dota86\.atena\vault\drafts\PEDIDO-para-conversa-do-site-vinculo-discord-dotinha86.md`".

## O que construir

A página `marizverso.com/discord/dotinha`, que liga a conta Marizverso de uma pessoa ao Discord dela e entrega o cargo **Membro** no servidor Dotinha86. O cargo abre as categorias `comunidade86` e `chats86`.

**Este pedido cobre só construir e testar localmente.** Publicar, migrar a VPS e mudar o ambiente é o lote B-D, com aprovação própria.

## Fluxo aprovado

1. A pessoa entra no servidor e aceita as regras nativas do Discord. Até ser aprovada, vê só `ajuda86` e `dotinha86`.
2. Em `📌-regras`, abre `marizverso.com/discord/dotinha`.
3. Entra com a conta Marizverso (a mesma do jogo, com e-mail confirmado). Sem conta, cria uma.
4. Autoriza o Discord (escopo `identify`).
5. O site confere que ela **está no servidor** e **já aceitou as regras**, grava o vínculo e entrega `Membro`.

## Regras que não podem mudar sem o dono

- A aprovação é automática; ninguém precisa ter jogado antes.
- Nenhum e-mail é digitado no Discord. O Discord não é fonte de verdade.
- O jogo **não** exige Discord, e criar conta não exige Discord (DEC-002).
- Um Discord por conta e uma conta por Discord.
- Desvincular remove o cargo. Excluir a conta remove o vínculo.
- Guardar só o ID e o nome do Discord, com aviso da finalidade na própria página.
- O vínculo é separado do vínculo de playtester (DEC-001).
- Não precisa de bot sempre ligado.
- Enquanto a página não estiver publicada, a equipe entrega `Membro` à mão.

## Dados do Discord

- Servidor `Dotinha86`, ID `1577995172740988938`, Comunidade ativada.
- Cargo: `Membro` (nome exato).
- Aplicação do bot: `1551202323768934470`, o mesmo token de `DISCORD_ROLES_BOT_TOKEN`.
- O cargo do bot precisa ficar acima de `Membro`. Depois da montagem, o dono troca `Administrator` por `Manage Roles` (ainda não confirmado).

**Nenhum token ou segredo vai para o chat, para o repositório ou para a evidência. Não clicar em "Reset Token": derruba o `playtest-bot`.**

## O que já existe no site (lido em 2026-12-03, sem alterar nada)

| Peça | Onde | Observação |
|---|---|---|
| Identidade da conta | `lib/account-auth/core.ts` `identity()` | Já exige e-mail confirmado e conta autorizada. |
| Sessão atual | `lib/playtest/http.ts` `currentSession()` | Pode devolver sessão antiga de playtest, sem `userId`. Para o vínculo, exigir `userId`. |
| OAuth do Discord | `lib/playtest/oauth.ts` | `identify`, PKCE S256, `state`, cookie assinado de 10 min. `purpose` só aceita `link`. |
| Rotas OAuth | `app/api/auth/discord/{login,callback}` | Exclusivas do playtest; redirecionam para `/playtest`. |
| Cargos | `lib/playtest/discord.ts` `createRolesClient` | `grant` e `revoke` por nome de cargo, trata 429. Aceita `roleName: "Membro"`. |
| Limites | `lib/playtest/runtime.ts` `limiters()` | |
| Aviso de privacidade | `components/account/AccountNotice` | |

## O que falta

1. Página `/discord/dotinha`, com os estados: sem conta · e-mail não confirmado · falta autorizar o Discord · fora do servidor · regras não aceitas · vinculado · falha · desvincular.
2. Tabela própria do vínculo, com ID do Discord e usuário únicos, e a migração (a última é `0011`).
3. Consulta do membro (`GET /guilds/{guild}/members/{user}`): **só entregar o cargo se `pending` vier explicitamente `false`.** Ausente ou `true` = não entregar. Dar um cargo antes pula a triagem de regras do Discord.
4. Configuração do servidor Dotinha **separada** de `DISCORD_GUILD_ID` e `DISCORD_INVITE_URL`, que são do servidor Marizverso e não podem mudar. Passar a variável nova no `docker-compose.yml` e no `.env.example`.
5. Retorno do OAuth sem alterar o fluxo do playtest. Recomendação: reaproveitar o mesmo callback com um `purpose` novo, para não precisar registrar outro redirect URI. Falta conferir a qual aplicação o `DISCORD_CLIENT_ID` pertence (não verifiquei).
6. Desvincular por `POST` com checagem de origem, removendo o cargo.
7. Quem sai do servidor e volta recebe o cargo de novo ao reabrir a página.
8. Pessoa fora do servidor: mostrar o convite do Dotinha. O dono precisa gerar um convite permanente; não há um registrado aqui.
9. Limite de tentativas e falha fechada quando o Discord não responder. Se o cargo falhar, não mostrar "vinculado".
10. Texto de privacidade e retenção (revisão jurídica fica junto da abertura pública).

## Dois pontos para resolver na spec antes do código

**1. Já existe login social pelo Discord nas contas** (`lib/account-auth/social.ts`; `site_accounts` com `providerId = 'discord'`, escopo `identify` + `email`). Não verifiquei se está ligado em produção. **Recomendação:** o vínculo do Dotinha fica em tabela própria e só com `identify`, como o plano aprovou; se a conta já tiver um Discord de login diferente do autorizado, recusar e explicar. Usar o login social como o próprio vínculo mudaria o plano e precisa do dono.

**2. Exclusão de conta.** Procurei em `lib/` e `app/` e não achei exclusão da conta compartilhada (só o `deleteMyData` do playtest). Confirmar. Se não existir, a tabela ainda deve apagar em cascata, o desvincular é o caminho do usuário, e o pedido de exclusão feito à equipe precisa remover o cargo.

## Aceite do B-C

- `Membro` só é entregue com conta de e-mail confirmado, pessoa no servidor e `pending` igual a `false`.
- Um segundo vínculo é recusado nos dois sentidos (mesma conta com outro Discord; mesmo Discord em outra conta).
- Desvincular remove o cargo.
- O fluxo de playtest (DEC-001) continua igual, com os testes dele passando.
- Testes cobrindo os itens acima e as falhas do Discord (fora do servidor, 429, indisponível), com cliente simulado.
- Nenhum segredo, e-mail ou token em log.

## Riscos

- **M4:** antes do B-D, testar com envio real se o e-mail de confirmação da conta chega. Sem isso ninguém passa da etapa 3.
- **M5:** DEC-001 e DEC-002 não cobrem o vínculo de jogador comum. Registrar a decisão no `.atena` do site neste lote.
- **M6:** retenção e privacidade do ID do Discord.
- `pending` na consulta do membro precisa ser conferido num teste real no B-D, com uma conta que ainda não aceitou as regras.

## Cuidados no repositório do site

- Seguir o ADD do site: `spec.md`, `plan.md`, `tasks.md` e `acceptance.md`, e as aprovações dele.
- Há mudanças não commitadas de outras conversas (inclusive em `services/discord`). Não tocar; adicionar ao commit só os arquivos deste lote.
- Commit só com autorização do dono; sem push nem publicação.

## Ao terminar

Informar: o que foi testado e o que não foi, o commit (se autorizado), as variáveis novas e os passos do dono para o B-D (redirect URI se for o caso, convite, variáveis na VPS). Depois da publicação, a conversa do Dota86 atualiza `discord/messages/regras.md` com o link da página.
