---
id: PLAN-DOTA86-065
status: DRAFT r1, aprovado pelo dono em 2026-12-07 ("Aprovo, por lote"), D1 a D8 como recomendadas; B-001 feito (evidence/RELOGIO-065-B001.md), B-002 feito, com o relógio movido para o topo (§9); aceito pelo dono em 2026-12-07 ("Aceito")
origem: pedido do dono em 2026-12-07 ("informação dos horários de reset das coisas que resetam"; "uma barra com os horários, preenchendo no horário atual")
papéis consultados: Atena (coordenação), Miyazaki (design da tela), Indiano (contrato de API e testes). Sequenciais, no mesmo assistente; sem revisão independente.
aprovação: por lote
---

# PLAN-DOTA86-065 — Relógio do jogo: barra do dia com os horários de reset

## 1. O que reseta hoje (lido do código, hora de Brasília)

| Quando | O que | Onde está a regra |
|---|---|---|
| 00h | Baú grátis, baús comprados, Forja, partidas com recompensa cheia | `services._roll_day` |
| 00h | Missões diárias (3 tarefas) | `missions.py` |
| 00h | XP de treino por carta | `services.py` |
| 00h | Ranked: defesas pagas (5) e partidas ranqueadas contra o mesmo defensor (3) | `pvp.py` |
| 00h | Pedidos de personagem (3) e votos (20) | `char_requests.py` |
| 00h, 08h, 16h | Pacotes avulsos (zeram) e giros da Roleta (entram, acumulam até o teto) | `economy.SINGLES_RESET_HOURS`, `wheel.py` |
| 00h, 08h, 14h, 20h | Janelas do Patrocínio (acumulam) | `sponsorship.WINDOW_STARTS` |
| Segunda 00h | Pool da semana da Roleta; semana das missões | `wheel.py`, `missions.py` |
| 28 dias | Ciclo de recompensas das missões, se `DOTA86_MISSIONS_CYCLE_START` estiver definido | `missions.py` |
| Dia 1º | Prêmio mensal (só sem o ciclo de 28 dias) | `missions.py` |

**Contagens pessoais, que não são horário fixo:** lista de oponentes da Ranked (1 h), leilões, item quebrado (24 h), troca de
nick (30 dias), prêmio Dotinha+ da Roleta (90 dias). **Externo:** renovação semanal de Marizetes (quem define é a Central).

## 2. O problema

- Os horários estão espalhados: "Cotas do dia" mostra só a contagem até a meia-noite; Loja, Roleta e Patrocínio mostram cada um o seu.
- Não existe visão de que há três ritmos diferentes no mesmo dia (diário, 8 h e Patrocínio).
- A tela não se atualiza sozinha na virada: `me` só é relido após uma ação (Roleta e Patrocínio têm temporizador próprio).

## 3. Desenho recomendado

Painel **"Relógio do jogo"** no Início, com uma barra de 00h a 24h preenchida até agora.

```
Relógio do jogo · horário de Brasília                      agora 13:12

 00h                08h            14h   16h       20h          24h
 |██████████████████|█████████████▌ |     |         |            |
                                    ↑ próximo

 Próximo: Patrocínio às 14h (em 48 min)

 14h  Patrocínio ........................................ em 48 min
 16h  Pacotes avulsos · giros da Roleta ................. em 2 h 48 min
 00h  Baú grátis · Forja · partidas cheias · missões .... em 10 h 48 min

 Mais longe: pool da Roleta e semana de missões, segunda 00h (em 3 dias)
 ▸ Tudo o que reseta
```

- Marcas já passadas ficam preenchidas; a próxima fica destacada.
- A lista abaixo traz só o **próximo** horário de cada ritmo, em ordem. A informação nunca depende só de cor.
- "Tudo o que reseta" (fechado por padrão) lista a tabela do §1 em texto de jogador.
- Sem animação contínua: a barra avança a cada 30 s.
- Celular (360 px): 14h e 16h ficam a ~27 px; cabe o rótulo curto. A conferir no navegador.

## 4. Decisões (recomendada marcada)

