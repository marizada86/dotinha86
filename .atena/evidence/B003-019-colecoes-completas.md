# B003-019 — B-003 do PLAN-DOTA86-019: Coleções completas (2026-12-01)

Execução do lote **B-003** (S-008 a S-010) da SPEC-DOTA86-016. Estado: **feito, sem commit** (aguarda autorização).
Números da economia: [ECON-r9](ECON-r9.md).

## O que mudou

| Etapa | Entrega | Arquivos |
|---|---|---|
| S-008 | Motor: `dota86/sets.py` (28 conjuntos a partir do catálogo: 12 times, 2 edições, 5 posições, 4 atributos, 5 lojas; completo = uma carta de cada membro, itens por descoberta) e `economy.set_reward`/`card_value` (valor da carta = o do desmontar, D4) | `engine/dota86/sets.py`, `economy.py`, `tests/test_sets.py` |
| S-009 | API: `SetClaim` (migração **0018**, só aditiva), `services.sets_state`/`claim_set` (resgate único, num lançamento `set_reward`; playtester não resgata), `GET /api/collections` e `POST /api/collections/claim`; **10 conquistas** de coleção (só título, `achievements.py` do motor e fatos `sets_*` na API) | `api/game/models.py`, `migrations/0018_setclaim.py`, `services.py`, `views.py`, `urls.py`, `achievements.py`, `engine/dota86/achievements.py`, `api/game/test_sets.py` |
| S-010 | Aba **Coleções** na Coleção (progresso, faltantes, prêmio e botão Resgatar, filtro por grupo); Manual (seção em Cartas e termo no glossário) | `web/src/pages/Collection.jsx`, `web/src/guide/manual.js`, `engine/dota86/manual.py` |
| Simulação | `economy_sim.py`: resgate dos prêmios, `--set-scale`, `--no-sets`, E9a e E9b; **ECON-r9** | `tools/economy_sim.py`, `.atena/evidence/ECON-r9.{md,json}` |

## Decisões de implementação

- **Moeda só no resgate.** O PLAN-019 D5 pedia "prêmio em Pontos e Fragmentos, mais um título", mas o PLAN-013 D8 e o teste AC2
  dizem que desbloquear conquista nunca paga moeda. Resolvi separando: as **conquistas** dão título; o **resgate** do conjunto
  paga (botão, num lançamento no Ledger). Assim AC2 continua intacto.
- **Os 28 conjuntos** ficam: time = a carta do time e os 5 pros dele; edição = as cartas de time (Campeões do TI com 9; Times
  atuais com 3); posição = os 12 pros da posição; atributo = os heróis do atributo; loja = Loja inicial (16) e Loja late por
  atributo (4).
- **Prêmio por tamanho** (7/2, 13/3, 26/7, 40/10, 53/13), calibrado: a tabela inicial pagava ~11% dos Pontos de partidas até o dia
  90 e reprovava o E5. Detalhes e comparação em ECON-r9.
- **Reabrir não repaga**: o prêmio fica registrado por conjunto; se o catálogo crescer, o prêmio já pago não se perde nem se repete.

## Critérios

| ID | Resultado |
|---|---|
| K5 (prêmio único) | **PASS**: segundo resgate recusado; conjunto reaberto e refeito não paga de novo; incompleto/desconhecido/playtester recusados sem lançamento (`api/game/test_sets.py`, 12 testes) |
| AC2 (conquista só título) | **PASS**: avaliar as conquistas de coleção não mexe em Pontos, Fragmentos nem no Ledger (teste dedicado) |
| E2–E6, E8a, E8c, E9b (economia) | **PASS** (E2 49,0 · E3 1,531 · E4 estável · E5 +0,051 · E6 −12,2% / −3,1%) |
| **E9a** (prêmio ≤ 5% dos Pontos de partidas até o dia 90) | **FALHA só no casual**: gratuito ativo 3,5%, VIP 2,4%, **casual 5,5%** (alvo 5%) |
| T1 (testes) | Motor **153 OK** (era 144); API **178 OK** (era 166); `makemigrations --check` sem mudanças; `npm run test:manual` e `test:guide` OK; `vite build` OK |

Navegador (conta de teste, já apagada): aba "Coleções 1/28"; o time Natus Vincere completo mostrou "completa" e o botão Resgatar;
ao resgatar, os Pontos e Fragmentos subiram uma vez e o botão sumiu ("resgatado"); a conquista Time completo ("Gerente") ficou
desbloqueada e a Dinastia mostrou 1/12.

## Pontos de atenção

- **E9a no casual (5,5% contra 5%)**: miss de 0,5 p.p. num critério novo; o próximo passo (se você quiser) é baixar a tabela um
  degrau, o que o E5 não garante (veja abaixo).
- **E5 é ruído perto do piso**: o ganho da Forja no dia 7 foi de +0,045 a +0,056 nas cinco tabelas testadas, sem tendência com o
  tamanho do prêmio. Qualquer compra a mais muda o caminho do gerador. Ele estava em +0,054 antes. **Recomendo decidir uma regra
  mais robusta para o E5** (mais seeds ou uma faixa), porque hoje passar ou falhar depende da sorte da seed; mudar o critério é decisão sua.
- **Todo jogador do simulador completa os 28 conjuntos** (catálogo pequeno): o prêmio total é sempre 638 Pontos e 159 Fragmentos,
  recebidos uma vez. Se o catálogo crescer por temporada, os conjuntos reabrem sem repagar.
- Visual: a aba foi conferida por leitura do DOM, **sem captura de tela**; falta você ver no desktop e no celular (360 px).
- O Guia (tarefas) não ganhou passo para a aba Coleções; o Manual cobre.
- O servidor de desenvolvimento não recarregou sozinho a rota nova; foi preciso `docker compose restart api` (só ambiente).

## Para commit (quando autorizado)

Com B-001 e B-002 (mesmos arquivos), o commit único recomendado inclui também: `engine/dota86/{sets.py,achievements.py}`,
`tests/{test_sets.py,test_collector.py}`, `api/game/{achievements.py,test_sets.py,migrations/0018_setclaim.py}`,
`web/src/pages/Collection.jsx`, `.atena/evidence/{ECON-r9.md,ECON-r9.json,B003-019-colecoes-completas.md}`.
