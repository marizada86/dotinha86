---
id: PLAN-DOTA86-073
title: Tudo em Diamantes, e subir e ligar o que falta
status: DRAFT r1 (2026-12-07). Nada aprovado nem executado.
approval_mode: per-batch (pedido do dono: cada lote e onda com autorização e aceite próprios)
revisa: PLAN-DOTA86-072 r1 (D9, D10 e onda 5); PLAN-DOTA86-060 r6 (B-004, B-012, B-013)
participação: Atena, sozinha, em sequência. Sem consulta aos procedimentos de especialistas e sem revisão independente.
levantado em: 2026-12-07, HEAD `06da496`.
---

# PLAN-DOTA86-073 · Dotinha86 em Diamantes

## 0. O essencial

1. **Hoje todo Marizete é crédito de teste.** Pelo registro, a Central devolve o saldo de cada conta a 100 toda quinta (`weekly.py`, SPEC-018), e a recarga com dinheiro (Pix) está pronta no site, mas desligada (`SPEC-DEPOSITO-PIX-20261203`). Converter 1:1 agora daria **100 Diamantes grátis por semana**, permanentes. A conversão só abre depois que o site encerrar a renovação semanal.
2. **Dá para ligar os Diamantes antes disso.** Com uma mudança pequena no código, a Loja VIP abre **convivendo** com as Marizetes: quem ganhou Diamantes gasta, quem quer comprar continua comprando. Roleta e ciclo de missões podem passar a pagar Diamantes sem esperar a Central.
3. **As Marizetes só deixam de comprar no dia em que a conversão ligar.** Assim ninguém fica sem como comprar.
4. **Comunidade, Mural e Patrocínio não esperam nada disto.**
5. **Urgente:** conferir o `janitor` antes de **08/12, 16:05**, quando vencem os itens quebrados.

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
| D10 | decidir o prêmio mensal antigo em janeiro | começar o ciclo antes de 31/01; nenhum prêmio em Marizetes chega a ser devido |
| Onda 5 | bloqueada pela Central | vira as ondas 5 a 8; só a 8 depende da Central |
| §8 "não ligar Loja VIP" | a venda pararia | vale para o código atual; o Lote L1 remove o motivo |
| D1 a D8, D11 a D13 | | **continuam como estavam** |

### PLAN-DOTA86-060

| Lote | Mudança |
|---|---|
| B-004 | o "crédito mensal de 3 Marizetes" deixa de existir; sai a dependência da Central para o prêmio |
| B-011 | mantido; a conversão real passa a exigir o fim do crédito de teste |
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
- Trocar o `sandbox` fixo por saldo real, com atestado de origem no recibo.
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
| Cadastro, 18 anos, política de privacidade, exclusão de conta (do site) | incluir na análise (§11) | |
| Fundador (Pix direto ao dono) | nada | decidir se continua |

## 7. Central: o que depende dela

Pedido pronto para colar: [PEDIDO-para-conversa-do-site-diamantes-dota86-r1](PEDIDO-para-conversa-do-site-diamantes-dota86-r1.md).

**Antes da resposta dá para entregar:** L1, L2, L4 (menos o bloco de conversão), L3 contra provedor simulado, e as ondas 5 a 7.
**Só depois:** conversão real e fim da venda em Marizetes (onda 8).

## 8. Transição: ninguém perde o que pagou

| Situação | Tratamento |
|---|---|
| Cotação aberta em Marizetes (vale 15 min) | pode confirmar pelo preço e moeda originais |
| Compra confirmando ou sem entrega | o worker conclui; enquanto isso o mesmo benefício fica bloqueado em Diamantes (já existe) |
| Dotinha+ ativo | mantém os dias; compra nova soma |
| Melhorias já adquiridas (Marizetes, Fragmentos, jogo, Fundador) | ficam; o pacote do Baú só acrescenta o que falta. Sem devolução de diferença |
| Saldo de Marizetes | fica na Central; nada é convertido sozinho |
| Prêmio mensal já registrado (`mission_monthly_pending`) | creditar 3 Diamantes uma vez, com a mesma referência. Esperado: **nenhum** (dezembro é transição); confirmar na leitura |
| Quem ganhou 30 dias na Roleta há menos de 90 dias | a espera continua contando para o prêmio novo |
| Reset de contas | não faz parte deste plano. Se um dia pedir, Diamante comprado **nunca** é apagado |

