---
id: PLAN-DOTA86-034
title: Discord do Dotinha86
revised_by: PLAN-DOTA86-034-r2-discord-estrutura-e-vinculo.md (estrutura, lotes, D3, D4 e D7)
status: APROVADO r1 (2026-12-03, "Recomendações aprovadas": D1 a D10, por lote, B-001 liberado). Execução do
  B-001 na SPEC-DOTA86-035.
approval:
  mode: "per-batch"
  approved_at: "2026-12-03"
  approved_by: "dono (chat, \"Recomendações aprovadas\")"
  released: ["B-001"]
base: PLAN-DOTA86-004 (acesso sem Discord), -032 (roteiro e playtest M1.4), -033 (Fundador),
  VISUAL-DOTA86-001; no site: PLN-001 (draft) e SPEC-003 (Discord como código)
papéis consultados (procedimentos lidos e aplicados em sequência pelo mesmo assistente; não é revisão independente):
  Atena (plano e gates), Miyazaki (comunidade e playtest), Indiano (automação), Prometeus (identidade)
origem: pedido do dono, com https://discord.gg/cartinha como referência
---

# PLAN-DOTA86-034: Discord do Dotinha86

## 1. A referência (lida em 2026-12-03, só dados públicos do convite)

| Item | cartinha |
|---|---|
| Nome | `cartinha 🎴` |
| Tamanho | 1.414 membros, 109 a 112 online |
| Impulsos | 178 (nível 3): link próprio `discord.gg/cartinha`, banner e ícone animados |
| Tag de servidor | `inha`, com o traço de perfil `cartinha.net` |
| Verificação | alta |
| Canal do convite | `🛡️-denuncias` (nomes com emoji e fonte estilizada) |
| Widget público | desligado |

**Não vistos:** categorias, canais, cargos, bots, regras e entrada. Exigem estar logado e no servidor. A estrutura da §3
é proposta nossa, não cópia da deles.

O que vale copiar: servidor só do jogo, nome curto no diminutivo, ligação clara com o site, convite fácil de lembrar,
canal de denúncia visível. O que não cabe agora: o que depende de volume ou de impulsos.

## 2. Decisões (recomendada marcada)

| Id | Decisão | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Onde | **Servidor próprio do jogo**; o do Marizverso continua do estúdio, com link entre os dois | categoria dentro do Marizverso (menos moderação, menos identidade) |
| D2 | Nome | **`Dotinha86`**; o jogo continua "Dota86" nas telas (renomear é outro assunto) | `Dota86` |
| D3 | Visual | **Emoji no começo do canal**, sem fonte estilizada (atrapalha busca e leitor de tela); ícone próprio "86" em brasa sobre pedra | sem emoji (não muda a ferramenta) |
| D4 | Tamanho | **Enxuto** (§3); canal novo só quando houver conversa para ele | estrutura completa desde o início |
| D5 | Como montar | **Como código**: arquivos em `dota86/discord/`, aplicados pela ferramenta do site com uma opção `--config` | montar à mão |
| D6 | Bot | **A mesma aplicação do Marizverso**, convidada ao novo servidor (sem token novo); o bot de playtest segue só lá | aplicação "Dotinha86" própria |
| D7 | Abertura | **Duas ondas**: fechada para o playtest M1.4, pública depois dos gates (§6) | pública já |
| D8 | Verificação | **Média** na fase fechada, **alta** na pública | alta desde o início |
| D9 | Convite | **Convite sem validade + redirecionamento** `marizverso.com/dotinha`, para trocar o código sem quebrar links | só o convite cru |
| D10 | Fora por agora | **Mercado e trocas, bot de ranking, webhook de patch, cargos Fundador e DOTA86+, tag e link próprio** | incluir já |

Regra herdada (canon): **o jogo nunca exige Discord**. A fonte de verdade de pedidos, contas e compras é o jogo; o
Discord é conversa e aviso.

## 3. Estrutura proposta

| Categoria | Canais | Quem escreve |
|---|---|---|
| 📌 COMECE AQUI | `👋-bem-vindo`, `📜-regras`, `❓-como-jogar` | equipe |
| 📣 NOVIDADES | `📣-anúncios`, `🧾-notas-de-patch` | equipe |
| 💬 COMUNIDADE | `💬-geral`, `🃏-decks-e-táticas`, `🎁-saiu-no-baú`, `🌀-off-topic` | todos |
| 🛠️ AJUDA | fóruns `🐞-bugs` (aberto, corrigido, não reproduzido), `💡-sugestões` (nova, em análise, aceita, recusada), `🙋-dúvidas` (aberta, resolvida); texto `🛡️-denúncias` | todos |
| 🧪 PLAYTEST | `🧭-como-testar`, `🗒️-feedback-do-teste` | só Playtester |
| 🎙️ VOZ | `Lounge`, `Playtest ao vivo` (Playtester) | todos |
| 🔒 EQUIPE | `equipe`, `denúncias-recebidas` | equipe |

