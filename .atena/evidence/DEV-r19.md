# Publicação de `59c140588f00` no dota86-dev

O log da VPS enviado pelo dono registra `PASS dota86-dev atualizado: 725d141c8f86 -> 59c140588f00` em 03/12/2026 às 23:16:09 (Brasília, 04/12 às 02:16:09 UTC). A versão inclui a lista de jogadores recentes e a faixa do Pacote Fundador em Avisos e Dotinha+, conforme o [PLAN-DOTA86-039 r2](../specs/SPEC-DOTA86-053/plan.md).

- API e web saudáveis. Worker em execução com a imagem nova e carteira ligada.
- A migração `0036_daily_activity_last_action.py` já estava aplicada. A atualização não aplicou novas migrações.
- Backup restaurado para conferência e cópia offsite confirmada. Imagens da versão anterior mantidas.
- Sondas confirmaram HTTP 200 na página inicial e em `/api/health`, `noindex`, login de desenvolvimento recusado com 403 e arte oficial disponível.
- Log da VPS: `/home/samanta-admin/atena-ops/dota86-dev-atualizar-20261204T021417Z.log`.

O aceite autenticado segue pendente. Conferir a lista no menu e a faixa em Avisos e Dotinha+ com conta elegível, conforme a [SPEC-DOTA86-053 r2](../specs/SPEC-DOTA86-053/spec.md).
