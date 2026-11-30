# SPEC-DOTA86-006 — M1.5: conta Marizverso e DOTA86+ com Marizetes

Status: **IMPLEMENTADA do lado do Dota86** (2026-11-30); integração com o central **aguarda a conversa do site**
([passagem](handoff-para-conversa-do-site.md)). Derivada de [PLAN-DOTA86-004](../../vault/canon/PLAN-DOTA86-004-conta-marizetes.md).

## 1. O que foi feito (padrão da Ruth)

| Peça | Dota86 | Base na Ruth |
|---|---|---|
| Login OIDC | `api/game/federation.py`: Authorization Code + PKCE S256, origem fixa (`PinnedSession`), metadados checados (emissor, RS256, endpoints na mesma origem), token cifrado (Fernet) em `FederatedSession` presa à sessão de banco, introspecção antes de operações com Marizetes (`active`, `client_id`, audiência, escopos, `identity_revision`), revogação no logout | `runtime_federation.py` |
| Diferença | Sem fluxo de vínculo com conta local (o Dota86 não tem senha própria): o 1º login cria o usuário `mz_<hex>` ligado ao `(issuer, sub)` e o jogador com os baús iniciais. O e-mail nunca é chave de vínculo | — |
| Carteira | `api/game/wallet.py`: `CentralWallet` (rota fixa `/api/internal/dota86-wallet/v1`, mesma origem do emissor, HTTPS fora do local, resposta limitada, sem proxy nem redirecionamento), intenção com impressão digital e validade de 15 min, confirmação com chave de idempotência, entrega só pela fila (`project` idempotente por `eventId`, recusa adulteração, void cerca apply tardio), `reconcile` | `wallet_client.py`, `wallet_purchases.py` |
| Worker | `python manage.py reconcile_wallet --every 5` (serviço `worker`, perfil `central` do Compose) | reconciliação da Ruth |
| Produto | `DOTA86+ (30 dias)`, 10 Marizetes (`economy.MARIZETE_PRODUCTS`; o preço que vale é o do central); soma 30 dias a `Player.subscriber_until`; assinante = 2 baús grátis por dia | — |
| Rotas | `GET /api/auth/mode`, `POST /api/auth/federation/begin`, `GET /api/auth/federation/callback`, `POST /api/auth/logout` (revoga), `GET /api/wallet`, `POST /api/wallet/intents {product}`, `GET|POST /api/wallet/intents/<id>` (status / confirmar `{key}`) | — |
| Front | Tela de entrada "Entrar com a conta Marizverso" (login de desenvolvimento só com DEBUG); página "DOTA86+ e Marizetes" (saldo, orçamento, confirmação, acompanhamento da entrega, histórico); selo DOTA86+ no topo | — |
| Configuração | Tudo desligado por padrão; variáveis `DOTA86_*` em `.env.central` (fora do git; exemplo em `.env.central.example`). Sem segredo no repositório | `settings.py` da Ruth |
| Dependências | Authlib 1.9.1, cryptography 50.0.2, requests 2.34.2 (aprovadas; mesmas versões da Ruth) | — |
| Migração | 0005: `Player.subscriber_until`, `FederatedIdentity`, `FederatedSession`, `WalletIntent`, `WalletDelivery` | — |

## 2. Testes

59 testes da API (20 novos em `api/game/test_account.py`, com provedor OIDC e central falsos) e 64 do motor passam.
Cobrem: 1º login cria usuário e reaproveita o vínculo; e-mail não é chave; token cifrado; e-mail não verificado ou `sub`
divergente recusados; introspecção recusa token inativo, de outro cliente, sem audiência, sem escopo, expirado ou com
revisão inválida; revogação e mudança de revisão derrubam a sessão; HTTP recusado fora do local; callback cria o jogador;
orçamento registrado e reaproveitado; compra entrega 30 dias e dobra o baú grátis; segunda compra soma; saldo insuficiente
volta ao orçamento; entrega idempotente e recusa adulteração; void nunca concede e cerca apply tardio; assinatura expira;
rota da carteira fixa, mesma origem, HTTPS e segredo de 43 caracteres; tudo desligado por padrão.

Ponta a ponta local, com tudo desligado: login de desenvolvimento funciona; `begin` e `intents` falham fechado (503).

## 3. Pendências

- **Central** (conversa do site): cliente OIDC `dota86`, escopo `dota86:purchase`, carteira do Dota86, origem nova no
  ledger, liga/desliga. Perguntas 1–2 da passagem (emissor local via `host.docker.internal`; credencial de introspecção).
- **Integração local ponta a ponta** contra o central local, depois que o site entregar.
- **Compras só com Marizetes de teste** até a revisão de IP (PLAN-001 §9).
- O `docker compose build` falha no Docker Desktop desta máquina (erro do "bake"); a imagem foi gerada com
  `docker build -t dota86-api api`. Ver README.
