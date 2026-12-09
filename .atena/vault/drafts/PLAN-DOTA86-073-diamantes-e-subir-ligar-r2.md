---
id: PLAN-DOTA86-073
title: Tudo em Diamantes, e subir e ligar o que falta
status: r2 com decisões D1 a D16 APROVADAS (2026-12-07: "Aprovo D1 a D16"). C1 a C5 (trava da Carreira, §9-B) APROVADAS em 2026-12-07 ("plano aprovado"). Ondas 0-R, 1 e 2 autorizadas uma a uma; lotes de código sem autorização; nada promovido a canon.
substitui: r1 (mesmo dia). r2 traz as decisões do dono sobre crédito de teste, domínio final e reset geral.
approval_mode: per-batch (pedido do dono: cada lote e onda com autorização e aceite próprios)
revisa: PLAN-DOTA86-072 r1 (D9, D10 e onda 5); PLAN-DOTA86-060 r6 (B-004, B-012, B-013)
participação: Atena, sozinha, em sequência. Sem consulta aos procedimentos de especialistas e sem revisão independente.
levantado em: 2026-12-07, HEAD `06da496`.
---

# PLAN-DOTA86-073 · Dotinha86 em Diamantes (r2)

## Decisões do dono que a r2 incorpora (07/12/2026)

- **F1.** Por enquanto não há problema o crédito de teste voltar a 100 toda semana e virar Diamantes.
- **F2.** O `dota86-dev.marizverso.com` é ambiente de testes e vai virar **`dotinha86.marizverso.com`**.
- **F3.** Nessa virada param as recargas automáticas de Marizetes.
- **F4.** No final, **todas as contas são resetadas** e o jogo começa do zero.
- **F5.** **Zerar também agora** as contas do `dota86-dev` (§9-A). São, portanto, dois resets: este e o da estreia.

Leitura adotada de F1: o saldo que volta a 100 é o de **Marizetes** (a renovação da Central), e é aceitável que ele alimente
Diamantes nos testes. O saldo de Diamantes em si não é reposto por nenhuma rotina nova.

## 0. O essencial

1. **Dois momentos:** testes no `dota86-dev` e estreia no `dotinha86.marizverso.com`.
2. **Nos testes, o crédito de teste pode virar Diamantes** (F1). A conversão deixa de esperar o fim da renovação; falta a Central cotar por quantidade e o código aceitar saldo de teste.
3. **Enquanto a Central não responde**, a Loja VIP abre convivendo com as Marizetes, e Roleta e ciclo já pagam Diamantes.
4. **Na estreia:** recargas automáticas param, o saldo de teste não pode virar Diamante, e o jogo começa do zero (§10).
5. **Comunidade, Mural e Patrocínio não esperam nada disto.**
6. **Zerar o dev agora** é o primeiro passo, antes de ligar qualquer coisa (§9-A).
7. **Urgente:** conferir o `janitor` antes de **08/12, 16:05**, quando vencem os itens quebrados.

## 1. O que mudou desde o PLAN-072

| Item | Antes | Agora | Prova |
|---|---|---|---|
| Mural | sem commit | commitado (`c908f2e`, `06da496`); playtest e nota aceitos | git, `HANDOFF.md` |
| Commits não enviados | 19 | **21** | `git log origin/main..HEAD` |
| Arquivos rastreados | 23 modificados | limpos | `git status` |
| Sem commit | | evidência da limpeza da VPS, plano 072, prompts r1 e r2, estado da conversa, `art/prompts/` (3), este plano e o pedido ao site | `git status` |
| Leitura da VPS | pedida | **não encontrei resposta** | evidências e conversas |
| Outras conversas | | nenhuma em execução | lista de sessões |

Onda 0 do 072: playtest do Mural e commits (a, b) **feitos**. Faltam leitura da VPS, `janitor`, commits (c, d, e) e push.

### Confirmação do que o prompt trazia

Tudo confirmado no código, com três acréscimos:

- A entrega da conversão grava sempre no saldo **de teste** e é recusada fora do ambiente local (`wallet.py`, `project`). Não basta ligar o provedor: precisa de código.
- A Loja VIP vende 8 melhorias da Oficina e a Melhoria do Baú. Ficam fora **7 melhorias e a vaga de deck**.
- As métricas contam Dotinha+ "pago" só por compra em Marizetes: compra em Diamantes apareceria como cortesia.

## 2. Revisão dos planos e textos

### PLAN-DOTA86-072

| Onde | Era | Passa a ser |
|---|---|---|
| D9 | não ligar Loja VIP nem ciclo de missões | ligar em etapas, Loja VIP em convivência (§9) |
| D10 | decidir o prêmio mensal antigo em janeiro | começar o ciclo antes de 31/01; nos testes nenhum prêmio em Marizetes chega a ser devido, e o reset zera o resto |
| Onda 5 | bloqueada pela Central | vira as ondas 5 a 8 (só a 8 depende da Central) e a estreia (onda 9) |
| §8 "não ligar Loja VIP" | a venda pararia | vale para o código atual; o Lote L1 remove o motivo |
| D1 a D8, D11, D12 | | **continuam como estavam** |
| D13 (reset) | não resetar sem pedido | **pedido feito** (F5): zerar o dev agora e de novo na estreia (F4) |

