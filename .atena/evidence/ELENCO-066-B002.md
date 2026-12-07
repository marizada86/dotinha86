# ELENCO-066-B002 — Fusão no Elenco e aviso de XP

PLAN-DOTA86-066 r1, lote B-002, liberado pelo dono em 2026-12-07. **Local, sem commit, sem publicação.**

## Entrega

- Elenco: seção "Fundir pro-players", com a mesma Fusão da Oficina (`workshop/Fusion.jsx`) filtrada para pares de pro.
- Aviso quando alguma das duas cópias tem XP, com nível e XP de cada uma:
  - Fundir um par (Elenco e Oficina): janela "Fundir e perder o XP?" (sem XP, continua em um clique);
  - Fundir em lote: a confirmação lista os pares que perdem XP e, nesse caso, não é pulada por "Sim, tenho certeza";
  - Quick fundir (detalhe da carta na Coleção): também abre a janela quando há XP. Não estava na tabela do plano; incluído porque é o terceiro caminho de fusão.
- Regra em `workshop/fusionXp.js` (testada em `test:workshop`), janela em `workshop/XpLoss.jsx`. A regra do jogo não mudou: a carta nova continua nascendo sem XP.

## Verificação

- `test:workshop` (com os 2 casos novos), `test:guide`, `test:manual`, `test:collection`, `test:achievements` OK; `vite build` compila.
- Navegador, `atena_patro` (recebeu 500 Fragmentos de teste no banco local): no Elenco, o par do "33" abriu a janela com "nv 2 (50 XP) e nv 1 (0 XP)"; Cancelar não gastou nem fundiu;
  "Fundir mesmo assim" criou a Rara nv 1, debitou 10 Fragmentos e a lista de pros foi de 14 para 13 linhas.
- **Não vistos no navegador:** lote e Quick fundir (a conta não tem as Melhorias) e a janela dentro da aba Fusão da Oficina (é o mesmo componente).

## Observações

- Com 3 ou mais cópias iguais, a fusão usa as duas primeiras da lista, mesmo que haja uma sem XP. O aviso mostra quais são; escolher as menos treinadas fica como melhoria possível.
- A API local estava lenta (cerca de 5 s por pedido, máquina com vários contêineres de pé); não é um laço da tela.
