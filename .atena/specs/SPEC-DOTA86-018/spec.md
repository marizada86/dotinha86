---
id: SPEC-DOTA86-018
status: APROVADA em 2026-12-02 pelo dono (escopo e D-A1 a D-A3 como recomendado; D-A4 segue fora); em implementação, sem commit
date: 2026-12-02
origem: PLAN-DOTA86-021, fases 2 e 2b (PLANO-DOTA86-021-marizetes-no-dota86-dev.md)
evidencia-base: .atena/evidence/CONTRATO-CARTEIRA-r1.md
contrato-externo: site, handoff-site-para-dota86-B-D0.md §6 (aviso da renovação semanal)
---

# SPEC-DOTA86-018: sessão que sobrevive ao token de 15 min + aviso da renovação semanal

## 1. Por quê

1. **Token de 15 min.** A Central emite token de acesso de 900 s, sem `refresh_token`. Hoje, depois disso, qualquer operação com Marizetes
   chama `logout` (`federation.py:246-248`), e o saldo do topo roda a cada carga de página e a cada `refresh()` (`Marizete.jsx:16`, `main.jsx:247,278`).
   Com a carteira ligada isso derruba o jogador do jogo. (Inferido da leitura; o ensaio B-D2 confirma.)
2. **Aviso semanal.** Enquanto o Marizverso está em testes, toda quinta 00:00 (Brasília) o saldo de toda conta volta a 100. A Central faz isso;
   o Dota86 deve **mostrar um aviso** uma vez por semana. Contrato no B-D0 §6. Hoje o Dota86 não tem a rota nem a tela.

As duas partes mexem no mesmo ponto (token guardado na sessão) e entram no mesmo pacote.

## 2. Escopo

**Dentro:** `federation.authorize`, `token_for`; novo cliente do aviso; duas rotas novas na API; mensagem e botão de renovar; diálogo do aviso; testes.
**Fora:**
- Qualquer mudança na Central (token mais longo, `refresh_token`): decisão do site, só se você preferir esse caminho.
- Migração, variável de ambiente nova, dependência nova (o `requests` já existe; a URL do aviso sai da origem do emissor).
- Mudar preços, produtos, flags da carteira ou o kit do site.
- **Modo playtester** (observação, ver §8): não é alterado aqui.

## 3. Parte A: token vencido não derruba a sessão (fase 2b)

### 3.1 Comportamento de `authorize(request)` (usado pela carteira)

| Situação | Hoje | Depois |
|---|---|---|
| Sem sessão federada, usuário diferente, conta inativa, emissor diferente | `logout` + `federation_session_revoked` | igual |
| `expires_at <= agora` (token vencido), sessão por outro lado íntegra | `logout` + `federation_session_revoked` | **sem `logout`**, `federation_token_expired` (401); sem chamar a Central |
| Introspecção responde `active:false`, outro cliente, sem audiência ou escopo, com o token ainda no prazo | `logout` | igual (`federation_session_revoked`) |
| `sub` ou `identity_revision` diferentes do guardado | `logout` | igual |
| Rede, HTTP não 2xx ou JSON inválido na introspecção | `logout` | **sem `logout`**, `federation_unavailable` (503); a operação falha fechada |

Regras:
- `token_for` passa a distinguir "vencido" dos demais casos: só levanta `federation_token_expired` quando a linha existe, o usuário e o emissor batem e `expires_at` já passou. Os outros casos continuam `federation_session_required`.
- `playtest.check` e `sign_out` seguem como estão (ambos capturam qualquer exceção); os testes atuais devem continuar verdes sem alteração.
- `wallet.delegated` repassa os dois códigos novos; `wallet_view` continua devolvendo `snapshot_error` em vez de erro, agora **sem** ter terminado a sessão.
- Compras (`prepare`, `confirm`, `status`) com token vencido devolvem 401 com o código novo; nenhum dinheiro se move. O caminho `pending` do `confirm` (resultado desconhecido, status ≥ 500) não muda.
- Nenhum chamador trata 401 como "saiu da sessão" além do `refresh()` do `me` (`main.jsx:199`); conferir isso nos testes de front.

### 3.2 Front

