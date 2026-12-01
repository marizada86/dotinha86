---
id: HANDOFF-DOTA86-CONTA-CARTEIRA-20261130
plan: PLAN-DOTA86-004 r1 (aprovado em 2026-11-30)
from: frente Dota86 (d:/dev/marizverso/games/dota86)
to: conversa do site (D:/dev/marizverso.com, dona do central e da VPS)
status: READY (pedido; nada no central foi alterado pela frente Dota86)
---

# Passagem: conta Marizverso e carteira para o Dota86

O Dota86 vai entrar com a conta Marizverso e vender um produto com Marizetes, **no mesmo padrão da Ruth**
(OIDC + carteira com intenção → confirmação → fila → entrega). Esta passagem pede ao site as peças do
central. Não autoriza produção, push, merge nem cobrança real.

## 1. Cliente OIDC

| Item | Valor |
|---|---|
| Cliente | `dota86` (confidencial, `client_secret_basic`, PKCE S256, só `authorization_code`) |
| Retorno local | `http://127.0.0.1:5173/api/auth/federation/callback` (o front Vite repassa `/api` para o Django; o cookie de sessão é do `:5173`) |
| Retorno de produção | `https://dota86.marizverso.com/api/auth/federation/callback` (quando houver VPS/domínio aprovados) |
| Retorno de teste (se houver) | `https://dota86-dev.marizverso.com/api/auth/federation/callback` (ambiente de teste, só com aprovação do dono) |
| Quem pode entrar | **Qualquer conta Marizverso** (decisão do dono em 2026-11-30), inclusive no `dota86-dev`. **Não** exigir aprovação de playtester, cargo `Playtester` nem vínculo com o Discord (DEC-001 do site não se aplica a este cliente) |
| Escopos | `openid profile email wallet:read dota86:purchase` |
| Recurso (audience) | `<SITE_URL>/api/internal/dota86-wallet/v1` |
| Introspecção | cliente de recurso separado, como `RUTH_RESOURCE_CLIENT_ID` |

Mudança no central: acrescentar `dota86:purchase` em `OIDC_SCOPES` (`lib/account-auth/oidc.ts`).

## 2. Carteira do Dota86

Recomendação aprovada pelo dono do Dota86: **espelhar** `ruth-purchases.ts` / `ruth-http.ts` / `ruth-runtime.ts`
num módulo `dota86-*`, sem mexer no código da Ruth. Generalizar quando houver um 3º app.

| Item | Valor |
|---|---|
| Rota | `/api/internal/dota86-wallet/v1` com os mesmos caminhos da Ruth: `GET /snapshot`, `POST /purchases`, `GET /purchases/<id>` (token delegado); `POST /intents`, `POST /projections/lease`, `POST /projections/<eventId>/ack`, `POST /purchases/<id>/void`, `POST /purchases/<id>/void-ack` (credencial de serviço) |
| Credencial de serviço | cabeçalho `Dota86-Projector <segredo de 43 caracteres>`, serviço `dota86-projector` |
| Escopo exigido | leitura `wallet:read`; compra `dota86:purchase` |
| Produto | `dota86_vip`: **10 Marizetes**, entrega 30 dias de assinatura DOTA86+ (o Dota86 soma ao período restante) |
| Intenção | `{intentId, subject, product, quantity, fingerprint, expiresAt}`; `quantity` = 1; validade até 15 min; resposta `{intentId, price, currency, expiresAt}` |
| Impressão digital | sha256 do JSON compacto `[intentId, subject, product, quantity]` |
| Ack / void-ack | corpo `{purchaseId, quantity, fingerprint}` |
| Evento da fila | `{eventId, purchaseId, intentId, subject, product, quantity, fingerprint, action: apply|void}` |
| Ledger premium | origem nova `dota86_vip` (migração no `CHECK` de `platform_premium_ledger.source`, hoje em `drizzle/0009_platform_wallet.sql`) |
| Idempotência e concorrência | iguais às da Ruth (`store.once`, sem transação durante HTTP, `void` só antes de `delivered`) |

Diferença em relação à Ruth: o produto **pode ser comprado várias vezes** (cada compra soma 30 dias). Não há
"versão esperada" de direito; a fila entrega cada compra uma vez (por `purchaseId`).

