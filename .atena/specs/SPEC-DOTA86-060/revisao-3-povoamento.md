---
plan_id: PLAN-DOTA86-060
spec_id: SPEC-DOTA86-060
revision: 3
status: APPROVED
origin: scope-change-proposal
checkpoint: B-003
---

# Povoamento dos campeonatos de 2026

O catálogo inicial tem 35 cartas de time, das quais 26 são de times atuais de 2026 e nove são históricas. O manifesto jogável tem 22 adversários regionais. O inventário anterior registra 91 ledgers e ainda está aberto. O escopo registrado de SPEC-DOTA86-059 acompanha os 26 times atuais selecionados. Isso não comprova cobertura de todas as equipes dos eventos em que eles participaram.

## Mudança proposta para o B-003

A unidade de cobertura passa a ser **campeonato, edição e fase da campanha**. Para cada evento de 2026 escolhido para integrar uma das seis trilhas ou a rota internacional até o TI, registrar **todas as equipes participantes da fase incluída**, mesmo quando a equipe não estiver entre as 26 atuais. Incluir qualificatórias apenas quando fizerem parte da campanha. Registrar separadamente as fases, para que a escalação de uma classificatória não seja atribuída ao evento principal.

1. **Fechar a lista de campeonatos.** Consolidar WEU, EEU, CN, SEA, SA, NA e internacional a partir da evidência existente. Registrar quais edições/fases entram na campanha e congelar a lista que servirá de denominador para o aceite.
2. **Levantar participantes e escalações.** Usar a lista ou chave do organizador para participantes quando disponível. Registrar fonte, região/rota, nomes alternativos, posições e substitutos confirmados. Preservar divergências e marcar equipes ou posições sem confirmação. Classificar fases ainda abertas ou agendadas como pendentes até a confirmação.
3. **Povoar catálogo e campanha.** Criar as equipes, cartas e escalações por evento que estiverem faltando. Preservar IDs atuais e reaproveitar registros compatíveis. Vincular cada equipe à fase correta e testar o encontro jogável. Evitar duplicar uma equipe dentro da mesma edição e fase, sem perder aparições legítimas em eventos diferentes.
4. **Auditar cobertura.** Entregar por campeonato e fase o total oficial de equipes, quantas estão presentes no catálogo, quantas têm formação completa e quantas estão jogáveis. Fechar a cobertura só quando todas as equipes do recorte confirmado estiverem cadastradas e conectadas à campanha. Expor as pendências de fonte ou escalação com seus respectivos efeitos sobre o fechamento.

## Ordem e autoridade

Em 05/12/2026, o usuário autorizou priorizar o povoamento antes de Decks. O povoamento usa como insumo o trabalho anterior de SPEC-DOTA86-059. O cursor daquela conversa e as operações de conta ficam fora desta revisão.

Referências: [SPEC-DOTA86-059](../SPEC-DOTA86-059/spec.md), [inventário existente](../../evidence/CARREIRA-B004-INVENTARIO.md), [manifesto atual](../../../data/seed/career_manifest.json) e [plano r2](plan.md).
