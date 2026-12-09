---
id: PLAN-DOTA86-072
title: Subir e ligar o que falta no Dotinha86
status: DRAFT r1 (2026-12-07). Nada aprovado nem executado.
approval_mode: per-batch (cada onda é um lote, com autorização e aceite próprios)
papéis consultados: Atena (plano), Indiano (código, interruptores, deploy), Miyazaki (economia e playtest). Execução em sequência pelo mesmo assistente, sem revisão independente.
levantado em: 2026-12-07, por volta de 16:15 (Brasília). HEAD `11f0a23`.
---

# PLAN-DOTA86-072 · Subir e ligar o que falta

## 0. Resumo

- No ar: `3191fc4` (migrações até `0057`), segundo o log que você enviou. Não consultei a VPS.
- Só o **Mural** ainda não foi commitado nem publicado. Os quatro lotes estão feitos; falta o seu playtest.
- **Comunidade** e **Patrocínio** já estão publicados: ligar não pede pacote novo.
- **Não ligue a Loja VIP.** Em produção ninguém consegue obter Diamantes, e ligá-la bloqueia a compra do Dotinha+ e de melhorias em Marizetes.
- O **Pacote Fundador** provavelmente está **ligado** no dev, ao contrário do que você anotou.
- Ordem: arrumar a casa → Comunidade → publicar o Mural desligado → ligar o Mural → Patrocínio. Missões em ciclo e Loja VIP esperam a Central.

## 1. Divergências entre as fontes

| Fonte diz | O que vale | Prova |
|---|---|---|
| Fundador desligado (sua lista e o roteiro r2) | **Ligado no dev em 03/12, até 02/01/2027, só para playtesters.** A linha fica em `secrets/api.env`, que o atualizador não troca. Estado atual: confirmar na leitura da VPS | `evidence/FUNDADOR-r1.md` |
| HANDOFF: Comunidade, Patrocínio, Relógio "sem publicação" | Publicados em `3191fc4` | git e `PUBLICACAO-070` |
| HANDOFF: PLAN-062 D, PLAN-067 e janitor "sem commit" | Commitados (`221ab38`, `e33c2e5`) | `git log` |
| HANDOFF: "próximo é o B-019 (Pro Net regional)" | Entregue pelos PLAN-069 e 070 e publicado | `59e1153` |
| PLAN-071: Comunidade não publicada | Publicada, desligada | `PUBLICACAO-070` |
| PLAN-071, lote D "aguarda aprovação" (estado de horas antes) | D feito hoje; falta playtest | `evidence/MURAL-071-D.md` |
| `DEPLOY.md` | Não lista Patrocínio, Mercado, Loja VIP, missões nem duelo; mostra carteira `0` no dev, e ela está ligada | `DEPLOY.md` |
| Planos 036, 039, 047, 054, 060 como "ativos" | Entregas já superadas por publicações; os registros não foram fechados | `state/conversations/*` |

## 2. Outras conversas

Nenhuma estava executando no momento da consulta.

| Conversa | Situação | Mexe em arquivos? |
|---|---|---|
| Funcionalidade de dicas da comunidade (Mural) | Esperando seu playtest | Terminou os lotes por volta de 16:14; é dona dos arquivos do Mural |
| Prompt para Gemini com Bíblia Visual | Esperando resposta sobre 9 bônus de item | Provável origem de `art/prompts/*` (pela data; não confirmei) |
| Limpeza da VPS | Encerrada; retoma a partir de 10/12 | Deixou a evidência sem commit |
| Análise do projeto pendente | Escreveu o prompt deste plano | Não |
| Imagens de jogadores; Patrocínio | Paradas | Não |

## 3. Git

- `main`: 19 commits à frente de `origin/main` (parado em 03/12). Sem push desta leva.
- Pelos nomes dos arquivos adicionados, não vi `.env`, chave, dump nem pacote nos 19 commits. Não li o conteúdo.
- `release/b005-dev` (worktree `D:/workspace/dota86-b005-dev`): 3 commits sem equivalente exato na `main`. O Mercado aberto a todos e a sobreposição do piloto estão na `main`; não comparei arquivo a arquivo. **Não fazer merge; manter como está.**
- `dota86/b007a`: sem commit fora da `main`.
- Sem commit: 23 arquivos modificados e os novos do Mural, `art/prompts/` (3), a evidência da limpeza, o prompt, este plano e o estado desta conversa.

## 4. Inventário

Legenda: **Pub** = publicado; **Lig** = ligado no dev.

