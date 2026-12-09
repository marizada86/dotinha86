# VISUAL-077-D · Conferência, nota de patch e playtest do dono

Plano: `vault/drafts/PLAN-DOTA86-077-entrega-visual-2026-12-09-r1.md`. Aprovação do dono em 2026-12-09: "Libero o D".
Branch `visual-077`, sobre os Lotes A, B e C. Sem commit.

## Conferência no celular (375 × 812)

| Tela | Resultado |
| --- | --- |
| Início com desafio | Arena no topo, emblema, Desafiar em largura total. O confronto "Você × Bot" encostava na borda do painel: **corrigido** em `home.css` (mesmo recuo do texto) |
| Mapa da Carreira (Trocar região) | Mapa estático, escolha pela lista; Enter numa região mostra o progresso e "Viajar para esta região" (não confirmado) |
| Loja | Temáticos em duas colunas com a arte nova; Posição com 1–5 |
| Roleta | Aro, medalhão e ponteiro cabem na largura |

Depois da correção: `vite build` passa (só CSS mudou desde a última rodada dos 23 testes).

## Nota de patch

Proposta em `vault/drafts/NOTA-PATCH-077-visual-r1.md`, fora de `data/patch_notes.json` até a publicação.

## Roteiro do playtest do dono

Ambiente: `http://localhost:5299` (front da worktree) com a API isolada `visual077` (porta 8077, Postgres próprio,
Roleta ligada). Login de desenvolvimento só pelo nome; use um nome novo para começar do zero.

1. **Conta nova.** Início mostra o baú do pacote inicial. Coleção vazia mostra o expositor; Oficina → Forja mostra a
   bigorna e "Ir para a Loja".
2. **Loja.** Abrir o baú 1 pelo botão; ver fechado → entreaberto → aberto, o verso de pedra nas comuns e o verso
   colorido nas Raras ou melhores. Virar uma carta com Enter. Fechar: o foco volta para "Abrir o baú 2".
3. **Temáticos.** Os quatro baús com arte; comprar um e ver a abertura com a placa do tema.
4. **Roleta.** Girar uma vez; ver a parada, a faixa "Você ganhou" e a tabela de chances.
5. **Decks.** Sugerir time → Usar sugestão → Salvar; "Gerenciar deck" guarda o Excluir.
6. **Carreira.** Escolher a região no mapa (passar o mouse, clicar, "Começar nesta região"); emblemas nos circuitos;
   no celular, trocar pela lista.
7. **Partida.** Preparar desafio com a mesa tática; resultado com a insígnia de vitória ou derrota.
8. **Início com desafio.** Arena ao fundo, emblema do circuito, botão Desafiar novo.

Para ver se aprovou: "aceito" ou a lista do que mudar.

## Resultado

**Playtest aceito pelo dono em 2026-12-09 ("Aceito").**

## Cuidados

- O cookie de login é por host: com outra aba em `localhost` noutra porta (o dev principal em 5173, por exemplo), o
  login de uma derruba o da outra. Use uma aba só.
- Não visto até aqui: escudo da defesa no Competitivo, Elenco vazio, vitrine do Mercado, "Girar todas" (pede a
  Melhoria) e movimento reduzido.
