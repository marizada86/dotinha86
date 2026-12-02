---
id: PLAN-DOTA86-019
title: Adaptar ao Dota86 as regras do cartinha.net
status: APROVADO r2 (2026-12-01, "recomendações aprovadas" + dois ajustes do dono: o sistema de janelas se chama **Patrocínio** e entra o sistema de **Pedir personagem**). Nível de aprovação **por lote**. A parte do B-007 (§4 D10–D12) é recomendação; o desenho final dela é aprovado no checkpoint do B-007.
approval:
  mode: "per-batch"
touches: PLAN-003 (economia), PLAN-005 (Forja), PLAN-001 §6 (mercado, M3), PLAN-013 (conquistas), PLAN-016 (manual), SPEC-006 (site/conta)
source: https://cartinha.net/regras (lida em 2026-12-01, só leitura, pelo navegador embutido)
roles: Atena (coordenação) e Miyazaki (game design), consultados em sequência na mesma sessão; não é revisão independente
---

# Adaptar as regras do cartinha ao Dota86

> **APROVADO r2 (2026-12-01).** Adaptamos **mecânicas**; textos, números e arte do site não são copiados. Os
> números do Dota86 saem do simulador de economia, nunca da tabela do cartinha.
>
> **Vocabulário (decisão do dono).** O que o cartinha chama de *janela* (a renda da coleção em horários fixos)
> chama-se **Patrocínio** no Dota86: "resgatar patrocínio", "patrocínio atrasado". Paga em **Pontos**, como o
> PLAN-003 §4.4 já previa para patrocínios.

## 1. O que o cartinha tem (resumo, em palavras nossas)

| Bloco | Regra do cartinha |
|---|---|
| Início | 5 pacotes grátis; objetivo livre (completar obras, raras, ranking, trocas) |
| Cartas | Níveis I–X (acima do V só por fusão), foil, 6 acabamentos raros com "sorte acumulada", carta Coringa |
| Melhorar | Fusão (2 iguais → nível acima; paga uma renda na hora), Girar (3 comuns → 1 sorteada acima), Upgrade com selinhos (aposta: sobe, nada, desce, destrói), Desmontar (até 20, definitivo) |
| Renda | Coleção rende selinhos 4×/dia (00, 08, 14, 20h), 1 janela atrasada guardada; faixas decrescentes por pontos da coleção (régua = mediana dos jogadores); bônus por **obra completa** |
| Social | Trocas (várias cartas, até 40, contraproposta, 24 h, espera de 3 s no Aceitar), Leilão (24 h, por selinhos ou por cartas, taxa, 1 lance/min, extensão no fim), Travar cartas, Lista de desejos, Perfil e Chaveiro, Coleções (pastas), Ranking por pontos, Jogo da memória, Feed, Amigos, Chat em 3 abas |
| Filtros | "Dá para fundir", "2x" (repetidos), foil/raras, ordenar, "Mostrar faltantes" em preto e branco |
| Página de regras | Abas O jogo / As cartas / Melhorar / Renda / Com os outros / Filtros / Os números (valores ao vivo) / Privacidade |
| Assinatura | cartinha+: renda maior e mais vagas (leilões, ofertas, coleções), sem vantagem de preço |

## 2. Princípios do Dota86 que filtram a adaptação (já canon)

1. Combate **determinístico e legível**: nada de aposta que destrói carta (PLAN-001 §5).
2. Duas moedas: **Pontos** (colecionar) e **Fragmentos** (combate); Marizetes nunca viram moeda de jogo (PLAN-003 §4.4).
3. O **VIP é a única forma de pay-to-win**, só em progressão e conveniência; nunca desconto de taxa nem prioridade de lance (PLAN-001 §6, PLAN-007).
4. Toda raridade se alcança **jogando**; o baú só acelera (PLAN-003 §3.4).
5. Mercado só em **Pontos**; Fragmentos não se negociam; pro negociado volta ao nível 1 (PLAN-001 §6).
6. Um só dono de `api/game/` por vez; commits só com autorização explícita (add.yaml).

