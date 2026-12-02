---
id: "SPEC-DOTA86-017"
title: "Pedir personagem (PLAN-DOTA86-019 B-007)"
plan: "PLAN-DOTA86-019"
status: "approved"
---

# SPEC-DOTA86-017 — Pedir personagem (**APROVADA r1**, 2026-12-01)

> **Estado: desenho aprovado pelo dono em 2026-12-01 ("Aprovar desenho"), com os padrões Q1–Q8 da §10.** Ajustes de execução:
> a lista da temporada sai por **comando do Django** (`python manage.py catalog_requests`), não por `tools/` (precisa ler o banco), e
> o rótulo da temporada vai num campo da barra de ações do admin.
>
> Texto original do rascunho: nada de código foi escrito na S-018. Executa a D10–D12 do
> [PLAN-DOTA86-019](../../vault/canon/PLAN-DOTA86-019-adaptar-regras-cartinha.md) (origem: o "Pedir personagem" do cartinha: o
> jogador pede quem falta, o pedido é aprovado e entra no jogo). Papéis consultados: Atena e Miyazaki, em sequência na mesma sessão.

## 1. Objetivo e limites

O jogador pede uma **carta que falta no catálogo** (pro, herói, item ou time); outros jogadores dão **+1**; **só o dono decide**.
O aprovado **não entra na hora**: vai para a **próxima temporada de catálogo**, por `tools/catalog_beta.py` e o importador do
OpenDota, para não desbalancear o combate (PLAN-001 §8).

**Fora do escopo** (por decisão do plano): upload de foto, importação automática para o catálogo, prêmio em moeda, e-mail ou
notificação fora do jogo, nome do jogador em listas públicas, qualquer mudança de economia ou de combate.

## 2. Modelo de dados (migração 0019, só aditiva)

| Modelo | Campos |
|---|---|
| `CharacterRequest` | `kind` (`pro`, `hero`, `item`, `team`), `name` (até 60), `ref` (até 200; ver §4), `note` (até 200), `norm_key` (tipo + nome normalizado), `status` (`pending`, `reviewing`, `approved`, `rejected`, `exists`, `added`), `reason` (até 200, do dono), `season` (rótulo da temporada, até 40, vazio até aprovar), `votes` (contagem guardada), `requester` (Player, quem abriu), `requester_seen` (o jogador já viu a última mudança de estado), `created`, `updated`, `decided_at` |
| `RequestVote` | `request`, `player`; único por (`request`, `player`). O pedido do autor conta como o 1º +1 |

`norm_key`: tipo + nome em minúsculas, sem acento, sem pontuação e sem espaços ("Anti-Mage" e "antimage" são o mesmo pedido). Único entre os pedidos que **não** estão
`rejected`, então o mesmo pedido vira +1 no existente em vez de duplicar.

## 3. Regras

1. **Já existe no catálogo?** Antes de criar, o servidor compara `norm_key` com os nomes do catálogo (heróis, itens, pros, times).
   Se existe: recusa com "Já existe no catálogo" (e a tela mostra a carta).
2. **Pedido repetido** (mesmo `norm_key` em `pending`, `reviewing` ou `approved`): não cria outro; registra +1 do jogador. Quem já
   deu +1 recebe "Você já apoiou este pedido".
3. **Limites** (iguais para gratuito e VIP): **3 pedidos novos por dia** (dia de Brasília, como os outros contadores), **10 pedidos
   abertos** ao mesmo tempo por jogador (`pending` ou `reviewing`) e **20 +1 por dia**. Um +1 por pedido e por conta.
4. **Quem pode pedir**: conta que **abriu o pacote inicial** (barreira barata contra robô) e que **não é de playtester**.
5. **Estados**: `pending` → `reviewing` (o dono abriu) → `approved` (com a `season`) | `rejected` (com `reason`) | `exists` (já
   estava no catálogo; `reason` aponta a carta). Quando a carta entra no catálogo, o dono marca **`added`**.
