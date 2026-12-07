# Onda 5 · Publicar L1 e L2 desligados (PLAN-DOTA86-073) · 2026-12-07

Autorização do dono: "Autorizo a onda 5". Commit `b48c38990184` (L1 `238223d`, L2 `19eb8fe`). Sem push.

## Verificado no computador

- API: `makemigrations --check` sem mudanças; 718 testes, OK, 1 pulado (código igual ao do commit).
- Motor, num clone limpo do commit: 269 passaram. Web: build e `npm run test:*` sem falhas antes do commit; o pacote
  construiu as duas imagens.
- Desde `6eec5db`: sem migração nova, sem mudança em Dockerfiles, compose, deploy ou dependências.
- Revisão do diff: com a Loja VIP desligada, as telas ficam como antes (todas as mudanças dependem dela ou de
  `DOTA86_WHEEL_DIAMONDS`).

## Pacote (`.atena/generated/pacotes/`, gerado de clone limpo)

- `Dota86-b48c38990184.tar` · `85778df8fb141c4c449b8697150c6a5fbec1328b90347e31aa902240b6390794`
- `Dota86-art-20261207.tar` · `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9` (o mesmo de antes)
- `sobrepor-dota86-dev.sh` · `b6bb1c61c2fd215c80c4699eea8b77852d3e527763de003dc35c935aa2e5c112` (sem mudança)

## Publicação

Executada pelo dono; saída colada por ele.

- `PASS dota86-dev atualizado: 6eec5dbf14ed -> b48c38990184` às 23:52:07 UTC; sem migrações; sondas OK.
  Backup `dota86_dev-20261207T235011Z.dump` (restauração com `auth_user=6`), cópia no Drive.
- `PASS sobreposições reaplicadas` às 23:53:02 UTC: api, `pilot-operations`, `janitor`, worker e web nessa versão;
  Comunidade, Mural, Mercado, Roleta, Fundador e carteira ligados; migrações até `0059`.
- Logs: `dota86-dev-atualizar-20261207T234938Z.log`, `dota86-dev-sobrepor-20261207T235220Z.log`.
- Voltar atrás: imagens `6eec5dbf14ed`.

Leitura depois da publicação (saída colada pelo dono): `VIP_SHOP_ENABLED`, `VIP_SHOP_SANDBOX`, `DIAMOND_SOURCE`,
`WHEEL_DIAMONDS` e `MISSIONS_CYCLE_START` ausentes; `mensal_pendente 0`, nenhum lançamento de Diamantes, nenhuma compra na
Loja VIP.

## Aceite das telas

Aprovado pelo dono em 2026-12-07: "Sim, tudo como antes".

## Primeira tentativa (23:45 UTC), recusada sem mudar nada

O primeiro pacote (`ed206567…`) foi gerado por engano com `--no-art`; o atualizador parou na conferência ("o MANIFEST não
declara DOTA86_ART=official"), com `6eec5dbf14ed` no ar. Pacote refeito com a arte: o MANIFEST difere do de
`6eec5dbf14ed` só em commit, nome e data (fora os hashes), e o pacote de arte é idêntico.
