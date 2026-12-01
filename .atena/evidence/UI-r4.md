---
id: UI-r4
spec: SPEC-DOTA86-009 (fase 4) e SPEC-DOTA86-010 (C4)
date: 2026-11-30
tool: tools/ui_shots.py + roteiro de interação da Coleção (Playwright + Microsoft Edge; nunca desmonta, cancela no modal) + roteiro de transbordo
images: .atena/generated/ui-r4 (páginas), ui-r4-int (álbum, filtro, detalhe, modo desmontar, modal, celular). Fora do git.
---

# UI-r4: Coleção como álbum

## O que entrou

| Peça | Arquivo |
|---|---|
| Álbum: uma entrada por carta do catálogo (208), **pilhas por raridade** com contador, cartas **não descobertas em silhueta** no fim, item descoberto sem cópia em cinza ("descoberta · sem cópia") | `web/src/album.js`, `web/src/pages/Collection.jsx` |
| Progresso "26/208 descobertas" com barra e **abas por tipo** com a contagem (Heróis 8/60, Pros 7/60, Itens 10/76, Times 1/12) | `Collection.jsx` |
| **Chips** de raridade, atributo, posição e estado (Tenho, Faltam, No deck, Desgastadas), busca e ordem | `Collection.jsx`, `album.js` (`matches`) |
| **Detalhe da carta** (gaveta): carta **L** com texto de regra, todas as cópias por raridade (nível/XP, durabilidade, deck, forjada), **"Combina com"** (pros de assinatura e itens do atributo do herói; heróis de assinatura e time do pro; pros do time; heróis que aproveitam o item) com "você tem / não tem", e atalho para a Oficina, os Decks ou a Loja | `Collection.jsx` (`Detail`), `album.js` (`combos`) — fecha a **C4** do PLAN-DOTA86-009 |
| **Modo desmontar explícito**: botão "Desmontar cartas" → cópias separadas, cartas em deck e da Forja esmaecidas com o motivo, "Selecionar as repetidas visíveis", barra fixa "N cartas → +X Fragmentos", modal com aviso de **última cópia que sai do álbum** | `Collection.jsx`, `album.js` (`duplicates`, `lockReason`) |
| Estados novos da carta (bíblia §6.4): **NOVA** (some ao abrir o detalhe; guardado no navegador por conta, a primeira visita marca tudo como visto), **bloqueada** (45% com o motivo na dica), **não descoberta** (silhueta) | `web/src/Card.jsx`, `styles.css` |

Sem mudança de API: descobertas de item vêm do `GET /api/combat/forge` que já existia.

## Critérios

| Critério | Resultado |
|---|---|
| Filtros combinam | Heróis + Pos 1 = 16; + Faltam = 15, todas em silhueta |
| Detalhe | Drow Ranger: carta L com imagem, 1 cópia, 6 combinações |
| Modo desmontar | 23 cópias bloqueadas (deck/Forja) com motivo; repetidas visíveis = 1 → "+10 Fragmentos"; modal confirmado com Cancelar (nada desmontado) |
| U1/U2 | chips com `aria-pressed`, detalhe e modal fecham com Esc; bloqueio com texto, não só opacidade; "✓/○" acompanhado de "você tem / não tem" |
| U5 360 / 768 / 1440 | sem transbordo em todas as páginas |
| Suítes | motor OK, API 74 OK, paridade 9/9, build OK |

## Limitações e propostas

1. **Descoberta de herói, pro e time** = ter uma cópia agora (só o item tem registro permanente, `ItemDiscovery`).
   Desmontar a última cópia tira a carta do álbum; o modal avisa. Proposta: generalizar o registro de descoberta para
   todos os tipos (uma migração; não feita agora para não cruzar com a migração do replay, então pendente).
2. **NOVA** fica no navegador (`localStorage`): em outro aparelho, a primeira visita marca tudo como visto.
   Com o registro de descoberta do item 1, a data de descoberta pode virar a fonte do selo.
3. "Fundir cópias iguais" leva à Oficina, que ganha as abas na fase 5.
