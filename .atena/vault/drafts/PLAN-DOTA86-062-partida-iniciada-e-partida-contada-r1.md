---
id: PLAN-DOTA86-062
title: Partida iniciada é partida contada (fechar a janela não pode escapar de uma derrota)
status: PROPOSTO r1 (2026-12-06), aguardando aprovação do dono. Nada foi alterado no código por este plano.
base: PLAN-DOTA86-060 (B-014 duelo com Diamantes de teste, B-017 chance de vitória no replay), SPEC-DOTA86-023 (janela da batalha), SPEC-DOTA86-045 (batalha rápida e `watched`)
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena (plano), Indiano (contratos da API e do front), Miyazaki (fluxo de jogo e incentivos)
---

# PLAN-DOTA86-062 · Partida iniciada é partida contada

Pedido (2026-12-06): "Se o jogador clicar para iniciar uma partida e fechar a modal, a partida não conta. Então o jogador pode fechar sempre que ele ver que for perder. Quero uma forma de corrigir isso."

## 1. O que eu verifiquei (e o que não)

**Verificado no código e no ambiente de QA (porta 5191):**

- **Carreira, Pro Net e Início:** `POST /api/pve/battle` joga o motor, paga ou desgasta, avança a etapa e grava o `Match` **dentro da requisição**, antes de qualquer janela (`battle_pve` e `battle_career`, `api/game/services.py`). A janela só reproduz um resultado que já existe. O `pending/reveal` do front apenas segura a atualização da tela até o fim ou o fechamento.
- **Prova:** iniciei partidas na Carreira e pelo botão Desafiar do Início e fechei no meio (6 min de 34). As 4 partidas ficaram com `watched=False`, `points=30`, `first_clear` aplicado, etapa avançada e lançamento `match_reward` no Ledger. Fechar não desfez nada.
- **Ranked (`pvp/battle`):** mesma estrutura. Pagamento, desgaste, `rating` e defesa são gravados no POST.
- **Conta playtester:** as partidas são casuais por desenho e não pagam nem contam (`playtest.is_casual`). Se a conta em teste for playtester, nada conta, com a janela aberta ou fechada.

**O furo real que encontrei:** o **duelo com Diamantes de teste** (B-014, `api/game/diamond_pvp.py`) separa a partida em dois passos acionados pelo cliente.

- `start` só marca `RUNNING` e sorteia a semente. O motor só roda quando alguém aciona `resolve` ("Simular e ver resultado").
- Se ninguém resolve em 2 minutos (`RUN_TTL`), `settle_due` encerra com `no_result` e **devolve as reservas**. Desistir (`forfeit`) é o único caminho de derrota.
- Ou seja: uma partida iniciada pode não contar. Hoje o jogador não vê o placar antes do `resolve`, então não dá para fugir de uma derrota conhecida. Mas basta o duelo ganhar replay ao vivo (a barra de chance do B-017 já existe) para a fuga virar vantagem. A regra tem de ser corrigida no servidor antes disso.

**Não consegui reproduzir:** um caminho em que fechar a janela da Carreira, do Início ou da Ranked faça a partida não contar. Se você viu isso acontecer, preciso do caminho exato (ver Q0). A suspeita mais provável é a confusão de exibição: ao fechar no Início, a janela some e **nenhum resultado aparece**, então parece que a partida foi descartada, embora esteja registrada.

## 2. Princípio

> **O servidor liquida a partida no instante em que ela começa. A janela é só reprodução.**

Liquidar quer dizer: rodar o motor com a semente, gravar o resultado, pagar, desgastar, atualizar o ranking e mover Diamantes, tudo numa transação com chave de idempotência. O cliente não tem nenhuma ação que decida se a partida conta.

## 3. Recomendações

### Lote A · Mapa e prova (rápido, sem mudar regra)

- Rodar um teste automatizado de **abandono** para cada caminho (Carreira, Pro Net, Início, Ranked, duelo): iniciar, descartar a resposta e não chamar mais nada, depois conferir `Match`, Ledger, etapa, rating e Diamantes. O duelo deve falhar hoje, os demais passam.
- Registrar a tabela de caminhos na evidência. Se o dono apontar um caminho que o mapa não cobre, ele entra aqui.

### Lote B · Duelo: liquidar no início (corrige o furo)

- `start` passa a **rodar o motor e liquidar na hora**, na mesma transação: pagar o vencedor, devolver ou capturar as reservas e gravar o `Match`. O estado `RUNNING` deixa de existir como espera por ação do cliente.
- `resolve` e `forfeit` deixam de decidir o resultado. `resolve` fica só como leitura idempotente do que já foi liquidado (compatível com telas abertas) e `forfeit` depois do início é recusado, porque já está decidido.
- `no_result` passa a existir só para falha técnica do servidor, nunca para abandono. Duelos `RUNNING` herdados são liquidados por `settle_due` jogando a semente guardada, sem devolver reservas.
- O replay do duelo vira leitura do `Match` gravado, como na Carreira. A tela "Simular e ver resultado" vira "Ver a batalha".
- Alternativa mais fraca, só como defesa extra: manter o `resolve` e fazer o servidor resolver sozinho no fim do prazo. Recomendo **não** usar isso como solução única: ainda deixa uma janela de 2 minutos de espera sem consequência.

