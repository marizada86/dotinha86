# DISCORD-r3: B-A do PLAN-DOTA86-034 r2 (2026-12-03)

Só local (SPEC-DOTA86-037). Nenhuma chamada ao Discord, sem commit. Mesmo assistente fez e conferiu.

| Id | Resultado |
|---|---|
| A1 | 38/38 testes e `typecheck` sem erros; `discord.yaml` e `messages/` do Marizverso sem diferença |
| A2, A3 | Matriz calculada pelas permissões: sem cargo só `ademirs` e `dotinha`, escrevendo apenas em `⛑️-suporte-equipe`; `Membro` abre `comunidade` e `chats`; `playtest` só com `Playtester`; `equipe` em nenhum dos quatro perfis |
| A4 | Migração simulada: 29 ações (6 categorias, 9 canais novos, 7 movidos, 5 mensagens, 1 edição, 1 ajuste), depois 0; sem duplicata |
| A5 | O texto de entrada manda pedir a liberação em `⛑️-suporte-equipe`; não há link de página |

**Seria apagado com `--prune` (24 itens):** categorias `📌 COMECE AQUI`, `📣 NOVIDADES`, `💬 COMUNIDADE`, `🛠️ AJUDA`,
`🧪 PLAYTEST`, `🎙️ VOZ`, `🔒 EQUIPE`, `Canais de Texto`, `Canais de Voz`; canais `👋-bem-vindo`, `📜-regras`,
`❓-como-jogar`, `📣-anúncios`, `🧾-notas-de-patch`, `💬-geral`, `🃏-decks-e-táticas`, `🎁-saiu-no-baú`, `🌀-off-topic`,
`🐞-bugs`, `💡-sugestões`, `🙋-dúvidas`, `geral`, `rules`, `Geral`. Os 5 padrões do Discord só aparecem se ainda
existirem.

## Não verificado
- Estado real do servidor: a simulação parte do que foi aplicado mais os padrões listados na DISCORD-r2. O dry-run do
  B-B é que vale.
- Comportamento real das permissões no Discord (conferir "Ver servidor como cargo" no B-B).
- O `--prune` pede `apagar` digitado: precisa ser rodado pelo dono num terminal.

## Observações
- Um `Playtester` sem `Membro` não vê `comunidade` nem `chats`: dar os dois aos convidados.
- Risco M1 resolvido movendo canais (`adoptChannels`), em vez de mudar a limpeza.
