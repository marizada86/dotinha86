# MOTOR-r1 — Motor da roleta (SPEC-DOTA86-049), 2026-12-03

Aprovação do dono: "Sim, aprovo o plano" (uma vez para os três lotes). Commit, pacote e publicação não autorizados.

## Entregue
- B-001: baús ganhos na Roleta respeitam "Pular abertura".
- B-002: Melhoria `wheel_multi` (50 giros, 250 Fragmentos) e `POST /api/wheel/spin-all`, sem migração.
- B-003: "Girar todas", resumo, Manual e nota de patch 2026-12-03.7.

## Testes automáticos (2026-12-03)
- Motor: 217 passed. Web: 12 `test:*` OK; build do Vite OK. API: 432 testes OK (1 pulado).

## Navegador (ambiente isolado, Roleta ligada só durante o teste)
- Sem a Melhoria: "Girar todas" com cadeado e "libere na Oficina › Bancada".
- Com a Melhoria: acionado por Enter; 5 giros reais gastos, resumo "18 Fragmentos" com os 5 prêmios.
- Resumo de cartas (13): abre direto, foco em Continuar, Esc fecha. Resposta **simulada no navegador** (cartas reais
  da conta de teste), porque o sorteio não deu baú.
- Giro avulso com baú (resposta simulada): sem "Pular abertura", cadeado; com ela, pula.
- 375, 390 e 1440 px sem rolagem horizontal.

## Não verificado
- 360 px exatos (conferido em 375).
- Movimento reduzido no navegador (o painel não emula); só pelo código: o "Girar todas" abre direto no resumo.
- Baú real sorteado pela Roleta na tela (os testes da API cobrem a entrega).
