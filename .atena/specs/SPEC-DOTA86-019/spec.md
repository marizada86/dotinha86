---
id: SPEC-DOTA86-019
title: MMR na Ranked (PLAN-DOTA86-025 M5)
status: DRAFT
date: 2026-12-02
fontes: PLAN-DOTA86-025 §13.2, §13.3 e §13.9 (aprovado); pesquisa R5a (drafts/research/mmr); SPEC-DOTA86-008
---

# 1. Objetivo
Trocar o placar atual (Elo decimal, início 1000, K 32) por um **MMR inteiro** com calibração, medalhas e estrelas
inspiradas no Dota 2. Nada foi implementado.

Já aprovado: "trancada" no menu enquanto bloqueada e MMR quando liberada (Q9); quem já jogou calibra de novo e mantém V/D
(Q10). Premiação em Pontos não muda.

**Q12 revista (dono, 2026-12-02, depois da MMR-r1 e da MMR-r2):** não há mais lista com escolha. O oponente é **sorteado**
e, sem oponente do mesmo nível, **a busca é cancelada** (ver §2).

Os números abaixo **não são oficiais da Valve** (ver R5a): são proposta a confirmar no simulador.

# 2. Regras
- **Buscar partida:** o jogador escolhe o deck e aperta buscar; não escolhe o adversário (`strength.draw_opponent`).
- **Mesmo nível:** defesa com índice de força a até **8,0** e MMR a até **500** do desafiante (faixa a confirmar na MMR-r3);
  entre as que servem, sorteia uma das 6 de MMR mais próximo. Ficam fora a própria, playtester, inativas há 14 dias e quem
  já foi enfrentado 3 vezes no dia (tirado **antes** do sorteio).
- **Sem pessoa do mesmo nível (dono, 2026-12-02: "deixe os bots da ranked por enquanto"):** o jogador enfrenta o bot do
  circuito de força mais próxima. **Vitória contra bot vale +10 de MMR** (dono, 2026-12-02); **derrota: −10** (dono, 2026-12-02). Passo fixo, sem
  dobro na calibração e sem contar como uma das 10 partidas dela. Gasto e recompensa seguem os de hoje.
- **O que conta:** partida da Ranked, contra pessoa (regra de variação abaixo) ou bot (±10). Modo Carreira, casual e
  playtest não mexem no MMR.
- **Início:** 2000. Inteiro, piso 0.
- **Variação:** `esperado = 1 / (1 + 10^((mmr_oponente − meu_mmr) / 1000))`; `variação = 50 × (resultado − esperado)`,
  arredondada, com módulo entre 10 e 40. Passa a usar a diferença de **MMR**, não mais a de índice.
- **Calibração:** as 10 primeiras partidas ranqueadas valem o dobro (módulo entre 20 e 80). Sem medalha até terminar.
- **Defesa:** não mexe no MMR de quem defende (R5-D1). Continua contando V/D de defesa e pagando Pontos.
- **MMR do oponente:** o valor no momento da partida (não o da lista, que pode ter até 1 h ou mais).
- **Medalhas:** Arauto 0, Guardião 770, Cruzado 1540, Arconte 2310, Lenda 3080, Ancestral 3850 (5 estrelas, 154 cada);
  Divino 4620 (5 estrelas, 200 cada); Imortal 5620 ou mais, sem estrelas, com a posição entre os Imortais.
- A medalha segue o MMR atual (sobe e desce). Sem reset, sem decaimento, sem região.
- **Ranking:** só quem terminou a calibração tem posição. Imortal sem ranqueada há 14 dias sai da lista, sem perder MMR.

# 3. Telas
- **Menu:** "trancada" enquanto bloqueada; liberada, `Calibrando N/10` ou o MMR.
- **Ranked:** medalha e estrelas, MMR, V/D, progresso da calibração e o botão de buscar partida. Achado o oponente: nome,
  MMR e `+x / −y`, e a partida resolve em seguida, sem recusar. Contra bot: aviso "Sem pessoa do seu nível: partida contra bot, vale 10 de MMR".
