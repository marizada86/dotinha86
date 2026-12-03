# DEV-r6 · Pacote ed771a973d31 para o dota86-dev (2026-12-02)

PLAN-DOTA86-032 B-002 ("Libero o lote 2"). **Não publicado.** A publicação vai num plano do marizverso, junto do novo painel admin
(passagem: `vault/drafts/PASSAGEM-DOTA86-para-plano-do-site-pacote-ed771a9.md`).

## Pacotes (`.atena/generated/pacotes/`)
| Arquivo | sha256 |
|---|---|
| `Dota86-ed771a973d31.tar` | `efdf4990fe3261f6c4ffa47086d362476987771da3c50fb67ce2443bf6ef70e6` |
| `Dota86-art-20261203.tar` (data em UTC; traz as medalhas) | `d1827e8cef6b6fe1c633be882598bff99c47027c3cc63947cce2acd643cf92cb` |

Sobre o `bce42e6b7dc0` (no ar): uma migração, `0025_player_perks`, aditiva e anulável. Nenhuma dependência, segredo ou variável de
produção nova (`DOTA86_MATCH_ENGINE` só vale com DEBUG). A partida por lutas vai no código, desligada.

Gerado de uma cópia limpa do commit (`git worktree`), porque outra conversa editava a árvore: o trabalho dela sem commit
(PLAN-031: Conquistas, Oficina, Guia, Bíblia) **não está no pacote**.

## Conferências (sobre o commit ed771a9)
| Conferência | Resultado |
|---|---|
| Motor | 199 OK |
| API na imagem nova, `DJANGO_DEBUG=0`, Postgres descartável | 367 OK (1 pulado); `check` limpo; migrações do zero até 0025; sem mudança pendente |
| Volta: imagem `bce42e6b7dc0` sobre o banco já migrado | cria conta e jogador normalmente |
| `npm run test:*` (11) | OK |
| `tools/art_fetch.py --check` | faltando 0 |
| `tools/package_prod.py` | OK; sha256 conferido |

## Não coberto
Login real, aparência na VPS, celular real, kit do site na VPS, revisão das telas pelo dono e o playtest M1.4.
