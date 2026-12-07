# B-004 · Preço do Dotinha+ e crédito das missões na Central

O Dotinha86 calcula elegibilidade para 3 Marizetes em um mês civil completo de missões. O resgate local cria um registro `mission_monthly_pending` com período, valor e chave de operação. A interface mostra o crédito como pendente. O transporte de carteira presente nesta árvore permite registrar intenções de compra, confirmar e receber eventos de entrega. A integração de créditos novos depende do contrato da Central.

## Preços acordados no jogo

O pacote `1910dd2eb8d7`, publicado no `dota86-dev` para B-006 a B-009, mantém `VIP_MONTH_PRICE = 5` e não inclui `api/game/missions.py`. A tela lê o catálogo do backend local, o que explica os valores 5/15/30 relatados pelo usuário. A árvore de trabalho do B-004 foi conferida com os preços 3/9/18. As cotações atuais da Central ainda não foram verificadas.

| Produto | Preço em Marizetes | Benefício |
| --- | ---: | ---: |
| `dota86_vip` | 3 | 30 dias |
| `dota86_vip_3m` | 9 | 90 dias |
| `dota86_vip_6m` | 18 | 180 dias |

Atualizar a tabela de preços da Central e conferir a cotação para os três produtos. A compra iniciada deve manter a cotação registrada, inclusive se houver mudança na configuração durante a validade da intenção. O jogo recusa uma nova confirmação cujo preço registrado diverge do catálogo local. Entregas já iniciadas seguem o fluxo de reconciliação.

A cópia local do pacote Central `2.0-rc6j` ainda exporta 5/15/30 em `/app/domain/dota86-wallet-lab.mjs`. Nessa cópia, a confirmação consulta novamente a tabela de preços e aplica o valor em vigor nesse momento. A troca precisa preservar as cotações abertas ou esperar que expirem antes de ativar os valores novos. O SSH do executor recebeu `Permission denied` na conexão. A imagem ativa e os valores efetivos devem ser conferidos por leitura no contêiner `central` em `/opt/marizverso-2.0` antes de preparar a atualização.

O usuário confirmou no contêiner ativo os valores 5/15/30. Foi preparado o patch local `.atena/generated/b004-central-price/central-rc6j-b004-precos.patch` contra a cópia rc6j, com 3/9/18 e as expectativas do verificador atualizadas. Passaram a aplicação em cópia isolada e o `node --check` dos dois arquivos. Pendente conferir a imagem e os arquivos no servidor, rodar o verificador da carteira em ambiente isolado e coordenar a troca com o B-004. O patch só trata do preço.

A VPS confirmou a imagem saudável `marizverso-central:2.0-rc6j` e os dois SHA-256 idênticos aos da base do patch. O pacote de ensaio `.atena/generated/b004-central-price/Central-rc6j-B004-precos-qa.tar` tem SHA-256 `b570639f879053993f53c05e5e0056c11ba046cb58ae77dd6c1139949387b48a`. O Dockerfile verifica os hashes novamente durante o build. O teste usa a imagem `marizverso-central:2.0-rc6j-b004-precos-qa`, sem rede nem volume de produção, com banco sintético em `tmpfs`. Build e teste aguardam execução na VPS.

O build do primeiro pacote passou na VPS. O verificador falhou na primeira compra porque três asserções esperavam saldo 167 em vez de 197 após o débito inicial de 3. O saldo 167 é esperado apenas após a segunda compra de 30 dias, quando o saldo já caiu para 170. Corrigido apenas o verificador no pacote `Central-rc6j-B004-precos-qa-r2.tar`, SHA-256 `49a23840871b8c9ea135af2d6171440794968ddd2779dac7b34083597b41ef87`. A aplicação do patch e a sintaxe passaram novamente. O ensaio corrigido aguarda execução.

O ensaio r2 na VPS passou com `PASS_DOTA86_WALLET_PROTOCOL` e 86 verificações. A imagem testada é `marizverso-central:2.0-rc6j-b004-precos-qa-r2`, manifesto OCI `sha256:a098cd742ff6a983c7fbf962ef2e600e5557ee789ac667d0c484dc62d31945e5`. O ensaio cobriu cotação, débito 3/9/18, repetição sem débito duplo, entrega, compensação e melhorias por 1 Marizete.

O patch `.atena/generated/b004-central-price/Dota86-B004-precos.patch` parte do commit publicado `1910dd2eb8d7` e inclui somente preços, recusa de cotação divergente, testes e a fixture do Manual. A aplicação isolada e a sintaxe Python passaram localmente. A validação Django isolada e a publicação coordenada estão pendentes. A integração do crédito das missões continua em uma frente separada.

Os 14 testes Django de carteira, pacotes e catálogo passaram em PostgreSQL no Compose isolado do usuário. Uma cópia separada foi congelada no commit local `643e3e05579d17fe66773322d38dc3c228985982`, com a mesma árvore Git da cópia testada. O pacote `Dota86-643e3e05579d.tar` tem SHA-256 `b9e7b6fc247961690d1c2fa28c3c3146c6322711d020bc0f4d422dd50e195074` e mantém a migração final 0047. Foi gerado sem build de produção local e pode reutilizar o tar de arte oficial já na VPS. A publicação aguarda autorização para a troca coordenada. A estratégia proposta é pausar novas compras do Dotinha86, deixar as cotações antigas expirarem, trocar os dois serviços e retomar compras após conferir a paridade. Em caso de retorno, restaurar os dois serviços com compras pausadas até verificar a paridade anterior.