## 3. Matriz de adaptação

Legenda: **Já existe** · **Adaptar** (barato, sem mexer na economia) · **Simular antes** (mexe na economia; só com dados ECON) · **M3** (vira especificação do mercado) · **Adiar** · **Não adaptar**.

| # | Regra do cartinha | Dota86 hoje | Decisão |
|---|---|---|---|
| 1 | 5 pacotes de início | Pacote inicial de 5 baús (PLAN-012/013) | **Já existe** |
| 2 | Limite diário de compra de pacotes; os ganhos não contam | `DAILY_LIMITS` de baús (5 / 8 VIP); baú grátis do dia | **Já existe** (conferir se o grátis fica fora do limite: lacuna G5) |
| 3 | Escada de desmontar ×3 por nível | `DISMANTLE` 10/30/90/270 (também ×3) | **Já existe** |
| 4 | Desmontar várias de uma vez, definitivo | Modo desmontar com seleção múltipla | **Já existe** (conferir o teto por vez: G5) |
| 5 | Regras com números ao vivo | Manual no Guia com números do motor (PLAN-016) | **Já existe**; **Adaptar** a estrutura (4 passos, Filtros, Privacidade) |
| 6 | Filtros "Dá para fundir" e "2x" | Faltam; já há "Faltam", "Tenho", ordem por recentes | **Adaptar** (B-001) |
| 7 | Fundir por lote | `fuse` só de um par por vez | **Adaptar** (B-001) |
| 8 | Travar cartas | Não existe | **Adaptar** em duas etapas: trava de segurança agora (contra desmontar, fundir e queimar), trava de troca no M3 |
| 9 | Sorte acumulada (garantia de raridade) | Chances fixas, sem garantia (Lendária 1%) | **Simular antes** (B-002); recomendo adotar |
| 10 | Bônus de obra completa | Conquistas existem (24), sem coleções completas | **Adaptar** como conquistas de coleção com prêmio único (B-003) |
| 11 | Renda da coleção em janelas fixas, 4×/dia | Pontos só vêm do combate e de missões | **Simular antes** como **Patrocínio** (B-004), decisão do dono depois dos dados |
| 12 | Carta Coringa na fusão | Não existe | **Simular antes** (B-004) |
| 13 | Girar cartas (3 → 1 sorteada) | Desmontar, Queimar e Fundir já usam as sobras | **Adiar**; entra só se a simulação mostrar sobra acumulada |
| 14 | Upgrade com risco de destruir | Raridade por fusão determinística | **Não adaptar** (fere o princípio 1) |
| 15 | Foil e acabamentos raros | Raridade já é poder; "Edição" diz qual carta é | **Adiar** para o M4 como **cosmético sem poder** (moldura/acabamento), com garantia própria |
| 16 | Perfil, Chaveiro (destaque), Coleções (pastas), perfil privado | Título e conquistas (PLAN-013); sem perfil público | **Adaptar** (B-005): vitrine de até 3 cartas, pastas, privacidade; o ranking da Arena respeita a privacidade |
| 17 | Lista de desejos | Não existe | **M3** (só faz sentido com trocas) |
| 18 | Trocas | M3 planejado (taxa 5%) | **M3**: regras a importar na §6 |
| 19 | Leilão | M3 planejado | **M3**: regras a importar na §6 |
| 20 | Ranking por pontos da coleção | Ranking é do PvP (força do deck) | **Adiar**: dois rankings competem; só se o dono quiser "colecionador" como prova de coleção |
| 21 | Jogo da memória (par vira carta) | Baú grátis do dia | **Adiar** (ideia de mini-jogo diário, DRAFT de design no M4) |
| 22 | Feed, Amigos, Chat | Conta e carteira vêm do site Marizverso | **Adiar** (depende do site, SPEC-006) |
| 23 | Pedir personagem (o jogador pede quem falta, o pedido é aprovado e entra no jogo) | O catálogo beta (60 heróis, 60 itens, 60 pros, 12 times) é fixo e vem do OpenDota | **Adaptar** (B-007), com aprovação do dono e entrada por temporada (D10–D12). **Reverte** a recomendação "não adaptar" da r1 |

