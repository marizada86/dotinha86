# PLAN-DOTA86-067 · Lote B, parte 2: selos, listas e Manual

Local, sem commit.

- Selo "na defesa" nas cartas (Coleção, Elenco, Decks, Oficina).
- Cartas da defesa saem de desmontar em lote, venda rápida, fusão e queima.
- Manual: parágrafo na seção Ranked.
- Checks manual, guide, collection, workshop, cards, defense, account e build passam.
- Navegador, porta 5190, `qa-067-ana` com defesa: selo visto na Coleção (Heróis) e no Elenco.
- Não exercitado na tela: Oficina (queima e fusão), seleção para desmontar, 390 px.

## Playtest (Lote C)

Ambiente em http://127.0.0.1:5190, conta `qa-067-ana`, sem senha. Ela tem dois decks com cartas diferentes: "Deck de teste" e "Ataque". Começa sem defesa.

1. Ranked: ver o aviso "Defina sua defesa"; **Desafiar** desativado.
2. Definir "Deck de teste" como defesa. Procurar oponentes.
3. Desafiar com "Deck de teste": aviso das cartas e início desativado. Trocar para "Ataque" e jogar.
4. Modo Carreira com "Deck de teste": mesmo aviso.
5. Coleção e Elenco: selo "na defesa". Selecionar cartas para desmontar: as da defesa não entram.
6. Oficina: as da defesa não aparecem como material de queima nem de fusão; reparar continua.
7. **Tirar defesa**: tudo volta a lutar e a Ranked volta a pedir defesa.
