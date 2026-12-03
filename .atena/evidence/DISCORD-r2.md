# DISCORD-r2: B-002, dry-run no servidor real (2026-12-03)

- S-004 feita pelo dono: servidor `Dotinha86` (`1577995172740988938`), Comunidade ativa, bot convidado.
- Duas tentativas recusadas por token: o local não valia mais; ao copiar o da VPS entrou um caractere a mais. O dono
  corrigiu o `.env`. Nenhum token foi exibido no chat nem alterado pelo assistente; não houve "Reset Token".
- S-005, só o dry-run: **43 ações, nenhum aviso, nada alterado** (1 ícone, 1 `@everyone`, 5 cargos, 7 categorias,
  19 canais, 6 mensagens, 2 regras de AutoMod, 1 aceite das regras, 1 ajuste do servidor). Igual à simulação sem rede.
  Nenhuma exclusão (sem `--prune`).

## `--apply` (aprovado pelo dono no chat, "Sim, aplicar", 2026-12-03)
- 43 de 43 ações concluídas, sem passo manual pedido pela ferramenta (AutoMod e aceite das regras inclusive).
- 2º dry-run: **"Nada a criar ou alterar"** (critério da S-005 cumprido; os nomes com emoji ficaram iguais).
- Listagem com `--prune` sem `--apply` (não apaga): sobram os padrões do Discord, `Canais de Texto`, `Canais de Voz`,
  `geral`, `Geral` e `rules`. O dono apaga à mão.
- **Pendente (S-006, dono):** apagar os 5 itens, dar `Admin` a si e conferir a visão do cargo `Membro`.
  Aparência das mensagens e do ícone não foi vista pelo assistente. B-003 e B-004 não liberados.
