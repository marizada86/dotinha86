---
id: ROTEIRO-PLAYTEST-FEED-080
title: Playtest do Feed de drops do Mercado (PLAN-DOTA86-080)
status: DRAFT r1 (2026-12-09). Roteiro para o dono; nada executado.
---

# Playtest do Feed de drops

## Onde jogar
**No ambiente local isolado, não no dota86-dev.** Ele já tem Mercado e Feed ligados, banco próprio e três contas semeadas, e não deixa o site fora do ar.
Ligar o Feed no dota86-dev exige recriar a API (8 a 12 min fora do ar); isso só depois do aceite.

- Endereço: `http://localhost:5380` (**não** `127.0.0.1`: o login só confia nesse nome).
- Se não abrir (o ambiente local é lento; espere uns 30 s), subir de novo no PowerShell:

```powershell
D:\dev\marizverso\games\dota86\.atena\generated\feed-080.ps1
```

- Login de desenvolvimento (só pelo nome de usuário, sem senha):

| Usuário | Nick | Perfil | Quem pode propor | Anuncia sozinho |
|---|---|---|---|---|
| `feed_ana` | FeedAna | público | todos | não |
| `feed_bia` | FeedBia | público | todos | **sim** |
| `feed_cai` | FeedCaio | **privado** | todos | sim |

Cada conta começa com 3.000 Pontos. Use janelas anônimas ou saia e entre de novo para trocar de conta.

## Parte 1 · Gerar drops
1. Entre como **`feed_ana`**. Vá à Loja e abra o baú grátis e uns 5 baús pagos (60 Pontos cada). O pacote inicial não entra no Feed.
2. Repita como **`feed_bia`** e como **`feed_cai`** (uns 5 baús cada). Só cartas Raras, Épicas e Lendárias contam; em média sai pouco mais de uma por baú.

## Parte 2 · O Feed
3. Como **`feed_bia`**: Mercado → aba **Feed de drops**. Deve aparecer o que a Ana tirou, com nick, carta, raridade e hora.
   - [ ] **Não** aparece nenhum drop seu (os próprios ficam de fora).
   - [ ] **Não** aparece nenhum drop do `feed_cai` (perfil privado).
4. Filtros: raridade, tipo (herói, pro, time, item), nome e **Só negociáveis**.
   - [ ] Cada filtro muda a lista como esperado.
   - [ ] Com "Só negociáveis" ligado, só ficam cartas na vitrine do dono.
5. Os drops da Ana (que não anuncia sozinha): 
   - [ ] Sem "Propor troca", com o motivo "O dono ainda não colocou esta carta na vitrine".
6. Como **`feed_ana`**: o Feed mostra os drops da Bia, que anuncia sozinha.
   - [ ] "Propor troca" aparece nas cartas dela.
   - [ ] Clicar abre a proposta já com a carta marcada. Envie a proposta.
   - [ ] O Feed passa a mostrar "1 proposta pendente" nessa carta.
7. Como **`feed_bia`**: a proposta chegou nas Trocas e dá para recusar ou aceitar, pelas regras de sempre.

## Parte 3 · Privacidade
8. Como **`feed_ana`**: Perfil → mude a visibilidade para **só amigos** (ou privado).
   - [ ] Como `feed_bia`, os drops da Ana **somem** do Feed, inclusive os antigos.
9. Volte a Ana para público: os drops voltam.
10. Em "Quem pode propor", mude a Bia para só amigos.
    - [ ] Como Ana, as cartas da Bia ficam sem "Propor troca", com o motivo "O dono não recebe propostas suas".
11. A opção de anunciar sozinho as cartas Raras ou melhores:
    - [ ] Está **desligada** por padrão para uma conta nova; só liga se o jogador escolher.

## Parte 4 · Texto e aparência
12. Manual → seção **Feed de drops do Mercado**.
    - [ ] Fala em 7 dias, perfil público, propostas pelas regras de sempre e vitrine automática desligada.
    - [ ] O aviso de privacidade está claro para um jogador comum.
13. Novidades: a nota `2026-12-09.3` "Feed de drops no Mercado" aparece (no local o Feed está ligado).
14. Tela estreita (celular, 375 px): aba do Feed, cartas e "Propor troca" sem estourar a borda.

## O que me mandar
- "tudo certo", **ou**
- a lista só do que falhou, com o número do passo e uma captura.

Se tudo passar, o próximo passo é gerar o pacote (com o ajuste da área do time e a nota corrigida), ligar `DOTA86_MARKET_ENABLED=1` e `DOTA86_MARKET_FEED_ON=1` no dota86-dev e republicar, com o site avisado de que ficará fora do ar uns 8 a 12 minutos.

## Fora do roteiro (já coberto por testes automáticos)
Expiração de 7 dias, conta apagada ou inativa, bloqueio entre jogadores, carta que mudou de dono, em deck, na defesa ou quebrada, e limite de varredura de 240 entradas.
