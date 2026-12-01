# PLAN-DOTA86-004 — Conta Marizverso e compras com Marizetes

Status: **APROVADO r1** (2026-11-30: Q1–Q6 aprovadas pelo dono conforme as recomendações: "Todas as recomendações aprovadas").
Pedido (2026-11-30): "vamos fazer no mesmo padrão das outras aplicações do site, login com a conta do marizverso e compra de produtos com marizetes".
Base: PLAN-DOTA86-001 §6 (DOTA86+) e §9 (revisão de IP antes de cobrar), PLAN-DOTA86-003 §4.4 (Marizetes nunca compram Pontos nem Fragmentos), SPEC-DOTA86-004 (pendência da conta central).

## 1. O padrão das outras aplicações (referência: Ruth)

Lido em `D:/dev/marizverso.com` em 2026-11-30.

| Peça | Como a Ruth faz | Onde |
|---|---|---|
| Login | **OIDC** (Authorization Code + PKCE S256) contra o central, que é o provedor (Better Auth `oauthProvider`, RS256, token de 15 min, registro dinâmico de cliente **desligado**). Escopos `openid profile email wallet:read ruth:purchase`. O token vai cifrado (Fernet) numa sessão de servidor; cada operação protegida faz **introspecção** no central (revogação, `identity_revision`). 1º login cria o usuário local ligado ao `sub` | `apps/ruth/backend/ruth_api/runtime_federation.py`, `federation_models.py`; `lib/account-auth/oidc.ts` |
| Carteira | API interna do central `/api/internal/ruth-wallet/v1`: saldo (`/snapshot`, token delegado) e compra | `lib/platform-economy/ruth-http.ts`, `ruth-purchases.ts` |
| Compra | 1) o app registra uma **intenção** com credencial de serviço (`Ruth-Projector`), com produto, preço, validade de 15 min e impressão digital; 2) o jogador **confirma** com o token delegado e uma chave de idempotência; o central debita no ledger premium; 3) o central põe o evento numa **fila (outbox)**; o app **busca a fila, entrega o direito na transação local e confirma** (`ack`). Falha na entrega vira estorno técnico (`void`/`void-ack`). Nunca há transação de banco aberta durante HTTP | `apps/ruth/backend/ruth_api/wallet_client.py`, `wallet_purchases.py`, `wallet_views.py` |
| Preço | Definido **no central** (Ruth: campanha 20, assento 5 Marizetes) | `ruth-purchases.ts` |
| Processo | A frente do app escreve uma **passagem para a conversa do site**, dona do central e da VPS; nada vai a produção sem ela | `.atena/specs/SPEC-RUTH-FINAL-20261130/handoff-*-para-conversa-do-site.md` |
| Marizetes hoje | Fase de testes: toda conta recebe **100 Marizetes de crédito de teste**; sem pagamento real | `DEC-ECON-CREDITO-TESTE-20261129-r1` (canon do site) |

Observação: a carteira do central é **específica da Ruth** (rota, tabelas `platform_ruth_*`, escopo `ruth:purchase`, credencial `ruth-projector`, origem do ledger). O Dota86 precisa de uma peça equivalente no central.

## 2. Proposta para o Dota86

### 2.1 Login (M1.5a)
- Copiar o adaptador da Ruth para `api/game/federation.py`: mesmo fluxo OIDC com PKCE, origem fixa, sessão de servidor com token cifrado, introspecção a cada ação que mexe em Marizetes, revogação no logout.
- Primeiro login cria o usuário e o `Player` (com os baús iniciais), ligado ao `sub` da conta. Se já houver usuário com o mesmo e-mail, pede vínculo explícito (como a Ruth).
- Rotas: `GET /api/auth/federation/begin`, `GET /api/auth/federation/callback`, `POST /api/auth/logout`. O login de desenvolvimento continua **só com DEBUG**.
- Front: tela de entrada com "Entrar com a conta Marizverso"; nome da conta no topo.

### 2.2 Produtos com Marizetes (M1.5b)
| Produto | Preço | O que entrega | Por quê |
|---|---|---|---|
| **DOTA86+ (30 dias)** | **10 Marizetes** (PLAN-001 §6) | Assinante por 30 dias, somando ao que restar: 2 baús grátis por dia em vez de 1 (já validado: E3, assinante ≤ 20% mais rápido) | Já existe no jogo (`Player.subscriber`); vira `subscriber_until` |
| Cosméticos (molduras, fundos de carta) | a definir | Só visual | **Fica para depois**: não há cosméticos no jogo ainda |
| Passe de temporada premium | a definir | Trilha cosmética | M4 (temporadas) |

Regras mantidas: Marizetes **nunca** compram Pontos, Fragmentos, cartas, raridade ou vantagem de combate (PLAN-003 §4.4).

