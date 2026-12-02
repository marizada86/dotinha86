---
id: SESSAO-TOKEN-r1
spec: SPEC-DOTA86-018 (aprovada em 2026-12-02; escopo e D-A1 a D-A3 como recomendado)
plano: PLAN-DOTA86-021, fases 2 e 2b
date: 2026-12-02
status: IMPLEMENTADO e COMMITADO LOCALMENTE em 2026-12-02 (aprovado pelo dono; sem push, sem pacote, sem publicação)
---

# Sessão que sobrevive ao token de 15 min + aviso da renovação semanal

## O que mudou

| Arquivo | Mudança |
|---|---|
| `api/game/federation.py` | `token_for` separa "vencido" (`federation_token_expired`, 401) de "sessão ausente". `authorize` só derruba a sessão em revogação, `sub` ou `identity_revision` diferentes; token vencido e Central fora do ar negam a operação **sem** `logout` (`federation_unavailable`, 503). Folga de 5 s para o token que vence entre a checagem local e a resposta da Central. `begin(request, return_to)` guarda um destino de uma lista fixa (`RETURN_TARGETS = {"marizetes"}`); `finish` o expõe |
| `api/game/views.py`, `urls.py` | `federation_begin` aceita `return_to` (corpo ruim não vira 500); o callback volta a `#/marizetes` depois de "Renovar"; rotas novas `GET wallet/weekly-reset` e `POST wallet/weekly-reset/ack` |
| `api/game/weekly.py` (novo) | cliente do aviso: mesma origem do emissor, HTTPS fora do local, sem proxy, sem redirecionamento, timeout 3+5 s, corpo ≤ 64 KB; resposta saneada (tipos, faixas, formato da semana só com dígitos ASCII); só conta federada; usa `token_for` (nunca `logout`); toda falha vira `{pending:false}` / `{ok:false}` |
| `web/src/api.js`, `Marizete.jsx`, `pages/Marizetes.jsx` | texto novo; `renewAccount("marizetes")`; botão "Renovar conta Marizverso" na carteira e compras desabilitadas com o token vencido; saldo do topo com título próprio |
| `web/src/weekly.js`, `WeeklyNotice.jsx` (novos), `main.jsx` | texto e data em Brasília; diálogo (`<dialog>` como o `confirm`); só "Entendi" faz o `ack`, Esc fecha sem marcar; não abre com o Guia ou o tour ativos |
| `web/scripts/check_weekly.mjs`, `package.json` | `npm run test:weekly` |
| `api/game/test_account.py`, `test_weekly.py` (novo) | 27 testes novos |

Sem migração, variável de ambiente nem dependência nova.

## Verificado (2026-12-02)

| Checagem | Resultado |
|---|---|
| Testes novos + `test_account` + `test_weekly` | 53 OK |
| **Mutação**: reintroduzi o `logout` no vencimento, o `logout` na falha de rede e tirei a validação da semana | **6 testes falharam**; arquivos restaurados e conferidos com `diff` |
| API completa, stack de dev (Postgres 17, `DEBUG=1`) | **232 OK** (205 anteriores + 27) |
| API completa, imagem de produção construída do working tree (`Dockerfile.api`, `DJANGO_DEBUG=0`, raiz somente leitura, `/tmp` gravável, Postgres descartável em rede própria; removidos depois) | **232 OK** |
| `check --deploy` na imagem de produção | só o aviso `security.W009` da chave de teste curta (<50 caracteres) que usei; não é do código |
| Motor | 159 OK |
| `npm run test:weekly`, `test:guide`, `test:manual`, `test:cards`, `test:sandbox`, `test:trace`, `test:report` | todos OK (guia: 84 marcas, 17 tarefas, 75 passos) |
| `docker build -f Dockerfile.web` (npm ci + `vite build`) | OK (compila o JSX novo) |

## NÃO verificado (e por quê)

- **Nada rodou contra a Central real.** O aviso e a carteira foram testados com Central falsa. O ensaio B-D2 (com o site) continua sendo o teste que importa, incluindo "esperar 15 min e recarregar".
- **Visual do diálogo e do botão "Renovar"** (1440 e 390 px): não abri no navegador. O login de dev não tem `me.account === "marizverso"`, então o aviso não aparece localmente sem uma Central; fica para o ensaio ou para um harness.
- **Comportamento real do `requests`** com HTTPS e a Central de produção (certificado, proxy): os testes substituem `requests.Session.request`.
- **Modo playtester** com token vencido (§8 da spec): inalterado, não testado.

## Atenção ao commitar (feito assim)

O working tree tem **mudanças de outra frente** (PLAN-DOTA86-022: `web/src/ui.jsx`, `Locked.jsx`, `pages/Bible.jsx`, `pages/Collection.jsx`, `pages/Dashboard.jsx`, trecho do `useDismissOutside` em `main.jsx`, e `.atena/HANDOFF.md`). O build e os testes acima rodaram com tudo junto. Se for commitar, separar:
- **Meus arquivos:** `api/game/federation.py`, `views.py`, `urls.py`, `weekly.py`, `test_account.py`, `test_weekly.py`; `web/package.json`, `web/scripts/check_weekly.mjs`, `web/src/api.js`, `Marizete.jsx`, `pages/Marizetes.jsx`, `weekly.js`, `WeeklyNotice.jsx`; em `main.jsx` só o `import WeeklyNotice` e o `<WeeklyNotice …/>` (usar `git add -p`); `.atena/specs/SPEC-DOTA86-018/`, esta evidência e `CONTRATO-CARTEIRA-r1.md`.
- Foi commitado só isso: `main.jsx` entrou apenas com o `import` e o `<WeeklyNotice …/>` (blob montado sobre o HEAD) e o `HANDOFF.md` só com o bullet da 021. As mudanças da frente 022 continuam no working tree, sem commit.
- O commit congelado do pacote da próxima janela precisa incluir estes arquivos de código.

## Texto do aviso (contrato B-D0 §6)

Usei o texto do site literalmente. Com `first_time`, troca só a primeira frase ("Você começa com N Marizetes para testar."); a segunda ("O que você já comprou continua na sua conta.") continua e pode soar estranha para quem acabou de chegar. Se quiser, o site ajusta o texto ou eu omito essa frase quando `first_time`.
