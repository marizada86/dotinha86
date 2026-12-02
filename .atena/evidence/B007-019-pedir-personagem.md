# B007-019 — B-007 do PLAN-DOTA86-019: Pedir personagem (2026-12-01)

Execução do lote **B-007** (S-018 a S-022) da SPEC-DOTA86-016, pela [SPEC-DOTA86-017](../specs/SPEC-DOTA86-017/spec.md) (aprovada
pelo dono em 2026-12-01: "Aprovar B-007" e "Aprovar desenho"). Estado: **feito, sem commit**.

## O que mudou

| Etapa | Entrega | Arquivos |
|---|---|---|
| S-018 | Especificação (aprovada r1) | `.atena/specs/SPEC-DOTA86-017/spec.md` |
| S-019 | Regras puras (`dota86/charrequests.py`: limites, nome normalizado sem acento, pontuação e espaço, limpeza de texto, link só nos 3 formatos); `CharacterRequest` e `RequestVote` (migração **0019**, só aditiva, único por nome vivo); serviços `char_requests.py` (criar ou +1, limites, busca, listas, resumo); rotas `GET /api/requests?view=top\|mine`, `POST /api/requests/create`, `GET /api/requests/search`, `POST /api/requests/<id>/vote` e `requests` no `GET /api/me` | `engine/dota86/charrequests.py`, `api/game/{models,char_requests,views,urls}.py`, `migrations/0019_character_requests.py` |
| S-020 | Admin do dono: filtros, ações **Marcar em análise**, **Aprovar para a próxima temporada** (campo "Temporada" na barra de ações) e **Marcar como adicionado**; o formulário exige temporada para aprovar e motivo para recusar ou "já existe"; o autor é avisado a cada mudança. Comando `python manage.py catalog_requests [--json] [--season X]` lista os aprovados (só lê) | `api/game/admin.py`, `api/game/management/commands/catalog_requests.py` |
| S-021 | Página `#/pedidos` ("Pedir personagem", menu Cartas, depois de Decks): formulário que **busca primeiro** ("já existe no catálogo" bloqueia o envio; pedidos parecidos com "Apoiar"), abas Mais pedidos e Meus pedidos, aviso no Início quando o dono responde; Manual (seção em Progressão, termo "Pedido", "?" da tela) com os limites vindos do motor | `web/src/pages/Requests.jsx`, `main.jsx`, `Dashboard.jsx`, `guide/manual.js`, `engine/dota86/manual.py` |
| S-022 | Conquista **Olheiro** (rara, só título; fato `requests_approved` com pedidos `approved` ou `added`) e testes | `engine/dota86/achievements.py`, `api/game/achievements.py`, `tests/test_char_requests.py`, `api/game/test_char_requests.py` |

## Desvios da spec (pequenos, a pedido da execução)

- **Criar pedido** é `POST /api/requests/create` (e não `POST /api/requests`), para não dividir o caminho com a listagem.
- **Nome normalizado sem espaços** (Q5 ajustada): "Anti-Mage", "anti mage" e "antimage" são o mesmo pedido; a spec foi atualizada.
- **Lista da temporada** é um comando do Django, não `tools/` (precisa ler o banco); registrado no topo da spec.
- Sem índice extra no banco (as tabelas são pequenas); o que importa é a restrição única do nome vivo.

## Critérios

| ID | Resultado |
|---|---|
| RQ1 | **PASS**: mesmo nome (com hífen, espaço ou maiúsculas) vira +1 sem duplicar; ninguém apoia duas vezes; mesmo nome em outro tipo é outro pedido; pedido recusado pode ser refeito |
| RQ2 | **PASS**: pro, herói, item e time que já existem no catálogo são recusados (a tela bloqueia antes) |
| RQ3 | **PASS**: 3 novos/dia (zera no dia seguinte), 10 abertos, 20 apoios/dia, iguais para VIP |
| RQ4 | **PASS**: texto limpo e limitado; links recusados em nome e nota; `ref` só nos 3 formatos (testado contra `http://`, domínio parecido, `javascript:` e `<script>`); HTML fica como texto |
| RQ5 | **PASS**: não há rota de decisão na API (404) e o admin exige ser funcionário; formulário e ações do admin testados |
| RQ6 | **PASS**: a lista pública não traz autor, motivo, link nem nota; "meus pedidos" traz |
| RQ7 | **PASS**: conta sem pacote inicial aberto e conta de playtester não pedem |
| RQ8 | **PASS**: Olheiro abre com o 1º pedido aprovado e não mexe em Pontos, Fragmentos nem Ledger; pedir também não mexe em moeda |
| RQ9 | **PASS**: migração 0019 só aditiva (`makemigrations --check` sem mudanças); nenhum critério de economia muda (nenhuma regra de economia foi tocada) |
| T1 | Motor **159 OK** (era 153); API **204 OK** (era 178; 26 novos); `npm run test:manual` e `test:guide` OK; `vite build` OK (78 módulos) |

Navegador (conta de teste, já apagada): o item "Pedir personagem" aparece no menu Cartas; digitar "Dendi" mostrou "Já existe no catálogo"
e desabilitou o botão; "Zeta Prime" foi enviado (toast "Pedido enviado", contador "novos hoje: 2 · abertos: 1", +1 em "Meus pedidos"
e em "Mais pedidos"); depois de o pedido ser aprovado, o Início mostrou "O dono respondeu um pedido seu de personagem" e a conquista
Olheiro ficou desbloqueada; `catalog_requests` listou `[Temporada 2] pro Zeta Prime (+1)`.

## O que não foi verificado

- **Visual**: conferi pelo DOM e por ações reais na tela, **sem captura de tela**; falta você ver a página no desktop e no celular (360 px).
- **O admin do Django no navegador**: testado por requisições (ações e formulário), não aberto na tela.
- **Moderação de conteúdo**: o sistema limita e limpa o texto, mas não filtra palavrões; o dono lê tudo antes de aprovar.
- A revisão de propriedade intelectual do catálogo segue pendente por decisão do dono; este sistema não altera o catálogo.

## Para commit (quando autorizado)

`engine/dota86/{charrequests,achievements,manual}.py`, `tests/{test_char_requests,test_collector}.py`, `tests/fixtures/manual_numbers.json`,
`api/game/{models,char_requests,views,urls,admin,achievements}.py`, `api/game/migrations/0019_character_requests.py`,
`api/game/management/commands/catalog_requests.py`, `api/game/test_char_requests.py`, `web/src/pages/{Requests,Dashboard}.jsx`,
`web/src/main.jsx`, `web/src/guide/manual.js`, `.atena/specs/SPEC-DOTA86-017/`, `.atena/evidence/B007-019-pedir-personagem.md`.
