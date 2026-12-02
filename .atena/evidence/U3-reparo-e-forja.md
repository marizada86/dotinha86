# U3 · Recuperar e forjar mais fácil, desgaste à vista e cadência do Início (PLAN-DOTA86-022 §4 e §3)

Data: 2026-12-02. Aprovação do dono: "Sim, seguir U3" (Q6: R1, R2, R3 e R5 só de interface; R4 fica para simulação). **Nada commitado.** Sem migração e sem mudança de regra de economia (preços, limites e fórmulas iguais).

## O que mudou
| Item | Entrega |
|---|---|
| **R1 · Reparar tudo** | Oficina > Reparo: barra com "N itens desgastados · reparar tudo custa X Fragmentos"; **Reparar tudo** (um só débito) e, quando o saldo não chega, **Reparar o que couber** (decks primeiro, depois os mais gastos). Confirmação mostra o custo e quantos são de deck. Lista ordenada: deck primeiro, depois o mais gasto. Cópias forjadas ficam fora do "tudo" (servem para queimar) |
| **R2 · Forja grátis no reparo** | "Forja grátis no mais gasto" (barra) e "Forja grátis" em cada item: forja a cópia Comum e já a queima no item gasto, em um passo, usando uma Forja do dia (grátis). Se o item não é forjável (requisito Épico/Lendário), usa o primeiro item forjável descoberto |
| **R3 · Queima assistida** | "Queimar sugeridas · N cópias · +G": as cópias forjadas livres (fora de deck, sem trava) doam a durabilidade aos itens mais gastos, num pedido só, com confirmação; o seletor de "Queimar outra carta" lista primeiro as cópias forjadas |
| **R1 · aviso de desgaste** | Início: aviso dentro do cartão do próximo desafio ("17 itens do deck estão desgastados · Reparar tudo · 190 Fragmentos · Outras formas de reparar"); Decks: faixa no topo do deck aberto (Reparar, desligado se há alterações não salvas) |
| **R5 · cadência** | Início: **ação principal primeiro** (pacote, primeiro deck ou desafio) e o Guia depois; "Tarefas do dia" mostra **quando reinicia** ("em 17 h 22 min", meia-noite de São Paulo, vindo do servidor); Jogar PvE: **recompensa cheia hoje X/Y** (ou "a recompensa cai para 25%" no limite) e o caminho "suba o poder na Oficina" quando o bot está à frente; **circuitos concluídos recolhidos** com "Ver etapas" |
| API | `POST /api/combat/repair-batch` (itens, custo esperado; um lançamento no Ledger), `POST /api/combat/forge-repair`, `POST /api/combat/burn-batch`; `/api/me` ganha `today.resets_at`. Tudo atômico; se algo falha, nada muda |
| Manual | 3 linhas novas na seção da Oficina (Reparar tudo, Forja grátis no reparo, Queimar sugeridas) |

Já existia e foi mantido: o chip **"Desgastadas"** na Coleção e o "Reparar tudo" por deck no fim do Início.

## Conferências
- `game.test_repair_flows`: 8 testes (lote com um só débito, orçamento mudado não cobra, carta de outro jogador e não-item recusadas, saldo insuficiente desfaz, forjar e queimar sem custo, limite diário desfaz tudo, item inteiro recusado, queima em lote tudo-ou-nada). Suíte completa da API: **261 testes OK** (253 + 8). `makemigrations --check`: sem mudanças. `test:guide`, `test:manual`, `test:account` e o build OK.
- Navegador (conta de teste local com 17 itens desgastados): "Forja grátis no mais gasto" (17 → 16; Forja 1/1 → 0/1; sem custo); "Reparar tudo" com confirmação (175 Fragmentos debitados: 600 → 425, estado vazio "Nenhum item desgastado"); "Queimar sugeridas" (+2, cópia sumiu); "Reparar o que couber" com 12 Fragmentos (1 item, 10 Fragmentos); Início, Decks e PvE com os avisos; Amador recolhido no PvE.
- `tools/ui_checks.py` (1440 e 390 px) em Início, Oficina, Decks e Jogar PvE: **0 abaixo da meta de contraste** (centenas de medições); Início a 390 px conferido por captura.

## Limites e pendências
- A Forja grátis dá o meio da faixa Comum de durabilidade (3 pontos hoje): é pouco para quem tem muito desgaste; a decisão de dar **mais Forjas** (acumulativa ou 2/dia) segue em E1 (simulação), não foi mexida.
- "Reparar tudo" repara no máximo 60 itens por pedido (limite de segurança); com mais, o botão avisa e basta repetir.
- **Não feito desta frente**: Forja ordenada por "falta no deck / está desgastado" com o horário de reinício no botão desabilitado; "Treinar os 5 do deck"; "Preencher só os itens" em Decks; recolher/expandir por circuito no PvE dentro do tutorial (o alvo `pve.trail` pode estar recolhido para quem já concluiu o Amador).
- A medição real de reparo por partida (E0) não foi feita.
- Contas de teste locais `atena_u3` (e as anteriores) ficaram no banco de desenvolvimento.
