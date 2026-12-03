---
id: SPEC-DOTA86-046
title: "Marcas Dotinha86 e Dotinha+ e conclusão do roteiro do jogo"
revision: r3
status: approved
base: "PLAN-DOTA86-001, PLAN-DOTA86-032 r2, SPEC-DOTA86-019 r2, SPEC-DOTA86-042, SPEC-DOTA86-045"
---

# Marcas Dotinha86 e Dotinha+ e conclusão do roteiro

**Objetivo.** Adotar **Dotinha86** como nome público do jogo e **Dotinha+** como nome público da assinatura. Consolidar as pendências em uma sequência que termine com uma versão jogável validada e um backlog explícito para o restante da visão original.

## Primeiro lote

- Alterar a marca textual no login, navegação e cabeçalho, o título do navegador, o convite do Guia, os créditos e as referências atuais ao nome no Manual, na Loja e no material de onboarding que pertencer a este repositório. Atualizar o título do README e o resumo vigente do HANDOFF. Conferir fontes de texto da API e arte existente antes de alterar.
- Padronizar **Dotinha+** nos textos vigentes da assinatura: menu, cartão da conta, tela de planos, Loja, Perfil, oferta do Fundador, Guia, Manual e avisos ativos sob controle do jogo. Conferir também os rótulos vindos da API, os textos de acessibilidade e a documentação ativa. Registrar a atualização dos rótulos do site central no B-004. O Discord já usa Dotinha86 como nome do jogo.
- Preservar cliente OIDC `dota86`, produto `dota86_vip`, URLs, variáveis, caminhos, chaves de armazenamento, IDs de planos e registros históricos. Preços, benefícios, vigência e assinaturas existentes mantêm as regras atuais.
- Aceite: **Dotinha86** no login, após autenticação, na aba e no onboarding. **Dotinha+** nas superfícies vigentes da assinatura sob controle do jogo, inclusive para contas ativas e expiradas. Em 360 e 390 px, os nomes cabem sem sobrepor ações. Verificar teclado, login, sessão, rotas e vínculo com o produto existente. Registrar varredura das ocorrências antigas e o motivo das remanescentes. Conferir também em 1440 px.
- Recuperação: reversão local do lote de marca. O lote não requer migração nem altera contas, progresso ou compras. Uma versão que inclua a Batalha rápida requer validação própria antes de empacotar.

## Condições para os lotes seguintes

- **Batalha:** preservar o desbloqueio único e os botões visivelmente bloqueados, conforme a decisão registrada. Confirmar preço, contagem de batalhas antigas e versão curta a partir do comportamento já codificado. Testar um registro por partida, titularidade, tutorial, replay antigo, Carreira repetida e Ranked.
- **Economia:** simular a 8ª carta antes de construir. Validar E2–E9a com 12 sementes, chances exibidas e registro no Ledger, conforme SPEC-042. Pacote temático de três cartas exige reavaliação posterior.
- **MMR:** conferir cinco defesas ativas sem playtesters na janela de 14 dias e alinhar as faixas de métricas com o site. Depois, validar sorteio, calibração, migração, medalhas e telemetria na escala atual.
- **Playtest:** no dev, preservar a decisão de rodar ao final dos lotes da versão candidata. Confirmar as metas da revisão r3. Recomenda-se medir separadamente a montagem do deck (<15 min) e o fim do Amador (<25 min desde a entrada). Recrutar três novatos entre três a cinco participantes para aplicar PT3, com pelo menos uma execução no celular.
- **Lançamento aberto:** registrar a decisão sobre ativos, nomes, fotos, logos, medalhas e oferta do Fundador antes de propor a abertura. A decisão anterior sobre a oferta no ambiente de testes fica registrada no PLAN-DOTA86-033. Commit, pacote, push e publicação seguem as aprovações do projeto.

Sequência, evidências e critérios por lote no [plano](plan.md).