## 4. Decisões (opção recomendada marcada; "recomendações aprovadas" aprova todas as marcadas)

- **D1. Alcance agora.** **(a, recomendada)** B-001, B-002 e B-003 (filtros, lote, trava, sorte acumulada, coleções completas) e a simulação do B-004, mais o B-007 (pedir personagem, pedido do dono). Os lotes B-005 e B-006 ficam depois do playtest M1.4. (b) Só B-001. (c) Tudo de uma vez.
- **D2. Sorte acumulada.** **(a, recomendada)** Dois contadores por conta, **Épica ou melhor** e **Lendária**, contando só cartas de baús abertos. A garantia nunca cai no meio de um baú: fica para o **próximo baú aberto**, e vira a 1ª carta dele (qualquer tipo de baú). VIP e gratuito iguais. Valores iniciais **a calibrar**: Épica+ a cada ~40 cartas e Lendária a cada ~150 (a Lendária hoje sai em média a cada 100 cartas). (b) Só a Lendária. (c) Não adotar.
- **D3. Contador visível.** **(a, recomendada)** Mostrar "faltam N cartas" na Loja e no Manual (transparência do cartinha). (b) Esconder.
- **D4. Valor da carta (pontos da coleção).** **(a, recomendada)** Derivar do `DISMANTLE` (10/30/90/270 por raridade), com o mesmo peso para pro, herói, item e time. Serve às conquistas de coleção agora e à renda depois.
- **D5. Coleções completas.** **(a, recomendada)** Conjuntos de catálogo: **Time completo** (os 5 pros + a carta do time), **Edição** (ex.: campeões do TI), **Posição** (todos os pros de uma posição), **Atributo** (heróis de força, agilidade, inteligência, universal) e **Loja** (itens de cada loja). Prêmio **único** (Pontos e Fragmentos, mais um título), maior em coleção maior. Se o catálogo crescer, a coleção reabre e o prêmio já pago não se perde.
  > **Execução do B-003 (2026-12-01).** O prêmio em moeda vem do **resgate** de cada conjunto; as **conquistas** de coleção
  > continuam dando só título (PLAN-013 D8 e o teste AC2 seguem valendo para elas). Tabela de prêmios calibrada no
  > [ECON-r9](../../evidence/ECON-r9.md): até 4 cartas 7 Pontos e 2 Fragmentos · até 9: 13 e 3 · até 14: 26 e 7 · até 19: 40
  > e 10 · 20 ou mais: 53 e 13 (o catálogo inteiro paga 638 e 159 uma vez). Itens contam por descoberta (como o álbum); o
  > prêmio já pago não se perde se o conjunto reabrir. Conta de playtester não resgata.
- **D6. Patrocínio** (a renda da coleção em horários fixos). **(a, recomendada)** Não implementar agora; **simular** (B-004) como cenário da economia e decidir com dados, depois do M1.4. (b) Implementar já. (c) Descartar. Se vier: faixas fixas (sem mediana enquanto houver poucos jogadores), no máximo ~20% dos Pontos diários de um jogador ativo, 4 patrocínios por dia, 1 atrasado guardado, VIP igual. Os patrocinadores são **fictícios** (nunca marcas reais nem de apostas; ver G8).
  > **Resultado do B-004 (2026-12-01, [ECON-r10](../../evidence/ECON-r10.md), só simulação).** O Patrocínio passa em E2–E6 na
  > escala ×0,13 (~9% dos Pontos de partidas, ≈ 18 Pontos por dia, E2 −2,5 dias, E3 1,50); ×0,27 deixa o E3 e o E6 no limite.
  > Recomendado como plano próprio depois do M1.4, sem multiplicador VIP.