| Item | Onde está | Prova | O que trava |
|---|---|---|---|
| Carreira até o TI | Pub, em uso | `PUBLICACAO-070` | Nada. Calibração adiada por você |
| Roleta | Pub e Lig | idem | Nada |
| Mercado (todos) | Pub e Lig | idem | Falta designar quem modera e confere a liquidação (B-005) |
| Carteira, pacotes, melhorias | Pub e Lig | idem e sua anotação | Compra não conferida depois da publicação |
| Elenco, Relógio, Defesa reservada, Decks, item quebrado | Pub, em uso | `PUBLICACAO-070` | `janitor` sem conferência de estabilidade |
| Comunidade | Pub, desligada | `598b8f5`, `COMUNIDADE-068` (playtest aceito) | Só autorização e conta no grupo Admin |
| Patrocínio | Pub, desligado | `73449e3`, `24cfd01`, `PATROCINIO-064-*` | Autorização; renda sem calibração |
| Mural | **Sem commit** | `MURAL-071-A` a `-D` | Playtest, texto da nota, commit, publicação |
| Pacote Fundador | Pub; **provavelmente Lig** | `FUNDADOR-r1` | Confirmar na VPS |
| Ciclo de missões | Pub, desligado | `MISSOES-060-B013` | Diamantes sem onde gastar; transição com a Central |
| Loja VIP, skin Brasa, Melhoria do Baú / Virar todas | Pub, desligadas | `LOJA-VIP-060-B012`, `BAU-060-B016` | Central (conversão) |
| Conversão Marizetes → Diamantes | Código fixo recusa fora do local | `wallet.py` (`conversion_provider`) | Central |
| Duelo com Diamantes | Só local, por desenho do código | `diamond_pvp.py` | Análise jurídica |
| Demais melhorias do B-012 | Não feitas | PLAN-060 | Preços seus |
| Calibração da Carreira | Não feita | PLAN-070, lote 3 | Seu pedido |
| 9 bônus de item que nunca entram na conta | Relato de outra conversa; **não verifiquei** | conversa do Gemini | Sua decisão (é rebalanceamento) |
| Arte SPEC-061 | DRAFT; T-001 a T-008 abertas | `specs/SPEC-DOTA86-061` | Revisão da bíblia visual e direitos de imagem |
| `art/prompts/` ITEM e PRO | Sem commit, DRAFT, fora das tarefas da SPEC-061 | arquivos | Idem |
| MMR por oponente (SPEC-019, M5.2 a M5.4) | Não construído, pelo último registro | HANDOFF 03/12 | Sua prioridade |
| Vínculo do Discord | Pedido escrito | PLAN-034 | Conversa do site |
| Playtest M1.4; PLAN-055 B-006; PLAN-057 S-004; PLAN-058 B-003 | Pendentes | estados das conversas | Você ou autorização |
| SPEC-052 (faixa do Fundador) | DRAFT sem resposta | `specs/SPEC-DOTA86-052` | A Comunidade já fixa o Fundador; reavaliar depois de ligá-la |
| Revisão de propriedade intelectual e fotos | Não feita | HANDOFF | Antes de lançamento aberto |
| `tools/import_career_phases.py` | Desatualizada | HANDOFF | Não rodar |
| Reset das contas | Não feito | memória do projeto | Só quando você pedir |
| VPS (fora do jogo) | A partir de 10/12 e até 31/12 há remoções; reinício pendente | evidência da limpeza | Janela própria |

## 5. Interruptores

| Variável | Hoje (registro) | Exige | Recomendação |
|---|---|---|---|
| `DOTA86_COMMUNITY_ON` | desligado | grupo `Dotinha86 · Admin` | **ligar (onda 1)** |
| `DOTA86_POSTS_ON` | não publicado | Comunidade ligada; migrações `0058`, `0059`; moderador | **ligar (onda 3)** |
| `DOTA86_SPONSORSHIP_ON` | desligado | conta não playtester para conferir | **ligar (onda 4)** |
| `DOTA86_WHEEL_ON`, `DOTA86_MARKET_ENABLED`, `DOTA86_MARKET_PILOT_IDS=*` | ligados | sobreposições | preservar |
| `DOTA86_WALLET_ENABLED`, `_BUNDLES_`, `_PERKS_` | ligados | federação, segredo, worker | preservar |
| `DOTA86_FOUNDER_ON` + `_UNTIL` | provável ligado | data final | confirmar e manter |
| `DOTA86_MISSIONS_CYCLE_START` | vazio | uma segunda-feira; início a partir de `DOTA86_MISSIONS_START` | não ligar |
| `DOTA86_VIP_SHOP_ENABLED` | desligado | `0049`; Diamantes obtíveis | não ligar |
| `DOTA86_VIP_SHOP_SANDBOX`, `DOTA86_PVP_DIAMONDS_SANDBOX`, `DOTA86_MATCH_ENGINE` | desligados | só valem no ambiente local | nunca na VPS |
| `DOTA86_METRICS_TOKEN`, `DOTA86_FOUNDER_TOKEN` | desconhecido | 32 bytes ou mais | só conferir se existem |

