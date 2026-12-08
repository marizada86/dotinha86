# PLAN-DOTA86-075 · Lote B (quatro fases) · evidência (2026-12-08)

Spec: `.atena/specs/SPEC-DOTA86-075/spec-lote-b.md`. Liberação: "Libera o lote B". Commit local pedido pelo dono depois do relatório; sem push. Playtest do dono: "playtest aprovado" (2026-12-08).

## O que mudou (só com `COMBAT_V2` ligada)

- Early 0–12 min (4 rodadas das 3 rotas), mid 12–25, late 25–40, super-late 40+.
- Super-late: 90% de lutas 5x5 e 10% de 4x4, 2,2 min entre confrontos, volta dos mortos 25% mais demorada.
- Super-late usa poder, tática, pro, itens e estimativa de vitória de late; não tem loja.
- Telas (relógio, resultado, histórico, resumo, console, lote) mostram "Super-late".
- Métricas: a chave `superlate` só aparece com a chave ligada ou se houver partida terminada nele.
- Números do Manual: fim do early e rodadas seguem a chave.

Escolhas de implementação que o plano não fixava: pesos 90/10 das lutas e o intervalo de 2,2 min no super-late;
intervalo do late mantido em 2,2 min (média de 6,3 confrontos; o plano diz "cerca de 6").

## Verificação

| Item | Resultado |
|---|---|
| Motor (`pytest tests`) | 298 testes; 297 na rodada completa e o 8º das fases repassado após corrigir o próprio teste |
| API (`manage.py test game`) | 732: 730 OK, 1 pulado, 1 erro por tempo esgotado (30 s) em `MarketConcurrencyTests`, com a máquina carregada; repetido sozinho: OK |
| Front (`npm run test:*`, 21 roteiros) | todos passaram; `test:battle` ganhou 2 replays de quatro fases |
| Chave desligada | 400 partidas por lutas (replay, log, barra), números do Manual, bots, montador e previsão idênticos ao commit anterior |
| Tela, chave ligada | histórico, resultado, relógio e lista de confrontos mostram Super-late; replay antigo de três fases abre |
| Ambiente de playtest | no ar; lote de 50 respondeu 39 no super-late, 10 no late, 1 no mid |

## Medição (1.500 partidas entre times montados, sem calibrar)

| | Termina no mid | no late | no super-late | Mediana | Máximo |
|---|---|---|---|---|---|
| Antes (três fases) | 1,0% | 99,0% | não existe | 42,9 min | 64,9 min |
| Quatro fases | 0,7% | 32,0% | 67,3% | 43,2 min | 60,8 min |

Igual ao previsto na §2 do plano (67% e 43 min). D9: aceitar e medir de novo depois das barracas.
Confrontos médios por partida: 12 no early, 8 no mid, 6,3 no late, 1,9 no super-late.

## Fora deste lote

- Super creeps no trono e onda +50% no super-late: lote E (barracas).
- Ouro no late e no super-late, XP e last hits: lote C.
- Placar por fase, Manual, Guia (textos "Early, Mid, Late") e nota de atualização: lote I.
- Estimativa de vitória não foi recalibrada (lote J). `tools/win_chance_fit.py` ainda não aceita partidas com a chave
  ligada.
- Métricas: ao ligar a chave em produção, o site passa a receber a chave nova `superlate`; avisar antes.

## Roteiro do seu playtest (uns 10 minutos)

Ambiente isolado, com banco próprio: http://127.0.0.1:5195, usuário `pt075` (playtester).
Subir (se estiver parado): `docker compose -p dota86-075 -f docker-compose.yml -f .atena/generated/combate-075.yml up -d`.
Parar: o mesmo comando com `stop` no lugar de `up -d`. A primeira abertura de cada tela pode demorar.

1. Entrar com `pt075` e abrir **Modo playtester**.
2. Em **Sandbox**, usar "Copiar bot de uma etapa" (etapa 12) e salvar o deck.
3. Em **Partida de teste**, escolher esse deck contra o bot da etapa 12 e jogar.
4. Na batalha, conferir: o relógio passa por Early (até 9 min, 4 rodadas), Mid (12), Late (25) e, se chegar, Super-late (40+).
5. No fim, abrir "Todos os confrontos": no super-late quase tudo é 5x5.
6. No **Lote**, simular 200 partidas: "Fase final" deve mostrar Super-late como o mais comum.
7. Abrir uma partida do lote que terminou no Late e outra no Super-late.

Responder: o ritmo das quatro fases faz sentido? A duração da animação incomoda? Algum texto confunde?
