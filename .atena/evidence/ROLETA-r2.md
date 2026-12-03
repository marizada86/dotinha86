# Roleta — B-002 e B-003 (SPEC-DOTA86-047 r3), 2026-12-03

**Feito, sem commit:** API (`GET /api/wheel`, `POST /api/wheel/spin`), migração `0034`, troca do pool pelo admin,
interruptor `DOTA86_WHEEL_ON` (desligado), página `#/roleta` no grupo Loja com marca de giros, seção no Manual e linha no
`DEPLOY.md`.

**Conferido:** motor 217 testes; API 428 testes (1 pulado), com Fundador e Roleta desligados no ambiente; os 12
`test:*` da web; `vite build`. No navegador local, com a Roleta ligada: menu, roda em 1440, 390 e 360 px sem rolagem
lateral, um giro real, resultado de 2 baús simulado na tela (abertura e Pular), tabela de chances e Manual em 360 px.

**Não conferido:** envelope da carta da semana e ganho do Dotinha+ na tela (só nos testes da API); movimento reduzido no
navegador; efeito na economia (D7). O Pular da abertura foi visto antes da SPEC-048, que muda esse botão.

**Diferente da spec:** sem tarefa nova no Guia nem "?" na página (há o botão "Como funciona" para o Manual); a nota de
patch não entrou em `data/patch_notes.json`, porque anunciaria algo desligado; as fatias da roda têm tamanho igual e a
chance real fica na tabela.

**Rascunho da nota de patch (B-004):** "Roleta: 5 giros grátis a cada 8 horas, com Fragmentos, baús, pacotes temáticos,
carta do pool da semana e, para quem fechou o Amador, um mês de Dotinha+. As chances de cada prêmio ficam na página."

**Próximo:** B-004 (medir, avisar, ligar e publicar), por decisão do dono.