### PLAN-DOTA86-060

| Lote | Mudança |
|---|---|
| B-004 | o "crédito mensal de 3 Marizetes" deixa de existir; sai a dependência da Central para o prêmio |
| B-011 | a conversão passa a aceitar saldo de teste **no ambiente de testes**; na estreia, só saldo que não seja de teste |
| B-012 | todas as melhorias entram na Loja VIP; a migração deixa de ser disparada pela abertura da loja e passa a ser disparada pela conversão; o "um só meio de compra por produto" fica suspenso durante a convivência |
| B-013 | ativação deixa de esperar a Central |
| B-014 | sem mudança: duelo fechado |
| B-009 (Roleta) | o prêmio de 30 dias de Dotinha+ vira 3 Diamantes |

### Canon que fica superado em parte

`PLAN-004` (conta e Marizetes), `007` (VIP), `014` e `023` (pacotes e preços), `038` (melhoria por 1 Marizete) e `024` (pagamento por Marizete). **Nada será editado nem promovido sem sua aprovação**; proponho um canon curto "Diamante é a moeda paga" no Lote L4.

## 3. Mapa das Marizetes e o destino

| Onde entra | Hoje | Destino | Lote |
|---|---|---|---|
| Dotinha+ 30 / 90 / 180 dias | 3 / 9 / 18 Marizetes | **3 / 9 / 18 Diamantes** (já na Loja VIP) | L1 |
| 8 melhorias da Oficina | 1 Marizete cada | 1 Diamante (já na Loja VIP) | pronto |
| Mãos extras, Pular, Quick abrir, Virar todas | 3 vendidas a 1 Marizete cada | Melhoria do Baú, 1 Diamante pelas quatro | pronto |
| Quick sell, Sim tenho certeza, Dashboard, Monitor de cartas, Montador, Motor da roleta, Batalha rápida | 1 Marizete | **1 Diamante** | L1 |
| Vaga de deck (até 10) | 1 Marizete | **1 Diamante** por vaga | L1 |
| Skin Brasa | não vendida em Marizetes | 1 Diamante | pronto |
| Prêmio mensal | 3 Marizetes pendentes | **3 Diamantes** | L2 |
| Roleta | 30 dias de Dotinha+ | **3 Diamantes** | L2 |
| Tela "Dotinha+ e Marizetes" (`Marizetes.jsx`) | compra e carteira | tela "Dotinha+"; a carteira vira o bloco "Converter Marizetes", só enquanto houver Marizverso | L4 |
| Bancada, botões trancados (`Bench.jsx`, `PaidPerk.jsx`) | "1 Marizete libera" | "Desbloquear por 1 Diamante" | L1, L4 |
| Cartão da conta, Perfil, resultado da partida | link para a tela antiga | link para a tela nova | L4 |
| Painel de missões | "Prêmio mensal · 3 Marizetes" | "3 Diamantes" | L2 |
| Aviso semanal (`WeeklyNotice.jsx`, `weekly.js`) | renovação de Marizetes | some quando o site encerrar a renovação | L4 |
| Mensagens de erro (`api.js`) | falam em Marizetes | só na conversão | L4 |
| Manual (Dotinha+, Bancada, Roleta, confirmações) | Marizetes e "um mês de Dotinha+" | Diamantes | L2, L4 |
| Guia (menu `nav.marizetes`) | menu Dotinha+ | mesmo destino, sem citar Marizetes | L4 |
| Notas de atualização antigas | citam Marizetes | **não reescrever**; nota nova explica | L2, L4 |
| Métricas (`metrics.py`) | "pago" = compra em Marizetes | contar também compra em Diamantes; separar ganho de comprado só se o site pedir chave nova | L2 |
| Painel do site | mapa `wallet` (orçamentos, entregues, anulados) | conversões entram nele; avisar o site | pedido |
| Exclusão de conta (`account_delete.py`) | registro financeiro = Marizetes ou Fundador | incluir Diamante comprado | L2 |
| README, `DEPLOY.md`, `.env.central.example`, comentários | Marizetes | atualizar | L4 |
| Nick reservado "marizete" | bloqueado | manter | nenhum |

**Fora do escopo:** o Pacote Fundador é pago por Pix direto, não por Marizetes. Continua como está até 02/01/2027. Os caminhos por jogo (Fragmentos) continuam.

## 4. Origem separada do uso

**Já pronto:** o saldo é do jogador do jogo (não da conta Marizverso), cada lançamento tem origem e referência única, e as lojas só olham o saldo.

**A construir (L3):**

