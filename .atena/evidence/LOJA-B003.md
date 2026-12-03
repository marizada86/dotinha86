# LOJA-B003 — base das Melhorias, "Mãos extras" e Bancada (PLAN-DOTA86-028, SPEC-DOTA86-025)

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), Edge sem janela via Playwright.

## Entregue
- `engine/dota86/perks.py` (só `open_all`: 20 baús abertos, 200 Fragmentos); `Player.perks` (migração 0025);
  `GET /api/perks`, `POST /api/perks/buy`, `me.perks`; `manage.py grant_perk`.
- Aba Bancada na Oficina; "Abrir todos" na abertura (travado sem a Melhoria); saíram "Pular tudo" e "Ver resumo".
- Manual, marca do Guia, `check_guide.mjs`. Nota de patch em `.atena/vault/drafts/NOTA-DOTA86-001-maos-extras.md`.

## Passou
| Verificação | Resultado |
|---|---|
| `manage.py test game` | 365 OK, 1 pulado (inclui `test_perks.py`) |
| `npm run test:*` (8) | OK; `guide` depois de incluir a aba nova |
| `vite build` (no container) | OK |
| Navegador 1440 e 390 px, contas novas | botão travado (44 px) com o caminho; Bancada travada com o que falta; compra com confirmação; "Abrir todos" leva ao resumo; principal na mesma posição nos três estados; sem erro de página nem rolagem lateral |

Capturas em `.atena/generated/loja-b003/` (fora do git).

## Dados locais
Migração 0025 aplicada. `grant_perk open_all --dev-accounts` rodado no banco local (PLAN-024 Q21).

## Não foi feito
- `guide_shots.py` e `ui_checks.py` não foram repetidos neste lote.
- Contraste do botão travado não foi medido.
- Servidor de dev e produção: nada aplicado.
- Preço e pré-requisito sem simulação.

## Git
Commit autorizado pelo dono ("sim", 2026-12-02); sem push.
