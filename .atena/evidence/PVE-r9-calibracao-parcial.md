# B-008c2 · calibração parcial (2026-12-03; nada gravado nos bots)

Duas buscas (nível 1–20, itens completos 0–6, iniciais 0/2/4; 3 sementes; 300 partidas por candidato). Scripts e
resultados no scratchpad da sessão (temporários).

- **Etapas 1–10:** `pve_sim.py --calibrate` chegou aos alvos (≤ 1 p.p.).
- **11–24:** cada etapa tem bot no alvo; em sequência com poder crescente, 11–24 ficam a ≤ 3 p.p.
- **Etapa 25:** com poder ≥ 2% acima da 24, o melhor é 27% (alvo 50%). Falta buscar bots mais fracos para 21–24.
- **Conflito nos alvos aprovados:** 10 e 11 usam a mesma referência (Comum nv1) e o alvo sobe de 45% para 70%; o bot da
  11 precisa ser mais fraco que o da 10. Resultado: mediana de poder da Qualificatória Regional 940, abaixo da Aberta
  (1122) → **P1 falha**. O erro é da tabela proposta pelo assistente.
- **Teste de alternativa (11–15 = 45/40/35/30/25):** todas exatas, poder 1024 → 1190; mediana 1115, ainda 7 abaixo da
  Aberta (a ajustar na escolha conjunta, não conferido).