**Como um interruptor chega à API na VPS.** O `compose.yaml` da VPS é o do kit; o `docker-compose.prod.yml` do repositório não é usado lá. A cópia do kit que tenho é antiga e não declara estes interruptores. A API lê `secrets/api.env` (foi assim com o Fundador).

Recomendação, **se a leitura confirmar** que nenhum compose declara a variável: pôr a linha em `secrets/api.env`. Ela sobrevive ao atualizador. Cópia do arquivo antes; depois recriar só a `api` com os três compose (`compose.yaml`, `compose.pilot-dev.yml`, `compose.wheel-dev.yml`), `.env`, `.env.pilot-social` e o perfil `pilot-social`. Recriar só com o `compose.yaml` derruba Mercado e Roleta. A web não precisa de rebuild.

**Desligar:** tirar a linha (ou pôr `0`) e recriar a `api` do mesmo jeito.

## 6. Ondas

Cada onda: sua autorização → execução → conferência → seu aceite. Só então a próxima.

### Onda 0 · Arrumar a casa (não muda nada para o jogador)

1. **Leitura da VPS** (comandos na seção 10).
2. **Conferir o `janitor` antes de 08/12, por volta de 16:05**: é quando vencem os itens quebrados não consertados.
3. **Playtest do Mural** (roteiro em `evidence/MURAL-071-D.md`, em `http://127.0.0.1:5193`) e aceite do texto da nota `2026-12-07.6`.
4. **Commits**, cada grupo com sua autorização, sem misturar:
   - a) código do Mural, testes, `DEPLOY.md`, compose e nota (depois do playtest);
   - b) plano, evidências, estado do Mural e `HANDOFF.md`;
   - c) evidência da limpeza da VPS;
   - d) este plano, o prompt e o estado desta conversa;
   - e) `art/prompts/` (só se você confirmar; continua DRAFT).
5. **Push** da `main` para o GitHub privado. Não altera a VPS. Pode ser feito já com os 19 commits, antes do Mural, como cópia de segurança.

**Aceite:** você sabe o que está ligado de verdade; `janitor` sem erro; árvore sem arquivos rastreados modificados; GitHub em dia.

### Onda 1 · Ligar a Comunidade

- **O jogador vê:** página Comunidade no grupo Social, com contador; linha no Início; "Ver todos os avisos" abre a mesma página; avisos e Fundador fixados no topo; votações.
- **Pré-requisitos:** sua conta no grupo `Dotinha86 · Admin` (conferir na leitura; se ninguém estiver, preparo o comando, que é uma mudança de dados com autorização própria). Manual pronto; não há tarefa de fundo.
- **Nota de atualização:** a `2026-12-07.4` aparece no histórico, **mas não como novidade**, porque a `.5` já publicada está acima dela. Recomendo criar um aviso no Início (`manage.py notice add`, com link para `#/comunidade`), sem pacote novo.
- **Economia:** nenhuma. Votação é consultiva.
- **Conferir:** conta comum vota e troca o voto; sua conta vê Painel → Comunidade; enviar uma imagem real de até 900 KB (envio pelo navegador na VPS nunca testado).
- **Voltar atrás:** desligar. Votos e imagens ficam no banco; as rotas respondem 404 e os Avisos voltam a ser como antes.

### Onda 2 · Publicar o Mural desligado

- Pacote novo do commit do Mural, com `python -I tools/package_prod.py` (exige arquivos rastreados limpos; com trabalho alheio, gerar de um clone limpo, copiando `web/public/art/official/`).
- Antes: suíte da API, motor, `test:*` e build sobre o commit exato (na API, `DOTA86_FOUNDER_ON=` vazio); ensaio de `0057` → `0059` em PostgreSQL descartável.
- Publicação pelo atualizador, que faz backup; depois reaplicar as sobreposições, com `pilot-operations` e `janitor`. Não reaplicar `compose.b004-wallet-pause.yml`.
- Eu entrego o bloco PowerShell (`cd` e `scp`) e, separado, os comandos da VPS, já ajustados pela leitura.
- **O jogador vê:** nada.
- **Aceite:** `PASS dota86-dev atualizado`, `/api/health` 200, Comunidade, Roleta, Trocas e Leilão como antes.
- **Voltar atrás:** imagens `3191fc42278c`; as migrações só acrescentam.

