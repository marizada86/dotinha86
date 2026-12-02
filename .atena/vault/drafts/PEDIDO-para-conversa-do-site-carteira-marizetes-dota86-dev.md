---
id: PEDIDO-SITE-CARTEIRA-MARIZETES-DOTA86-DEV
status: DRAFT r2 (o dono cola o texto da §0 na conversa do site; nada aqui altera o repositório do site nem a VPS)
date: 2026-12-02
from: frente Dota86 (D:/dev/marizverso/games/dota86)
to: conversa do site (D:/dev/marizverso.com, dona da Central e da VPS)
contexto: PLANO-DOTA86-021-marizetes-no-dota86-dev.md (mesma pasta); EVID-MZ2-RC6B-PROD-20261201 e prompt-continuacao-20261201 do site
---
# Pedido ao site: ligar a carteira de Marizetes no dota86-dev

> **r2 corrige o r1.** O r1 dizia que a Central não tinha a rota da carteira (eu sondei só o caminho-base, que dá 404).
> Na verdade a rc6b está em produção desde 2026-12-01 com a carteira do Dota86 **desligada**: `GET /snapshot` responde
> `503 {"code":"wallet_unavailable"}` e `GET /api/wallet/weekly-reset` responde `401`. O que falta é provisionar, ensaiar e ligar.

## 0. Texto para colar na conversa do site

> Atena, a frente Dota86 quer ligar os Marizetes no dota86-dev e alinhou o plano com o que vocês já têm (rc6b em produção,
> carteira do Dota86 desligada, item 2 do prompt de continuação). Pedimos, em ordem, **sem ligar nada antes do ensaio**:
> 1. **Revisão de contrato: feita pela frente Dota86 (leitura).** `api/game/wallet.py` × `dota86-wallet-lab.mjs`: o protocolo bate,
>    sem diferença bloqueante. Relatório: `D:\dev\marizverso\games\dota86\.atena\evidence\CONTRATO-CARTEIRA-r1.md`. Não rodamos o
>    `verify-dota86-wallet`; se vocês rodarem, melhor. Uma pergunta que sobrou para vocês: o token do Dota86 vale 15 min
>    (`accessTokenTtl:900`) e o cliente não tem `refresh_token`. Vamos tratar a expiração do nosso lado; se preferirem dar token
>    mais longo ou refresh, avisem.
> 2. **B-D2 (ponta a ponta local)**, que ainda não tem evidência: Central local + Dota86 do pacote em Docker, com login,
>    compra fictícia dos 4 produtos, idempotência, `void` antes da entrega e o `worker`. A frente Dota86 roda o lado dela.
> 3. **Kit B-D4**: o `compose.yaml` não tem o `worker` (`reconcile_wallet`, perfil `wallet`) e fixa `DOTA86_WALLET_ENABLED` e
>    `DOTA86_WALLET_BUNDLES_ENABLED` em `"0"` no texto. Precisa do perfil `wallet`, das flags vindas do `.env`
>    (`${...:-0}`, como a arte) e do script de ligar/desligar a carteira com rollback.
> 4. **Segredo do projetor**: o `dota86-dev-segredos.sh` já grava um `DOTA86_WALLET_PROJECTOR_SECRET` de reserva. Pelo
>    desenho de vocês, o valor que vale nasce no provisionamento (`/conta/dota86-carteira`, mostrado uma vez). O script de
>    ligar tem de **substituir** o de reserva por esse, senão a API e a Central ficam com segredos diferentes.
> 5. **Aviso semanal**: a primeira renovação é quinta 2026-12-03. O Dota86 ainda não mostra o aviso; a frente Dota86 implementa
>    (rotas na API do Dota86 que repassam o token guardado na sessão) e entrega num pacote novo, junto com a carteira.
> 6. **Janela**: só depois do aceite do login no dota86-dev (B-D5) e com checkpoint do dono. Primeiro um produto
>    (`dota86_vip`), com `DOTA86_WALLET_BUNDLES_ENABLED=0`; os pacotes de 3, 6 e 12 meses numa etapa seguinte.
> Não precisamos de nada novo na Central além do provisionamento e do liga/desliga que vocês já têm. Não alterem o segredo do
> cliente OIDC nem a federação que já funciona.

## 1. Fatos verificados em 2026-12-02 (só GET, sem credencial)

| Sonda | Resultado | Leitura |
|---|---|---|
| `GET https://marizverso.com/api/internal/dota86-wallet/v1/snapshot` | 503 `wallet_unavailable` | rota existe; carteira desligada (`MZ_DOTA86_WALLET_ENABLED=0`) |
| `GET https://marizverso.com/api/internal/ruth-wallet/v1/snapshot` | 401 | comparação: a da Ruth está ligada |
| `GET https://marizverso.com/api/wallet/weekly-reset` | 401 `unauthenticated` | rota ligada; renovação a partir de 2026-12-03 |
| `GET https://dota86-dev.marizverso.com/api/health` | 200 | dota86-dev no ar |
| `compose.yaml` do kit B-D4 | sem `worker`; flags da carteira fixas em `"0"` | precisa de ajuste (item 3) |
| Evidência de B-D2 (E2E local) | não existe | item 2 |

## 2. Contrato do lado do Dota86 (para a revisão do item 1)

- Chamadas de serviço: `Authorization: Dota86-Projector <segredo de 43 caracteres [A-Za-z0-9_-]>`; com token delegado:
  `Authorization: Bearer <token>` (`api/game/wallet.py:67`). Caminhos aceitos pelo cliente: `/snapshot`, `/intents`,
  `/purchases`, `/purchases/<uuid>`, `/purchases/<uuid>/void`, `/purchases/<uuid>/void-ack`, `/projections/lease`,
  `/projections/<uuid>/ack`; corpo até 8 KB; sem proxy, sem redirecionamento, timeout 3 s + 5 s.
- Produtos e preços: `dota86_vip` 10, `dota86_vip_3m` 27, `dota86_vip_6m` 51, `dota86_vip_12m` 96 (a Central vale; avisar se mudar).
- Intenção: `{intentId, subject, product, quantity, fingerprint, expiresAt}`, validade até 15 min; impressão digital =
  sha256 do JSON compacto `[intentId, subject, product, quantity]`; evento da fila `{eventId, purchaseId, intentId, subject, product, quantity, fingerprint, action: apply|void}`.
- Detalhe completo: `.atena/specs/SPEC-DOTA86-006/handoff-para-conversa-do-site.md` (§2, §7).

## 3. O que este pedido não autoriza

Produção, push, merge, cobrança real, ligar flag, mexer em segredo, mexer no código da Ruth. Compras só com Marizetes de
teste. Nada da Central nem do kit foi alterado pela frente Dota86.
