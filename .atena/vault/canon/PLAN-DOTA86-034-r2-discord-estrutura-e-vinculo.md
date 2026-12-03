---
id: PLAN-DOTA86-034
title: Discord do Dotinha86, r2 (estrutura do print e entrada por conta vinculada)
status: APROVADO r2 (2026-12-03, "Recomendações aprovadas": E1 a E9, por lote, B-A liberado). Substitui as §3 e §4 e as
  decisões D3, D4 e D7 da r1; o resto da r1 continua valendo. Execução do B-A na SPEC-DOTA86-037.
approval:
  mode: "per-batch"
  approved_at: "2026-12-03"
  released: ["B-A"]
papéis consultados (procedimentos aplicados em sequência pelo mesmo assistente; não é revisão independente):
  Atena (impacto e gates), Indiano (vínculo e ferramenta), Miyazaki (entrada e canais), Prometeus (aparência)
origem: pedido do dono com um print da barra de canais do cartinha (2026-12-03)
---

# PLAN-DOTA86-034 r2

> **Ajuste do dono (2026-12-03):** as categorias levam o sufixo `86` (`ajuda86`, no lugar de `ademirs`; `dotinha86`, `comunidade86`,
> `chats86`, `playtest86`, `equipe86`). Os canais não mudam.

## 1. Pedido
- Estrutura de canais usando o print como referência.
- `comunidade` e `chats` só abrem depois da aprovação: aceitar as regras **e** informar o e-mail usado no jogo, para
  vincular à conta Marizverso.

## 2. O que o print mostra (fecha a lacuna L1, só para a barra de canais)
`ademirs` (denuncias, suporte-equipe, bugs) · `cartinha` (avisos, regras) · `comunidade` (cargos, suporte,
perolas-da-curadoria) · `chats` (papinho, trocas-e-leiloes, pets). Os canais das duas últimas têm cadeado; os das duas
primeiras, não. Nomes em fonte monoespaçada, sem emoji nas categorias. O que há abaixo do corte é desconhecido.

## 3. Estrutura proposta
| Categoria | Canais | Quem vê | Quem escreve |
|---|---|---|---|
| `ademirs` | `🛡️-denúncias` | todos | equipe (explica a denúncia em privado) |
| | `⛑️-suporte-equipe` (acesso e conta) | todos | todos |
| | `🪲-bugs` (fórum) | todos | Membro |
| `dotinha` | `📢-avisos`, `📌-regras` | todos | equipe |
| `comunidade` 🔒 | `✨-cargos`, `🫧-pérolas-da-curadoria` | Membro | equipe |
| | `⛑️-suporte` (fórum: dúvida, sugestão, resolvida) | Membro | Membro |
| `chats` 🔒 | `💬-papinho`, `🐾-pets`, voz `Lounge` | Membro | Membro |
| `playtest` 🔒 (além do print) | `🧭-como-testar`, `🗒️-feedback-do-teste`, voz | Playtester | conforme hoje |
| `equipe` 🔒 (além do print) | `equipe`, `denúncias-recebidas` | equipe | equipe |

Para onde vai o que existe: bem-vindo e regras → `📌-regras`; como-jogar, anúncios e notas de patch → `📢-avisos`;
geral e off-topic → `💬-papinho` e `🐾-pets`; dúvidas e sugestões → `⛑️-suporte`; decks-e-táticas e saiu-no-baú saem
(voltam quando houver volume).

## 4. Entrada do membro
1. Entra e aceita as regras (aceite nativo, já ligado). Vê só `ademirs` e `dotinha`.
2. Em `📌-regras`, abre o link `marizverso.com/discord/dotinha`.
3. Entra com a conta Marizverso (o e-mail do jogo, confirmado). Sem conta, cria ali.
4. Autoriza o Discord (só `identify`).
5. O site confere que a pessoa está no servidor e **já aceitou as regras** (`pending` falso), guarda o vínculo e dá o
   cargo `Membro`. `comunidade` e `chats` aparecem.