## 3. Regras de produto (Dota86)

- Marizetes **nunca** compram Pontos, Fragmentos, cartas, raridade ou vantagem de combate (PLAN-DOTA86-003 §4.4).
- Decisão do dono do Dota86 (2026-11-30): a revisão de IP fica para depois; os Marizetes vêm de **doações**. As compras do Dota86 seguem as regras da carteira central como a Ruth. Pedido: um liga/desliga `DOTA86_WALLET_ENABLED` no central.

## 4. O que a frente Dota86 entrega do lado dela

Adaptador OIDC e cliente de carteira copiados da Ruth (Authlib 1.9.1, cryptography 50.0.2, requests 2.34.2,
aprovadas), worker de entrega, DOTA86+ com `subscriber_until`, testes com provedor e carteira falsos. Integração
ponta a ponta contra o central **local** quando o site entregar §1–§2.

## 5. Perguntas para o site

1. O emissor local é `http://127.0.0.1:<porta>/api/account-auth`? A API do Dota86 roda em Docker e não alcança o
   `127.0.0.1` do Windows. Proposta para o laboratório local: o central local com `SITE_URL=http://host.docker.internal:<porta>`
   (o Docker Desktop põe esse nome no arquivo hosts do Windows, então o navegador também o resolve). O adaptador do
   Dota86 aceita `http` só para `127.0.0.1` e `host.docker.internal`, e só com DEBUG.
2. Preferem que o Dota86 use a mesma credencial de introspecção da Ruth ou uma própria (recomendado: própria)?

## 6. Claim de playtester (PLAN-DOTA86-011, decisão do dono em 2026-11-30)

O **acesso** continua aberto a qualquer conta Marizverso (§1). Separado disso, o Dota86 tem um **modo playtester**
(sandbox de decks, partidas casuais e console de eventos), e a permissão vem da **conta playtester do Marizverso**
(a aprovação de playtester do DEC-001 do site).

| Item | Pedido |
|---|---|
| Claim | `marizverso_playtester` (booleano), `true` só para contas com a aprovação de playtester vigente |
| Onde | no **userinfo** e na **resposta da introspecção** do cliente `dota86` (o Dota86 reconfere por introspecção a cada 5 min enquanto usa o modo) |
| Escopo | sem escopo novo (vai junto com `profile`), salvo se o site preferir um escopo próprio (ex.: `marizverso:roles`) |
| Revogação | tirar a aprovação deve refletir no claim da próxima introspecção (e, se o site usar, mudar o `identity_revision`) |
| Ausente | o Dota86 trata claim ausente como `false` (falha fechada) |

## 7. Pacotes do DOTA86+ (PLAN-DOTA86-014, aprovado pelo dono em 2026-12-01)

Pedido ao site: cadastrar **três produtos novos** na carteira do Dota86, com o mesmo fluxo do `dota86_vip`
(intenção → confirmação → fila → entrega; `quantity` = 1; podem ser comprados várias vezes).

| Produto | Preço | Entrega (o Dota86 soma ao período restante) |
|---|---|---|
| `dota86_vip` (já pedido) | 10 Marizetes | 30 dias |
| `dota86_vip_3m` | **27 Marizetes** | 90 dias |
| `dota86_vip_6m` | **51 Marizetes** | 180 dias |
| `dota86_vip_12m` | **96 Marizetes** | 360 dias |

- Ledger premium: as origens novas (ou a mesma `dota86_vip` com o produto no detalhe, como o site preferir).
- Sem renovação automática e sem reembolso: o `void` continua só para falha técnica antes da entrega.
- O Dota86 já aceita entregar os quatro produtos. Ele só **oferece** os pacotes com `DOTA86_WALLET_BUNDLES_ENABLED=1`,
  que a frente Dota86 liga quando o site confirmar que os produtos existem no central (local e produção).
- O preço que vale é o do central (resposta da intenção). Se o site mudar algum preço, avisar a frente Dota86 para
  alinhar o `economy.MARIZETE_PRODUCTS`, que é o preço mostrado antes do orçamento.
