---
id: CONTRATO-CARTEIRA-r1
plan: PLAN-DOTA86-021 (rascunho), fase 1
date: 2026-12-02
tipo: revisão de leitura (nada executado, nada alterado)
---

# Revisão de contrato: cliente da carteira do Dota86 × carteira do Dota86 na Central (rc6b)

**Método.** Li `api/game/wallet.py`, `federation.py`, `views.py` (wallet), `models.py` (WalletIntent) e `web/src/Marizete.jsx` do Dota86 e,
na Central (`D:/dev/marizverso.com/workspace/marizverso-2.0/repo-2.0/apps/central`): `domain/dota86-wallet-lab.mjs`,
`domain/account-lab.mjs` (provisionamento e introspecção), `site.mjs` (roteamento). **Não rodei** código, testes nem o
`verify-dota86-wallet.mjs`; é leitura. O ensaio de verdade continua sendo o B-D2.

## Veredito

**O protocolo da carteira bate nos dois lados; não achei diferença que bloqueie.** Achei **um problema de comportamento**
(sessão de 15 min) que pode ser o que mais incomoda quem liga a carteira, e três observações menores.

## 1. O que confere (ponto a ponto)

| Ponto | Dota86 | Central | Conclusão |
|---|---|---|---|
| Rota-base | `/api/internal/dota86-wallet/v1` (`wallet.py:29`) | `DOTA86_WALLET_PATH` idêntico; 404 se houver query | igual |
| Credencial de serviço | `Authorization: Dota86-Projector <43 chars>` (`:67`) | exige o prefixo `Dota86-Projector ` e `^[A-Za-z0-9_-]{43}$`; compara sha256 em tempo constante | igual |
| Segredo gerado | exige 43 chars | `randomBytes(32).toString('base64url')` = 43 chars; entregue uma vez em `dota86-wallet.json` com a chave `DOTA86_WALLET_PROJECTOR_SECRET` | compatível |
| Token delegado | `Authorization: Bearer <token>` | `/snapshot` e `/purchases` exigem Bearer; GET `wallet:read`, POST `dota86:purchase` | igual |
| Registro da intenção | `{intentId, subject, product, quantity, fingerprint, expiresAt}` | `strict` com exatamente esses 6 campos | igual |
| Impressão digital | sha256 de `json.dumps([pk, subject, product, quantity], ensure_ascii=False, separators=(",",":"))` | `sha(JSON.stringify([id,subject,product,quantity]))` | igual (JSON compacto, sem escape de não-ASCII nos dois) |
| UUIDs | `uuid4` (modelo) e `crypto.randomUUID()` na chave (front) | regex v1–v8, variante 8–b, minúscula | compatível |
| Resposta da intenção | lê `price` inteiro > 0 | `{intentId, price, currency, expiresAt}` | igual |
| Compra | corpo `{intentId, key}` | `strict(['intentId','key'])`; 202 `pending_delivery`, 200 se já entregue | igual; Dota86 aceita 200/201/202 |
| Resposta da compra | `purchaseId`, `intentId`, `state` ∈ {pending_delivery, delivered, void_pending, compensated}, `receipt` objeto, `snapshot.accountId == subject` | devolve exatamente isso | igual |
| Snapshot | `W.snapshot(...).get("snapshot")` | `{snapshot:{accountId, revision, currency, balance, receipts}}` | igual |
| Fila (lease) | POST `{}`; evento com exatamente 8 campos (`EVENT_FIELDS`) | `strict(input, [])`; `event()` devolve os 8 campos; `action` apply/void | igual |
| Ack | `{purchaseId, quantity, fingerprint}` em `/projections/<eventId>/ack` | `strict` nos 3 campos; confere com a compra | igual |
| Void | `void-ack` com o mesmo corpo de 3 campos | `voidAck` exige estado `void_pending`; compensa com lançamento `refund` | igual |
| Corrida apply × void | `project` idempotente por `eventId`; devolve o estado anterior | "apply já gravado antes do void vence; nunca estorna" | consistente |
| Preços/produtos | `MARIZETE_PRODUCTS` 10/27/51/96 | `PRICES` 10/27/51/96 | igual; os 4 já existem na Central |
| Corpo máximo | 8192 B | 8192 B | igual |
| Introspecção no login | `active`, `client_id`, `aud ∋ resource`, escopos, `sub`, `identity_revision` int, `exp` | provedor devolve esses campos; a Central usa o mesmo conjunto de checagens | igual |
| Quem valida o token na Central | — | cliente de introspecção **próprio da Central**, criado no provisionamento da carteira; não é variável do Dota86 | confirma que o Dota86 não precisa de credencial extra |

