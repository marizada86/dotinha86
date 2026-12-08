# PLAN-DOTA86-075 · Lote C (economia) · evidência (2026-12-08)

Spec: `.atena/specs/SPEC-DOTA86-075/spec-lote-c.md`. Liberação: "Libera o lote C". Commit local pedido pelo dono depois
do relatório; sem push nem publicação.
Playtest do dono: "aprovado" (2026-12-08).

## O que mudou (só com `COMBAT_V2` ligada)

- Ouro passivo 90/min e XP passiva 50/min; ouro confiável e não confiável.
- Last hits em creeps (um farmador por trilha, pela prioridade), com crescimento e catapulta.
- Sem farm enquanto luta ou está morto.
- XP da trilha, tabela 7.42, poder por nível (2%) e por grau de ultimate (4% em 6, 12 e 18).
- Abate, sequência, primeiro abate, assistência, perda ao morrer e ouro de torre.
- Compra na hora em que o ouro dá; cada lista abre na sua fase.
- Replay traz compras com o minuto, níveis e totais. Batalha mostra itens na hora, "nv N", primeiro abate, sequência
  derrubada e chegada das ultimates; resumo ganha Nv e LH. Montador e previsão usam os marcos novos.
- Módulo novo: `engine/dota86/match_economy.py`.

Escolhas onde o plano não fixava: ver o fim da spec.

## Verificação

| Item | Resultado |
|---|---|
| Motor (`pytest tests`) | 319 passaram |
| API (`manage.py test game`) | 732 testes: OK, 1 pulado |
| Front (`npm run test:*`, 21 roteiros) | todos passaram |
| Chave desligada | partidas, replay, números do Manual, bots, montador e previsão idênticos ao commit anterior (mesmo hash) |
| Conta do ouro | início + ganho − perdido − gasto = sobra |
| Tela, chave ligada | resumo com Nv e LH; confrontos com nível, itens, primeiro abate, sequência derrubada e níveis 6/12/18; vitória por trono no super-late (43 min) |
| Tela, não conferida | rótulos novos do montador em Decks ("Compra desde a saída", "Abre aos 12/25 min"): o usuário de conferência não tinha cartas |

## Medição (800 partidas, sem calibrar)

| | Hoje | Lote C |
|---|---|---|
| Tempo por partida | 10,5 ms | 34,9 ms |
| Replay | 23 KB | 29 KB |

Termina no late 34%, no super-late 65%, no mid perto de 0%. Mediana 43,2 min, máximo 60,8 min.

Mediana por posição:

| Posição | Nível | Last hits | Ouro ganho | Gasto | Sobra | Perdido |
|---|---|---|---|---|---|---|
| 1 | 16 | 175 | 17.571 | 12.695 | 3.182 | 786 |
| 2 | 17 | 172 | 16.724 | 11.955 | 2.816 | 792 |
| 3 | 15 | 172 | 15.602 | 12.690 | 2.803 | 737 |
| 4 | 14 | 56 | 9.927 | 7.540 | 2.284 | 456 |
| 5 | 14 | 34 | 8.816 | 6.340 | 2.081 | 380 |

15% dos heróis terminam com mais de 6 itens: o limite de espaços é do lote D.

## Riscos

- Lote de 1.000 partidas do playtester passa a levar cerca de 35 s dentro da requisição; em produção, com a chave
  ligada, pode estourar o tempo. O índice de força também fica mais lento (lote J).
- O Manual ainda descreve a economia antiga (lote I).
- Chance de vitória não recalibrada; `tools/win_chance_fit.py` não aceita partidas com a chave ligada (lote J).

## Incidentes da execução

- O módulo novo foi gravado por engano sobre `engine/dota86/economy.py` (Pontos, Fragmentos e baús). O arquivo não
  tinha alteração pendente e foi restaurado do commit; o módulo virou `match_economy.py`. A suíte da API passou depois.
- O serviço do Docker caiu no meio da primeira rodada da API; a rodada foi repetida inteira.

## Achado no playtest (não é do lote C)

Na Carreira, uma derrota na etapa ainda não vencida mostrava "Desafiar a próxima etapa" em vez de "Tentar de novo"
(o botão já levava à mesma etapa; só o rótulo estava errado). Vem de `59e1153` (2026-12-07). Corrigido em
`web/src/pages/Pve.jsx`; build e os 21 roteiros do front passaram; falta conferir na tela com uma derrota.
Vai em commit separado.

Pedido no playtest: a janela do resultado agora leva a cor do resultado inteira (verde na vitória, vermelha na
derrota), com o X dentro. Arquivos: `MatchOutcome.jsx`, `battle/BattlePlayer.jsx`, `battle/battle.css`. Build e os 21
roteiros passaram; vitória conferida na tela; derrota conferida só pela troca da classe de cor.

## Roteiro do seu playtest (uns 10 minutos)

Ambiente isolado, com banco próprio: **http://localhost:5195** (mudou: antes era 127.0.0.1), usuário `pt075`.
Subir (se estiver parado): `docker compose -p dota86-075 -f docker-compose.yml -f .atena/generated/combate-075.yml up -d`.
Parar: o mesmo comando com `stop` no lugar de `up -d`. A primeira abertura de cada tela pode demorar.

1. Entrar com `pt075` e abrir **Modo playtester**.
2. Em **Sandbox**, "Copiar bot de uma etapa" (etapa 12) e salvar. A previsão deve falar em "Na saída", "Até 25 min" e
   "Até 40 min".
3. Em **Partida de teste**, jogar esse deck contra o bot da etapa 12.
4. Na batalha, conferir: "Compras na saída"; itens aparecem ao longo da partida; "nv" sobe; há aviso de primeiro abate,
   de sequência derrubada e de nível 6.
5. No resumo, conferir Nv e LH: posições 1 a 3 com muito mais last hits que 4 e 5.
6. No **Lote**, simular 200 partidas e abrir duas.

Responder: o ritmo das compras faz sentido? Os avisos ajudam ou poluem? Algum número parece absurdo?