### Lote C · Clientes: o jogador entende que fechar não cancela

- Ao **fechar no meio** (X ou Esc), mostrar o resumo do resultado em vez de apenas sumir, em todas as telas: Carreira, Início, Ranked e duelo. Fechar passa a significar "pular para o fim".
- No Início, depois de fechar, mostrar um aviso curto: "Derrota por trono registrada · Ver a batalha". A janela da batalha ganha, no cabeçalho, "O resultado já vale. Fechar não cancela a partida."
- Conta playtester: a janela mostra "Partida de teste: não paga nem conta", para ninguém achar que é falha.

### Lote D · Resposta perdida (rede e aba fechada)

- O POST de partida recebe uma chave de idempotência (`nonce`). Se a aba fechar durante a requisição, repetir não cobra de novo.
- Na abertura seguinte, o front pergunta ao servidor pelas partidas **não vistas** (`watched=False` e recentes) e oferece "Você tem uma batalha não vista · Ver resultado". Assim ninguém perde nem desconhece uma partida contada.

### Descartado

- **Impedir o fechamento da janela:** hostil, não impede fechar a aba e não resolve a regra.
- **Contar derrota se fechar:** o cliente não pode decidir o resultado, e o servidor já liquidou.
- **Guardar o resultado no cliente e confirmar depois:** é exatamente o desenho que gera o furo.

## 4. Aceite

- Em todo caminho, iniciar e abandonar (fechar, recarregar, derrubar a conexão) deixa a partida contada uma única vez, com o mesmo resultado que o replay mostraria.
- Duelo: depois de `start` não existe ação de cliente que devolva as reservas. Perder por abandono é perder.
- Repetição do POST com o mesmo `nonce` devolve a mesma partida sem cobrar de novo.
- Fechar no meio mostra o resumo e a janela avisa que o resultado vale.
- Nenhuma tela revela o resultado antes da hora que ela já revelava, e o teste de spoiler da batalha continua passando.

## 5. Riscos e dependências

- O duelo é ensaio com Diamantes sintéticos, e a publicação com Diamantes reais exige análise jurídica separada (B-014). Esta correção melhora a regra, mas não muda essa exigência.
- Mudar o fluxo do duelo altera telas já aceitas no B-014: exige novo playtest em duas sessões.
- Compatibilidade: `resolve` e `forfeit` ficam aceitos e idempotentes por um ciclo, para não quebrar aba aberta antiga.

## 6. Decisões para aprovar

- **Q0 (preciso de você):** em que tela e com que botão você viu a partida não contar (Carreira, Início, Ranked ou duelo), e a conta é playtester? Sem isso, o Lote A decide se existe um caminho que eu não achei.
- **Q1:** liquidar o duelo no `start` (recomendado) ou só adicionar a resolução automática por prazo.
- **Q2:** fechar no meio pula direto ao resumo do resultado (recomendado) ou só mostra um aviso.
- **Q3:** oferecer "batalha não vista" na abertura seguinte (recomendado).
- **Q4:** partida de teste de playtester continua não contando, com o aviso explícito na janela (recomendado).

## 6b. Decisão do dono (2026-12-06): trava de tela

Depois de ver o plano, o dono pediu que, mesmo fechando a janela, a tela fique travada com um contador até acabar o tempo do combate, liberando **Resultado da Partida** (ou **Ir para o resultado**, da Melhoria Batalha rápida). Feito como o Lote C ampliado, do lado do cliente, e aceito no playtest do dono (2026-12-06): [TRAVA-062-batalha](../../evidence/TRAVA-062-batalha.md). Seguem em aberto os Lotes B (duelo liquidado no início), D (resposta perdida) e a versão da trava imposta pelo servidor.

## 6c. Lote A executado (2026-12-06)

Aprovado ("Aceito e aprovo") e feito: [ABANDONO-062-A](../../evidence/ABANDONO-062-A.md). Confirmou o mapa: só o duelo escapa.

## 6d. Lote B executado (2026-12-06)

Aprovado ("Aprovo o Lote B") e implementado local: [DUELO-062-B](../../evidence/DUELO-062-B.md). O duelo liquida no `start`; o replay do duelo (gravar `Match`) ficou de fora.

## 6e. Lote C executado (2026-12-07)

Pedido no playtest do Lote B (abrir o combate entre os dois) e aprovado (D1 a D4); playtest aprovado em 2026-12-07: [DUELO-062-C](../../evidence/DUELO-062-C.md).

## 7. Ordem sugerida

Lote A primeiro (prova e mapa), depois B (a correção de regra), C e D. Recomendo aprovar por lote, como no PLAN-DOTA86-060, e começar pelo Lote A depois do aceite do B-018.

## 6f. Lote D implementado (2026-12-07)

Pedido "Prepare o Lote D": [NAOVISTA-062-D](../../evidence/NAOVISTA-062-D.md). Playtest pendente.
Aceito no playtest do dono (2026-12-07, "tudo aprovado").