- **D7. Coringa e Girar.** **(a, recomendada)** Simular no B-004; **Coringa** é candidata (poupa uma cópia na fusão de 8 para 7 cartas), **Girar** só se houver sobra acumulada. (b) Implementar os dois. (c) Descartar.
  > **Resultado do B-004.** Coringa ×1 (0,9% e 0,3%) passa em E2–E6 e encurta o E2 em ~2 dias; ×3 falha no E5. **Girar não é
  > recomendado agora** (ganho de ~1,5 dia, E3 sobe a 1,58). O E5 mede ruído: efeito real de +0,048 em 24 seeds, antes e depois
  > deste plano; a regra do E5 fica para decisão do dono.
- **D8. Trava.** **(a, recomendada)** Trava simples por pilha de carta, sem cotas, que bloqueia desmontar, fundir e queimar. As cotas de "trava de personagem/obra" do cartinha só entram no M3. (b) Já com cotas.
- **D9. Mercado (M3).** **(a, recomendada)** Manter o canon (taxa de 5% só na venda, mercado em Pontos) e importar as regras de segurança da §6; **não** copiar a taxa antecipada do leilão. VIP só ganha mais vagas, como o cartinha+. (b) Copiar o modelo de taxa do cartinha.
- **D10. Pedir personagem: o que se pode pedir.** **(a, recomendada)** Pro, herói, item e time que **faltam no catálogo**. O formulário pede tipo, nome, **link da Liquipedia ou id do OpenDota** (é o que permite buscar estatísticas) e o motivo. **Sem upload de foto**: a arte é própria e as fotos de pros só existem em testes (CARD-r5, PLAN-015 §8). Antes de enviar, a busca mostra se já existe; pedido repetido vira **+1** no pedido existente. (b) Só pros e times. (c) Aceitar foto, como o cartinha.
- **D11. Pedir personagem: fluxo e entrada no jogo.** **(a, recomendada)** Estados: pendente, em análise, aprovado, recusado, já existe. **Só o dono aprova** (Django admin, com motivo da recusa). **Aprovado não entra na hora**: entra na **próxima temporada de catálogo**, por `tools/catalog_beta.py` e pelo importador do OpenDota, para não desbalancear o combate (PLAN-001 §8). O jogador vê o estado no Início e uma lista pública "mais pedidos" por +1. (b) Entrada imediata. (c) Sem lista pública.
- **D12. Pedir personagem: limites e prêmio.** **(a, recomendada)** 3 pedidos novos por dia e 1 +1 por pedido e por conta, **iguais para gratuito e VIP**; texto livre limpo e limitado; **sem prêmio em moeda**, só uma conquista com título ("Olheiro") quando um pedido do jogador é aprovado. (b) Com prêmio em Pontos (convida a spam). (c) Sem conquista.

## 5. Lotes e etapas

Ordem pensada para o menor risco primeiro e para não atrasar o playtest M1.4.

