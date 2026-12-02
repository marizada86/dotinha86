# RANK-r1: medalhas oficiais das patentes na Ranked (PLAN-DOTA86-029 r1, 2026-12-02)

## Entregue
- `tools/rank_art.py`: lê o `pak01_dir.vpk` do Dota 2 instalado (CRC conferido) e grava `rank0`–`rank8` e `pip1`–`pip5`
  em `web/public/art/official/ranks/` (fora do git). Só stdlib; sem rede.
- `tools/art_fetch.py` lista `ranks` no manifesto; `art.js` (`rankLayers`), `RankMedal.jsx`, `PvpPage.jsx`, `play.css`.
- Aviso do rodapé com as medalhas; bíblia r10.

## Verificado
| Item | Resultado |
|---|---|
| 14 imagens a olho, fundo escuro e claro, estrelas sobre a medalha | corretas |
| Motor `pytest tests` (inclui `test_rank_art.py`, VPK sintético) | 196 passam |
| `npm run test:*` (8, no host; no contêiner faltam as fixtures) e `vite build` | passam |
| Chave ligada, 1440 px: cartão 96 px (`rank5`) e tabela 32 px com as 8 patentes | corretas |
| Chave ligada, 375 px, com nome longo e placar 118–102 | tabela cabe no painel |
| Chave desligada (API local reiniciada com `procedural` e religada) | nenhuma imagem; coroa e nome; sem o aviso |
| Manifesto antes e depois | mudaram só `ranks`, `source` e `fetched` |
| Pacote de arte (`build_art_package`, saída temporária) | 14 medalhas dentro |
| Git | `official/` ignorado; nenhum arquivo da Valve rastreado |

Os dados do ranking nas conferências visuais foram **de exemplo, injetados só na aba do navegador**; nada foi gravado.

## Limites
- Estrelas: o componente aceita, mas a API não as envia; entram na M5.3.
- Cartão "Sem patente ainda" (`rank0`) visto na conta local; o de playtester não tem medalha.
- `package_prod.py` completo não rodou (exige árvore commitada). Commit local autorizado depois pelo dono; nada publicado.
