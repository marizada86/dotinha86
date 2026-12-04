# PLAN-MZ-PENDENCIAS-20261203 · B-003 (Discord), 2026-12-03

Aprovação do dono no chat: "Aprovo o B-003". **Janela na VPS pendente (dono).**

Conferido neste PC: `SHA256SUMS.rc6f` com 6 OK; hash do tar igual ao fixado no script; `bash -n` nos 3 scripts; sem CR.
Por fora, antes da janela: home 200, `/discord/dotinha` 404, carteira do Dota86 401 (ligada); convite
`KVhjJG6KPN` aponta para o servidor `1577995172740988938` (Dotinha86), sem expiração.

Roteiro: `D:/dev/marizverso.com/.atena/vault/drafts/RUNBOOK-JANELA-DISCORD-DOTINHA-20261203.md`.
Depois da janela: teste de ponta a ponta, `Manage Roles` no lugar de Administrator, link em `discord/messages/regras.md`.

## 1ª tentativa (23:29 UTC): parou na etapa 0, nada mudou
`FAIL compose: não achei exatamente um volume em /app/data`. O compose real usa lista em linha
(`volumes: ["central_data:/app/data"]`), formato não coberto. `rc6f-compose.py` corrigido (hash novo `d931aced693383247ee1c345dde35c65d7ffc355f7c20e117d816891a125efa9`).
Testado com o trecho real num compose de exemplo: aplicar, reverter idêntico, recusar reaplicação, formato antigo e
`docker compose config` (segredo montado somente leitura). Os segredos já foram gravados na VPS (`PASS`), sem aviso de
Administrator no bot.

## Publicado pelo dono (23:32 a 23:34 UTC, log colado na conversa)
**PASS rc6f em produção.** Verificadores na imagem (146, 10, 37, 44, 72, 67), ensaio e sondas públicas OK; backup
`central-20261203T233339Z.tar` com Drive; 10 contas preservadas; 0 vínculos; carteira do Dota86 como antes (401);
`mz-keep-central-rc6e` criado. **Pendente:** teste de ponta a ponta (5 passos) e link em `discord/messages/regras.md`.
Próximo pacote da Central parte de `release/rc6f`; chaves por `central-rc6f-flags.sh`.

## Testes adiados pelo dono (2026-12-03)
"deixe esses testes para depois pois acabaram minhas contas, vou pedir para os playtesters quando acabar tudo".
B-003 segue **sem aceite**: os 5 passos, o e-mail de confirmação, o `pending` real e o link nas regras ficam para a
rodada com os playtesters, ao fim dos lotes.