- Uma "porta de entrada" com um só trabalho: cotar, confirmar, receber o recibo e creditar. Hoje a porta é `marizetes_conversion`; no site próprio será outra (compra direta). Lojas, preços, saldo e histórico não mudam.
- Um interruptor que diz qual porta está aberta: `DOTA86_DIAMOND_SOURCE` (vazio = nenhuma; `marizetes`). **Variável nova, ainda não existe.**
- Trocar o `sandbox` fixo pela carteira normal do jogo e conferir o atestado de origem no recibo.
- Um segundo interruptor, `DOTA86_DIAMOND_ACCEPT_TEST` (**novo**, desligado por padrão): ligado só no `dota86-dev`, aceita saldo de teste. Na estreia fica desligado, e o jogo recusa saldo de teste mesmo que a Central falhe.
- Exportação para conferência (B-011): saldo, lançamentos, recibos, sem credenciais.

## 5. Diamante comprado × ganho

| Origem no histórico | Tipo |
|---|---|
| `marizetes_conversion`, futura compra direta | comprado |
| `mission_cycle` (existe), `mission_monthly`, `wheel` (novas) | ganho |

**Recomendação:** mesmo uso, mesmos preços, **sem validade**. Para estorno e prestação de contas, considerar que o ganho é gasto primeiro; isso se calcula pelo histórico, sem saldo separado nem migração. Se a análise jurídica pedir tratamento diferente, o histórico já permite.

## 6. O que prende o jogo ao Marizverso

| Vínculo | Preparar agora | Deixar para depois |
|---|---|---|
| Pagamento (carteira, fila, worker) | porta de entrada trocável (L3) | compra direta e provedor |
| Login (OIDC; vínculo por emissor + identificador) | nada no código; registrar que a troca precisa de um período em que a pessoa liga o login novo à conta antiga, **antes** de desligar o Marizverso | login próprio |
| Aviso semanal de Marizetes | some junto com a renovação | |
| Métricas para o painel do site | manter o contrato | painel próprio |
| Avisos com o símbolo e autor "Marizverso" (Avisos, Mural, Comunidade) | nada | troca de marca |
| Discord (servidor próprio; ferramenta de configuração e vínculo no site) | nada | vínculo próprio |
| Domínio, proxy, atualizador, backup, VPS | nada | infraestrutura própria |
| Cadastro, 18 anos, política de privacidade, exclusão de conta (do site) | incluir na análise (§12) | |
| Fundador (Pix direto ao dono) | nada | decidir se continua |

## 7. Central: o que depende dela

Pedido pronto para colar: [PEDIDO-para-conversa-do-site-diamantes-dota86-r2](PEDIDO-para-conversa-do-site-diamantes-dota86-r2.md).

**Antes da resposta dá para entregar:** L1, L2, L4 (menos o bloco de conversão), L3 contra provedor simulado, e as ondas 5 a 7.
**Só depois:** conversão (onda 8, ainda com saldo de teste) e a estreia.

**Atenção na estreia:** parar a recarga não apaga o que já está nas contas. A `DEC-ECON-CREDITO-TESTE` do site diz que o crédito de teste **permanece** ao fim da fase. Sem zerar ou separar esse saldo, cada conta entraria no jogo zerado com Marizetes grátis para converter. A decisão é sua e atinge o site inteiro (a carteira também serve a Ruth).

## 8. Transição

### Durante os testes (`dota86-dev`)

| Situação | Tratamento |
|---|---|
| Cotação aberta em Marizetes (vale 15 min) | pode confirmar pelo preço e moeda originais |
| Compra confirmando ou sem entrega | o worker conclui; enquanto isso o mesmo benefício fica bloqueado em Diamantes (já existe) |
| Dotinha+ ativo | mantém os dias; compra nova soma |
| Melhorias já adquiridas | ficam; o pacote do Baú só acrescenta o que falta |
| Saldo de Marizetes | fica na Central; nada é convertido sozinho |
| Prêmio mensal já registrado | esperado: nenhum; se houver, creditar 3 Diamantes uma vez |
| Quem ganhou 30 dias na Roleta há menos de 90 dias | a espera continua contando |

### Na estreia (reset geral)

O que foi obtido nos testes **não passa**: cartas, Pontos, Fragmentos, Diamantes (inclusive os convertidos), Dotinha+, melhorias, skins, missões, Roleta, Carreira, Ranked, Patrocínio e Mercado. Por isso, nos testes, não se gasta esforço com migração nem compensação.

**Exceção a proteger:** o que foi pago com **dinheiro de verdade**. Hoje o único caminho registrado é o Pacote Fundador (Pix). Se a leitura mostrar algum Fundador, o pacote é concedido de novo no jogo novo (o comando `grant_founder` já existe).

Depois da estreia, vale a regra permanente: **Diamante comprado nunca é apagado**.

## 9. Lotes e ondas

### Lotes de código (só local, sem publicar)

