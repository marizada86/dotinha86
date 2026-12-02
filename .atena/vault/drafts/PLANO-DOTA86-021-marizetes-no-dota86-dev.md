---
id: PLAN-DOTA86-021
status: draft (não promovido a canon; nada executado)
date: 2026-12-02
mode: guided
papeis: Atena (coordenação e integração); a execução do lado do site é da conversa do site
origem: pergunta do dono "os Marizetes não deveriam estar funcionando no dota86-dev?"
relacionados: SPEC-DOTA86-006, PLAN-DOTA86-014, PEDIDO-para-conversa-do-site-carteira-marizetes-dota86-dev.md,
  site: PLAN-MZ-FECHAMENTO-20261201 (B-D2, B-D5), EVID-MZ2-RC6B-PROD-20261201, prompt-continuacao-20261201 (item 2)
---

# PLAN-DOTA86-021 — Marizetes no dota86-dev

## 1. Resumo

Os Marizetes estão **desligados de propósito** no dota86-dev (`DOTA86_WALLET_ENABLED=0`, aprovado no B-D3). A Central já tem
a carteira do Dota86 em produção (rc6b), também desligada. O caminho até ligar é curto, mas tem **três lacunas reais**:
nunca houve ensaio ponta a ponta entre a Central real e o cliente do Dota86; o kit B-D4 não sabe subir o `worker`; e o
Dota86 ainda não mostra o aviso da renovação semanal. Recomendo ligar **um produto primeiro** (`dota86_vip`), com checkpoint do dono.

## 2. Estado verificado

| Fato | Fonte |
|---|---|
| Central rc6b em produção desde 2026-12-01; carteira do Dota86 **desligada** (`MZ_DOTA86_WALLET_ENABLED=0`); produtos 10/27/51/96 existiam (**preços mudaram em 2026-12-02 para 5/15/30, sem o de 12 meses: PLAN-DOTA86-023**) | EVID-MZ2-RC6B-PROD-20261201; prompt de continuação |
| `GET /api/internal/dota86-wallet/v1/snapshot` → 503 `wallet_unavailable`; Ruth → 401; `weekly-reset` → 401 | sondas GET de 2026-12-02 (sem credencial) |
| Renovação semanal ligada, 1ª em **quinta 2026-12-03 00:00 BRT**, aplicada no primeiro acesso da conta | EVID-MZ2-RC6B-PROD |
| dota86-dev: carteira `0`, federação `1`, pacote `8c27f2dcb285`; **login ainda sem aceite do dono** (PC + celular) | `DEPLOY.md`, HANDOFF, prompt de continuação |
| Kit B-D4: `compose.yaml` **sem `worker`** e com `DOTA86_WALLET_ENABLED`/`BUNDLES_ENABLED` fixos em `"0"` | `B-D4-dota86-dev/compose.yaml` |
| `dota86-dev-segredos.sh` já grava um `DOTA86_WALLET_PROJECTOR_SECRET` de reserva; o valor que vale nasce no provisionamento (`/conta/dota86-carteira`, mostrado **uma vez**, arquivo `dota86-wallet.json`) | `segredos.sh`; prompt de continuação |
| Não existe evidência de B-D2 (ponta a ponta local) | `.atena/evidence` do site e do Dota86 |
| O Dota86 **não tem** as rotas do aviso semanal (`weekly-reset`); o cliente da carteira só foi testado com Central falsa | `api/game/urls.py`; SPEC-006 §2 |
| O `dota86-dev-atualizar.sh` nunca rodou na VPS (só `bash -n`) | prompt de continuação, item 5 |

Correção de registro: na primeira resposta eu disse que a Central "não tinha a rota" (sonda no caminho-base, 404). Estava
errado: a rota existe e está desligada.

## 3. Decisões que são suas