## 9. Lotes e ondas

### Lotes de código (só local, sem publicar)

| Lote | Entrega | Aceite |
|---|---|---|
| **L1** Loja VIP completa e convivência | 7 melhorias e vaga de deck na loja (Motor da roleta só com a Roleta ligada); loja aberta **sem** desligar as Marizetes | com conversão desligada, cada produto pode ser comprado pelos dois meios, uma cobrança por compra, sem entrega dupla de melhoria; testes em PostgreSQL; seu playtest |
| **L2** Prêmios em Diamantes | Roleta (interruptor novo `DOTA86_WHEEL_DIAMONDS`, só vale com a Loja VIP), prêmio mensal em Diamantes, métricas, exclusão de conta, Manual, telas, nota | com o interruptor desligado, tudo como hoje; chances da tela iguais às do servidor; giro repetido não paga duas vezes; seu playtest |
| **L3** Porta de entrada | §4, com provedor simulado | trocar de porta nos testes sem mudar saldo, preço ou histórico; conversão recusada com a porta fechada |
| **L4** Fim das Marizetes como compra | textos e telas do §3, bloco "Converter", fim da venda ligado à porta | com a porta aberta não existe botão de compra em Marizetes; com ela fechada, a convivência volta |

Cada lote tem autorização, aceite e commit próprios. **Não começar antes de gerar o pacote do Mural**, ou gerar o pacote de um clone limpo do commit do Mural.

### Ondas (da mais segura à mais arriscada)

| Onda | O que é | Depende de Diamantes? |
|---|---|---|
| 0 | arrumar a casa (leitura da VPS, `janitor`, commits restantes, push) | não |
| 1 | ligar a Comunidade | não |
| 2 | publicar o Mural desligado | não |
| 3 | ligar o Mural | não |
| 4 | ligar o Patrocínio | não |
| 5 | publicar L1 e L2 desligados | sim |
| 6 | ligar a Loja VIP em convivência | sim |
| 7a | ligar os Diamantes da Roleta | sim |
| 7b | ligar o ciclo de missões | sim |
| 8 | ligar a conversão e encerrar a venda em Marizetes | **Central** |

As ondas 1 a 4 seguem o PLAN-072 §6, sem alteração. Se os lotes ficarem prontos antes, a onda 5 pode vir antes da 4.

**Não podem entrar juntos:** publicar pacote e ligar interruptor; Patrocínio e ciclo de missões (duas mudanças de economia); 7a e 7b; Loja VIP e conversão; conversão e fim da renovação semanal (o site primeiro, conferido); reset de contas com qualquer onda.

**Regra de segurança:** depois da onda 7a, **a Loja VIP não é mais desligada**, ou os Diamantes ficam sem onde gastar. Para pausar, desliga-se a origem (Roleta, ciclo ou porta).

### Ficha do que será ligado

**Como o interruptor chega à API (todas):** pelo registro, linha em `secrets/api.env` e recriação da `api` com os três compose, `.env`, `.env.pilot-social` e o perfil `pilot-social` (PLAN-072 §5). **A confirmar na leitura**, inclusive se os workers leem o mesmo arquivo: a onda 8 depende do worker da carteira. Não usar `compose.b004-wallet-pause.yml`.