O usuário autorizou a publicação coordenada dos preços. O SSH do executor voltou a receber `Permission denied` ao abrir a conexão. A operação segue pelo terminal do usuário. A primeira etapa é enviar o pacote do jogo e conferir os dois tar, a imagem da Central já ensaiada e o commit ativo do jogo antes de pausar novas compras.

A VPS confirmou os hashes dos dois tar, a imagem da Central ensaiada `sha256:a098cd742ff6a983c7fbf962ef2e600e5557ee789ac667d0c484dc62d31945e5` e o jogo em `1910dd2eb8d7`. Para a pausa, bloquear temporariamente POST de criação e confirmação de intenções no Nginx do jogo. A API antiga marca a intenção como `confirming` antes de consultar a configuração da carteira, então desligar só a flag na API não é a opção escolhida. A pausa no Nginx permite a leitura da carteira e a reconciliação pelos workers. Aguardar 16 minutos após comprovar o bloqueio para cobrir o prazo de 15 minutos com margem e conferir operações pendentes antes da troca.

A sonda pública confirmou saúde HTTP 200 e bloqueio HTTP 503 para abrir cotação. A VPS marcou a troca como elegível às 04:05:44 (Brasília). A ordem definida é publicar o jogo primeiro, refazer as sobreposições e manter o bloqueio no Nginx. O jogo novo recusa cotações de Plus com preço divergente. A Central é trocada e verificada antes de remover o bloqueio.

O primeiro tar do jogo foi recusado antes de trocar os serviços porque declarava arte procedural. O tar corrigido mantém o commit e os arquivos do jogo e declara o pacote de arte oficial já na VPS. SHA-256 corrigido: `3bab1cf39adf86e5652b349b8502cf1e8f1c400792af7dd47d58828099ae60eb`.

A VPS publicou o Dotinha86 `643e3e05579d` às 08:28:10 de 06/12/2026 (Brasília). O backup com cópia externa passou, não havia migrações pendentes, as sondas públicas e a arte oficial passaram e os workers foram iniciados. A conferência final confirmou 3/9/18 no catálogo do jogo e HTTP 503 para cotação. A próxima ação é publicar a imagem ensaiada da Central com suas labels públicas, após backup validado, e verificar a paridade antes de reabrir as compras.

Em 06/12/2026, a Central foi publicada com a imagem ensaiada. O backup `central-20261206T113131Z.tar` passou com cópia externa. O contêiner ficou saudável, as sondas passaram e o catálogo da Central retornou 3/9/18. O checkout do Dotinha86 ainda retornava HTTP 503 por causa da pausa planejada. Falta retirar a sobreposição do Nginx e testar uma cotação autenticada sem confirmar a compra.

A remoção da sobreposição recriou o contêiner web, que voltou saudável. A sonda pública de saúde passou e a requisição de cotação anônima retornou HTTP 403, confirmando a retirada do bloqueio temporário HTTP 503. Falta o teste de cotação com sessão autenticada.

O usuário confirmou a cotação autenticada de 30 dias por 3 Marizetes. A publicação de preços 3/9/18 e a reabertura do checkout estão aceitas. A validação em produção cobriu a cotação, sem uma compra real registrada neste ensaio. O crédito mensal das missões continua pendente.

## Convênio de crédito mensal a confirmar

- A Central aplica exatamente 3 Marizetes para o identificador federado da conta e o início do mês civil. A origem é o resgate confirmado pelo Dotinha86.
- Idempotência e deduplicação por conta, mês e origem do prêmio. Uma nova tentativa após resposta perdida devolve o recibo anterior. A mesma chave com valor ou destino divergente gera conflito.
- A operação precisa ser recuperável enquanto existir pendência local. A transação do jogo grava a origem, a chave e o período. A Central credita e devolve um recibo verificável. O jogo só então pode marcar o prêmio como entregue.
- Confirmar como o crédito se comporta na renovação semanal da carteira de teste. Validar a cobrança do Plus e o resgate em uma carteira de teste, incluindo o período imediatamente antes e depois do reset.

### Diagnóstico da integração mensal

- O jogo já calcula elegibilidade no mês civil de Brasília e grava um resgate pendente com identificador único por jogador e mês. O worker atual só entrega compras e a carteira da Central ainda não expõe uma operação de prêmio mensal.
- Proposta de contrato: o jogo registra destinatário federado, período e identificador da operação no resgate. O worker envia o pedido à Central. A Central valida a conta, aplica o valor fixo de 3 e grava um recibo estável, com unicidade por conta e mês. O jogo confirma a entrega só após validar o recibo. Uma tentativa após timeout reaproveita a operação original.
- A implementação local da renovação semanal da Central repõe o saldo de teste em um valor fixo. Creditar o prêmio no saldo atual, sem registrar sua origem para a renovação, permite que o próximo reset absorva os 3 Marizetes. Recomenda-se preservar o saldo ainda não gasto desse prêmio no reset de teste. A regra econômica de sobrevivência ao reset aguarda decisão.

## Aceite de ponta a ponta

Simular dois pedidos do mesmo prêmio e uma interrupção após o crédito central. Comprovar uma única entrada de 3 Marizetes lembrada em auditoria e um recibo consistente. Depois comprar 30 dias com esses 3 Marizetes e verificar a entrega da assinatura uma única vez.