- `api.js` (`ERROR_TEXT`): `federation_token_expired`: "A conexão com a conta Marizverso venceu (dura 15 minutos). Renove para usar Marizetes."
- `MarizeteBalance`: com `snapshot_error === "federation_token_expired"` mostra "—" e o título "Renove a conta Marizverso"; o link continua levando à página de Marizetes. Não chama mais nada.
- Página "DOTA86+ e Marizetes": no lugar do erro cru, botão **"Renovar conta Marizverso"**: `api("auth/federation/begin", {})` e `window.location.assign(authorization_url)`. A volta é `#/?conta=conectada` (já existe) e atualiza o token.
- Compra interrompida pelo vencimento: a mensagem explica e o mesmo botão aparece; o orçamento (15 min) pode ter vencido junto: "Peça outro" já existe.
- Opcional (D-A3): voltar direto a `#/marizetes` depois de renovar (lista fixa de destinos aceitos, guardada na intenção do `begin`).

## 4. Parte B: aviso da renovação semanal (fase 2)

### 4.1 Contrato com a Central (B-D0 §6)

| Item | Valor |
|---|---|
| Consulta | `GET <origem do emissor>/api/wallet/weekly-reset`, `Authorization: Bearer <token do jogador>`; resposta `{enabled, pending, week, next_reset_at, amount, balance, previous_balance, first_time, starts_week?}` |
| Visto | `POST <origem>/api/wallet/weekly-reset/ack`, JSON `{"week": "<week da consulta>"}` → `{"ok": true}` |
| Erros | 401, 404, 429: **sem aviso, o jogo segue**. Limite: 60 chamadas/min por conta |
| Quem valida | a Central, com o cliente de introspecção dela; exige a carteira do Dota86 **provisionada** (não exige a flag ligada) |

### 4.2 Backend

- Módulo novo `api/game/weekly.py` (ou função em `wallet.py`; decidir na implementação): transporte próprio, fixo nos dois caminhos acima, **mesma origem do emissor**, HTTPS fora do local, sem proxy do ambiente, sem redirecionamento, timeout 3+5 s, corpo da resposta limitado (64 KB), sem retentativa. Não reaproveita `CentralWallet.call`, que só aceita caminhos da carteira.
- Token: `token_for` (sem introspecção local e **sem `logout` em nenhum caso**). Vencido ou ausente = sem aviso.
- Saneamento da resposta: `pending` e `enabled` booleanos; com `pending=true`, `week` no formato `AAAA-MM-DD`, `next_reset_at` ISO válido, `amount` e `balance` inteiros 0..1.000.000, `first_time` booleano; qualquer coisa fora disso vira `{"pending": false}`. Só esses campos vão ao navegador. O token nunca vai ao navegador.
- Rotas (exigem login, como as demais): `GET /api/wallet/weekly-reset` → `{pending:false}` ou o aviso saneado; `POST /api/wallet/weekly-reset/ack` com `{week}` (formato validado antes de qualquer chamada) → `{ok:true|false}`. **Nunca respondem erro 4xx/5xx por falha da Central**: devolvem `{pending:false}` / `{ok:false}`.
- Só roda para conta federada com a federação ligada. Conta de desenvolvimento e federação desligada → `{pending:false}` sem chamada externa.
- Independe de `DOTA86_WALLET_ENABLED` (decisão da Central: o provisionamento basta).
- Sem log de token, sem log do corpo da resposta; falhas contam como métrica genérica, se houver.

### 4.3 Front

- Componente `WeeklyNotice`, montado no shell (`main.jsx`) quando `state === "ready"` e o modo é conta Marizverso (`auth/mode.central`). Chama o `GET` uma vez por carga de página; não repete enquanto o diálogo está aberto.
- Diálogo acessível (`role="dialog"`, `aria-modal`, foco no botão, Esc fecha **sem** marcar como visto; só **"Entendi"** chama o `ack`). Funciona a 1440 e 390 px. Não abre enquanto o Guia/tour está aberto; abre depois.
- Texto (B-D0 §6): "**Seu saldo foi renovado: você tem {balance} Marizetes.** Enquanto o Marizverso estiver em testes, os saldos voltam para {amount} toda quinta-feira. O que você já comprou continua na sua conta. Próxima renovação: qui, DD/MM." Com `first_time`: "Você começa com {balance} Marizetes para testar." DD/MM de `next_reset_at` em `America/Sao_Paulo`.
- Depois do "Entendi" chama `refresh()` para o saldo do topo acompanhar. Com a carteira desligada o saldo do topo continua "—" e o aviso ainda aparece (é o saldo da Central).

## 5. Testes