### Onda 3 · Ligar o Mural

- **O jogador vê:** aba Mural na Comunidade (aberta por padrão), publicar dica ou ideia com imagem, curtir, denunciar; Manual; nota `.6` como novidade.
- **Pré-requisitos:** Comunidade ligada; migração `0058` dá a permissão de moderar a Admin e Moderador; **você modera**: nada aparece sem aprovação. Quem posta: conta com nick e 3 dias ou mais.
- **Economia:** nenhuma; curtida não dá prêmio.
- **Conferir:** publicar com **foto real de celular** (não testado, o nginx aceita até 1 MB), aprovar, recusar com motivo, denunciar até sair do ar, suspender. Os três últimos só passaram em testes automáticos.
- **Risco:** conteúdo de terceiros, sem análise jurídica, num site aberto a qualquer conta Marizverso. A imagem removida pode ficar até 1 hora no cache de quem já viu. As imagens aumentam banco e backup.
- **Voltar atrás:** `DOTA86_POSTS_ON=0`. Posts ficam no banco, ocultos.

### Onda 4 · Ligar o Patrocínio

- **O jogador vê:** painel no Início e no menu, o rendimento em cada carta do Elenco, tarefa no Guia, seção no Manual. Quatro janelas por dia (0h, 8h, 14h, 20h); guarda no máximo uma atrasada.
- **Pré-requisitos:** uma **conta que não seja playtester** (playtester não resgata nem vê a tarefa). Sem tarefa de fundo.
- **Nota:** a `2026-12-07.1` fica no histórico, sem destaque. Usar um aviso, como na onda 1.
- **Economia:** só Pontos, para todos, Dotinha+ igual ao gratuito. Registro: cerca de 16,6 Pontos por dia com 16 cartas. Há faixas decrescentes. **Valores sem calibração, por decisão sua**, e o painel de métricas não mede o Patrocínio.
- **Conferir:** resgatar, repetir (não paga duas vezes), ver o saldo e o valor por carta.
- **Voltar atrás:** desligar interrompe o rendimento. **Os Pontos já resgatados ficam**; só restaurando backup, o que apaga o resto do período. Por isso é a última.
- Se você pretende resetar as contas, peça **antes** desta onda.

### Onda 5 · Missões em ciclo e Loja VIP (bloqueada)

Sem data. Abre quando a Central cotar por quantidade e comprovar a origem do saldo de Marizetes. Vai precisar de código novo (hoje a conversão é recusada fora do ambiente local) e de plano próprio.

## 7. Junto ou separado

**Pode junto:** playtest do Mural com a leitura da VPS; os commits da onda 0 (em grupos); Comunidade ligada antes ou depois do pacote do Mural.

**Não pode junto:**
- publicar pacote e ligar interruptor na mesma janela (se algo falhar, não se sabe a causa);
- Comunidade e Mural ao mesmo tempo (moderação estreia sem a base conferida);
- Patrocínio com qualquer outra mudança de economia (missões, calibração, bônus de itens);
- reset de contas com qualquer onda;
- Loja VIP ou ciclo de missões com qualquer coisa.

## 8. O que recomendo não ligar agora

| O quê | Por quê |
|---|---|
| **Loja VIP** | Ao ligar, o Dotinha+ e as melhorias migradas deixam de ser vendidos em Marizetes (`wallet_product_migrated`), e os Diamantes não podem ser obtidos. A venda para. |
| **Ciclo de missões** | A 4ª semana dá 3 Diamantes que não teriam onde ser gastos; troca os 60 Pontos semanais e o prêmio mensal; pede conciliação com a Central. |
| **Duelo com Diamantes** | Análise jurídica pendente; o código só o habilita localmente. |
| **Sandbox da Loja VIP e do duelo** | São de teste. |
| **Arte nova de pros** | A bíblia visual atual não permite desenho parecido com a pessoa; fotos de terceiros. |