Fluxo no Dota86 (igual à Ruth): `POST /api/wallet/intents {product}` → orçamento com preço e validade → `POST /api/wallet/intents/<id>/confirm {key}` → o worker busca a fila do central e **entrega** (estende `subscriber_until`) → `ack`. Saldo em `GET /api/wallet`. Um serviço `worker` no Compose roda a reconciliação a cada poucos segundos; a confirmação também dispara uma reconciliação imediata.

### 2.3 O que o central precisa (passagem para a conversa do site)
1. Registrar o cliente OIDC `dota86` (URIs de retorno local e `https://dota86.marizverso.com/...`).
2. Escopo novo `dota86:purchase`.
3. Carteira do Dota86: rota `/api/internal/dota86-wallet/v1` espelhando a da Ruth (intenções, compras, fila, ack, estorno), produto `dota86_plus` a 10 Marizetes, credencial de serviço `dota86-projector`, origem nova no ledger premium.
4. Recomendação: **espelhar** o módulo da Ruth em vez de generalizá-lo agora (não mexe no código da Ruth, que acabou de ir para produção); generalizar quando houver um 3º app.

## 3. Portões (gates)

> **Decisão do dono em 2026-11-30:** a propriedade intelectual (nomes reais de heróis, itens e pros) fica como está e será resolvida depois. Os Marizetes vêm de **doações** (apoio ao Marizverso). As compras com Marizetes não ficam restritas aos Marizetes de teste.

A linha "Revisão de IP antes de cobrar" abaixo foi substituída por essa decisão.

> **Decisão do dono em 2026-11-30 (acesso):** **todas as contas Marizverso** podem entrar e testar o Dota86, inclusive num
> eventual `dota86-dev.marizverso.com`. Sem lista de playtesters aprovados, cargo ou vínculo com o Discord. O Dota86 só
> exige o que já exige: conta do central com e-mail verificado.


| Gate | Por quê | Recomendação |
|---|---|---|
| Dependências novas no Dota86: **Authlib 1.9.1, cryptography 50.0.2, requests 2.34.2** (as mesmas da Ruth) | `add.yaml`: dependências exigem aprovação | Aprovar |
| Mudanças no central | Outro repositório, outra conversa e outro dono da VPS | Escrever a passagem; o site implementa |
| **Revisão de IP antes de cobrar** (PLAN-001 §9: nomes reais de heróis, itens e pros) | Vender com Marizetes é monetizar | Liberar compras **só enquanto os Marizetes forem crédito de teste**; fazer a revisão antes de qualquer Marizete comprado com dinheiro real ou do beta aberto |
| Roadmap | Antecipa parte do M4 (assinatura) | Aceitar: só o DOTA86+; temporadas e passe continuam no M4 |
| Ambiente local | A API roda em Docker e o adaptador da Ruth só aceita `http://127.0.0.1` em modo local | Testar contra o central local com uma rede do Compose (configuração explícita, sem afrouxar a validação em produção) |

## 4. Etapas recomendadas

| Etapa | Entrega | Depende de |
|---|---|---|
| **M1.5a Login** | Adaptador OIDC, modelos, rotas, tela de entrada, testes com um provedor OIDC falso | Dependências aprovadas |
| **M1.5b Marizetes** | Intenção, confirmação, worker de entrega, DOTA86+, tela de carteira e loja premium, testes com carteira falsa | M1.5a |
| Passagem para o site | Cliente OIDC, escopo, carteira do Dota86 | Aprovação deste plano |
| Integração local | Dota86 contra o central local, ponta a ponta | Site entregar a carteira |
| **M1.4 Playtest** | Com contas reais do Marizverso | Integração local |

## 5. Decisões (aprovadas em 2026-11-30)

Q1 sim (padrão da Ruth) · Q2 DOTA86+ 30 dias por 10 Marizetes · Q3 Authlib 1.9.1, cryptography 50.0.2 e requests 2.34.2 aprovadas · Q4 passagem para a conversa do site · Q5 compras só com Marizetes de teste até a revisão de IP (**substituída em 2026-11-30**: IP depois; Marizetes vêm de doações) · Q6 login e Marizetes antes do playtest M1.4.

Perguntas originais:

- **Q1**: Aprovar o padrão da Ruth para login (OIDC) e compras (intenção → confirmação → fila → entrega)?
- **Q2**: Primeiro produto: DOTA86+ 30 dias por 10 Marizetes (cosméticos e passe depois)?
- **Q3**: Aprovar as dependências Authlib, cryptography e requests (versões da Ruth)?
- **Q4**: Pedir ao site, por passagem, o cliente OIDC, o escopo e uma carteira do Dota86 espelhada na da Ruth?
- **Q5**: Compras só com Marizetes de teste até a revisão de IP?
- **Q6**: Fazer o login e os Marizetes **antes** do playtest M1.4, para o playtest já usar contas reais?
