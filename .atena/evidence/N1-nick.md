# N1 · Nick do jogador (PLAN-DOTA86-022 §9, Q8)

Data: 2026-12-02. Aprovação do dono: "Sim, começar pela N1" (Q8 como recomendado). **Nada commitado.**

## Problema
- `/api/me` devolvia o **e-mail** como `username` nas contas Marizverso: aparecia em "Olá, …" e no rodapé do menu, e a Coleção o usava como chave no `localStorage`.
- Ranking, Arena e defesas mostravam "Jogador {id}" (o `display_name` escondia o e-mail, mas não havia nick).

## O que mudou
| Parte | Entrega |
|---|---|
| Modelo | `Player.nick`, `nick_key` (minúsculas), `nick_changed`, `nick_history`; restrição única condicional em `nick_key`; `save()` mantém a chave; migração **0020** (aditiva) |
| Regras | `api/game/nick.py`: 3 a 16 caracteres (letras sem acento, números, `_`, `-`), começa e termina com letra ou número, pelo menos uma letra; sem nomes reservados (`admin`, `jogador7`, `mz_`, `pvp_`, `marizverso`…); lista de bloqueio de ofensas **vazia, para o dono preencher** (`BLOCKED_SUBSTRINGS`); 1ª escolha livre, correção 1× na 1ª hora, depois 1 troca a cada 30 dias; histórico das últimas 10 |
| API | `POST /api/nick`, `GET /api/nick/check?nick=` (só confere, não grava); `/api/me` traz `username` (= nick), `nick`, `needs_nick`, `nick_next_change`, `player` e **não traz mais o e-mail**; `display_name()` usa o nick |
| Web | `NickDialog.jsx`: no 1º acesso de conta Marizverso abre "Escolha seu nick" (sem fechar sem escolher; confere formato e disponibilidade ao digitar); "Nick: …" no rodapé do menu abre a troca (com aviso da próxima data); "Olá, {nick}" no Início; "Sair" sem nome; Coleção usa `me.player` na chave e apaga chaves antigas com "@" |
| Admin | `Player` mostra e busca por nick; `nick_key` somente leitura |

## Conferências
- `game.test_nick`: 15 testes (regras, API, e-mail ausente, unicidade sem caixa e no banco, conferência sem gravar, janela de correção, bloqueio de 30 dias, histórico, `display_name`).
- Suíte completa da API: **247 testes OK** (antes 205 na rodada do guia; o resto veio das outras frentes e dos 15 novos). `makemigrations --check`: sem mudanças. `test:guide`, `test:manual` e `vite build` OK.
- Navegador (conta local federada de teste `mz_auditoria_nick`, e-mail só no banco): modal no 1º acesso sem e-mail em lugar nenhum; "Admin" recusado com "Esse nick é reservado"; "Capitao86" salvo com Enter; Início "Olá, Capitao86"; rodapé "Nick: Capitao86 · Sair"; `/api/me` sem "@".

## Limites e pendências
- **Contas Marizverso que já existem** continuam aparecendo como "Jogador {id}" no ranking até o próximo acesso, quando o modal pede o nick. Defensores que não voltam ficam assim.
- **Lista de bloqueio** de palavras ofensivas: vazia de propósito; o dono define a lista (arquivo `api/game/nick.py`).
- Sem limite de taxa em `nick/check` (os nicks já são públicos no ranking); se virar problema, limitar por jogador.
- Pedir ao site central um apelido como **sugestão** (SPEC-DOTA86-006) fica como melhoria opcional; o jogo não depende disso.
- O cartão "DOTA86+" do menu (N3) vai reaproveitar a linha "Nick: …"; N2 (excluir deck) é a próxima.
- Conta de teste local `mz_auditoria_nick` ficou no banco de desenvolvimento.
