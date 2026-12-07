# PATROCINIO-064-B002 — API do Patrocínio

PLAN-DOTA86-064 r2, lote B-002, liberado pelo dono em 2026-12-06. **Local, sem commit, sem publicação, interruptor desligado por padrão.**

## Entrega

- `api/game/sponsorship.py` (novo): `state`, `claim`, `summary`, interruptor. Lê só cartas de time e pro (cada cópia conta, anunciadas em Trocas/Leilão também), trava a conta (`S._locked`),
  grava o estado e paga **só Pontos** por `S._move` com a ação `sponsorship`. Repetir o `request_id` devolve o mesmo resgate (como a Roleta); conta `playtester` não resgata.
- `api/game/sponsorship_views.py` (novo): `GET /api/sponsorship` e `POST /api/sponsorship/claim` (`{"request_id"}`); desligado, 404.
- Modelo `SponsorshipState` (conta, janela do último resgate, taxa, resto) e migração **`0054_sponsorship`**, que depende da `0053_durability_ranges` (as `0047`–`0053` estão só locais, sem commit: se outra frente criar outra `0054`, renumerar).
- Interruptor `DOTA86_SPONSORSHIP_ON` em `settings.py`, `docker-compose.yml` (vazio) e `docker-compose.prod.yml` (`0`).
- Arquivos compartilhados tocados, só com acréscimos: `models.py`, `urls.py`, `settings.py`, `docker-compose.yml`, `docker-compose.prod.yml`.
- `api/game/test_sponsorship.py` (novo): 20 testes.

## Verificação (PostgreSQL 17 do Compose, `DOTA86_FOUNDER_ON=` vazio)

- `python manage.py test game.test_sponsorship`: 20 OK.
- `python manage.py makemigrations --check --dry-run`: sem mudanças (a migração escrita à mão bate com o modelo).
- `python manage.py test game`: 593 testes, **3 falhas herdadas, nenhuma do Patrocínio**: `PveGateTests.test_pve_needs_first_deck_and_locks_show_steps` (erro anterior, HANDOFF),
  `CombatShopTests.test_repair` (20 ≠ 12) e `ForgeTests.test_forged_copies_cannot_fuse_or_dismantle_but_can_burn` (3 ≠ 2), das faixas antigas de durabilidade (pendência do PLAN-063, HANDOFF).
- Cobertos: desligado = 404 e nada gravado; só time e pro contam e cópias somam; o estado não grava; próxima janela; login obrigatório; playtester recusado; primeiro resgate paga 1 janela só em Pontos
  (Ledger com `fragments_delta = 0`); mesma chave não paga duas vezes; segundo resgate na mesma janela recusado; só uma janela guardada; chave inválida; conta sem time/pro gasta a janela e paga 0;
  comprar antes do resgate não rende (e a tela já mostra a taxa que vale); trocar a carta de dono antes do resgate reduz o pago; carta anunciada ainda rende; 20 dias de resgates sem perda por arredondamento;
  rota POST com repetição.

## Limites (ditos com franqueza)

- **Corrida real de dois resgates simultâneos não foi exercitada com threads**: a garantia vem da linha da conta travada (`select_for_update`, igual à Roleta); o teste cobre a sequência (segundo resgate recebe "Nenhuma janela"), não duas conexões ao mesmo tempo.
- O `summary` (para `/api/me` e o botão do Início) existe, mas **ainda não foi ligado ao `/api/me`**: é do B-003, junto das telas.
- Ensaio no navegador e no dev: não feitos (nada na interface ainda; publicação e interruptor no dev pedem autorização própria).

## Próximo

B-003 (Início com "Resgatar", painel, selo "+x/dia" na carta, Manual, tarefa do Guia, nota de patch), com aprovação.
