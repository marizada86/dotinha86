---
id: SPEC-DOTA86-053
title: "Presença nas últimas 24 horas e Pacote Fundador no Dotinha86-dev"
revision: r2
status: approved
---

## Escopo

- Mostrar no menu de dota86-dev.marizverso.com, imediatamente acima de “Fan game sem afiliação com a Valve.”, o total e os nicks dos jogadores que acessaram o jogo nas últimas 24 horas. A lista é para quem está logado.
- Confirmar a faixa do Pacote Fundador no topo dos Avisos do Início e reutilizá-la no topo de Ver todos os avisos e abaixo do título de Dotinha+. A Loja já usa a mesma faixa.
- Esta proposta incorpora o escopo de interface do [SPEC-DOTA86-052 r1](../SPEC-DOTA86-052/spec.md). Não há mudança comercial, de assinatura, de público da oferta ou de Pix.

## Evidência

- [activity.py](../../../api/game/activity.py) já grava acessos autenticados em DailyActivity.last_at com limitação de escrita. [metrics.py](../../../api/game/metrics.py) usa last_action_at para players_24h, exclui playtesters e mede ações. A [publicação registrada](../../evidence/MZ-ADMIN-PAINEL-B003.md) confirma a migração 0036 no dev.
- [Notices.jsx](../../../web/src/Notices.jsx) já monta FounderBanner fixado no Início. [Founder.jsx](../../../web/src/Founder.jsx) depende de me.founder.offer, que o [backend](../../../api/game/founder.py) limita à janela, ao público configurado e às contas que ainda não são Fundadoras.
- A [ativação anterior do Fundador](../../evidence/FUNDADOR-r1.md) registra o dev ligado só para playtesters até 02/01/2027. A configuração e a sessão atuais ainda precisam ser conferidas. O host não resolveu o DNS do dev nesta sessão.

## Aceite

1. Um acesso autenticado, inclusive só abrindo o jogo, aparece na lista. Vários acessos e dias civis ainda dão uma entrada por conta. A entrada sai ao completar 24 horas sem acesso. Contas playtester participam, contas inativas ou sem nick público ficam de fora. O total corresponde à lista elegível.
2. Exibir só o nick do jogo. Consulta restrita a usuários logados, com os acessos mais recentes primeiro. Mostrar até 10 de início, com acesso aos demais, estado vazio e tratamento de erro. Atualizar ao navegar ou abrir o menu móvel. Preservar a métrica administrativa.
3. Com oferta elegível, Início, Ver todos os avisos, Dotinha+ e Loja abrem a mesma modal existente. Nos Avisos, a faixa aparece fixada, sem botão Entendi. Oferta desligada, encerrada ou indisponível à conta não renderiza a faixa. Em modo playtester, a modal exibe o aviso já existente sobre a fase de teste.
4. Conferir em 390 e 1440 px. Validar com contas elegível e comum, dois jogadores com acessos recentes e um fora da janela. Abrir a modal sem enviar pagamento nem informar pagamento no ambiente publicado.