- **Nenhum e-mail é digitado no Discord.** O login prova que o e-mail é da pessoa.
- Sem conferir o `pending`, dar o cargo pelo bot pularia o aceite das regras.
- Um Discord por conta e uma conta por Discord. Desvincular no site tira o cargo; apagar a conta apaga o vínculo.
- Guardar só o ID e o nome do Discord; avisar no site para que servem.
- Já existe no site: contas com e-mail confirmado, OAuth do Discord (PKCE) e cliente que dá e tira cargo. Falta: a
  página, o registro do vínculo (separado do vínculo de playtester da DEC-001) e o cargo no segundo servidor.
- Não precisa de bot ligado o tempo todo.
- Regra preservada: **o jogo não exige Discord**; só o Discord passa a exigir a conta.

## 5. Decisões (recomendada marcada)
| Id | Decisão | Recomendação | Alternativa |
|---|---|---|---|
| E1 | Como informar o e-mail | **Login no site e autorização do Discord** (§4) | caixa no Discord pede o e-mail e o site manda link de confirmação (o e-mail passa pelo Discord, exige bot ligado e SMTP) |
| E2 | Aprovação | **Automática** com as duas condições | alguém da equipe confirma cada entrada |
| E3 | Exigir já ter jogado | **Não**: basta a conta confirmada | exigir um acesso ao Dota86 |
| E4 | Fonte dos nomes | **Fonte normal** (busca e leitor de tela), mantém a D3 | monoespaçada, como no print (sem acentos) |
| E5 | `trocas-e-leiloes` | **Não criar até existir mercado** (M3) | criar fechado para escrita, "em breve" |
| E6 | `✨-cargos` | **Criar já com "em breve"**; escolha automática em lote futuro | criar só quando funcionar |
| E7 | Além do print | **Manter playtest, equipe, voz; bugs e suporte como fórum** | copiar o print à risca |
| E8 | Antes de o vínculo funcionar | **Equipe dá `Membro` à mão** aos convidados do playtest | ninguém entra até o vínculo |
| E9 | Permissão do bot | **Depois de montar, trocar Administrator por Gerenciar Cargos** (reativar só para mudar a estrutura) | deixar Administrator |

## 6. Lotes
| Lote | Entrega | Onde | Aceitação |
|---|---|---|---|
| **B-A** | Nova `discord.yaml` e textos; ferramenta com acessos `membro`, `membro-só-leitura` e "todos veem, Membro escreve"; limpeza casando categoria **e** nome | Dota86 e site (local) | testes verdes; simulação: sem `Membro`, só `ademirs` e `dotinha` |
| **B-B** | Aplicar e remover o antigo | servidor | dry-run aprovado; exclusões confirmadas pelo dono; 2º dry-run limpo; conferência como cargo |
| **B-C** | Passagem para a conversa do site e construção da página e do vínculo | site (local) | só dá o cargo com conta confirmada e `pending` falso; recusa segundo vínculo; desvincular tira o cargo; testes |
| **B-D** | Publicar e testar de ponta a ponta | VPS | conta nova entra, vincula e vê os canais; publicação aprovada à parte |
| **B-E** (depois) | Escolha de cargos; canal de trocas com o M3 | — | plano próprio |

O B-003 (playtest) e o B-004 (abertura) da r1 continuam; a abertura passa a depender também do B-D.

## 7. Riscos e lacunas
| Id | Tipo | Item | Default |
|---|---|---|---|
| M1 | RESOLVABLE | A ferramenta casa por nome: `equipe` e `denúncias-recebidas` mudam de categoria e poderiam duplicar ou sobrar | corrigido no B-A, ensaiado sem rede |
| M2 | RESOLVABLE | O Discord não deixa apagar o canal de regras ou de avisos em uso | criar o novo, trocar a configuração, só então apagar |
| M3 | RESOLVABLE | Apagar é definitivo | servidor sem convidados; listar tudo antes e o dono confirma |
| M4 | RESOLVABLE | E-mail de confirmação do site não verificado com envio real nesta leitura | teste com conta nova antes do B-D |
| M5 | RESOLVABLE | DEC-001 e DEC-002 do site não cobrem vínculo de jogador comum | registrar decisão no site no B-C |
| M6 | DEFERRED | Privacidade e retenção do vínculo | texto curto no B-C; revisão jurídica junto da abertura |

**BLOCKING: 0**, depois de respondidas as decisões E1 a E9.

## 8. Pendências da r1
S-006 (conferência do dono) e o commit dos registros do `--apply` seguem abertos; o B-B refaz a conferência.