| # | Decisão | Opções | Recomendação |
|---|---|---|---|
| D1 | Quantas barras | **(a) uma barra com todas as marcas** · (b) três barras, uma por ritmo | **(a)**. É o pedido, ocupa pouco; a lista abaixo diz o que é cada marca |
| D2 | Onde fica | **(a) Início, acima de "Cotas do dia"** · (b) mini barra no topo de todas as telas · (c) os dois | **(a)**. O topo já está cheio no celular (TOP-r1). A frase "Reinicia em…" das Cotas sai |
| D3 | Ciclos de semana, 28 dias e mês | **(a) uma linha de texto abaixo** · (b) segunda barra semanal | **(a)**. Numa barra de 24 h eles não cabem |
| D4 | Fuso | **(a) horário de Brasília, escrito no título** · (b) hora do aparelho | **(a)**. É o que o servidor usa. As outras telas (que mostram a hora do aparelho) ficam como estão |
| D5 | Fonte dos horários | **(a) o servidor manda** · (b) fixos no código da tela | **(a)**. Mudar uma constante ou ligar um interruptor reflete sozinho; relógio errado no aparelho não desloca a barra |
| D6 | Recursos desligados | **(a) não aparecem** | **(a)**. Roleta, Patrocínio (e conta playtester, no Patrocínio) seguem a regra que já têm |
| D7 | Virada de um horário | **(a) a tela relê `me` uma vez** · (b) só a barra anda | **(a)**. Evita barra dizendo "renovou" com contador velho |
| D8 | Contagens pessoais (§1) | **(a) fora** · (b) incluir | **(a)**. Cada uma já tem lugar na própria tela e não é horário do jogo |

## 5. Lotes

**B-001 — servidor (Indiano).**
`api/game/clock.py` novo; `me` ganha `clock`: `now`, `day_start`, `day_end`, `marks` (instante e ids do que reseta) e `later`
(pool, semana, ciclo ou mês). Só leitura, sem migração. Os horários saem das constantes do motor.
Teste: 07:59, 08:00, 23:59, domingo para segunda, interruptores desligados, ciclo ligado e desligado.

**B-002 — tela (Miyazaki + Indiano).**
`web/src/GameClock.jsx`, funções puras em `web/src/clock.js` e `web/scripts/check_clock.mjs` (`test:clock`); painel no Início;
releitura na virada e ao voltar para a aba; texto no Manual e nota de patch.
Verificação: testes, build e navegador em 360 px e desktop, incluindo uma virada simulada.

**Playtest do dono** (depois do B-002): em 10 segundos, dá para dizer o que renova a seguir e a que horas? A barra atrapalha o
Início no celular? Sem a sua resposta, esse critério fica pendente.

## 6. Aceite

- A barra está preenchida na proporção do dia de Brasília, qualquer que seja o fuso do aparelho.
- Todo horário mostrado coincide com a virada real do servidor; recurso desligado não aparece.
- Passado um horário com a tela aberta, contadores e barra se atualizam sem recarregar.
- O conteúdo é legível por leitor de tela (texto, não só desenho).

## 7. Riscos e limites

- **Árvore com trabalho não commitado** (batalha não vista e `match_nonce`) em `views.py`, `main.jsx` e `web/package.json`.
  O B-001 e o B-002 tocam arquivos em comum. Recomendação: fechar aquele trabalho antes; se não, editar por trechos e separar no commit.
- Sem calibração de nada: nenhum horário, limite ou prêmio muda.
- Sem dependência nova. Commit, push e publicação exigem autorização própria.
- Fora do escopo: notificações, alarme, mini barra no topo e a renovação de Marizetes.

## 8. Pendências

Nenhuma BLOCKING. D1 a D8 valem como recomendadas se o plano for aprovado sem ajustes.

## 9. Mudança do dono (2026-12-07), substitui D2

Pedido: "coloque o relógio do jogo como uma opção no menu superior, que ao clicar, desce uma barra com o relógio do jogo,
podendo ser acessado de qualquer lugar do site".

- O relógio vira um botão no topo; o clique abre uma barra logo abaixo, em qualquer tela. Fecha no botão, com Esc, ao clicar
  fora e ao trocar de tela.
- O painel sai do Início, para não haver duas cópias. "Cotas do dia" continua.
- Servidor, contas, textos e releitura na virada não mudam.