- A lista de até 3 oponentes e a troca de 1 em 1 hora **saem**.
- **Resultado e replay:** MMR antes → depois; aviso quando a calibração termina.
- **Manual:** regra e números vindos do motor (`manual.numbers()`), dizendo que é inspirada no Dota 2.
- **Nota de patch:** avisa que o placar recomeça em calibração e que as vitórias e derrotas ficam.

# 4. Dados e código
- `Rating`: colunas novas `mmr` (padrão 2000) e `calibration_played` (padrão 0), **com `db_default`**, para a volta à
  imagem anterior continuar funcionando. A coluna `rating` fica parada nesta versão e sai numa migração posterior.
- `dota86.economy`: todos os números. `dota86.strength`: `mmr_update`, `medal(mmr) -> (nome, estrelas)`.
- `api/game/pvp.py`: partida, lista e ranking. `web/src/pages/PvpPage.jsx`, `Replay.jsx`, menu e Guia.
- **Conquistas** (`ancestral`, `imortal`): passam aos pisos novos e só contam depois da calibração. Quem já ganhou, mantém.
  Ficam bem mais difíceis: de 2000, Ancestral pede saldo de cerca de 75 vitórias contra iguais.
- **Métricas do site** (`rating_buckets`): as faixas atuais (`lt900`, `900_999`…) são do contrato `metrics/v1` e deixam
  de fazer sentido. Exige acordo com a conversa do site antes de publicar (D6).

# 5. Simulação antes de fixar os números
`tools/mmr_sim.py`: população com forças diferentes, pareada pela regra real (índice de força), 200 partidas por jogador,
com 10, 50 e 500 jogadores.

| Critério | Alvo proposto |
|---|---|
| S1: o MMR ordena os jogadores pela habilidade real | correlação de postos ≥ 0,6 após 100 partidas |
| S2: os 20% mais fortes e os 20% mais fracos se separam | diferença de mediana ≥ 400 após 100 partidas |
| S3: inflação por só o atacante mexer | média da população sobe ≤ 150 em 100 partidas |
| S4: volume sozinho não promove | jogador médio com 3× mais partidas fica ≤ 200 acima |

**Resultado MMR-r1:** com a lista por força, S1 falhou (0,47 com 10 jogadores; cerca de 0 com 500). Com a regra da §2
(variante C, 50 jogadores), S1 = 0,99. Medição da regra adotada: MMR-r2. Se S1, S2 ou S4 falharem, voltar ao dono.
**Risco de população:** com poucos jogadores, muitas buscas caem em bot, que não conta, e a calibração demora. Proporção
medida na MMR-r3; medir quantos jogadores com defesa existem no dev.

# 6. Entregas (cada uma com parada para o dono)
1. **M5.1** motor (`mmr_update`, medalhas, testes) e simulador, com evidência `MMR-r1`. Sem mudar o jogo.
2. **M5.2** API e migração.
3. **M5.3** telas, menu, conquistas, Manual, Guia e nota de patch.
4. **M5.4** métricas acordadas com o site, pacote e janela (publicação é do dono).

# 7. Aceite
Testes do motor para os limites da variação, a calibração e cada fronteira de medalha; testes da API para: defensor não
muda, bots e casual não mudam, V/D preservados na migração, imagem anterior cria `Rating` no banco migrado; S1–S4
registrados; telas conferidas no computador e no celular.

# 8. Fora do escopo
Temporadas, reset, decaimento, Glicko/confiança, regiões e prêmios por medalha.

# 9. Decisões para o dono
D1 a D5 e a recomendação da D6 aprovadas pelo dono em 2026-12-02 ("começar M5.1").

| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| D1 (R5-D1) | A defesa mexe no MMR? | **Não, só o atacante** | metade; os dois lados |
| D2 (R5-D2) | MMR inicial | **2000** | 1000 |
| D3 (R5-D3) | Faixas de medalha | **Tabela da comunidade do Dota** | faixas mais curtas no beta |
| D4 (R5-D4) | Imortal | **Piso de 5620** (no beta é provável que ninguém chegue) | os N primeiros do ranking |
| D5 | Mostrar `+x / −y`? | **Sim, depois do sorteio, antes do resultado** (sem recusar) | só depois da partida |
| D6 | Métricas do site | **Pedir ao site faixas novas por medalha antes de publicar** | publicar sem o campo, se o contrato permitir (não conferido) |
