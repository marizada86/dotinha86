Atena, elabore um plano com suas recomendações para o Dotinha86 (`D:\dev\marizverso\games\dota86`) funcionar **todo com Diamantes** e, junto, subir e ligar o que ainda falta. Nesta conversa o pedido é **só o plano**: não mude código, não faça commit, push, publicação nem mexa na VPS ou em interruptores antes de eu aprovar. Responda em português, em linguagem simples.

## 1. O que eu decidi (07/12/2026)

- O **Diamante é a moeda paga do jogo**. Tudo o que hoje se compra com Marizetes passa a ser comprado com Diamantes.
- **Marizetes só servem para virar Diamantes** (registro atual: 1 Marizete = 1 Diamante, sem volta).
- O **prêmio mensal são 3 Diamantes**, no lugar de 3 Marizetes.
- O **prêmio da roleta é em Diamantes**.
- A conversão vale enquanto o Dotinha86 está no Marizverso. **Quando tiver site próprio, haverá só Diamante.** Quero a estrutura pronta para isso desde já.

Isto revisa o PLAN-DOTA86-072 (decisões D9 e D10), o PLAN-DOTA86-060 e o que o Manual, o Guia e as telas dizem sobre Marizetes. Mostre o que muda em cada um. Não promova nada a canon sem minha aprovação.

## 2. Base já levantada

Leia `.atena/vault/drafts/PLAN-DOTA86-072-subir-e-ligar-r1.md` (inventário, interruptores, ondas e leitura da VPS). Confira o que puder ter mudado: `git status`, `git log origin/main..HEAD`, outras conversas, evidências mais novas. Se eu já tiver enviado a leitura da VPS, use-a; se não, peça.

O que foi visto no código em 07/12 (confirme antes de usar):

- Já existe carteira de Diamantes local: saldo, reserva e histórico com origem e referência (`api/game/diamonds.py`, migração `0048`), ligada ao jogador do jogo.
- Já existe a Loja VIP em Diamantes (Dotinha+ por 3, 9 e 18; parte das melhorias por 1; Melhoria do Baú; skin Brasa), publicada e desligada.
- A **conversão real não existe**: `api/game/wallet.py` (`conversion_provider`) recusa fora do ambiente local. A Central ainda não cota por quantidade nem comprova a origem do saldo (`evidence/DIAMANTES-060-B011.md`).
- **Ligar a Loja VIP hoje pararia a venda**: os produtos migrados deixam de aceitar Marizetes e ninguém consegue obter Diamantes.
- Várias melhorias ainda são vendidas por 1 Marizete e não estão na Loja VIP.
- O ciclo de missões de 28 dias (desligado, `DOTA86_MISSIONS_CYCLE_START`) já dá 3 Diamantes na 4ª semana. O programa antigo, ativo, oferece 3 Marizetes pelo mês completo, que a Central não credita; janeiro de 2027 é o primeiro mês elegível.
- A Roleta **não tem hoje prêmio em Marizetes nem em Diamantes** (`engine/dota86/wheel.py`). O prêmio de maior valor são 30 dias de Dotinha+ (5%, no máximo um a cada 90 dias). Os giros são grátis.

## 3. O que o plano de Diamantes precisa resolver

1. **Mapa completo** de onde entra Marizete (produtos, preços, telas, textos, Manual, Guia, notas, métricas, painel do site) e o destino de cada um em Diamantes.
2. **Origem dos Diamantes separada do uso.** O jogo gasta Diamantes sem saber de onde vieram. A entrada é uma peça trocável: hoje, conversão de Marizetes pela Central; no site próprio, compra direta. Trocar de site não pode mexer em saldo, preços, lojas nem histórico.
3. **O que prende o jogo ao Marizverso** além do pagamento (login, painel, métricas, avisos, Discord): liste e diga o que preparar agora e o que deixar para depois. Não construa o site próprio nem escolha provedor de pagamento neste plano.
4. **Diamante comprado × Diamante ganho** (missão, roleta): o histórico precisa distinguir. Recomende se há alguma diferença de uso ou validade.
5. **Dependências da Central** para a conversão, incluindo o reset semanal das Marizetes. Redija o pedido para a conversa do site. Diga o que dá para entregar antes dela responder.
6. **Transição:** compras e cotações abertas em Marizetes, Dotinha+ e melhorias já adquiridos, saldos atuais e prêmio mensal já pedido. Ninguém pode perder o que pagou.
7. **Ordem de ligar**, sem nenhum momento em que o jogador fique sem como comprar ou com Diamantes sem onde gastar.
8. **Economia:** quantos Diamantes grátis um jogador junta por mês somando missões e roleta, e o que isso compra. Mostre o número antes de recomendar. Não calibre nem rebalanceie o resto.
9. **Riscos** a analisar antes de publicar: moeda paga como prêmio de sorteio, público menor de idade, e o duelo com Diamantes (continua fechado até análise jurídica). Não dê parecer jurídico; diga o que precisa ser analisado.

Perguntas que quero ver como decisões, com recomendação:

- Na Roleta, os Diamantes **substituem** o prêmio de 30 dias de Dotinha+ ou **entram além** dele? Quantos, com que chance e limite? (Ponto de partida a avaliar: 3 Diamantes no lugar dos 30 dias, mesma chance e mesmo limite de 90 dias. Giros continuam grátis e não são vendidos.)
- O prêmio mensal passa a ser o do ciclo de 28 dias ou continua pelo mês do calendário?
- Preço em Diamantes de cada produto que hoje custa Marizete.

## 4. Subir e ligar o resto

Mantenha as ondas do PLAN-DOTA86-072 para o que não depende de Diamantes (Comunidade, Mural, Patrocínio) e diga onde as ondas de Diamantes entram. Não atrase aquelas por causa destas.

## 5. O que o plano precisa trazer

1. Inventário em tabela: item, onde está (sem commit, commitado, no GitHub, publicado, ligado), prova e o que trava.
2. Para cada coisa a ligar: o que o jogador passa a ver, interruptor e como chega ao contêiner na VPS, pré-requisitos, efeito na economia, como conferir e como desligar.
3. Lotes e ondas, da mais segura para a mais arriscada, cada um com aceite e autorização próprios. Diga o que não pode entrar junto.
4. O que você recomenda não ligar agora e por quê.
5. Minhas decisões numeradas, cada uma com a recomendação marcada, e no fim uma única pergunta.

Salve em `.atena/vault/drafts/`.

## 6. Cuidados

- `.atena/add.yaml`: commit, merge, publicação e dependência nova pedem minha aprovação, por lote. Nunca faça stage de arquivos de outra sessão.
- O empacotador (`tools/package_prod.py`) exige arquivos rastreados limpos; com trabalho alheio, gere de um clone limpo.
- O SSH do assistente para a VPS é recusado: eu rodo os comandos. Entregue o PowerShell só com `cd` e `scp` (sem `ssh`) e os comandos da VPS em bloco separado. Peça leitura (somente consulta, sem segredos) antes de montar comandos que alteram algo.
- O atualizador usa só o `compose.yaml` do kit. Depois dele, reaplicar `compose.pilot-dev.yml` e `compose.wheel-dev.yml` com `.env.pilot-social` e o perfil `pilot-social`. Não reaplicar `compose.b004-wallet-pause.yml`.
- Reset das contas: só quando eu pedir.
- Não rodar `tools/import_career_phases.py`.
