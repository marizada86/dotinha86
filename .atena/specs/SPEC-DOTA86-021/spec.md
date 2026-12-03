---
id: SPEC-DOTA86-021
title: Loja, lote B-001 (abertura em três faixas com o botão principal no mesmo lugar)
status: IMPLEMENTADA (2026-12-02, liberada pelo dono: "Libero o B-001"). Evidência em .atena/evidence/LOJA-B001.md; falta o dono ver (L7).
origem: .atena/vault/canon/PLAN-DOTA86-028-loja-vitrines-e-abertura.md §4, §6 e §7 (L2, L3)
---

# SPEC-DOTA86-021 — B-001: abertura com botão fixo

## 1. Escopo
**Dentro:** a sobreposição de abertura (`OpeningOverlay.jsx`), para pacote inicial, baú grátis, comprados, temáticos e
pacote avulso.

**Fora:** quantidade de baús e vitrines (B-002); Melhorias (B-003). Sem mudança de API, banco, motor, economia ou
dependência. **"Pular tudo" e "Ver resumo" continuam grátis neste lote** (só saem no B-003, junto com a Melhoria).

## 2. Comportamento
1. **Três faixas** de altura estável, ocupando a tela (largura máxima de 980 px): título e **✕** no topo; baú, fila e cartas
   no meio (só esta faixa rola); barra de ação no rodapé.
2. **Botão principal:** um único elemento, central na barra, 240 px no computador e largura total abaixo de 640 px.

   | Momento | Rótulo | Secundário (ao lado, sem mover o principal) |
   |---|---|---|
   | abrindo | Pular | Pular tudo (se houver mais baús) |
   | baú aberto, há outro | Próximo baú · 2 de 3 | Ver resumo |
   | fim | Continuar | — |

   Movimento reduzido: não há "Pular"; a abertura começa no resultado.
3. **Guarda de clique duplo:** por 400 ms depois de o rótulo **mudar**, o botão ignora clique, Enter e Espaço (inclusive tecla
   segurada). Não usa `disabled`, para não perder o foco. Não vale na primeira montagem.
4. **✕:** fecha a qualquer momento. Se ainda havia carta sem revelar, aviso: "As cartas já estão na sua Coleção".
5. **Esc e clique fora:** durante a animação, pulam só o baú atual; com o baú aberto e outro na fila, não fazem nada; no fim,
   fecham.
6. **Pacote avulso:** mesma barra; o envelope continua abrindo sozinho ou ao toque.
7. Foco preso, volta a quem abriu, anúncio por `aria-live` (o que existe hoje).

## 3. Arquivos
- `web/src/OpeningOverlay.jsx`, `web/src/opening.css`; `web/src/pages/Shop.jsx` só para ligar o aviso do ✕.
- `web/src/guide/` e `tools/ui_checks.py`, `tools/guide_shots.py` se os alvos mudarem. As âncoras `loja.opening` e
  `loja.opening-close` são mantidas.

## 4. Verificação
- A 1440 × 900 e 390 × 844: posição e tamanho do botão principal **idênticos** nos três momentos, medidos no navegador, para
  1 baú, fila de 5 e pacote avulso (L2).
- Dois cliques seguidos em "Pular" param no baú aberto (L3).
- Teclado (Tab, Enter, Esc), movimento reduzido, e o tutorial "Abrir o pacote inicial": o balão do Guia **não cobre** a barra
  de ação no celular.
- `npm run test:guide`, `test:manual` e demais `test:*`; `npm run build`.
- Evidência em `.atena/evidence/`. Commit só com autorização.

## 5. Riscos
- Outra conversa trabalha no repositório (MMR e batalha). Os arquivos deste lote estão sem alteração pendente hoje; conferir
  `git status` antes de começar.