- `🛡️-denúncias` é só leitura e ensina a denunciar **em privado** (denúncia aberta expõe pessoas).
- "Pedir personagem" **não** ganha canal: já existe dentro do jogo.
- Cargos: `Admin`, `Community Manager`, `Dev`, `Playtester`, `Membro`. Os de notificação entram quando houver como
  a pessoa escolher sozinha.
- Segurança: AutoMod de spam e de menções em massa, aceite das regras na entrada, `@everyone` sem menção geral.
- Regras: as do Marizverso, mais idade mínima do Discord (13), nada de venda ou troca de conta, nada de dados de
  pagamento no chat, e o aviso "fan game sem afiliação com a Valve".
- Arte: sem logo, retratos ou medalhas da Valve, sem fotos de pros e sem logos de times, em ícone, emojis e anúncios.

## 4. Lotes

| Lote | Etapa | Entrega | Quem | Aceitação |
|---|---|---|---|---|
| **B-001 Preparar** (local) | S-001 | `dota86/discord/discord.yaml` e textos (bem-vindo, regras, como jogar, como testar, denúncias) | assistente | dono lê e aprova os textos |
| | S-002 | No site: `--config <pasta>` e nomes com emoji em `services/discord` | assistente | `npm test` e `typecheck` verdes; sem opção, o plano do Marizverso não muda |
| | S-003 | Ícone próprio 512×512 em PNG, a partir do favicon e da bíblia visual | assistente | dono aprova a imagem; legível a 32 px |
| **B-002 Criar** | S-004 | Criar o servidor, ativar Comunidade, convidar o bot, anotar o ID | **dono** | bot no servidor |
| | S-005 | Dry-run, revisão do plano, `--apply` (aprovação à parte) | os dois | 2º dry-run diz "Nada a criar ou alterar" |
| | S-006 | Conferir com uma conta sem cargo; completar à mão o que a API recusar | dono | sem cargo, não se vê Playtest nem Equipe |
| **B-003 Playtest M1.4** | S-007 | Convidar de 3 a 5 pessoas, cargo Playtester, roteiro em `🧭-como-testar` (SPEC-007) | dono | feedback humano registrado em evidência |
| **B-004 Abrir** | S-008 | Convite sem validade, redirecionamento, link no jogo, anúncio, verificação alta | os dois | gates da §6 cumpridos |

**B-005, depois e com plano próprio:** webhook das notas de patch, cargo Fundador (quando o pacote for ligado), canal da
Ranked, canal de trocas (com o mercado, M3), tag e link próprio (dependem de impulsos).

Arquivos: B-001 cria `discord/**` no Dota86 e altera `services/discord/**` no site. O repositório do site tem
alterações sem commit de outro trabalho: preservar e conferir antes de editar. Sem dependência nova. Recuperação: B-001
é reversível pelo git; no Discord a ferramenta não apaga nada sem `--prune`, que **não será usado**.

Esforço: B-001 pequeno (uma sessão); B-002 cerca de 30 minutos do dono mais a conferência.

## 5. Playtest M1.4 pelo Discord (resumo; o detalhe é o SPEC-007)

- **Testar:** pessoa nova completa o deck e vence o Circuito Amador.
- **Build:** o pacote publicado no `dota86-dev.marizverso.com` na data.
- **Metas (SPEC-007 r2):** deck completo em menos de 15 minutos (PT1′); Circuito Amador vencido em menos de 25 (PT1′b).
- **Observar:** onde travou, o que não entendeu, o que quis repetir.
- **Feedback:** em `🗒️-feedback-do-teste`; diversão e dificuldade ficam sem verificação até ele existir.

## 6. Gates da abertura pública (B-004)

1. Revisão de propriedade intelectual; fotos de pros fora e arte oficial desligada (PLAN-032 §2.5, bíblia visual).
2. Recalibração B-008 concluída e pacote publicado.
3. Playtest M1.4 feito e pendências graves tratadas.
4. Pelo menos mais uma pessoa para moderar, ou o dono assume a moderação sozinho por escrito.

O Fundador não é anunciado antes dos gates do PLAN-033. O Pix nunca é postado no Discord.

## 7. Lacunas

| Id | Tipo | Lacuna | Default |
|---|---|---|---|
| L1 | RESOLVABLE | Estrutura interna do cartinha não vista | dono entra no Discord pelo painel do navegador ou manda capturas; revisão r2 antes do B-002 |
| L2 | RESOLVABLE | Moderação no começo | dono; Community Manager a partir de ~50 pessoas |
| L3 | RESOLVABLE | Tamanho inicial | canais vazios são o risco: não criar além da §3 |
| L4 | DEFERRED | Gates da §6 | travam só o B-004 |

**BLOCKING para o B-001: 0.**

## 8. Achado fora do escopo

O convite do Discord do Marizverso registrado no site e no launcher (`discord.gg/8MeNMzjgc`,
`LAUNCHER-LINKS-approved-r1`) respondeu **"O convite expirou"** em 2026-12-03. Só o dono pode gerar outro.
