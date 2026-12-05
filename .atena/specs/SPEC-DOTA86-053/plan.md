---
id: PLAN-DOTA86-039
spec_id: SPEC-DOTA86-053
revision: 2
status: approved
approval:
  mode: per-plan
---

# Presença recente e Pacote Fundador no Dotinha86-dev

Atena coordena. O procedimento de Indiano foi consultado para comparar os contratos existentes, delimitar a implementação e definir a validação.

| Lote | Etapa | Entrega e verificação |
| --- | --- | --- |
| B-001 | S-001 | Criar consulta autenticada que deduplica DailyActivity.last_at por jogador em uma janela móvel de 24 h. Filtrar contas inativas e sem nick público. Integrar o painel ao menu, imediatamente acima de “Fan game sem afiliação com a Valve.”, com total e lista ordenada pelo acesso mais recente. Verificar limite da janela, troca de dia, deduplicação, leitura autenticada, elegibilidade e ausência de dados privados. Avaliar a consulta antes de propor índice ou migração. |
| B-002 | S-002 | Reutilizar FounderBanner na página completa de Avisos e em Dotinha+. Confirmar a faixa já existente no Início e na Loja. Verificar contas elegíveis e inelegíveis, oferta encerrada, modal, teclado, estados vazios e layout em 390 e 1440 px. |
| B-003 | S-003 | Após validação local, conferir configuração efetiva da oferta no dev com autorização e pedir aprovação de publicação. Registrar versão anterior e evidências. Publicar pelo fluxo do Marizverso, testar o Início e Dotinha+ com contas apropriadas e voltar à versão anterior em caso de regressão. |

Escopo técnico de implementação previsto em api/game e web/src. Reaproveitar sessões, atividade e elegibilidade existentes. Pagamento real e abertura da oferta para todas as contas ficam fora deste plano.

Sem bloqueio técnico identificado para implementar localmente. A situação atual da oferta e a verificação autenticada no dev são pendências da etapa de publicação. Se a faixa continuar ausente numa conta elegível, verificar me.founder.offer e as configurações de ativação, encerramento e público antes de qualquer ajuste autorizado.

O dono corrigiu a posição da lista e aprovou o restante por plano nesta conversa. Commit, push e publicação dependem das aprovações do projeto.

1. S-001 - Integrar a lista de jogadores ao menu.
2. S-002 - Reutilizar a faixa do Pacote Fundador.
3. S-003 - Publicar com autorização e verificar no dev.

## Approval record

```yaml
mode: per-plan
checkpoints:
  - id: PLAN
    status: approved
    scope_revision: 2
    approved_by: "usuário"
    approved_at: "2026-12-03T22:50:18-03:00"
```

## Execução de S-001 e S-002

- A presença ficou imediatamente acima do aviso de afiliação no menu. O endpoint autenticado retorna apenas nicks. O acesso ao próprio endpoint não renova a presença.
- A página completa de Avisos e a página Dotinha+ usam o mesmo componente da oferta já presente no Início e na Loja.
- API em SQLite: 39 testes focados passaram, incluindo janela móvel, deduplicação, exclusões e autenticação. Nenhuma migração detectada. Motor: 217 testes passaram. Web: 12 verificadores passaram, e o Vite 7.3.8 do lockfile compilou 130 módulos em cópia de validação.
- Edge local com API simulada: em 390 e 1440 px, posição no menu, expansão da lista, faixa fixada em Avisos e abertura da modal em Avisos e Dotinha+. A 390 px, a faixa ficou ausente nas duas páginas com conta inelegível.
- S-003 aguarda autorização explícita de commit e publicação. A oferta e a presença ainda precisam ser conferidas com uma sessão real no dev.
- Suíte completa da API em SQLite: 448 de 449 passaram. O teste existente de grant_perk tentou abrir /dev/null no Windows e passou isoladamente com a saída substituída por um buffer em memória. O repositório mantém o teste original.

## Autorização de S-003

O dono autorizou o commit e a publicação no dota86-dev nesta conversa. O SSH para marizada-vps e o Docker do ambiente retornaram acesso negado. O ambiente também não resolveu o DNS público do dev.

## Publicação de S-003

O dono publicou `59c140588f00` no dota86-dev e enviou o log com as sondas bem-sucedidas. A etapa segue aberta para a verificação em sessão autenticada. [Evidência da publicação](../../evidence/DEV-r19.md).
