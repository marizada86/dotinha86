# Onda 2 · Publicar o Mural desligado (PLAN-DOTA86-073) · 2026-12-07

Autorização do dono: "Autorizo a onda 2". Sem commit nem push.

## Verificado no computador, commit `06da49667a8c`

- API: `makemigrations --check` sem mudanças; 694 testes, OK, 1 pulado (`DOTA86_FOUNDER_ON` vazio).
- Motor: 268 passaram. Web: 21 `npm run test:*` sem falhas e build OK.
- Ensaio em PostgreSQL 17 isolado: banco parado em `0057`, com 1 jogador, migrado para `0058` e `0059`; o jogador
  permaneceu; `moderate_posts` ficou em Admin e Moderador.
- A primeira execução da suíte falhou porque um contêiner de teste meu, de um comando parado, ocupava o banco de teste.
  Removido o contêiner, a suíte passou.

## Pacote (`.atena/generated/pacotes/`)

- `Dota86-06da49667a8c.tar` · `b7c8471674d8abfbfa7b49eb4a7138cea04c345816141f3d861e338cd00baedb`
- `Dota86-art-20261207.tar` · `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9`
- Depois do atualizador: `sobrepor-dota86-dev.sh` · `0c65d90cef248cc1407af4bcd49e6aa01ccc2ef10708e95ea3748200b2ce615f`
  (só sintaxe conferida).

## Publicação (saída colada pelo dono)

- Atualizador: `PASS dota86-dev atualizado: 3191fc42278c -> 06da49667a8c` às 20:09:28 UTC; migrações `0058` e `0059`;
  sondas públicas OK. Backup `dota86_dev-20261207T200741Z.dump` (restauração com `auth_user=1`), cópia no Drive.
- Log: `~/atena-ops/dota86-dev-atualizar-20261207T200713Z.log`.
- Sobreposições: `PASS sobreposições reaplicadas` às 20:12:49 UTC; api, `pilot-operations`, `janitor`, worker e web em
  `06da49667a8c`; Comunidade ligada, Mural desligado, demais interruptores como antes; `0058` e `0059` aplicadas.
  Log: `~/atena-ops/dota86-dev-sobrepor-20261207T201208Z.log`.
- Aceite das telas (Comunidade, Roleta, Trocas, Leilão): o dono respondeu "Sim, tudo normal" (2026-12-07). Onda 2
  encerrada. Não informado se o voto foi testado com uma segunda conta.
- Observação: `auth_user=1` indica uma só conta no dev às 20:07; o voto por uma segunda conta (aceite da onda 1) pode
  não ter sido exercitado. A confirmar com o dono.

## Não verificado

Ensaio com cópia do banco da VPS; imagens de produção rodando migrações antes da publicação.