| Lote | Entrega | Aceite |
|---|---|---|
| **L0** Trava de entrada da Carreira | §9-B (C1 a C5) | conta nova vê a Carreira trancada, monta o time e libera; pacote inicial sempre permite; contas com progresso seguem; seu playtest |
| **L1** Loja VIP completa e convivência | 7 melhorias e vaga de deck na loja (Motor da roleta só com a Roleta ligada); loja aberta **sem** desligar as Marizetes | com conversão desligada, cada produto pode ser comprado pelos dois meios, uma cobrança por compra, sem entrega dupla de melhoria; testes em PostgreSQL; seu playtest |
| **L2** Prêmios em Diamantes | Roleta (interruptor novo `DOTA86_WHEEL_DIAMONDS`, só vale com a Loja VIP), prêmio mensal em Diamantes, métricas, exclusão de conta, Manual, telas, nota | com o interruptor desligado, tudo como hoje; chances da tela iguais às do servidor; giro repetido não paga duas vezes; seu playtest |
| **L3** Porta de entrada | §4, com provedor simulado | trocar de porta nos testes sem mudar saldo, preço ou histórico; conversão recusada com a porta fechada; saldo de teste recusado sem `ACCEPT_TEST` |
| **L4** Fim das Marizetes como compra | textos e telas do §3, bloco "Converter", fim da venda ligado à porta | com a porta aberta não existe botão de compra em Marizetes; com ela fechada, a convivência volta |

| **L5** Preparar a estreia | roteiro de instalação limpa no domínio novo, lista do que levar, textos sem "fase de testes" | ensaio de instalação do zero; login, carteira e métricas conferidos; interruptores de teste desligados |

Cada lote tem autorização, aceite e commit próprios. **Não começar antes de gerar o pacote do Mural**, ou gerar o pacote de um clone limpo do commit do Mural.

### Ondas (da mais segura à mais arriscada)

| Onda | O que é | Depende de Diamantes? |
|---|---|---|
| 0 | arrumar a casa (leitura da VPS, `janitor`, commits restantes, push) | não |
| 0-R | **zerar as contas do dev** (§9-A) | não |
| 1 | ligar a Comunidade | não |
| 2 | publicar o Mural desligado | não |
| 3 | ligar o Mural | não |
| 3-B | publicar a trava da Carreira (L0), em pacote próprio | não |
| 4 | ligar o Patrocínio | não |
| 5 | publicar L1 e L2 desligados | sim |
| 6 | ligar a Loja VIP em convivência | sim |
| 7a | ligar os Diamantes da Roleta | sim |
| 7b | ligar o ciclo de missões | sim |
| 8 | ligar a conversão (com saldo de teste) e encerrar a venda em Marizetes | **Central** |
| 9 | **estreia** no `dotinha86.marizverso.com`, jogo do zero, sem saldo de teste | **Central e site** |

As ondas 1 a 4 seguem o PLAN-072 §6, sem alteração. Se os lotes ficarem prontos antes, a onda 5 pode vir antes da 4.

**Não podem entrar juntos:** publicar pacote e ligar interruptor; Patrocínio e ciclo de missões (duas mudanças de economia); 7a e 7b; Loja VIP e conversão; estreia e qualquer mudança de regra ou de código (a estreia usa o mesmo pacote já testado no dev).

**Regra de segurança:** depois da onda 7a, **a Loja VIP não é mais desligada**, ou os Diamantes ficam sem onde gastar. Para pausar, desliga-se a origem (Roleta, ciclo ou porta).

### Ficha do que será ligado

**Como o interruptor chega à API (todas):** pelo registro, linha em `secrets/api.env` e recriação da `api` com os três compose, `.env`, `.env.pilot-social` e o perfil `pilot-social` (PLAN-072 §5). **A confirmar na leitura**, inclusive se os workers leem o mesmo arquivo: a onda 8 depende do worker da carteira. Não usar `compose.b004-wallet-pause.yml`.

| Onda | O jogador vê | Interruptor | Pré-requisitos | Economia | Conferir | Desligar |
|---|---|---|---|---|---|---|
| 1, 3, 4 | ver PLAN-072 §6 | `DOTA86_COMMUNITY_ON`, `_POSTS_ON`, `_SPONSORSHIP_ON` | idem | idem | idem | idem |
| 6 | Loja VIP no menu, saldo de Diamantes no topo, preços em Diamantes (Marizetes ainda compram) | `DOTA86_VIP_SHOP_ENABLED=1` (nunca o `_SANDBOX`) | L1 publicado, migração `0049` | nenhuma: ainda não há Diamantes | loja abre com saldo 0; compra em Marizetes continua; botões trancados do baú | `0` (seguro só antes da 7a) |
| 7a | 3 Diamantes na roda no lugar de 1 mês de Dotinha+ | `DOTA86_WHEEL_DIAMONDS=1` (novo) | onda 6 | até ~12 Diamantes/ano por jogador; sai o mês grátis | tabela de chances, um giro, histórico da loja | `0`: volta o mês de Dotinha+; Diamantes já ganhos ficam |
| 7b | ciclo de 28 dias; 55 Fragmentos por diária; baús e Fragmentos por semana; 3 Diamantes na 4ª | `DOTA86_MISSIONS_CYCLE_START=2027-01-04` | onda 6; aviso no Início uma semana antes | **a maior mudança:** saem os 60 Pontos semanais; entram de 4.626 a 5.286 Fragmentos, 6 baús e 3 Diamantes por ciclo (medida do B-013) | primeira diária credita uma vez; painel e Relógio | antes da data: apagar a linha. Depois: evitar; prêmios de ciclo não resgatados somem da tela |
| 8 | "Converter Marizetes"; compra só em Diamantes | `DOTA86_DIAMOND_SOURCE=marizetes` e `DOTA86_DIAMOND_ACCEPT_TEST=1` (novos) | Central cota por quantidade; L3 e L4 publicados | Diamantes praticamente sem limite nos testes: até 100 por semana (aceito, F1) | cotar, converter 1, comprar, repetir; compra antiga pendente concluída | fonte vazia: volta a convivência; Diamantes convertidos ficam |