**Prazo a observar nas missões.** Com o ciclo desligado, vale o programa antigo: quem completar **todos os dias de um mês** pode pedir 3 Marizetes, que ficam "pendentes" porque a Central não os credita. Dezembro está em transição; **janeiro de 2027 é o primeiro mês elegível**. Decidir antes do fim de janeiro: pagar à mão, ajustar o texto ou concluir a Central. Não conferi se a VPS mudou a data de início das missões.

## 9. Decisões suas

| # | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Como aprovar | **Por onda** | por passo |
| D2 | Push agora, com os 19 commits | **Sim**, como cópia de segurança | só depois do Mural |
| D3 | Pacote Fundador, se estiver ligado | **Manter** até 02/01/2027, só playtesters | desligar |
| D4 | Ligar a Comunidade antes do Mural | **Sim** | esperar e ligar as duas no mesmo dia, uma depois da outra |
| D5 | Ligar o Mural no dev sem análise jurídica | **Sim, só no dev, com aprovação prévia sua**; análise antes de lançamento aberto | publicar e deixar desligado |
| D6 | Quem modera | **Só você** no início | convidar um Moderador |
| D7 | Ligar o Patrocínio com os valores atuais | **Sim, por último**, sabendo que não há calibração nem métrica | calibrar antes (pede plano) |
| D8 | Anunciar Comunidade e Patrocínio | **Aviso no Início** | reordenar as notas no próximo pacote |
| D9 | Loja VIP e ciclo de missões | **Não ligar**; levar a conversão à conversa da Central | |
| D10 | Prêmio mensal antigo (janeiro) | **Decidir em janeiro; até lá, acompanhar** | tratar a Central agora |
| D11 | 9 bônus de item | **Verificar em separado**, fora destas ondas; mudar só com seu pedido | ignorar por enquanto |
| D12 | `art/prompts/` | **Commit como DRAFT**, separado | deixar fora do git |
| D13 | Reset de contas | **Não fazer** sem seu pedido | fazer antes da onda 4 |

Depois das ondas, recomendo uma limpeza de registros (HANDOFF, `DEPLOY.md` e planos ainda "ativos"), em lote próprio.

## 10. Leitura da VPS (somente consulta)

Não mostra segredos: dos arquivos de ambiente saem só os nomes das variáveis; os valores impressos são de interruptores. A saída traz nicks das contas com papel de equipe.

```sh
cd /opt/dota86-dev
sudo ls -1 . secrets
sudo grep -n 'DOTA86_' compose*.yml
sudo grep -ohE '^[A-Z0-9_]+' .env .env.pilot-social
sudo grep -oE '^[A-Z0-9_]+' secrets/api.env
sudo docker ps --filter name=dota86-dev --format '{{.Names}}  {{.Image}}  {{.Status}}'
sudo docker exec dota86-dev-api-1 printenv | grep -E '^DOTA86_(COMMUNITY_ON|POSTS_ON|SPONSORSHIP_ON|WHEEL_ON|MARKET_ENABLED|MARKET_PILOT_IDS|VIP_SHOP_ENABLED|VIP_SHOP_SANDBOX|PVP_DIAMONDS_SANDBOX|MISSIONS_START|MISSIONS_CYCLE_START|FOUNDER_ON|FOUNDER_UNTIL|FOUNDER_AUDIENCE|WALLET_ENABLED|WALLET_BUNDLES_ENABLED|WALLET_PERKS_ENABLED|ART)=' | sort
sudo docker exec dota86-dev-api-1 python manage.py shell -c "from game.models import Player as P; [print(p.pk, p.nick, p.playtester, [g.name for g in p.user.groups.all()]) for p in P.objects.filter(user__groups__name__startswith='Dotinha86').distinct()]; print('playtesters', P.objects.filter(playtester=True).count(), 'de', P.objects.count())"
sudo docker logs --tail 20 dota86-dev-janitor-1
sudo docker logs --tail 20 dota86-dev-pilot-operations-1
df -h /
```

## 11. Pendências e o que não foi conferido

- **BLOCKING para as ondas 1 a 4:** a leitura da VPS.
- **BLOCKING para a onda 2:** playtest do Mural e autorização de commit.
- Não consultei a VPS nem abri o site publicado. Não rodei testes; os números vêm das evidências.
- Não conferi o que os controles bloqueados da abertura do baú mostram com a Loja VIP desligada. Vale olhar no site.
- Não li uma a uma as 61 specs; o inventário parte dos estados de conversa, evidências recentes, git e código dos interruptores.
- Os 3 commits de `release/b005-dev` não foram comparados arquivo a arquivo.
