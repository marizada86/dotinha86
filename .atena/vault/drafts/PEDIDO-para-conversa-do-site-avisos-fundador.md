---
id: PEDIDO-DOTA86-avisos-fundador
status: DRAFT (o dono entrega à conversa do site; nada foi mudado no repositório dela)
base: SPEC-DOTA86-041
---

# Para a conversa do site: mostrar no painel admin os "Informar pagamento" do Dota86

## O que o jogo expõe
`GET https://dota86-dev.marizverso.com/api/internal/founder/v1`, só com `Authorization: Bearer <token>`.

```json
{"ok": true, "schema": "founder-claims/v1", "env": "dev", "generated_at": "2026-12-03T18:00:00+00:00", "total": 1,
 "claims": [{"player": 12, "nick": "fulano", "reported_at": "2026-12-03T17:55:00+00:00", "playtester": true}]}
```

- Pendentes, do mais antigo ao mais novo; no máximo 200 linhas (`total` conta todos).
- Erros: `503 disabled` (sem token no jogo), `401 unauthorized`. Só GET, `no-store`.
- `playtester: true` = **não liberar** (o jogo avisa que playtester não recebe o pacote).
- Um aviso **não prova pagamento**: conferir no extrato.

## O que pedimos
1. Tela no painel admin (admin com MFA) que consulta a rota na hora e lista nick, data e o selo "playtester, não liberar".
2. Token no servidor do site, nunca no navegador. É **outro** token, diferente do `METRICS_TOKEN_DOTA86`.
3. Não gravar o nick no banco do site; não pôr token nem nick em URL ou log.
4. Sem ação de escrita. Ao lado de cada linha, mostrar o comando para copiar:
   `manage.py grant_founder <nick>` (libera) ou `manage.py grant_founder <nick> --dismiss` (tira da lista).
   O nick vem do jogador: escapar na tela e no comando.

## No lado do jogo, para ligar
Pacote com a migração `0030` e `DOTA86_FOUNDER_TOKEN` (≥ 32 bytes) no `env_file`; conferir se o compose do site repassa a
variável e as `DOTA86_FOUNDER_*`.

---

# Pedido 2: doar qualquer valor por Pix e receber Marizetes (já feito, não refazer)

Implementado em 2026-12-03 na Central, branch `feat/deposito-pix` do repositório do site, desligado, no commit local `cc3bc7d2`.
Registro: `SPEC-DEPOSITO-PIX-20261203` (emenda de valor livre). Nada a fazer a partir deste arquivo.
