# DISCORD-r1: B-001 do PLAN-DOTA86-034 (2026-12-03)

Execução local (SPEC-DOTA86-035). Nada foi criado no Discord e nenhum token foi usado. Commit local autorizado pelo dono; sem push.
Mesmo assistente fez e conferiu; não é revisão independente.

## Entregue
- `discord/`: `discord.yaml`, 5 textos, README e ícone `D86` (SVG e PNG 512×512).
- Site, `services/discord`: `--config` (exige `--guild`), `guild.name` como trava, emoji em nomes de canal,
  `src/target.ts` e teste, README; adendo na SPEC-003. As alterações anteriores de outro trabalho naquela pasta
  (`playtest-bot.ts`, `register-commands.ts`, `statistics-client*`) não foram tocadas.

## Conferido
| Id | Resultado |
|---|---|
| A1 | `npm test` 32/32; `npm run typecheck` sem erros |
| A2 | `discord.yaml` e `messages/` do Marizverso sem diferença; sem `--config` o alvo continua o do `.env` |
| A3 | `--config` sem `--guild` recusado na linha de comando; trava de nome coberta só por teste unitário |
| A4 | Simulação sem rede: servidor vazio gera 5 cargos, 7 categorias, 19 canais, 6 mensagens, 2 regras de AutoMod; servidor aplicado gera 0 ações |
| A5 | Sem cargo, ficam ocultos os 2 canais de Playtest, a voz do playtest e os 2 de Equipe |
| A6 | Aprovado pelo dono em 2026-12-03 (textos e ícone `D86`) |

Emoji no nome: o convite do cartinha devolve `U+1F6E1 U+FE0F` no nome do canal, indício de que o Discord preserva.

## Não verificado
- Nenhuma chamada real à API: o dry-run de verdade é a S-005.
- Se o Discord alterar algum nome, o 2º dry-run vai mostrar diferença.
- Ícone visto como imagem e reduzido a 32 px; o recorte do Discord só se vê no servidor.

## Revisão do ícone (2026-12-03, pedido do dono)
O dono pediu o nome no símbolo ("Dotinha86" ou "D86"). Duas versões comparadas, recortadas em círculo a 240, 96 e
48 px. O dono escolheu a `D86`, a mais legível a 48 px; a outra foi removida.

## Observações
- `Dev` também vê `denúncias-recebidas` (a ferramenta só tem um nível "equipe").
- O plano resumia a meta do playtest como "menos de 15 min"; corrigido para PT1′ (15) e PT1′b (25) da SPEC-007 r2.
- A SPEC-007 r2 ainda cita ambiente local e etapa 5/6; o texto do canal usa o dota86-dev e "circuito" sem número.
