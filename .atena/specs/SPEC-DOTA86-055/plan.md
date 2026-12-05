---
id: PLAN-DOTA86-055
spec_id: SPEC-DOTA86-055
revision: 1
status: approved
approval:
  mode: per-plan
  decision: "aprovado por plano"
  scope_revision: 1
---

# Preparação do desafio

Implementação proposta em três lotes conforme a [especificação](spec.md). Atena integra. Miyazaki contribuiu com a leitura de jogo e Indiano com o fluxo e os contratos existentes, em consulta sequencial.

| Etapa | Lote | Entrega e verificação |
| --- | --- | --- |
| S-001 | B-001 | Preparação na Carreira. Ligar Início, etapa e revanche à tela com adversário, seletor de deck e confirmação. Conferir alvo, cancelamento, travas, erros, fluxo do Guia, transição para o replay e bloqueio de clique duplicado. |
| S-002 | B-002 | Editor de build. Reaproveitar cartas, regras e prévia do editor. Entregar fases por posição, ouro e alertas, editar time e tática, salvar e descartar. Conferir correspondência da previsão com o motor, erros de salvamento, habilidade de voltar e uso em telas de 360 px e desktop. |
| S-003 | B-003 | Ligar a preparação à Ranked. Validar adversário da lista, troca de deck, regras de elegibilidade, bots, humanos, defesa congelada e modo playtester. Rodar build web, checks do Guia e de batalha e testes de API existentes pertinentes ao comportamento. |

**Playtest proposto**, após a integração. Na versão com a tela da Carreira e da Ranked, montar a build de um herói, reordenar um item para mudar a compra prevista e iniciar a partida. Na Ranked, trocar de deck e confirmar com o oponente original. Registrar se foi fácil entender quando cada item chega, se o próximo passo estava claro e se a partida usou o deck esperado. Conferência técnica pela Atena e avaliação de clareza e sensação pelo jogador.

**Progresso** · 3/3 lotes implementados. Compilação, verificações automatizadas e renderização inicial conferidas. Validação interativa em navegador, integração com a API Django e playtest pendentes. [Evidência](../../evidence/PREPARACAO-DESAFIO-r1.md).