6. **O jogador vê** o estado e o motivo dos **seus** pedidos; o motivo **não** aparece nas listas públicas.
7. **Conquista "Olheiro"** (título, só título): quando um pedido **seu** chega a `approved` ou `added`. Fato novo `requests_approved`.
   Nenhuma moeda, nenhum lançamento no Ledger (AC2 continua valendo).

## 4. Texto, links e abuso

- `name` e `note`: removem-se caracteres de controle, espaços repetidos viram um só e o texto é cortado no limite; **sem links** (a
  validação recusa `http`, `www.` e `@` nesses dois campos). A tela escapa tudo (React), sem HTML.
- `ref` (opcional, mas pedido para pro): só aceita um destes formatos, validados por expressão regular:
  `https://liquipedia.net/dota2/<nome>`, `https://www.opendota.com/players/<número>` ou `opendota:<número>`. Qualquer outro
  endereço é recusado. A tela mostra o `ref` **como texto**, sem link clicável (o dono abre à mão).
- **Sem foto**: a arte é própria e as fotos de pros só existem em testes (PLAN-015 §8, CARD-r5).
- Limites do §3 e `select_for_update` no jogador (mesmo padrão de `claim_set`) contra corrida entre abas.
- O nome do jogador **nunca** sai da API nas listas públicas; o dono vê o autor no admin.

## 5. API (sempre com login, como o resto)

| Rota | O que faz |
|---|---|
| `GET /api/requests?view=top` | pedidos abertos e aprovados ordenados por +1: `{id, kind, name, votes, status, season, mine, voted}`; sem autor, sem motivo |
| `GET /api/requests?view=mine` | os pedidos do jogador, com `status`, `reason`, `season`, `ref`, `note`; marca `requester_seen` ao abrir |
| `GET /api/requests/search?kind=&q=` | duplicados antes de enviar: cartas do catálogo e pedidos abertos com nome parecido |
| `POST /api/requests` | cria (`kind`, `name`, `ref`, `note`) ou, se repetido, registra +1; devolve o pedido |
| `POST /api/requests/<id>/vote` | +1 num pedido aberto de outra pessoa |
| `GET /api/me` | ganha `requests: {unseen, open, left_today}` para o aviso no Início |

Erros em português, 400 com a regra violada (como o resto da API).

## 6. Admin do dono (Django admin)

`CharacterRequestAdmin`: filtros por estado e tipo, busca por nome, colunas `votes`, `kind`, `name`, `status`, `season`,
`requester`; ações em lote **"Marcar em análise"**, **"Aprovar para a próxima temporada"** (pede o rótulo da temporada) e
**"Marcar como adicionado ao catálogo"**; recusar e "já existe" pedem `reason` (campo obrigatório no formulário). `votes`,
`norm_key` e `requester` são só leitura. A permissão é a de funcionário do admin que já existe (`is_staff`); não há rota de decisão
na API pública. Lista para a temporada: `python -B tools/catalog_requests.py` imprime os `approved` (tipo, nome, `ref`, +1) em texto
e em JSON para quem for rodar o `catalog_beta.py`; **não grava nada no catálogo**.

## 7. Tela (`#/pedidos`, "Pedir personagem")

- Item no menu, no grupo **Cartas**, com o "?" do Manual.
- Abas: **Mais pedidos** (lista por +1, botão "+1" em quem você ainda não apoiou) e **Meus pedidos** (estado, temporada e motivo).
- Formulário **busca primeiro**: o campo de nome consulta `search` e mostra "já existe" ou "pedido parecido: apoiar" antes de
  deixar enviar.
- Início: cartão "Seu pedido X foi aprovado/recusado" quando há mudança não vista.
- Manual: seção **Pedir personagem** (em Progressão) com os limites vindos do motor, sem números à mão; glossário "Pedido".
- Sem token novo de cor e sem ícone novo (a bíblia visual não muda); estados com tag de texto (`tag`, `tag ok`, `tag warn`, `tag bad`).

## 8. Critérios de aceitação