## 9-A. Zerar o `dota86-dev` agora

**Quando:** onda 0-R, depois da leitura da VPS e **antes** de ligar Comunidade, Mural ou Patrocínio. Não junto com publicação nem interruptor.

### Dois caminhos

| | **A. Banco vazio** (recomendado) | B. Zerar o progresso mantendo as contas |
|---|---|---|
| Código novo | nenhum | sim: comando para todas as contas, testes e publicação |
| Quando dá para fazer | assim que a leitura chegar | depois de um lote e de um pacote |
| Apaga | tudo do jogo, inclusive contas, nicks, amigos, chat, grupos de equipe, marca de playtester, avisos e histórico | o progresso |
| Precisa refazer | papéis, playtesters, avisos, Fundadores pagos | nada |

Sobre o B: já existe o reinício de **uma** conta (`sandbox.reset_account`, ferramenta de playtester), mas ele é parcial: mantém o Dotinha+ e não toca em Diamantes, skins e baús de missão. Não serve para o pedido sem ser completado.

### Roteiro do caminho A

1. Leitura da VPS (§16): nomes dos serviços e do banco, compras pendentes, Fundadores, playtesters e papéis.
2. Conferir que não há compra em `confirming` ou `pending_delivery`. Se houver, o worker conclui antes; senão a Central fica com um evento que o jogo novo não reconhece.
3. Tirar o jogo do ar (web), para ninguém abrir compra, e esperar 16 minutos (validade das cotações).
4. Conferir de novo as pendências.
5. Backup completo, com cópia externa, e conferir o arquivo. É a volta atrás.
6. Parar API e tarefas de fundo; recriar o banco; aplicar as migrações; subir com os três compose.
7. Refazer: seu acesso ao grupo `Dotinha86 · Admin`, moderadores, playtesters, avisos e Fundadores pagos.
8. Conferir: saúde 200; seu login cria conta nova, pede nick e mostra o pacote inicial; Roleta, Trocas e Leilão abrem; tarefas de fundo sem erro.

**Os comandos que apagam dados não estão escritos ainda:** dependem da leitura, e a execução pede o seu "pode zerar" na hora.

**Preservado:** segredos, interruptores (`secrets/api.env`), arte e a conta Marizverso de cada pessoa. As Marizetes ficam na Central; o que foi gasto nos testes não é devolvido pelo jogo.

**Efeitos a esperar:** o painel de métricas do site recomeça a contagem (avisar a conversa do site); com as contas zeradas, o prazo de 08/12 dos itens quebrados deixa de importar, mas o `janitor` continua precisando funcionar.

**Voltar atrás:** restaurar o backup do passo 5, que desfaz tudo o que aconteceu depois dele.

**Aceite:** nenhuma conta antiga no banco, seu acesso de Admin funcionando e você consegue jogar do começo.

## 9-B. Trava de entrada da Carreira (pedido de 2026-12-07; C1 a C5 APROVADAS: "plano aprovado")

Pedido do dono: a Carreira começa bloqueada e abre quando o jogador equipar 5 heróis e 5 pro players (podem ser
aleatórios). Lote próprio (**L0**), sem relação com Diamantes.

### Hoje

- A Carreira abre para conta nova: o Pro Net aceita formação provisória com cartas emprestadas, sem deck salvo (PLAN-069 e
  070; frase no Manual). O pedido muda essa decisão.
- Salvar deck já exige pro player e herói nas 5 posições, em qualquer combinação, sem herói repetido. A conquista
  "Primeiro deck" marca isso, e a tela de página trancada (`Locked.jsx`) já existe.
- O pacote inicial só garante 3 posições de pro e 3 de herói. Simulação de 20.000 pacotes: **43,7%** terminam sem 5 pro
  players ou 5 heróis diferentes (faltam 0,66 carta em média, no máximo 4).

### Decisões aprovadas