| Onda | O jogador vê | Interruptor | Pré-requisitos | Economia | Conferir | Desligar |
|---|---|---|---|---|---|---|
| 1, 3, 4 | ver PLAN-072 §6 | `DOTA86_COMMUNITY_ON`, `_POSTS_ON`, `_SPONSORSHIP_ON` | idem | idem | idem | idem |
| 6 | Loja VIP no menu, saldo de Diamantes no topo, preços em Diamantes (Marizetes ainda compram) | `DOTA86_VIP_SHOP_ENABLED=1` (nunca o `_SANDBOX`) | L1 publicado, migração `0049` | nenhuma: ainda não há Diamantes | loja abre com saldo 0; compra em Marizetes continua; botões trancados do baú | `0` (seguro só antes da 7a) |
| 7a | 3 Diamantes na roda no lugar de 1 mês de Dotinha+ | `DOTA86_WHEEL_DIAMONDS=1` (novo) | onda 6 | até ~12 Diamantes/ano por jogador; sai o mês grátis | tabela de chances, um giro, histórico da loja | `0`: volta o mês de Dotinha+; Diamantes já ganhos ficam |
| 7b | ciclo de 28 dias; 55 Fragmentos por diária; baús e Fragmentos por semana; 3 Diamantes na 4ª | `DOTA86_MISSIONS_CYCLE_START=2027-01-04` | onda 6; aviso no Início uma semana antes | **a maior mudança:** saem os 60 Pontos semanais; entram de 4.626 a 5.286 Fragmentos, 6 baús e 3 Diamantes por ciclo (medida do B-013) | primeira diária credita uma vez; painel e Relógio | antes da data: apagar a linha. Depois: evitar; prêmios de ciclo não resgatados somem da tela |
| 8 | "Converter Marizetes"; compra só em Diamantes | `DOTA86_DIAMOND_SOURCE=marizetes` (novo) | resposta da Central, renovação encerrada, L3 e L4 publicados, análise do §11 | passa a haver Diamante comprado | cotar, converter 1, comprar, repetir; compra antiga pendente concluída | vazio: volta a convivência; Diamantes convertidos ficam |

## 10. Diamantes grátis: o número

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

**Recomendação:** manter os 3 que você decidiu, sem calibrar nada agora, e rever com dados depois de 2 ciclos, antes de cobrar dinheiro.

## 11. Riscos para analisar (sem parecer jurídico)

| Tema | O que precisa ser analisado | Quando |
|---|---|---|
| Moeda paga como prêmio de sorteio | giro grátis e não vendido, mas o prêmio é a mesma moeda que se compra; chances exibidas; limite de 90 dias | antes da onda 8 e de abrir ao público |
| Menores de idade | sorteio, compra, Dotinha+ que acelera; hoje o 18+ é só confirmação na recarga do site; regras de proteção de crianças e adolescentes em jogos | idem |
| Doação que vira moeda de jogo | se é doação ou venda; reembolso e arrependimento; imposto; validade; encerramento do serviço | antes da onda 8 |
| Migração para site próprio | consentimento para levar dados e saldos | antes do site próprio |
| Duelo com Diamantes | aposta, comissão, sorte × habilidade | **continua fechado** |
| Imagens, nomes e logos | pendência antiga de propriedade intelectual, agora com venda | antes da onda 8 |

## 12. Inventário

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
| Conversão real | **não existe** | `wallet.py` | L3, Central, fim do crédito de teste |
| Duelo com Diamantes | só local | `diamond_pvp.py` | análise jurídica |
| 21 commits | só locais | git | autorização de push |
| Arte SPEC-061, `art/prompts/`, MMR, vínculo do Discord, calibração, 9 bônus de item | como no PLAN-072 §4 | idem | fora deste plano |

## 13. O que recomendo não ligar agora

| O quê | Por quê |
|---|---|
| Loja VIP com o código atual | para a venda e não há Diamantes |
| Roleta ou ciclo pagando Diamantes antes da Loja VIP | Diamantes sem onde gastar |
| Conversão com a renovação semanal ligada | 100 Diamantes grátis por semana |
| Recarga Pix do site antes da conversão pronta | dinheiro real entrando sem o caminho conferido; o pedido pede coordenação |
| Duelo com Diamantes e interruptores `_SANDBOX` | análise pendente; são de teste |