| # | Decisão | Recomendação |
|---|---|---|
| D1 | Aviso semanal: pacote próprio ou junto com a carteira? | **Junto**, num pacote só, com a Fase 2b. A Central valida o token do Dota86 assim que a carteira é **provisionada** (não precisa da flag ligada), então o aviso *poderia* ir antes; mas a 1ª renovação (quinta 12/03) é amanhã e não dá tempo de ensaiar, então um pacote só evita duas janelas. A 1ª renovação passa sem aviso, e o saldo mostrado já vem renovado |
| D5 | Token de 15 min (Fase 2b): corrigir no Dota86 ou pedir ao site token mais longo/`refresh_token`? | **No Dota86** (separar expiração de revogação): não depende da Central e mantém a falha fechada nas compras |
| D2 | Pacotes de 3 e 6 meses (o de 12 deixou de existir) | **Etapa separada**, depois de um dia de observação com `dota86_vip` só |
| D3 | Rodar o B-D2 local antes da VPS | **Sim, é obrigatório na minha recomendação.** É o único teste do cliente real contra a Central real |
| D4 | Ordem dentro da janela | pacote novo (carteira off) → provisionar → ligar Dota86 e Central → fumaça. Ver §4, fase 5 |

## 4. Plano por fase

### Fase 0 — Aceite do login (dono)
Entrar no dota86-dev com conta comum, no PC e no celular. Bloqueia a carteira (decisão do B-D5 do site). Se falhar, o
problema é de federação e esta frente para até corrigir.

### Fase 1 — Revisão de contrato (Dota86, leitura apenas) · **FEITA em 2026-12-02**
Resultado em [CONTRATO-CARTEIRA-r1](../../evidence/CONTRATO-CARTEIRA-r1.md): o protocolo bate nos dois lados (rotas, cabeçalhos,
campos, impressão digital, fila, ack, void, preços). **Um problema de comportamento** (token de 15 min derruba a sessão do jogo,
ver Fase 2b) e três observações menores. Foi leitura; o `verify-dota86-wallet` e os testes não foram rodados.

### Fase 2 — Aviso da renovação semanal (Dota86, código) · precisa de aprovação de commit
- API: `GET /api/wallet/weekly-reset` e `POST /api/wallet/weekly-reset/ack` na API do Dota86, repassando ao
  `https://marizverso.com/api/wallet/weekly-reset` com o token guardado na sessão (o navegador nunca vê o token).
  Qualquer erro = resposta vazia e o jogo segue. Respeitar o limite de 60 chamadas/min.
- Front: aviso uma vez por semana, depois do login e antes da Loja ou do Guia, com o texto do B-D0 §6; "Entendi" chama o `ack`.
- Testes com Central falsa (cobrem `pending`, `first_time`, 401, 404, 429, rede fora); `check --deploy` e `test_prod` continuam passando.
- Sem migração, variável ou dependência nova esperadas. Se aparecer uma, volta a você antes.

### Fase 2b — Token de 15 min não pode derrubar o jogo (Dota86, código) · precisa de aprovação de commit
Achado da Fase 1: com a carteira ligada, `authorize()` chama `logout` quando o token (15 min, sem refresh) venceu, e o saldo do topo
chama isso a cada carga de página. Recomendo: separar "token expirou" de "sessão revogada" (só revogação, `sub` ou
`identity_revision` diferentes deslogam); expirou → código novo `federation_token_expired`, sem `logout`; a página de Marizetes oferece
"Renovar a conta Marizverso" (refaz `federation/begin`). Saldo do topo e aviso semanal nunca deslogam. Testes: token vencido,
revogado, `identity_revision` trocado, rede fora. Alternativa que muda a Central (token mais longo ou `refresh_token`) fica com o site, se você preferir.

### Fase 3 — Kit B-D4 (conversa do site)
Pedido já redigido no [PEDIDO r2](PEDIDO-para-conversa-do-site-carteira-marizetes-dota86-dev.md): serviço `worker` no perfil
`wallet` (mesma imagem, `env_file`, redes `db` e `out`, `read_only`, `/tmp` em tmpfs), flags vindas do `.env`, script de
ligar/desligar a carteira que **substitui** o segredo de reserva pelo do provisionamento, e rollback. Esta frente não mexe no kit.

