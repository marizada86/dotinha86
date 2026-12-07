# B-013 · Recompensas das missões

Implementação local do PLAN-DOTA86-060 r6 com QA em PostgreSQL concluído e aceite do usuário registrado como «tudo aprovado». O início do novo programa usa a variável `DOTA86_MISSIONS_CYCLE_START`. O valor padrão vazio mantém o programa legado. O corte configurado deve cair em uma segunda-feira, no horário de Brasília, a partir do início das missões.

## Entrega

- Cada missão diária concluída credita 55 Fragmentos automaticamente. O crédito, o lançamento e a ação que conclui a missão ficam na mesma transação. A chave por jogador, missão e data impede crédito duplicado.
- Quatro semanas compõem o ciclo de 28 dias. Seis dias completos qualificam uma semana. Cada semana qualificada libera o próximo prêmio. Uma semana perdida impede os 3 Diamantes naquele ciclo. Os primeiros três prêmios somam 6 baús e 666 Fragmentos, além dos créditos diários.
- Os baús resgatados entram no saldo de baús de missão na Loja e usam a abertura e o drop do baú comum. O resgate e a abertura permanecem independentes das cotas diárias de baús grátis e comprados. A migração `0050_mission_chests` adiciona o saldo com valor inicial zero.
- O painel mantém os resgates das janelas legadas disponíveis no corte e exibe a transição. O histórico de prêmios mensais já registrados permanece auditável. Antes da ativação, ainda é necessário confirmar a conciliação dos pagamentos legados com a Central e avisar sobre o mês civil incompleto. A data de ativação real fica sem configuração.
- A entrega dos 3 Diamantes usa a carteira do jogo, com a mesma referência do resgate. O teste de ponta a ponta troca os 3 Diamantes por 30 dias de Dotinha+ em ambiente sintético.

## Simulação de economia

A projeção usa os valores atuais da Forja, Roleta, Dotinha+ e baú comum. Ela considera pelo menos 24 dias completos nas quatro semanas para ganhar todos os prêmios, ou 28 dias completos no cenário máximo. O sorteio dos baús usa 10.000 amostras e o bônus atual de 20%.

| Medida por ciclo | Resultado |
| --- | --- |
| Fragmentos das diárias e prêmios semanais | 4.626 a 5.286, além dos ganhos das ações |
| Cartas dos seis baús de missão | 36 garantidas, média de 37,2 com a carta extra |
| Baús grátis em 28 dias com o benefício diário inteiro | Gratuito passa de 28 a 34 com os prêmios. Dotinha+ passa de 56 a 62 |
| Forja | Mantém as cotas de 1 por dia no gratuito e 2 no Dotinha+. Os Fragmentos equivalem a 1.156 a 1.321 pontos de reparo pelo custo atual de 4 |
| Roleta | Mantém 15 Fragmentos esperados por giro e 225 por 15 giros, considerando só os prêmios diretos em Fragmentos |
| Dotinha+ | Os 3 Diamantes de um ciclo perfeito em semanas compram 30 dias. Em ciclos consecutivos, podem sustentar a assinatura se usados para renovação |

Os números medem a oferta direta. Consumo, retenção e comportamento dos jogadores ainda precisam de observação no piloto.

## Validação

- A suíte de missões, carteira, Loja VIP, conta, Mercado, Oficina e Roleta descobriu 119 testes. Passaram 113 em SQLite. Os seis restantes, incluindo concorrência no resgate, exigem PostgreSQL.
- A regressão ampliada com `game.tests` passou com 226 testes em SQLite, entre 232 descobertos. Os mesmos seis testes ficaram reservados para PostgreSQL.
- O Django confirmou a correspondência entre o modelo e a migração. O build web e as checagens de Guia, Manual, Coleção, conta e abertura passaram. A preparação das duas contas de QA foi validada em SQLite, com repetição idempotente.
- O Compose passou na checagem de isolamento. O terminal recebeu `permission denied` do Docker Desktop antes de iniciar a suíte em PostgreSQL.
- Na execução do usuário, os 119 testes passaram em PostgreSQL em 25,859 segundos, incluindo a concorrência no resgate. O build web terminou, os três contêineres ficaram saudáveis e o runner registrou `PASS_B013_MISSIONS_POSTGRES_QA`, `PASS_B013_MISSIONS_VISUAL_SEED` e `PASS_B013_MISSIONS_VISUAL_READY` na porta 5189.

## Playtest

1. Rodar `& 'D:\dev\marizverso\games\dota86\.atena\generated\b013-missions-qa.ps1'`. A saída deve incluir `PASS_B013_MISSIONS_POSTGRES_QA` e `PASS_B013_MISSIONS_VISUAL_READY`.
2. Abrir [Dotinha86 de QA](http://127.0.0.1:5189/) e entrar com `qa-b013-ciclo`, sem senha. No Início, conferir se o ciclo anterior oferece os quatro prêmios. Resgatar os 3 Diamantes. Na Loja VIP, confirmar que eles pagam 30 dias de Dotinha+. Resgatar um prêmio com baú e conferir a abertura na Loja.
3. Entrar com `qa-b013-perdeu`. Conferir que o ciclo anterior mostra os três primeiros prêmios e a perda dos Diamantes. Abrir um baú grátis para concluir a primeira diária do dia e verificar o crédito de 55 Fragmentos.
4. Registrar se o painel explica os dias completos, a perda do prêmio final e onde usar os baús e Diamantes.
