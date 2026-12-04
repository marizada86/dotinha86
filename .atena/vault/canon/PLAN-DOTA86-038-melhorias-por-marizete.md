---
id: PLAN-DOTA86-038
title: Melhorias da Bancada por 1 Marizete
revision: r1
status: APROVADO em 2026-12-03 (D1 a D7); nenhum lote liberado; nada implementado
date: 2026-12-03
approval_mode: per-batch
base: PLAN-DOTA86-024 §1.11 e Q17, Q19, Q20, Q33 (canon); PLAN-DOTA86-004 (carteira); SPEC-DOTA86-027 a 029, 045, 048, 049
---

# Melhorias por 1 Marizete

Pedido do dono: "é possível liberar a melhoria pagando 1 marizete em cada, sem precisar liberar".

Papéis consultados em sequência, pelo mesmo assistente: Atena (coordenação), Stanley (contrato e escopo), Miyazaki
(Bancada). Sem revisão independente.

## 1. Resposta

**Sim, é possível. Falta fazer no jogo e na Central.** Isto já está no canon: o PLAN-024 r9 aprovou (Q1 a Q35, como
recomendado) que cada Melhoria se libera jogando **ou com 1 Marizete, na hora, sem pré-requisito e sem moeda do jogo**
(Q17, Q20, Q33). O caminho dos Marizetes ficou esperando a carteira, que hoje está ligada.

## 2. Como está hoje

- `engine/dota86/perks.py`: 19 Melhorias (18 únicas e "Novo deck", com 9 vagas compráveis).
- `buy_perk` (`api/game/services.py`) exige o uso e cobra Fragmentos. Não há outro caminho.
- Marizetes só compram o Dotinha+. `wallet.py` e a Central só conhecem `dota86_vip`, `_3m` e `_6m`.
- **Dá para gastar Marizetes no dev hoje, no Dotinha+.** Evidência: carteira ligada desde 02/12, compra real de 1 mês e
  pacotes de 3 e 6 meses ligados em 03/12 (`evidence/MZ-PENDENCIAS-B004.md`, `-B005.md`). O `"0"` do
  `docker-compose.prod.yml` é só a referência do repositório; o kit do site usa `${DOTA86_WALLET_ENABLED:-0}` e o
  `.env` da VPS. Não conferi a VPS por dentro nem o saldo.
- `PLAN-MZ-PENDENCIAS` (draft de outra conversa) adiou este item: "manter só Fragmentos. Criar produto exige spec,
  preço e contrato novo". Aprovar este plano substitui esse adiamento.

## 3. Regra aprovada: dois caminhos para a mesma Melhoria

Palavras do dono (2026-12-03): "Não substitui, o jogador pode tanto comprar com suor (uso e fragmentos) ou com pix
(marizetes)".

| Caminho | Pede | Cobra |
|---|---|---|
| Suor (como hoje, não muda) | o uso feito à mão | Fragmentos |
| Marizetes | nada | 1 Marizete |

O jogador escolhe a cada Melhoria. Nenhuma é exclusiva de um caminho.

### 3.1 Casos especiais

| Caso | Recomendação |
|---|---|
| Novo deck | 1 Marizete = a **próxima** vaga, qualquer que seja o preço em Fragmentos, até 10. Não exige ter deck salvo |
| Quick reparar, Monitor de cartas, Reparo automático | compráveis **sem** a Melhoria de que dependem; cada uma funciona sozinha pela trava da API (conferir na tela, lote B-002) |
| Motor da roleta, Roleta desligada | continua escondida; a intenção de compra é recusada |
| Playtester | já tem todas: sem botão, e a API recusa a compra |
| Já liberada, ou 10 vagas | sem botão, e a API recusa |
| Conta sem Marizverso, carteira ou chave desligada | só o botão de Fragmentos |
| Pacote Fundador | não muda: dá as 18 únicas; o estorno dele não tira o que foi comprado à parte |
| "Sim, tenho certeza" | compra com Marizete **sempre** confirma |

### 3.2 Na Bancada
- Cada Melhoria ganha um segundo botão, **"Liberar por 1 Marizete"**, sempre habilitado enquanto não for sua (o saldo
  insuficiente vem como mensagem). A barra de uso e o botão de Fragmentos ficam como estão.
- Confirmação com o preço **orçado pela Central**, o saldo e "vale para sempre nesta conta, sem reembolso".
- Estados: processando a entrega, saldo insuficiente, sessão vencida (renovar e **voltar à Bancada**), Central fora.

### 3.3 Regras de dinheiro
- Um produto por Melhoria: `dota86_perk_<id>`, 1 Marizete, quantidade 1. Mesmo fluxo do Dotinha+ (orçamento,
  confirmação, entrega pela fila). Nada é liberado pela resposta da compra.
- Com uma compra da mesma Melhoria em andamento, o botão de Fragmentos dela é recusado.
- Se na entrega a conta já a tiver (Fundador ou `grant_perk` no meio), o jogo **pede o estorno** (`/void`, que a
  Central já tem) em vez de aplicar. É código novo no jogo.
- A Central recusa uma segunda compra enquanto a anterior não foi entregue (`purchase_pending`): as compras são uma a
  uma.
- Marizetes continuam sem comprar Pontos, Fragmentos, cartas ou poder de combate.

## 4. O que depende do site central

Sem isto o botão não funciona. Trabalho em `apps/central`, a partir da `rc6g` (lido em `rc6g-clean`).

