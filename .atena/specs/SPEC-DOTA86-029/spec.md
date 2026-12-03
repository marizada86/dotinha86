# SPEC-DOTA86-029 · Melhorias de painel e capacidade (PLAN-DOTA86-032 B-006; PLAN-DOTA86-024 §1.11)

Status: APROVADA pelo lote ("Sim, libero o lote 6", 2026-12-02). Commit local autorizado depois ("Sim, commite"); sem merge ou publicação. Migração `0026` (aditiva).

## Entrega
| Id | Pede | Custo | O que libera |
|---|---|---|---|
| `dashboard` | baú grátis aberto em 3 dias | 200 | painel "Pendências" no Início, com contagens e atalhos |
| `card_marks` | ter o Dashboard | 150 | selos na Coleção (desgastada, funde, repetida); começam desligados |
| `deck_helper` | salvar deck 3 vezes | 250 | "Preencher só os itens" (`decks/fill-items`) |
| `auto_repair` | Bancada de reparo e 30 itens reparados | 400 | repara o deck antes da partida, opt-in, com reserva e teto do dia |
| `deck_slots` | ter um deck salvo | 300, 600, 1000, 1500… | +1 vaga por compra, até 10 |

## Regras
- Conta nova começa com 1 deck; quem já tem vários mantém (migração); excluir libera a vaga; playtester tem 10.
- Salvar um deck novo sem vaga é recusado no servidor; editar nunca é.
- Reparo automático: só partidas que contam; itens mais baratos primeiro; nunca deixa o saldo abaixo da reserva nem passa do
  teto do dia; o fim da partida diz quanto gastou.

## Fora
"Planejar esta Épica" (planejador); selos no menu (nível 2); selo "falta no seu deck"; atalhos do painel que já executam a
ação; Melhoria da semana; Marizetes; simulação.

## Aceite
Testes por regra e por trava; migração do zero e sobre o banco atual; telas em 1440 e 375 px.