## 2. Problema encontrado: o token vale 15 minutos e acabar derruba a sessão do jogo

**Fatos.**
- O recurso da carteira do Dota86 é criado com `accessTokenTtl: 900` (`account-lab.mjs:325`); o cliente só tem `authorization_code`, sem `refresh_token` nem `offline_access`.
- O Dota86 guarda só o `access_token` (`federation.py:216`) e, antes de qualquer operação com Marizetes, chama `authorize()`, que introspecta; com o token vencido `check_proof` falha e o `except` chama `logout(request)` (`federation.py:246-248`).
- O saldo no topo (`MarizeteBalance`, `Marizete.jsx:16`) chama `GET /api/wallet` ao montar e quando `me` muda; com a carteira ligada isso chama `W.snapshot` → `authorize()`.

**Consequência (inferida da leitura, não reproduzida).** Com `DOTA86_WALLET_ENABLED=1`, quem entrou há mais de 15 minutos e recarrega
a página, ou abre "DOTA86+ e Marizetes", é **deslogado do jogo inteiro** pela chamada do saldo; na tela volta o login. Hoje, com a carteira
desligada, isso não acontece (a rota responde sem tocar no token). O mesmo vale para o aviso semanal se usar `authorize()`.

**Gravidade.** Não bloqueia dinheiro nem segurança (falha fechada), mas é a primeira coisa que o dono sentiria ao ligar. Merece correção antes da janela.

**Opções (a decidir; só do lado do Dota86, sem mudar a Central):**
1. **Recomendada.** Separar "token expirou" de "sessão revogada": expirou/rede fora → a operação de Marizetes falha com um código novo (ex.:
   `federation_token_expired`) **sem** `logout`; só revogação, `sub` ou `identity_revision` diferentes derrubam a sessão. O saldo do topo e o aviso
   semanal nunca deslogam. A página "DOTA86+ e Marizetes" mostra "Renovar a conta Marizverso" e refaz `federation/begin` (a sessão da Central costuma estar viva, então é um salto rápido).
2. Pedir ao site um token mais longo ou `refresh_token` (muda a Central e o cliente `dota86`; mais seguro, mais caro e depende do site).
3. Não fazer nada e documentar: conviver com "sair e entrar" (a mensagem `federation_session_revoked` já existe no front).

## 3. Observações menores (sem ação obrigatória)

- **Códigos de erro colapsam.** O Dota86 só reconhece 9 códigos (`SAFE_CODES`). Os demais da Central (`intent_conflict`, `invalid_subject`,
  `invalid_product`, `receipt_conflict`, `rate_limited`, `invalid*`) viram `wallet_unavailable` (mantendo o status 401/403/404/409/429). Só afeta a
  mensagem exibida. Se quiserem mensagem melhor para `invalid_subject` (conta sem e-mail verificado ou inativa) e `rate_limited`, entra no pacote.
- **Tolerância de relógio.** A Central só aceita `expiresAt` até `agora + 15 min + 5 s`. Relógio do Dota86 adiantado mais de ~5 s em relação
  à Central → intenção recusada (400, aparece como indisponível). Os dois estão na mesma VPS; vale conferir NTP na fumaça.
- **Uma compra por vez por conta.** A Central responde `purchase_pending` (409) enquanto há entrega em andamento; o Dota86 já trata (`SAFE_CODES`).

## 4. Efeito no plano (PLAN-DOTA86-021)

- O **aviso semanal não depende** da flag da carteira nas duas pontas: a Central valida o token do Dota86 assim que a carteira está
  **provisionada** (comentário em `account-lab.mjs:341-343`), mesmo com `MZ_DOTA86_WALLET_ENABLED=0`. Dá para entregá-lo antes de ligar os Marizetes.
- Entra uma **Fase 2b**: tratar a expiração do token sem deslogar (opção 1 acima), antes de ligar a carteira.
- O ensaio B-D2 deve incluir "esperar 15 min e recarregar" como caso.
