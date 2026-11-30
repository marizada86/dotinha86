# SPEC-DOTA86-004 — M1: Coleção + PvE (site)

Status: APROVADA r1 (derivada de PLAN-DOTA86-001 §7 M1 e PLAN-DOTA86-003; decisões de 2026-11-30)
Ambiente: Docker Compose local (aprovado). Nada de VPS, domínio, publicação ou push sem aprovação.

## Arquitetura

```
web (React + Vite)  ──HTTP JSON──▶  api (Django)  ──▶  db (PostgreSQL)
                                       │
                                       └── engine/dota86 (motor offline, importado como biblioteca)
```

- O **motor** é a única fonte das regras de combate e de economia (`rules.py`, `economy.py`). A API nunca reimplementa regra.
- **Catálogo** lido de `data/seed/*.json` (somente leitura no M1).
- **Autenticação**: o login da conta central Marizverso fica atrás de um adaptador. No M1 local, usa um login de desenvolvimento (usuário/senha do Django). O protocolo da conta central (OAuth/OIDC?) é **pendência do dono**.

## Etapas

| Etapa | Entrega |
|---|---|
| **M1.1 Backend** | Compose (db, api, web); modelos; serviços de economia e batalha; API JSON; testes no container |
| **M1.2 Front** | Menu lateral + atalhos; dashboard; álbum; abertura de baú animada, pulável e em lote; montagem do deck com **potencial** e **previsão de build**; lojas (colecionáveis e combate); replay da partida em fases |
| **M1.3 PvE** | Circuito em escada de decks-bot com poder efetivo crescente; recompensas com limite diário. **Detalhado e implementado em [SPEC-DOTA86-005](../SPEC-DOTA86-005/spec.md)** (substitui a escada provisória de 5 níveis) |
| **M1.4 Playtest interno** | Roteiro: novo jogador monta o deck e vence o 1º circuito em < 15 min (critério do PLAN-001) |

## M1.1 — Requisitos

| ID | Requisito |
|----|-----------|
| B1 | `Player` (1:1 com usuário): Pontos, Fragmentos, assinante (flag), contadores diários (partidas com recompensa cheia, baús comprados, cartas avulsas, baú grátis do dia). |
| B2 | `Card`: dono, tipo (pro, hero, team, item), id da carta, raridade, durabilidade (itens). Uma linha por exemplar. |
| B3 | `Deck`: dono, nome, tática, carta de time, 5 slots (pro, herói, até 6 iniciais, até 6 completos, todos como referências a `Card`), validado pelo motor (inclui "um herói por time"). |
| B4 | Baús: iniciais (3, na criação do jogador), grátis diário (1 ou 2 para assinante), comprados (60 Pontos, até 5/dia). Sorteio com as chances de `economy.py`. |
| B5 | Loja de colecionáveis: baú; carta avulsa (cópia Comum de carta escolhida, 40 Pontos, até 4/dia). |
| B6 | Loja de combate (Fragmentos): fundir (2 iguais da mesma raridade + custo), reparar (5 por ponto), desmontar (rende Fragmentos). Queimar (doa durabilidade). **Reparo automático do deck** com orçamento mostrado antes de confirmar. |
| B7 | Batalha PvE: deck do jogador × deck-bot, `play_match` com seed registrada; resultado, log e seed salvos (`Match`); recompensas (Pontos e Fragmentos) com limite diário; desgaste só dos itens comprados. |
| B8 | Previsão do deck: potencial de cada carta, teto de nível, poder efetivo e previsão de build (quais itens chegam em cada loja, simulando ouro médio). |
| B9 | Todas as ações de economia são atômicas (transação no banco) e registradas em `Ledger` (quem, o quê, quanto, saldo depois). |

## Critérios de aceite do M1.1

| ID | Critério |
|----|----------|
| C1 | `docker compose up` sobe db, api e web localmente; `docker compose run api python manage.py test` passa. |
| C2 | Testes de serviço cobrem: baús e limites diários, carta avulsa, fusão, desmontar, reparo, queima, reparo automático, montagem e validação de deck, batalha PvE com recompensa e desgaste, ledger e saldos nunca negativos. |
| C3 | A API não duplica regra: constantes vêm de `rules.py` e `economy.py`. |
| C4 | Os 51 testes do motor continuam passando. |