| ID | Critério |
|---|---|
| RQ1 | Pedido repetido (mesmo `norm_key`) vira +1 sem duplicar; o mesmo jogador não apoia duas vezes |
| RQ2 | Pedido de carta que já existe no catálogo é recusado |
| RQ3 | Limites: 3 novos/dia, 10 abertos e 20 +1/dia, iguais para VIP; o contador zera no dia seguinte |
| RQ4 | Texto limpo e limitado; `name`/`note` sem link; `ref` só nos três formatos; nada de HTML na resposta |
| RQ5 | Só funcionário do admin muda o estado; a API pública não tem rota de decisão |
| RQ6 | Listas públicas não trazem autor nem motivo; "meus pedidos" trazem o motivo |
| RQ7 | Conta sem pacote inicial aberto e conta de playtester não pedem |
| RQ8 | "Olheiro" abre com o 1º pedido `approved`/`added` e **não** mexe em Pontos, Fragmentos nem Ledger |
| RQ9 | Migração 0019 só aditiva; nenhuma tabela existente muda; E2–E6, E8 e E9 não mudam (não há economia aqui) |
| T1 | Motor, API e front verdes; `npm run test:manual` com a seção nova; `vite build` |

## 9. Etapas (já no plano, sem mudança)

| Etapa | Entrega | Arquivos |
|---|---|---|
| S-018 | **Esta especificação** (DRAFT) | `.atena/specs/SPEC-DOTA86-017/spec.md` |
| S-019 | Modelos, migração 0019, serviços (busca, criar, +1, limites, normalização) e rotas | `api/game/models.py`, `migrations/0019_*`, `requests.py` (serviços), `views.py`, `urls.py`, testes |
| S-020 | Admin com as ações, `tools/catalog_requests.py` | `admin.py`, `tools/catalog_requests.py` |
| S-021 | Tela `#/pedidos`, aviso no Início, Manual e `HELP_PLACES` | `web/src/pages/Requests.jsx`, `main.jsx`, `Dashboard.jsx`, `guide/manual.js` |
| S-022 | Conquista "Olheiro" e testes de limite, duplicado, +1, permissão e privacidade | `engine/dota86/achievements.py`, `api/game/achievements.py`, testes |

## 10. Lacunas e decisões (padrão recomendado em negrito)

| ID | Tipo | Pergunta | Padrão |
|---|---|---|---|
| Q1 | RESOLVABLE | Quem pode pedir? | **Quem abriu o pacote inicial e não é playtester** (RQ7) |
| Q2 | RESOLVABLE | Quais links no `ref`? | **Só Liquipedia (dota2) e OpenDota (jogador), por regex, mostrados como texto** |
| Q3 | RESOLVABLE | Limites | **3 novos/dia, 10 abertos, 20 +1/dia**, iguais para VIP |
| Q4 | RESOLVABLE | O motivo da recusa é público? | **Só o autor vê** |
| Q5 | RESOLVABLE | Como comparar nomes? | **Minúsculas, sem acento, sem pontuação e sem espaços** (`norm_key`) |
| Q6 | RESOLVABLE | Quem marca `added`? | **O dono, à mão, no admin** (sem automação) |
| Q7 | RESOLVABLE | Raridade do título "Olheiro" | **Rara** |
| Q8 | RESOLVABLE | Onde fica no menu? | **Grupo Cartas, depois de Decks** |
| Q9 | DEFERRED | Aviso por e-mail ou Discord | Fora desta especificação |
| Q10 | DEFERRED | Votar com peso maior para o VIP | **Não**: o VIP só ganha progressão e conveniência (PLAN-001 §6) |

**BLOCKING: 0.** A revisão de propriedade intelectual do catálogo continua pendente por decisão do dono; este sistema não adiciona
nada ao catálogo sozinho.

## 11. Recuperação e gates

Migração 0019 só aditiva (desfazer pela migração inversa e `git revert` do commit do lote, quando houver). Gates que continuam:
commit, merge, publicação, dependência nova, migração em banco que não seja o de desenvolvimento.
