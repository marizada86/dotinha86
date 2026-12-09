# PLAN-DOTA86-075 · Revisão dos itens com número chutado · r1 (APLICADA em 2026-12-09: Halberd, Vanguard e Pipe; os outros 10 mantidos)

Origem: `evidence/LOTES-E2B-J-075.md`, pendência 4. Valores em `data/seed/item_fx.json`, mecânicas em `engine/dota86/itemfx.py`.
Tudo vale só com `COMBAT_V2` e nada foi calibrado. São **13 itens** (o "11" do HANDOFF era uma contagem aproximada).

Como ler: "Plano" é o que o r4 §8.3 pede; "No jogo" é o que está implementado hoje; "Recomendo" é a minha sugestão.
Se você responder "recomendações aprovadas", eu aplico só os itens marcados **Mudar**; os marcados **Manter** ficam como estão.

| # | Item | Plano (r4 §8.3) | No jogo hoje | Diferença | Recomendo |
|---|---|---|---|---|---|
| 1 | Satanic | SALVA 30% depois de o portador matar | SALVA 30% (`SALVA: 0.3`), sem a condição | salva mesmo sem ter matado | **Manter**: a condição pede estado por herói na luta; o ganho de fidelidade é pequeno |
| 2 | Heaven's Halberd | TRAVA no inimigo com mais LETAL | TRAVA 20% (`TRAVA: 0.2`), alvo normal da TRAVA | não escolhe o mais letal | **Mudar**: fazer a TRAVA do Halberd escolher o inimigo com mais LETAL, que é a graça do item |
| 3 | Eye of Skadi | TRAVA leve; anula CURA e SALVA | TRAVA 10% e FURA de CURA e SALVA | a FURA vale para o time todo, não só o alvo | **Manter** |
| 4 | Spirit Vessel | FURA a SALVA por cura | FURA de SALVA e CURA | igual, com CURA também | **Manter** |
| 5 | Guardian Greaves | CURA forte e dissipa TRAVA | CURA 35% | não dissipa TRAVA | **Manter**: dissipar TRAVA pede uma regra nova de remoção e a CURA já cobre o item |
| 6 | Power Treads | +2 no atributo principal do herói | sem efeito na luta (só os atributos 2/2/2 e push 1 do item) | efeito não feito | **Manter**: os atributos já contam; o "+2" é uma troca de atributo que o motor não modela |
| 7 | Tango | CURA de rota só no early; some aos 12 min (D14) | CURA 5% sem separar o early | cura vale em qualquer fase | **Manter**: 5% é pequeno; separar por fase pede estado de consumível |
| 8 | Healing Salve | idem Tango | CURA 5% sem separar o early | idem | **Manter** (junto com o Tango) |
| 9 | Vanguard | TANQUE leve, mais forte no early e mid | TANQUE 10% sem reforço por fase | sem reforço no early e mid | **Mudar**: 15% no early e no mid e 10% no late, para o item ter a cara do jogo de rota |
| 10 | Pipe of Insight | AURA de IMUNE parcial contra EXPLODE e ÁREA | AURA IMUNE 50%, vale também contra TRAVA | cobre a TRAVA | **Mudar**: restringir a EXPLODE e ÁREA, como o plano; senão a Pipe vira um anti-controle que o plano não pediu |
| 11 | Linken's Sphere | IMUNE contra a 1ª TRAVA ou EXPLODE | IMUNE 100% (1 vez), vale também contra ÁREA | cobre a ÁREA | **Manter**: ÁREA é um alvo escolhido na prática e a Linken é 1 vez por luta |
| 12 | Kaya | + força de EXPLODE e ÁREA do portador | AMP de EXPLODE e ÁREA em 50% | amplifica só o que o portador já tem | **Manter** (sem EXPLODE ou ÁREA no portador não faz nada, como no plano) |
| 13 | Aether Lens | mais chance de TRAVA e EXPLODE próprias, menos de ser vítima | AMP de TRAVA e EXPLODE em 25% | não reduz a chance de ser vítima | **Manter** |

## Resumo da recomendação

- **Mudar 3:** Halberd (alvo mais letal), Vanguard (15% no early e mid) e Pipe (só EXPLODE e ÁREA).
- **Manter 10**, com a explicação na própria tabela.
- Efeito esperado: pequeno e só com a chave ligada; sem calibrar. Depois das mudanças eu rodo os testes do motor e mantenho o hash com a chave desligada.

## O que acontece depois

1. Você responde "aprovado" (ou corrige a coluna "Recomendo" de qualquer linha).
2. Eu aplico só o que for **Mudar**, com testes dos itens, e deixo o commit para a sua autorização.
3. Nada aqui mexe em preços, raridades ou no jogo com a chave desligada.