| Item | Mudança |
|---|---|
| `domain/dota86-wallet-lab.mjs` | `PRICES` ganha os 19 `dota86_perk_<id>` a 1 |
| **migração nova** | `dota86_purchase_intents.product` tem `CHECK` só com os produtos VIP (`0009_dota86_wallet.sql`): a tabela precisa ser recriada com a lista nova |
| `domain/ledger-label.mjs` | extrato e estorno com o nome da Melhoria; hoje mostraria `purchase`/`refund` |
| `verify-dota86-wallet.mjs` | produtos novos, preço, produto desconhecido recusado |
| kit `B-D4-dota86-dev` | `compose.yaml` passa `DOTA86_WALLET_PERKS_ENABLED`; `SHA256SUMS` novo |

**Ordem:** Central primeiro, depois o jogo com a chave desligada, depois ligar a chave.

## 5. Arquivos afetados no jogo

| Arquivo | Mudança |
|---|---|
| `engine/dota86/perks.py` | preço em Marizetes (fonte única) e id do produto |
| `engine/dota86/economy.py` | só o comentário do que Marizete compra; `MARIZETE_PRODUCTS` **fica só com o VIP** (o Manual e a tela Dotinha+ o percorrem) |
| `api/game/wallet.py` | catálogo comum para `prepare` e `envelope` (hoje um produto fora do VIP quebraria); `project` entrega Melhoria ou vaga; estorno do repetido |
| `api/game/services.py` | `perks_state` informa o preço em Marizetes quando disponível; liberar sem uso nem Fragmentos; `buy_perk` recusa com compra em andamento |
| `api/game/views.py` | recusas da intenção (playtester, repetida, escondida); volta à Bancada após renovar a sessão |
| `api/dota86_api/settings.py`, `docker-compose.prod.yml`, `.env.central.example`, `DEPLOY.md` | chave `DOTA86_WALLET_PERKS_ENABLED`, desligada por padrão |
| `web/src/pages/workshop/Bench.jsx`, `web/src/api.js` | botão, orçamento, confirmação e estados |
| `web/src/pages/Marizetes.jsx` | nome da Melhoria no histórico de compras; texto "Marizete compra Dotinha+ e Melhorias" |
| `web/src/guide/manual.js`, `data/patch_notes.json` | Manual e nota de patch |
| `api/game/test_perks.py`, `test_account.py` | ver aceite |

**Sem migração no jogo** (`WalletIntent.product` tem 30 posições; o maior id usa 24). A `0035` fica livre para o
PLAN-DOTA86-037. Numeração: este é o plano **038** e a spec será a **SPEC-DOTA86-051** (a 050 está reservada pelo 037).
Os dois planos mexem em `patch_notes.json` e `DEPLOY.md`: implementar um de cada vez. Sem dependência nova.

## 6. Lotes e aceite

| Lote | Entrega | Para em |
|---|---|---|
| B-001 | motor, API, entrega, estorno, chave, testes | evidência local |
| B-002 | Bancada, Manual, nota de patch; telas a 1440 e 390 px | evidência local |
| B-003 | Central: produtos, migração, extrato, verificadores | pacote local |
| B-004 | janelas na VPS (Central, jogo, ligar a chave) e uma compra real | relato do dono |

Aceite:
1. Conta nova, sem uso e sem Fragmentos, libera uma Melhoria por 1 Marizete; Pontos e Fragmentos não mudam.
2. A mesma entrega repetida libera uma vez só; a Dotinha+ não ganha dias.
3. Novo deck: duas compras dão duas vagas; na 10ª não há botão.
4. Repetida, playtester e escondida são recusadas na API; chave desligada não mostra botão.
5. Já possuída na entrega gera estorno e o saldo volta.
6. O extrato da Central mostra o nome da Melhoria.
7. Caminho por Fragmentos e compra do Dotinha+ iguais a antes (testes atuais passam).

**Volta:** o que foi comprado fica em `Player.perks`. Antes de voltar a imagem do jogo, não pode haver compra de
Melhoria pendente: a versão antiga não conhece o produto e o worker falharia nela.

Commit, push, pacote, publicação e janela na VPS pedem autorização própria, a cada vez.

## 7. Decisões do dono (2026-12-03)

| Id | Decisão |
|---|---|
| D1 | **Dois caminhos**: uso + Fragmentos **ou** 1 Marizete (sem uso e sem Fragmentos); um não substitui o outro no jogo |
| D2 | Cada vaga de deck: 1 Marizete |
| D3 | Melhoria dependente é vendida sem a base |
| D4 | Pacote "Bancada completa" adiado |
| D5 | Sem reembolso, salvo o estorno automático de compra repetida |
| D6 | Construir depois do quadro de avisos (PLAN-DOTA86-037) |
| D7 | Aprovação por lote: cada lote da §6 espera o seu sim |

D2 a D7 aprovadas como recomendado.

"Pix", na fala do dono, foi só um modo de dizer "pagando" (esclarecido em 2026-12-03): o plano não envolve Pix.

## 8. Avisos para o dono (não pedem decisão agora; economia não será balanceada neste plano)

- Com as recomendações, tudo custa **27 Marizetes** (18 únicas e 9 vagas), contra 15.050 Fragmentos e o uso pedido.
  O canon já apontava que passa do preço de 3 meses de Dotinha+ (15).
- Na fase de testes o saldo volta a 100 toda quinta (SPEC-018): qualquer conta Marizverso poderá liberar tudo de graça.
  Isso atrapalha o playtest de quem deveria conquistar jogando.
- A revisão jurídica pendente "antes de abrir ao público" deve incluir este novo item pago.

## 9. Não conferido
VPS por dentro (`.env`, saldo, carteira respondendo agora); a tela no navegador; se a migração da Central tem outro
efeito além do `CHECK`; se alguma Melhoria dependente se comporta mal na tela sem a base. Nenhum código foi alterado
nem teste rodado.
