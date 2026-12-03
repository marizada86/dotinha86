# BATALHA-r1 — janela da batalha com minimapa (SPEC-DOTA86-023), 2026-12-02

Liberação: "Aprovo e libero" (J1 a J4 como recomendado). Sem commit, sem publicação, motor novo desligado.

## Comandos
- `PYTHONPATH=engine python -B -m pytest tests`: 196 ok (depois da mudança em `fingerprint.py`).
- `python manage.py test game` (contêiner descartável): 360 ok, 1 pulado. A árvore inclui mudanças de outras conversas.
- `npm run test:battle`: 3 partidas, 76 confrontos; 67 s, 28 s e 92 s em 1×. `test:guide`, `cards`, `sandbox`, `trace`,
  `report`, `weekly`, `account`: ok. `vite build`: ok.
- `test:manual`: **falha** em dois textos de baú de `web/src/guide/manual.js` (algarismo escrito à mão), arquivo alterado
  por outra conversa; não mexi.

## Navegador (site isolado, banco próprio, contas de teste)
- W1: com a chave desligada, a Carreira mostra o log por fases de antes, sem janela.
- W2: Carreira e Ranked abrem a janela; saldo e contador de partidas só mudam depois de pular ou fechar.
- W3/W4: pelo `test:battle`; pausa, pular e fechar conferidos na tela. Duração real não foi cronometrada na tela.
- W5: 390×760 sem rolagem lateral, controles com 40 px; Tab preso, Esc (resultado, depois fecha), foco devolvido;
  tutorial da Missão 1 espera no fim da 1ª rodada, vai até 6/6 e a batalha segue; histórico mostra o mesmo minimapa;
  1280 e 1440 sem rolagem lateral (antes dos ajustes de celular).

## Defeitos achados e corrigidos
Anel do push na torre errada; foco perdido ao fechar (botão desabilitado durante a partida); espera do tutorial nunca
ligava (id da missão em vez do id da tarefa); mapa cortado pelo balão no celular; frase repetida no early; seed
engordando a barra de controles no celular.

## Além da spec
Botão **Pausar**; `engine/dota86/fingerprint.py` inclui `MATCH_ENGINE` quando não é `duels` (separa o cache dos bots
entre os motores; a spec dizia "sem mudança no motor"); ação "Voltar à Ranked"; o console do playtester ignora replay 2;
no celular a seed fica oculta.

## Não verificado
- Movimento reduzido: só a regra no CSS; o painel não emula a preferência.
- `tools/ui_checks.py` não foi alterado nem rodado.
- Arena com oponente humano; leitor de tela; aparelho real.
- W6 (humano): o dono ainda vai assistir.
