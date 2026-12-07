# PLAN-DOTA86-069, Lote B: telas da Carreira regional

2026-12-07. Pedido do dono: "Sim, começa o Lote B". Local, sem commit.

## Feito

- Carreira: escolha da região na primeira entrada; botão "Região: X · Trocar"; só o Pro Net e a trilha da região ativa (a classificatória europeia aparece para WEU/EEU ou se já aberta); prêmio da etapa some quando já foi pago em outra região.
- Início: convite para escolher a região; próximo desafio da região ativa.
- Guia: passo novo de escolha de região na primeira batalha. Manual: texto do Pro Net regional.
- Duas frases antigas corrigidas (Manual e Guia diziam que o jogo começava pelo Circuito Amador).
- API: `rewards.advanced` na vitória que avança sem pagar prêmio de 1ª vitória; nomes dos times em `regions`.
- Nota `2026-12-07.5`: tópico da Carreira reescrito e tópico novo das 75 cartas. **Texto aguarda aprovação do dono.**

## Conferido no navegador (ambiente local, conta de teste com decks)

Computador (1366x768):
- Início sem região convida a escolher; a Carreira abre só com o seletor de seis regiões.
- Escolhida SA: adversários "Time misto · SA", Pro Net 0/40.
- Empréstimos de pro em SA: 120 cartas, todas Comuns, só dos 12 times sul-americanos. A formação sorteada dá preferência às cartas do próprio jogador, que podem ser de qualquer time.
- Partida da etapa 1 vencida: prêmio de 1ª vitória pago, etapa 2 como próxima, 1/40.
- Troca para WEU: 0/40, só a trilha WEU e a classificatória europeia; etapa 1 sem o prêmio já recebido.
- Volta para SA: continua em 2/10.

Celular (375x812): Carreira e seletor sem rolagem lateral (largura da página 375); Início mostra o próximo desafio de SA; Manual abre com o texto novo.

## Checagens

- Todas as `test:*` do site sem falha; compilação concluída.
- `validate_career_manifest.py` passa (142 bots).
- Motor: 262 testes OK.
- API: suíte completa, 673 testes OK (1 ignorado).

## Não conferido no navegador

- Passo novo do Guia durante o tour (só a checagem `test:guide`).
- Conta antiga (Pro Net dispensado) e conta nova sem nenhum deck; fim do Pro Net abrindo a trilha. Cobertos por testes da API.

## Observação

O contador "Modo Carreira: 1/142 etapas vencidas" conta o Pro Net uma vez (40), não uma vez por região.