## 14. Decisões suas

| # | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Como aprovar | **Por lote e por onda** | por passo |
| D2 | Roleta: no lugar dos 30 dias ou além | **No lugar:** 3 Diamantes, 5%, 1 a cada 90 dias, só depois do Regional, giros grátis | além dos 30 dias (dobra o valor do prêmio) |
| D3 | Prêmio mensal | **O do ciclo de 28 dias** (já pronto e aceito; 6 de 7 dias) | mês do calendário: exige todos os dias; até 36 por ano; sem os baús e Fragmentos do ciclo |
| D4 | Preços | **Dotinha+ 3 / 9 / 18; cada melhoria, vaga de deck, Baú e skin: 1** | preço maior para vaga de deck |
| D5 | Comprado × ganho | **Mesmo uso, sem validade, ganho gasto primeiro** | validade para o ganho |
| D6 | Convivência (Loja VIP antes da conversão, Marizetes ainda comprando) | **Sim** | esperar a Central para tudo |
| D7 | Marizetes de teste | **Não convertem;** a conversão só abre com a renovação encerrada e os saldos de teste zerados ou separados pela Central | a Central comprovar a origem de cada parte do débito (mais complexo) |
| D8 | Dotinha+ grátis permanente para quem cumpre tudo | **Aceitar por ora** e rever após 2 ciclos | reduzir o ganho antes de ligar |
| D9 | Data do ciclo | **Segunda 04/01/2027**: nenhum mês antigo chega a ser devido | outra segunda até 25/01; depois disso o L2 paga o mês em Diamantes |
| D10 | Ligar os Diamantes da Roleta no dev antes da análise jurídica | **Sim, só no dev**, sem moeda comprada | esperar a análise |
| D11 | Site próprio | **Só a porta de entrada e a exportação agora** | começar o login próprio |
| D12 | Decisões D1 a D8 e D11 a D13 do PLAN-072 | **Manter** | rever uma a uma |

## 15. Leitura da VPS (somente consulta)

Rode os comandos do PLAN-072 §10 e mais estes dois. Não mostram segredos; saem só contagens e nomes. Não há nada para copiar por `scp` nesta etapa.

```sh
sudo docker exec dota86-dev-api-1 python manage.py shell -c "from django.utils import timezone as T; from django.db.models import Count, Sum; from game.models import Player, WalletIntent, DiamondAccount, DiamondEntry, VipPurchase, Ledger; print('intents', list(WalletIntent.objects.values('product','state').annotate(n=Count('pk')))); print('diamantes', list(DiamondAccount.objects.values('sandbox').annotate(n=Count('pk'), s=Sum('balance')))); print('lancamentos', DiamondEntry.objects.count(), 'compras_vip', VipPurchase.objects.count()); print('mensal_pendente', Ledger.objects.filter(action='mission_monthly_pending').count()); print('dotinha_plus_ativo', Player.objects.filter(subscriber_until__gt=T.now()).count())"
```

```sh
sudo docker exec dota86-dev-worker-1 printenv | grep -E '^DOTA86_(WALLET|VIP)[A-Z_]*ENABLED=' | sort
```

O nome do contêiner do worker é uma suposição; use o que o `docker ps` mostrar.

## 16. Pendências e o que não foi conferido

- **BLOCKING para ondas 1 a 6:** leitura da VPS.
- **BLOCKING para a onda 8:** resposta da conversa do site e análise do §11.
- **BLOCKING para L1:** suas decisões D4 e D6. **Para L2:** D2, D3, D5.
- Não consultei a VPS, não abri o site e não rodei testes.
- A renovação semanal e a recarga Pix desligada vêm de registros no repositório do site; o estado atual quem confirma é a conversa dele.
- Não conferi se a volta de conta de playtester (reset) mexe na espera da Roleta.