| # | Recomendação |
|---|---|
| C1 | Libera ao salvar o primeiro deck (pro player e herói nas 5 posições; sem exigir posição certa, itens ou carta de time). Reaproveita "Primeiro deck" |
| C2 | Liberada, não tranca de novo (mesmo que apague o deck ou perca cartas) |
| C3 | O pacote inicial passa a garantir 5 pro players e 5 heróis diferentes: no último baú, itens ou repetidas viram pro/herói Comum. Mantém o piso de posições atual |
| C4 | Depois de liberar, o Pro Net continua oferecendo cartas emprestadas |
| C5 | Conta que já tem progresso na Carreira fica liberada; playtester entra sempre, como nas outras travas |

### L0 (implementação ainda sem autorização)

Servidor: trava na API da Carreira (não só na tela), passos da tela trancada, piso do pacote. Web: tela com o que falta e
botão para Decks. Textos: Guia, Manual, nota de patch. Testes: trava, liberação, contas antigas, piso em muitas sementes.
Aceite: conta nova abre o pacote, vê a Carreira trancada, monta o time e joga o primeiro desafio.

Publicação: pacote próprio, depois da onda 3, sem juntar com interruptor. Não muda preços, prêmios nem chances dos baús
pagos.

## 9-C. Resposta do site (S1 a S4 APROVADAS em 2026-12-07)

O dono enviou ao site as duas partes ("mandei os 2"). Valem: S1, saldo de teste separado por origem, sem zerar (emenda a
D7 e o que o §10 disser sobre zerar); S2, crédito manual não conta como pago; S3, estreia só quando a recarga Pix puder
ser ligada logo em seguida; S4, contestação manual, métricas separadas, cliente de login e credencial próprios no domínio
novo. Autorizado ao site apenas o passo 1 dele (branch com o que está no ar, só git local). Contrato e análise:
`ANALISE-resposta-do-site-diamantes-r1.md`. Reembolso e recarga seguem dependendo de orientação jurídica.

## 10. A estreia (`dotinha86.marizverso.com`)

**Recomendação:** instalar o jogo no domínio novo com **banco vazio**, em vez de apagar o banco do dev. É o reset geral sem comando destrutivo (não existe um hoje), e o dev continua disponível para testar.

| Passo | Quem | O que conferir |
|---|---|---|
| Encerrar as recargas automáticas e o crédito para contas novas | site | extrato sem renovação na quinta seguinte |
| Zerar ou separar o saldo de teste | site, com sua decisão | conta antiga não converte saldo de teste |
| Registrar o domínio novo no login e na carteira da Central | site | login e retorno funcionam |
| DNS, proxy, pasta e segredos novos; `DOTA86_PUBLIC_URL`, hosts e `DOTA86_METRICS_ENV=prod` | você, com meus comandos | saúde 200; backup agendado |
| Subir o pacote já testado, com banco vazio | você | migrações aplicadas; contagem de jogadores zero |
| Configurar o que não vem do banco vazio | você | grupo Admin e moderadores, avisos, Fundadores pagos, tarefas de fundo |
| Interruptores: porta `marizetes` (ou fechada), `ACCEPT_TEST` desligado, sem `_SANDBOX` | você | saldo de teste recusado |
| Data nova do ciclo de missões | você | segunda-feira da estreia ou posterior |
| Backup final do dev; avisar no dev e no Discord | você | aviso publicado antes |

**O que se perde com banco vazio:** nicks, amigos, votos, posts do Mural e imagens. Se quiser levar algum desses, precisa de um lote próprio.

**Travas da estreia:** análise do §12, revisão de propriedade intelectual e fotos, e a decisão sobre vender (recarga Pix ligada) ou estrear sem venda.

## 11. Diamantes grátis: o número

Conta direta pelas regras atuais, não é simulação de comportamento.

- **Ciclo de missões:** 3 a cada 28 dias, exigindo 6 de 7 dias nas 4 semanas. Máximo de **39 por ano**.
- **Roleta:** 5% por giro, depois do Regional, no máximo um prêmio a cada 90 dias. Quem gira todo dia leva em média 2 a 3 dias para acertar quando volta a valer: **cerca de 12 por ano**.

| Jogador | Por mês (média) | Por ano |
|---|---:|---:|
| Fecha todos os ciclos e gira sempre | ~4,2 | ~51 |
| Só fecha os ciclos | ~3,2 | 39 |
| Só gira | ~1 | ~12 |
| Nenhum dos dois | 0 | 0 |

**O que isso compra**

- Dotinha+ o ano inteiro custa cerca de 36,5 Diamantes.
- Todas as compras únicas custam cerca de **26**: 16 melhorias ou pacotes, 9 vagas de deck e 1 skin.
- Então quem cumpre tudo pode ter **Dotinha+ permanente de graça** e sobrar ~14 por ano. Sem comprar Dotinha+, leva as 26 compras em cerca de 6 meses.
- Referência: pelos pacotes de Pix do site (desligados), um mês de Dotinha+ sairia por cerca de R$ 2 a R$ 3.

**Comparação com hoje:** a Roleta já dá cerca de 4 meses de Dotinha+ por ano, e as Marizetes de teste compram tudo. O novo é o ciclo, que sozinho sustenta a assinatura. Isso pesa porque o Dotinha+ acelera a progressão em 1,5×.

