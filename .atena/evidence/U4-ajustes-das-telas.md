# U4 · Ajustes das telas de uso diário (PLAN-DOTA86-022)

Data: 2026-12-02. Aprovação do dono: "Sim, atualizar o HANDOFF e seguir com o U4". **Nada commitado.** Só web (e dois nomes de botão em `tools/ui_checks.py`); nenhuma regra, API ou migração mudou.

## O que mudou
| Tela | Mudança |
|---|---|
| **Loja** | **Barra da Sorte acumulada** (uma por garantia, nas cores de Épica e Lendária, com "26/40 · faltam 14 cartas" ou, quando vencida, "garantida na 1ª carta do próximo baú" em ouro); **preço no botão** dos baús temáticos ("Baú de Pros · 80 Pontos") |
| **Coleção** | **"Só as que tenho"** ligado por padrão (as 173 cartas que faltam saem da vista; o filtro "Faltam" e o botão desligam; a contagem de descobertas fica); o botão vermelho **"Desmontar cartas" virou "Selecionar cartas"** (secundário, não destrutivo; a ação destrutiva fica na barra de baixo); mensagem de lista vazia com "Mostrar também as que faltam"; correção de memo para o filtro valer |
| **Arena PvP** | sem defesa, **a defesa vem primeiro e ocupa a largura toda** e a patente fica abaixo; com defesa, patente e defesa lado a lado; o **ranking começa recolhido** até a 1ª partida contra outro jogador |
| **Conquistas** | filtro **Todas · Próximas · Desbloqueadas**; bloco **"Mais perto de desbloquear"** (as 4 de maior progresso); em "Próximas" as bloqueadas vêm do maior progresso para o menor |
| **DOTA86+ e Marizetes** | com a carteira desligada, **somem** o painel "Carteira Marizverso" e a oferta de compra; ficam a tabela de comparação, "Sua assinatura" e uma linha dizendo que a compra ainda não está disponível |
| **Pedir personagem** | exemplos nos campos (nome e motivo) |
| `tools/ui_checks.py` | usa os novos nomes de botão da Coleção ("Selecionar cartas", "Sair da seleção") |

## Conferências
- `test:guide` (84 marcas), `test:manual`, `test:account` e `vite build` OK.
- `tools/ui_checks.py --actions` (1440 e 390 px, movimento reduzido) em Coleção, Arena, Conquistas, DOTA86+, Loja e Pedidos: **0 abaixo da meta de contraste** (centenas de medições) e **os 12 fluxos com ação passam** (inclui o "modo desmontar" com os nomes novos).
- Navegador (conta de teste local): barras da Loja com 26/40 e 150/150 (garantida); Coleção 34 cartas com o filtro ligado e 208 (173 não descobertas) desligado; Arena com a defesa antes da patente; Conquistas com o bloco de 4, "Próximas" com 31 e "Desbloqueadas" com 5; DOTA86+ só com 2 painéis; placeholders novos.

## Limites
- O estado de "Só as que tenho" não é lembrado entre visitas (volta ligado).
- A Arena recolhida do ranking depende de existir `rank.me`; o playtester continua vendo o ranking como antes.
- Não conferi a Arena sem defesa no celular por captura (só os contrastes e os fluxos).
- Ficaram para depois: o que sobrou da U3 e a U0.