### Fase 4 — B-D2: ponta a ponta local (Dota86 + site)
Central local + Dota86 em Docker com `.env.central` (emissor `host.docker.internal`). Casos mínimos:
1. login e saldo (`GET /api/wallet`);
2. compra de `dota86_vip`: intenção → confirmação → fila → `worker` → +30 dias e 2 baús grátis por dia;
3. segunda compra soma 30 dias; saldo insuficiente volta ao orçamento;
4. idempotência (mesma chave de confirmação duas vezes) e entrega duplicada;
5. `void` antes da entrega concede nada; `void` depois da entrega é recusado;
6. intenção vencida (15 min) e impressão digital adulterada;
7. com `BUNDLES_ENABLED=1`: os três pacotes entregam 90, 180 e 360 dias;
8. aviso semanal: `pending:true` com ack, `pending:false` depois, erro = silêncio;
9. **sessão de 15 min**: logar, esperar o token vencer, recarregar e abrir "DOTA86+ e Marizetes": o jogo não pode deslogar (Fase 2b);
10. relógio: intenção aceita com os dois relógios iguais; observar o erro com ~10 s de diferença só como curiosidade.
Evidência: `EVID-DOTA86-E2E-LOCAL-<data>.md` (site) e cópia no `.atena/evidence/` do Dota86. Nota: o `docker compose build`
falha no Docker Desktop desta máquina; usar `docker build -t dota86-api api` (README).

### Fase 5 — Janela na VPS (dono, com checkpoint)
Cada passo com backup antes e rollback anotado:
1. Gerar o pacote do commit congelado (Dota86; `package_prod.py`, com o tar de arte) e rodar o `dota86-dev-atualizar.sh`
   **com a carteira ainda desligada**. É a 1ª execução real do script: acompanhar de perto.
2. Provisionar a carteira em `/conta/dota86-carteira` (admin com MFA); guardar o `dota86-wallet.json` onde só o dono lê. O segredo aparece uma vez.
3. Rodar o script de ligar do site: grava o segredo em `/opt/dota86-dev/secrets/api.env`, `DOTA86_WALLET_ENABLED=1`, sobe o
   `worker`, reinicia a API; e na Central `central-rc6b-flags.sh dota86wallet on`.
4. Fumaça com uma conta de teste: abrir "DOTA86+ e Marizetes" (saldo e orçamento), comprar `dota86_vip`, ver o selo no topo,
   conferir o ledger com `wallet-saldos-ro.sh` e os logs do `worker`.
5. **Rollback**: `DOTA86_WALLET_ENABLED=0` no `.env` e subir de novo; `central-rc6b-flags.sh dota86wallet off`; a imagem anterior fica pelo `compose.yaml.pre-<commit>`.

### Fase 6 — Observação e pacotes
Um dia com `dota86_vip` só. Conferir a 1ª renovação (quinta 12/03, saldo 100) e se alguma compra ficou pendente na fila. Aí o
site confirma os 3 produtos, e se liga `DOTA86_WALLET_BUNDLES_ENABLED=1` (nova flag, nova janela curta).

## 5. Riscos e o que fazer

| Risco | Mitigação |
|---|---|
| Segredo do projetor diferente entre API e Central | substituir o de reserva pelo do provisionamento (item 4 do pedido); a API se recusa a subir sem segredo de 43 caracteres, o que ajuda a perceber |
| O cliente do Dota86 foi escrito contra o contrato, não contra a Central real | Fases 1 e 4 antes de qualquer janela |
| 1ª execução do `atualizar.sh` na VPS | pacote com a carteira off; backup do banco antes; rollback testado em ensaio |
| Contas que entraram antes do provisionamento podem ter token sem o recurso aceito | fumaça com conta já existente e com conta nova; se falhar, pedir novo login (sem perda de dados) |
| Compra de Marizetes "real" | os saldos são de teste (renovam para 100 toda quinta); a revisão de IP (PLAN-001 §9) continua pendente. Nada é cobrado |
| Janela da VPS: reinício pendente (52 atualizações) e disco em 78% | não é desta frente; o site marca a janela de manutenção própria |

## 6. Aprovações (ADD, `add.yaml`)

| Ação | Quem aprova |
|---|---|
| Promover este plano a canon | dono |
| Commit local das Fases 1–2 | dono (`git.local_commits: explicit-approval`) |
| Gerar o pacote e levá-lo à VPS; ligar flags | dono (`publishing`), com checkpoint próprio |
| Mudanças no kit B-D4 e na Central | conversa do site |
| Dependência nova, se surgir | dono |

## 7. Próximo passo sugerido

Fase 1 feita. Rascunho de spec das **Fases 2 e 2b** escrito: [SPEC-DOTA86-018 (aprovada)](../../specs/SPEC-DOTA86-018/spec.md).
Falta você aprovar o escopo (e as decisões D-A1 a D-A4 da §9 da spec) antes de qualquer código.
Você faz a **Fase 0** (aceite do login) e cola o PEDIDO r2 na conversa do site.
