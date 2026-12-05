# B-002 · Perfil e Amigos

Concluído localmente em 04/12/2026 sob PLAN-DOTA86-054 r3. A execução começou após o [relato do playtest M1.4](PLAYTEST-M14-2026-12-04.md).

- O Perfil público abre pelo ranking ou por `#/perfil/<nick>`. O Perfil próprio mantém os dados de conta e inclui a configuração de privacidade. Contas sem preferência explícita mantêm o padrão público. O ranking preserva a posição e oculta identidade, link e estatísticas de perfil reservado para quem não pode acessá-lo.
- Amigos permite enviar, aceitar, recusar, cancelar e remover vínculos, além de bloquear e desbloquear. Limites iniciais: 100 amizades, dez pedidos enviados pendentes e dez por janela móvel de 24 h. Bloqueio encerra o vínculo e impede visitas e novos pedidos em ambas as direções. Desbloqueio não restaura o vínculo. Em exclusão ou anonimização da conta, preferências, pedidos, amizades e bloqueios são apagados.
- A migração aditiva `0037_profilepreference_friendship_playerblock.py` cria as três tabelas. A escrita das relações adquire os bloqueios das duas linhas de jogador em ordem de ID. No SQLite, os testes exercitaram duplicidade em sequência e permissões. A semântica de bloqueio concorrente em PostgreSQL ficou por conferir porque o daemon Docker local estava indisponível.

## Validação

- Django com SQLite isolado: 47 testes de social, perfil, conquistas, ranking/playtest, nick e presença, mais três testes de exclusão. Migrações aplicadas durante os testes. `makemigrations --check --dry-run` sem mudanças pendentes.
- Build Vite e `test:account` / `test:achievements` aprovados em cópia isolada com a base do repositório e as alterações do B-002. Edge a 1440 e 390 px, com API simulada: salvar visibilidade, enviar pedido de amizade, abrir perfil alheio e ver o ranking com perfil reservado.
- Alteração local. Migração na VPS e conferência autenticada nesse ambiente seguem pendentes.
