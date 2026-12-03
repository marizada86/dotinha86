# Pacote `e34d465871b0` (2026-12-03)

Substitui o `6e91f2339bb4`, que o log mostrou já estar no ar. Acrescenta o Motor da roleta e o conserto do Pular. Migração nova: `0034`, aditiva. A Roleta só aparece com `DOTA86_WHEEL_ON=1`
no serviço `api`; o kit do site ainda precisa passar a variável. **Publicado no dev em 2026-12-03** (log colado pelo dono).

- `Dota86-e34d465871b0.tar` · `121ea65dea61c7731a35df71fce1c96a9369b8d4709d1002eadd50b0a365ca87`
- `Dota86-art-20261203.tar` · `0d07ca333c574a354e91ac93a98fe86efd396ccd635f2db552fb5d8f3a5b3578` (refeito)
- Testes antes do commit: motor 217, API 432 (1 pulado), 12 checagens web; [MOTOR-r1](MOTOR-r1.md).
- Sem ensaio de atualização `0033` → `0034` sobre a versão no ar. O script do site faz backup antes de migrar.

## Publicação
- `PASS dota86-dev atualizado: 6e91f2339bb4 -> e34d465871b0` (23:51:30). Log: `/home/samanta-admin/atena-ops/dota86-dev-atualizar-20261203T234939Z.log`.
- Backup restaurado e conferido antes: `dota86_dev-20261203T234951Z.dump`. "No migrations to apply" (a `0034` já estava aplicada).
- Sondas públicas OK; api, web e worker na imagem nova.
- O log não mostra se `DOTA86_WHEEL_ON` está ligada. Conferência no uso: o dono relatou tudo certo (2026-12-03).

Voltar: imagens `6e91f2339bb4`.
