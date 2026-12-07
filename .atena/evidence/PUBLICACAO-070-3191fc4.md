# Publicação no dota86-dev: `643e3e05579d` → `3191fc42278c` (2026-12-07)

Executada pelo dono no terminal da VPS; esta evidência vem da saída que ele enviou. Sem o Mural (PLAN-071).

- Backup antes da migração, com cópia externa: `dota86_dev-20261207T190420Z.dump` (970448 bytes, 16 usuários).
- Migrações até `0057_community`; `check --deploy` sem problemas; `DEBUG=False`.
- `PASS dota86-dev atualizado` às 19:06:27 UTC (16:06 de Brasília). Log: `~/atena-ops/dota86-dev-atualizar-20261207T190316Z.log`.
- API, web, worker da carteira, `pilot-operations` e `janitor` (novo) com `3191fc42278c`. Home, `/api/health`, Central, Ruth e arte oficial passaram nas sondas.
- Sobreposição nova instalada (sha256 conferido); a anterior ficou em `compose.pilot-dev.yml.pre-3191fc42278c`.
- Consulta na API: Roleta ligada, Mercado ligado para todos, carteira ligada.

## Aceite

Dono conferiu as telas com a própria conta em 2026-12-07 ("Sim, tudo confere").

## Não verificado

Primeiro ciclo do `pilot-operations`, estabilidade do `janitor` (a leitura foi segundos após subir; log vazio), compra na carteira.

## Observações

- Os itens quebrados ganharam 24 h a partir da migração: a faxina apaga os não consertados por volta de 16:05 de 2026-12-08 (Brasília).
- Calibração da Carreira adiada pelo dono. Sem reset de contas. Sem `git push`.