| Lote | Etapa | Entrega | Mexe em |
|---|---|---|---|
| **B-001 Coleção mais fácil** | S-001 | Filtros "Dá para fundir" e "Repetidos" (2×) na Coleção; ordem "Dá para fundir primeiro" | `web/src/pages/Collection.jsx`, `matches` |
| | S-002 | **Fundir por lote** (`POST` com lista de pares; o motor valida; um só lançamento no Ledger) | `api/game/services.py`, `views.py`, front |
| | S-003 | **Trava de segurança** por pilha (`Card.locked`, migração 0016), bloqueia desmontar/fundir/queimar | `models.py`, `services.py`, front |
| | S-004 | Manual: "O jogo em 4 passos", Filtros e Privacidade; `HELP_PLACES` para telas novas | `engine/dota86/manual.py`, Guia |
| **B-002 Sorte acumulada** | S-005 | `economy.PITY` + contadores por conta (migração 0017) e regra "próximo baú" no motor | `economy.py`, `services.py` |
| | S-006 | `economy_sim.py` com a garantia; critérios E8a–E8c (§7); evidência **ECON-r8** | `tools/economy_sim.py` |
| | S-007 | Contador na Loja e no Manual; teste de que a garantia nunca cai no meio do baú | front, testes |
| **B-003 Coleções completas** | S-008 | Definição dos conjuntos a partir do catálogo (`engine/dota86/sets.py`); valor da carta (D4) | motor |
| | S-009 | Conquistas e títulos de coleção; migração 0018 se precisar | `achievements.py` |
| | S-010 | Tela de coleções no álbum (progresso, faltantes em silhueta) | front |
| **B-004 Simulação das mecânicas candidatas** | S-011 | Cenários no simulador: **Patrocínio**, Coringa, Girar (só simulação, **sem código de produção**) | `tools/economy_sim.py` |
| | S-012 | Evidência **ECON-r10** com recomendação de seguir ou descartar cada uma; decisão do dono | evidência |
| **B-005 Perfil e vitrine** (depois do M1.4) | S-013..S-016 | Perfil público, vitrine de 3 cartas, pastas, privacidade e ranking da Arena | planejado |
| **B-006 Especificação do M3** (depois do M1.4) | S-017 | `SPEC-DOTA86-0xx` do mercado com as regras da §6; DRAFT | só documento |
| **B-007 Pedir personagem** (spec antes do código; checkpoint próprio) | S-018 | Especificação DRAFT do sistema (D10–D12) para o dono aprovar o desenho final | só documento |
| | S-019 | Modelo e API: `CharacterRequest` e `RequestVote` (migração 0019), pedidos, +1, limites diários, busca de duplicados no catálogo | `models.py`, `services.py`, `views.py` |
| | S-020 | Fila de aprovação no Django admin (estados, motivo da recusa) e lista de aprovados para a temporada de catálogo | `admin.py`, `tools/catalog_beta.py` |
| | S-021 | Tela "Pedir personagem" (busca, formulário, meus pedidos, mais pedidos) e item no Manual/Guia | front |
| | S-022 | Conquista "Olheiro" e título; testes de limite, duplicado, +1 e permissão (só o dono aprova) | `achievements.py`, testes |

Contratos: um só dono de `api/game/` por vez; migrações em ordem (0016 trava, 0017 sorte acumulada, 0018 coleções, 0019 pedidos de personagem);
sem nova dependência.

## 6. Regras de segurança do cartinha a importar na especificação do M3

Estas entram **como requisitos do M3**, não são implementadas agora:

- Troca com várias cartas de cada lado, **limite de 40**; expira em **24 h**; resposta aceita, recusa ou **contraproposta**.
- Na proposta oferece-se **pelo menos o mesmo valor** que se pede; pedir mais só na contraproposta. Trocar carta por **igual** não vale.
- A mesma carta pode estar em várias propostas: a **primeira aceita vence** e as outras caem na hora (teste de concorrência do M3).
- **Espera de 3 s** no Aceitar (configurável); cartas dos dois lados visíveis antes de aceitar.
- Quem pode propor: ninguém, só amigos ou qualquer jogador; **bloquear trocas** por pessoa.
- Leilão de 24 h, **1 lance por minuto**, lance nos minutos finais estende o prazo, quem é coberto recebe de volta na hora; carta leiloada fica **presa** (não funde, não troca, não desmonta).
- Lance mínimo por raridade (a partir do valor da carta, D4), limite de leilões novos por 72 h e de abertos ao mesmo tempo; o VIP só dobra as vagas.
- Pro negociado volta ao nível 1; item negociado mantém a durabilidade (canon).

## 7. Critérios de aceitação