## Execução M1.1 (2026-11-30)

- **C1 ok**: `docker compose up -d` sobe db (PostgreSQL 17), api (Django, Python 3.13) e web (Vite + React 19). Front em http://127.0.0.1:5173, API via proxy em `/api`, admin em http://127.0.0.1:8000/admin. Portas presas a 127.0.0.1.
- **C2 ok**: 20 testes da API passam no container (`docker compose run --rm api python manage.py test game`): baús e limites, carta avulsa, fusão, desmontar, queima, reparo, reparo automático com orçamento, proteção de cartas em deck, montagem e validação de deck (herói repetido, carta repetida, carta no lugar errado, carta de outro jogador), batalha PvE com recompensa, limite diário e desgaste só dos itens comprados, ledger e saldo nunca negativo, fumaça da API.
- **C3 ok**: a API importa `dota86.rules`, `dota86.economy`, `forecast`, `builders` e `play_match`; nenhuma constante de regra foi copiada.
- **C4 ok**: 53 testes do motor passam (inclui a regra "um herói por time" e a previsão de build em `engine/dota86/forecast.py`).
- Fluxo verificado pelo proxy: CSRF → login de desenvolvimento → carteira → baú grátis → coleção (20 cartas).

Pendências:
- **Conta central Marizverso**: protocolo de autenticação (OAuth/OIDC?) e endpoint, a definir pelo dono. Hoje: login de desenvolvimento só com DEBUG.
- **Treino de XP do pro** (loja de combate): regra de XP por partida e preço ainda não definidos; o nível do pro fica em 1 por enquanto.
- O PvE usa uma escada provisória de 4 níveis (bots com raridade máxima comum/rara/épica/lendária); o circuito de verdade é o M1.3.

## Execução M1.2 + ajustes (2026-11-30)

**XP do pro** (adendo aprovado ao PLAN-003): 30/10 XP por partida para cada pro do deck, curva 50×n, treino 1 Fragmento = 5 XP (até 500/dia por pro), XP permanente e teto de nível só no combate. Migração 0002.

**Front (React + Vite, sem dependências extras)** em `web/src`: menu lateral + atalhos no topo (Pontos, Fragmentos, recompensa cheia do dia, baú grátis, Jogar); páginas Início (carteira, limites do dia, decks com poder efetivo e **reparo automático com orçamento**, últimas partidas), Coleção (álbum com filtros, potencial, durabilidade, nível/XP e desmontar em lote), Loja de colecionáveis (baús grátis/comprados/em lote com **abertura animada e pulável**, carta avulsa), Loja de combate (fusão por pares, reparo e queima, treino), Decks (montagem com ordem de compra, **potencial por carta**, **previsão de build** por item, "Preencher com a coleção"), Jogar PvE e Partidas (replay com barra de push, lojas e rolagens). Visual grafite e laranja; raridade por cor, moldura e brilho. Responsivo (menu vira faixa no celular). `npm run build` sem erros.

**API**: lista de partidas (`GET /api/matches`), treino (`POST /api/combat/train`).

**Achados do teste de ponta a ponta** (script pelo proxy do front, imitando um jogador novo):
1. **Baús iniciais não garantiam um deck** (vieram 3 pros e 5 heróis). Corrigido conforme o PLAN-001 §8.1: o 1º baú traz 5 pros (um por posição) e 5 heróis aptos; o 2º, 1 time e 8 itens (5 iniciais baratos + 3 completos de requisito Comum); o 3º é aleatório. Teste: 15 jogadores novos montam deck válido.
2. **Jogador novo perdia 6/6 para o PvE nível 0** (bots com build otimizada). Criado o nível **Iniciante** (bot montado como baú inicial, 1 inicial + 1 completo, sem carta de time): jogador novo vence 10/12 e 12/12. A escada passa a ter 5 níveis (Iniciante, Comum, Rara, Épica, Completo). O circuito de verdade continua sendo o M1.3.

Testes: 53 do motor e 25 da API passam.

**Não verificado**: a aparência no navegador (não há navegador disponível nesta sessão). O front compila e todos os fluxos foram exercidos pela API através do proxy.
