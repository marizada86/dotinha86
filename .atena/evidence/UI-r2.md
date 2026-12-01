---
id: UI-r2
spec: SPEC-DOTA86-009 (fase 2)
date: 2026-11-30
tool: tools/ui_shots.py + roteiro de interação dos Decks (Playwright + Microsoft Edge; nunca salva) + roteiro de transbordo
images: .atena/generated/ui-r2 (página), ui-r2-int (seletor, sair sem salvar, deck novo montado, celular). Fora do git.
---

# UI-r2: Decks em 5 lanes com prévia ao vivo

## O que entrou

| Peça | Arquivo |
|---|---|
| **`POST /api/decks/preview`**: prévia do rascunho sem salvar. Completo: potenciais, build, poder de cada lane por fase e sinergia (assinatura / apto / fora de posição / pro deslocado). Incompleto: build das lanes que já têm herói + o que falta. Valida as cartas como o salvar | `api/game/services.py` (`_draft`, `deck_draft_preview`; `_lineup` passa a usar `_draft`), `views.py`, `urls.py` |
| Regras para o front: números de cada tática e de sinergia (sem copiar constante) | `engine/dota86/export.py` |
| Textos e ordenação do seletor (assinatura do pro primeiro, herói apto, potencial 100%, item que combina com o atributo do herói, bônus de time) com o motivo de cada sugestão; descrição da tática gerada dos números | `web/src/deck.js` |
| Página nova: cabeçalho (nome, tática + uma linha do que ela faz, carta de time, **Poder**, aviso "alterações não salvas", Salvar), abas dos decks, **5 lanes lado a lado** (pro e herói como carta S, sinergia, poder E/M/L da lane, **linha do tempo de build** com os três marcos de loja e "Não chega"), itens com **arrastar** e ↑ ↓ ×, estado vazio "Montar meu time em 1 clique" | `web/src/pages/Decks.jsx`, `styles.css` |
| **Guarda de saída**: sair da página ou trocar de deck com alterações pede confirmação (modal); fechar a aba usa o aviso do navegador | `web/src/main.jsx` (`useHash` + `ctx.setLeaveGuard`) |

## Itens do PLAN-008 §2.6

| # | Recomendação | Resultado |
|---|---|---|
| 1 | Escalação em 5 lanes com linha do tempo de build | 5 colunas ≥ 1280 px, 3 até 820 px, 1 no celular |
| 2 | Seletor em gaveta, filtrado e ordenado, com motivo | ex. Pos 1: "apto para Pos 1 · potencial 85%" antes de "fora de posição: −20%"; pro: "Pos 1 é a posição dele" antes de "joga na Pos 2: −10% aqui" |
| 3 | Arrastar para reordenar (↑ ↓ no teclado) | conferido: Null Talisman arrastado do 1º para o 3º lugar |
| 4 | Prévia ao vivo sem salvar | trocar o herói da Pos 1 por um fora de posição: Poder 615,7 → 583,8, sem salvar (POST de prévia) |
| 5 | Cabeçalho com poder, tática explicada e time; aviso de alterações | "+4% de poder em todas as fases" (Equilibrada), "Early +12% · Mid +5% · Late −15% · push +20% no Early e no Mid · +150 de ouro…" (Push cedo); modal "Sair sem salvar?" ao clicar em Início, Cancelar mantém nos Decks |
| 6 | "Preencher com a coleção" como estado vazio | deck novo → "Montar meu time em 1 clique" → 5 lanes preenchidas, Poder 635,5 |

## Critérios

| Critério | Resultado |
|---|---|
| U1 teclado | seletor, abas e ↑ ↓ × por teclado; arrastar é só um atalho |
| U2 nada só por cor | sinergia escrita na tag; item que não chega/quebrado com ícone e rótulo |
| U5 360 / 768 / 1440 | sem transbordo em todas as páginas |
| U6 primeiro deck ≤ 2 min | caminho mínimo: 2 cliques (Montar meu time → Salvar). Medida real fica para o PT1 |
| Testes | API 73 OK (4 novos em `DeckDraftPreviewTests`), motor 73 OK, paridade 9/9, build OK |

## Observações

- Desvio da bíblia: a §7 descreve a linha do tempo como **trilho horizontal**; com as 5 lanes lado a lado (princípio 1)
  cada lane tem ~220 px, então o trilho ficou **vertical** (o tempo desce). Proposta: registrar na §7 que o trilho é
  vertical dentro da lane e horizontal só onde a lane ocupa a largura toda.
- A conta de teste tem todos os itens quebrados: as capturas mostram o pior caso ("Não chega" cheio).
- O Início ainda pede uma prévia por deck (G13) e mostra "Poder efetivo": fica para a fase 6.
