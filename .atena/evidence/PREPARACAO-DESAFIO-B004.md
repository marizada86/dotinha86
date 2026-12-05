# PREPARACAO-DESAFIO · B-004 · 04/12/2026

[Revisão 2](../specs/SPEC-DOTA86-055/revisao-2.md). B-004 aprovado por lote na conversa.

- A preparação usa uma modal no Início, na Carreira e na Ranked. A página de origem fica montada, com rolagem própria no conteúdo da modal e ações no rodapé. A modal segue o padrão de foco e sobreposição da batalha, abaixo dos controles do Guia. O fechamento trata rascunho pendente e operação em andamento.
- O seletor de posição exibe retrato, nome e função. O herói ativo aparece junto da build. Os ícones de item usam o recorte limitado de miniatura do `CardArt`, com o mesmo resolvedor de arte e fallback das cartas.
- Compilação de produção aprovada em cópia de validação com dependências do mesmo lockfile, com aviso do Vite sobre tamanho do bundle. Checks de Guia, batalha, cartas e sandbox aprovados. Renderização inicial em React com portal simulado conferiu semântica da modal, deck selecionado, marca do Guia e integração com Início, Carreira e Ranked.
- O roteiro `tools/ui_checks.py` cobre abertura, retratos visíveis, largura da modal e retorno de foco após Escape quando o ambiente está rodando. O acesso ao Docker local foi negado na tentativa de validação. Conferência interativa do roteiro, layout em 360 px e desktop e partida com a API Django seguem pendentes.

**Próximo checkpoint** · B-005 aguarda autorização para implementar as filas de itens por fase.