**Recomendação:** manter os 3 que você decidiu, sem calibrar nada agora, e rever **antes da estreia**, de preferência depois de 2 ciclos. Nos testes, o gasto dos jogadores não serve de medida enquanto houver Marizetes de teste.

## 12. Riscos para analisar (sem parecer jurídico)

| Tema | O que precisa ser analisado | Quando |
|---|---|---|
| Moeda paga como prêmio de sorteio | giro grátis e não vendido, mas o prêmio é a mesma moeda que se compra; chances exibidas; limite de 90 dias | antes da estreia |
| Menores de idade | sorteio, compra, Dotinha+ que acelera; hoje o 18+ é só confirmação na recarga do site; regras de proteção de crianças e adolescentes em jogos | antes da estreia |
| Doação que vira moeda de jogo | se é doação ou venda; reembolso e arrependimento; imposto; validade; encerramento do serviço | antes da primeira venda com dinheiro |
| Migração para site próprio | consentimento para levar dados e saldos | antes do site próprio |
| Duelo com Diamantes | aposta, comissão, sorte × habilidade | **continua fechado** |
| Imagens, nomes e logos | pendência antiga de propriedade intelectual; a arte oficial foi aceita só para testes | antes da estreia |

## 13. Inventário

| Item | Onde está | Prova | O que trava |
|---|---|---|---|
| Carreira, Elenco, Relógio, Decks, Defesa reservada, item quebrado | publicado, em uso (`3191fc4`) | `PUBLICACAO-070` | `janitor` sem conferência |
| Roleta, Mercado | publicado e ligado | idem | moderador e liquidação do Mercado (B-005) |
| Carteira Marizetes, pacotes, melhorias | publicado e ligado | idem | compra não conferida após publicação |
| Comunidade | no GitHub: não; publicado, desligado | `598b8f5` | autorização; conta no grupo Admin |
| Patrocínio | publicado, desligado | `73449e3` | autorização |
| Mural | commitado, não publicado | `c908f2e` | push, pacote, publicação |
| Pacote Fundador | publicado; provavelmente ligado | `FUNDADOR-r1` | leitura da VPS |
| Carteira de Diamantes | publicada, sem uso | migração `0048` | porta de entrada |
| Loja VIP, Baú, skin | publicadas, desligadas | `LOJA-VIP-060-B012`, `BAU-060-B016` | L1 |
| Ciclo de missões | publicado, desligado | `MISSOES-060-B013` | Loja VIP ligada |
| Roleta e prêmio mensal em Diamantes | **não existem** | `wheel.py`, `missions.py` | L2 |
| Conversão | **não existe** | `wallet.py` | L3 e Central |
| Domínio `dotinha86.marizverso.com` | **não existe** | `DEPLOY.md` só descreve o dev | L5, site |
| Reset geral | **não há ferramenta** | `management/commands` | banco vazio na estreia |
| Duelo com Diamantes | só local | `diamond_pvp.py` | análise jurídica |
| 21 commits | só locais | git | autorização de push |
| Arte SPEC-061, `art/prompts/`, MMR, vínculo do Discord, calibração, 9 bônus de item | como no PLAN-072 §4 | idem | fora deste plano |

## 14. O que recomendo não ligar agora

| O quê | Por quê |
|---|---|
| Loja VIP com o código atual | para a venda e não há Diamantes |
| Roleta ou ciclo pagando Diamantes antes da Loja VIP | Diamantes sem onde gastar |
| `DOTA86_DIAMOND_ACCEPT_TEST` fora do dev | na estreia daria Diamantes grátis |
| Recarga Pix do site durante os testes | dinheiro real num jogo que vai ser zerado |
| Duelo com Diamantes e interruptores `_SANDBOX` | análise pendente; são de teste |

## 15. Decisões suas

Já decididas por você: F1 a F5. **D1 a D16 aprovadas em 2026-12-07 com a recomendação marcada** ("Aprovo D1 a D16"). A aprovação não executa lote, onda, commit, push nem reset.

| # | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Como aprovar | **Por lote e por onda** | por passo |
| D2 | Roleta: no lugar dos 30 dias ou além | **No lugar:** 3 Diamantes, 5%, 1 a cada 90 dias, só depois do Regional, giros grátis | além dos 30 dias |
| D3 | Prêmio mensal | **O do ciclo de 28 dias** | mês do calendário |
| D4 | Preços | **Dotinha+ 3 / 9 / 18; cada melhoria, vaga de deck, Baú e skin: 1** | vaga de deck mais cara |
| D5 | Comprado × ganho | **Mesmo uso, sem validade, ganho gasto primeiro** | validade para o ganho |
| D6 | Convivência enquanto a Central não cota por quantidade | **Sim** | esperar a Central |
| D7 | Saldo de teste **na estreia** | **Separar por origem, sem zerar** (emenda S1, 2026-12-07; antes: a Central zerava) | zerar o saldo de teste |
| D8 | Dotinha+ grátis permanente para quem cumpre tudo | **Aceitar nos testes** e rever antes da estreia | reduzir já |
| D9 | Data do ciclo no dev | **Segunda 04/01/2027** | outra segunda até 25/01 |
| D10 | Diamantes na Roleta e conversão no dev antes da análise jurídica | **Sim**, sem dinheiro real e com reset no fim | esperar a análise |
| D11 | Site próprio além do domínio novo | **Só a porta de entrada e a exportação agora** | começar o login próprio |
| D12 | Decisões D1 a D8, D11 e D12 do PLAN-072 | **Manter** | rever uma a uma |
| D13 | Como fazer o reset geral | **Instalação nova com banco vazio** no domínio novo | apagar os dados no banco atual |
| D14 | O que levar para o jogo novo | **Só Fundadores pagos e papéis de equipe** | levar também nicks e posts do Mural |
| D15 | Pacote Fundador comprado com dinheiro | **Conceder de novo** no jogo novo (vale para os dois resets) | reembolsar |
| D16 | Como zerar o dev agora | **A: banco vazio**, com backup, antes das ondas 1 a 4 | B: manter contas e nicks, esperando código e publicação |

## 16. Leitura da VPS (somente consulta)

Rode os comandos do PLAN-072 §10, os quatro abaixo e os três do fim desta seção (para montar o reset). Não mostram segredos; saem só contagens e nomes. Não há nada para copiar por `scp` nesta etapa.

```sh
sudo docker exec dota86-dev-api-1 python manage.py shell -c "from django.utils import timezone as T; from django.db.models import Count, Sum; from game.models import Player, WalletIntent, DiamondAccount, DiamondEntry, VipPurchase, Ledger; print('intents', list(WalletIntent.objects.values('product','state').annotate(n=Count('pk')))); print('diamantes', list(DiamondAccount.objects.values('sandbox').annotate(n=Count('pk'), s=Sum('balance')))); print('lancamentos', DiamondEntry.objects.count(), 'compras_vip', VipPurchase.objects.count()); print('mensal_pendente', Ledger.objects.filter(action='mission_monthly_pending').count()); print('dotinha_plus_ativo', Player.objects.filter(subscriber_until__gt=T.now()).count())"
```

```sh
sudo docker exec dota86-dev-worker-1 printenv | grep -E '^DOTA86_(WALLET|VIP)[A-Z_]*ENABLED=' | sort
```

```sh
sudo docker exec dota86-dev-api-1 python manage.py shell -c "from game.models import Player; print('fundadores', Player.objects.filter(founder_since__isnull=False).count())"
```

```sh
sudo docker exec dota86-dev-api-1 python manage.py shell -c "from game.models import Player; print('playtesters', [(p.pk, p.nick) for p in Player.objects.filter(playtester=True)])"
```

O nome do contêiner do worker é uma suposição; use o que o `docker ps` mostrar.

Para o reset (§9-A), também só de consulta:

```sh
cd /opt/dota86-dev
sudo docker compose -f compose.yaml -f compose.pilot-dev.yml -f compose.wheel-dev.yml --env-file .env --env-file .env.pilot-social --profile pilot-social config --services
sudo docker volume ls --filter name=dota86
sudo ls -1t ~/atena-ops | head
```

## 17. Pendências e o que não foi conferido

- **BLOCKING para ondas 1 a 6:** leitura da VPS.
- **BLOCKING para zerar o dev:** leitura da VPS, D16 e o seu "pode zerar" na hora.
- **BLOCKING para a onda 8:** Central cotando por quantidade.
- **BLOCKING para a estreia:** recargas encerradas, D7, D13 a D15, análise do §12 e revisão de propriedade intelectual.
- **BLOCKING para L1:** suas decisões D4 e D6. **Para L2:** D2, D3, D5.
- Não consultei a VPS, não abri o site e não rodei testes.
- A renovação semanal e a recarga Pix desligada vêm de registros no repositório do site; o estado atual quem confirma é a conversa dele.

## 18. Pedido do dono no teste da onda 8 (2026-12-08): botões de confirmar

Palavras do dono: "adicione ao plano: botões de confirmar estão ruins". **Registrado; sem autorização para implementar.**

- Visto na imagem enviada: confirmação "Dotinha+" por 3 Diamantes, no dota86-dev (`fa4e6f51f24c`). A janela ocupa quase
  toda a altura da tela, com o texto e os botões no topo e um grande vazio abaixo; "Cancelar" quase não parece botão.
- A leitura do defeito acima é da assistente; a causa não foi investigada, nem se outras confirmações têm o mesmo.
- Lote próprio (**L6**): levantar as telas com confirmação, corrigir o componente, conferir no computador e no celular.
  Aceite: playtest do dono. Não entra no meio da ativação.
- O PLAN-DOTA86-074 (melhorias de menu, loja e oficina) não trata disto, pela busca feita; se o dono preferir, o item
  passa para lá.