| ID | Critério | Alvo |
|---|---|---|
| C1 | Filtros e lote | Os filtros mostram exatamente as pilhas com par; o lote funde N pares num único pedido, sem cobrança parcial |
| C2 | Trava | Carta travada não desmonta, não funde e não queima, nem em lote; destravar a libera |
| E8a | Sorte acumulada: teto | Em 100% das seeds, ninguém passa de N cartas de baú sem Épica+ (e sem Lendária) |
| E8b | A garantia nunca cai no meio do baú | Em 100% dos casos, vira a 1ª carta do próximo baú aberto |
| E8c | E1–E7 continuam passando | Sem novo desvio; E3 (VIP) fica em 1,50–1,56× |
| K5 | Conquistas de coleção | Prêmio pago uma única vez, mesmo com reabertura do conjunto |
| T1 | Testes | Motor, API e front verdes; `npm run test:manual` e `test:guide` atualizados |

## 8. Lacunas

| ID | Tipo | Lacuna | Default |
|---|---|---|---|
| G1 | RESOLVABLE | Quantas cartas por contador de sorte | Valores iniciais da D2, calibrados no ECON-r8 |
| G2 | RESOLVABLE | A fonte pode mudar | Cada etapa cita a data da leitura; não há sincronização automática |
| G3 | RESOLVABLE | O cartinha é produto do dono ou de terceiros | Adaptar só mecânicas (já é assim); se for de terceiros, o dono confirma antes de publicar |
| G4 | RESOLVABLE | Garantia vale para qualquer baú, inclusive temático | Sim (D2) |
| G5 | RESOLVABLE | Baú grátis do dia conta no limite diário? Há teto de desmontar por vez? | Conferir no código na S-001 e alinhar ao cartinha (grátis fora do limite) |
| G6 | DEFERRED | Amigos, feed, chat e lista de desejos dependem do site Marizverso | Fora desta aprovação |
| G7 | DEFERRED | Patrocínio, Coringa, Girar e acabamentos | Só com ECON-r10 e novo checkpoint |
| G8 | RESOLVABLE | Quem são os patrocinadores do Patrocínio | Marcas **fictícias** do Marizverso; nunca marcas reais nem de apostas (a Aurora já ficou sem logo por isso, PLAN-015) |
| G9 | RESOLVABLE | "Pedir personagem" traz risco de IP, de spam e de texto ofensivo | Sem foto, limites diários, texto limpo e limitado, só o dono aprova (D10–D12); a revisão de IP segue pendente por decisão do dono |
| G10 | RESOLVABLE | Janela de entrada de personagens aprovados | Próxima temporada de catálogo (D11); a data fica com o dono |

**BLOCKING: 0.**

## 9. Limites, recuperação e gates

- Tentativas: no máximo 3 por etapa; orçamento de arquivos por lote definido na hora de aprovar.
- Recuperação: cada lote em commit local próprio (mediante autorização), migrações só aditivas; reverter com `git revert` e migração inversa; `data/seed/` copiado para o scratchpad antes de qualquer reescrita.
- Gates que continuam: commit, merge e publicação (add.yaml), dependência nova, migração em banco que não seja o de desenvolvimento e qualquer cobrança em Marizetes.
- Regra de parada: se E1–E7 ou E8 falharem fora das faixas, o lote para e o motivo vai ao HANDOFF.

## 10. Aprovação

Aprovado em 2026-12-01 pelo dono no chat ("recomendações aprovadas"), nível **por lote**. O escopo aprovado é B-001 a B-004 mais o B-007 (D10–D12); B-005 e B-006 ficam para depois do M1.4. Em cada fronteira de lote a execução **para**, mostra o resultado e a próxima etapa preparada, e espera o ok do lote seguinte.

```yaml
mode: "per-batch"
checkpoints:
  - id: "B-001"
    status: approved
    approved_at: "2026-12-01"
    approved_by: "dono (chat, \"recomendações aprovadas\")"
    scope_revision: 2
    steps: ["S-001", "S-002", "S-003", "S-004"]
  - id: "B-002"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps: ["S-005", "S-006", "S-007"]
  - id: "B-003"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps: ["S-008", "S-009", "S-010"]
  - id: "B-004"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps: ["S-011", "S-012"]
  - id: "B-007"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps: ["S-018", "S-019", "S-020", "S-021", "S-022"]
```