**API (Django, `DEBUG=0` também):**
- A: token vencido → `authorize` levanta `federation_token_expired`, sessão **continua** autenticada; `wallet_view` devolve `snapshot_error` e a próxima chamada ao `me` ainda responde 200; revogada, `sub` diferente, `identity_revision` diferente, audiência/escopo errados → `logout` (os dois testes atuais continuam); rede fora e JSON inválido → 503 sem `logout`; `prepare`/`confirm`/`status` com token vencido não tocam a carteira e não mudam nada no banco; `playtest.check` sem mudança.
- B: com `FakeCentral`: `pending:true` saneado; `first_time`; `pending:false`; `enabled:false`; 401/404/429/timeout/não JSON/corpo grande/campo fora do formato → `{pending:false}` e sessão intacta; `ack` com corpo exato, semana inválida recusada **antes** de chamar a Central; conta de dev e federação desligada sem chamada externa; origem diferente ou redirecionamento recusados; resposta nunca contém token; funciona com `WALLET_ENABLED=0`.
- `python manage.py check --deploy` e `test_prod.py` continuam passando.

**Front:** `npm run test:*` existentes verdes; script novo para o texto e a data em Brasília (inclui virada de ano e `first_time`); `ui_checks`/shots a 1440 e 390 px do diálogo e do botão "Renovar".

**Ensaio (B-D2, com o site):** esperar 15 min e recarregar; abrir "DOTA86+ e Marizetes"; confirmar que o jogo não desloga, que "Renovar" volta logado e que o aviso aparece uma vez e some com "Entendi".

## 6. Critérios de aceite

1. Com a carteira ligada, nenhuma carga de página ou clique no saldo termina a sessão do jogo por token vencido ou Central fora.
2. Compras com token vencido falham sem mover Marizetes, e o jogador chega ao botão "Renovar".
3. Revogação e troca de identidade continuam derrubando a sessão.
4. O aviso aparece no máximo uma vez por semana por conta, só com "Entendi" marcado como visto, e nunca impede nem atrasa o jogo.
5. Nenhuma migração, variável, dependência nova; motor e API completos verdes; evidência gravada em `.atena/evidence/`.

## 7. Arquivos previstos

`api/game/federation.py` · `api/game/wallet.py` · `api/game/weekly.py` (novo) · `api/game/views.py` · `api/game/urls.py` · `api/game/test_account.py` e `test_weekly.py` (novo) ·
`web/src/api.js` · `web/src/Marizete.jsx` · `web/src/pages/Marizetes.jsx` · `web/src/WeeklyNotice.jsx` (novo) · `web/src/main.jsx` · `web/scripts/check_weekly.mjs` (novo) · `.atena/HANDOFF.md` · `DEPLOY.md` (nota: sem variável nova).

## 8. Observação fora do escopo: modo playtester

`playtest.check` reconfere o claim a cada 5 min usando o mesmo token. Passados 15 min do login o token vence, a reintrospecção falha e o código grava `playtester = False`
(`playtest.py:53-57`). Se isso procede, **o modo playtester some 15 a 20 min depois de cada login** no dota86-dev, mesmo com federação ligada hoje. Não verifiquei no ar (exige conta
playtester). **O dono disse (2026-12-02) que nunca viu o modo sumir**, mas o aceite do login no dota86-dev (B-D5) ainda não foi feito, então isso
não refuta a leitura: provavelmente o modo nunca foi usado por mais de 15 min logado lá. O caso entra no ensaio B-D2 (esperar 15–20 min com conta playtester). Fora desta spec porque a regra é fechada de propósito (permissão); vale **você me dizer se já viu o modo sumir**. Soluções: o mesmo "Renovar" no aviso do
modo, ou token mais longo na Central.

## 9. Decisões para você

| # | Decisão | Recomendação |
|---|---|---|
| D-A1 | Central fora do ar: a operação falha fechada e a sessão **continua** (hoje derruba a sessão) | aceitar: é o que evita deslogar por instabilidade; nenhuma compra passa |
| D-A2 | "Esc" no aviso conta como visto? | não; só "Entendi" (como o contrato) |
| D-A3 | Voltar a `#/marizetes` depois de "Renovar" | incluir (pequeno; lista fixa de destinos) |
| D-A4 | Modo playtester com token vencido (§8) | fora desta spec; decidir depois da sua resposta |

## 10. Aprovações (ADD)

Promover esta spec a `.atena/specs/SPEC-DOTA86-018/` e implementar: **dono**. Commit local: **dono** (`git.local_commits`). Pacote e janela: **dono**, com checkpoint. A Central não é tocada.
