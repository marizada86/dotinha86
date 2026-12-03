# DEV-r7 · Pacote 30cc81c6a6df para o dota86-dev (2026-12-02)

Pedido do dono: "Sim, gere o pacote". **Não publicado.** Substitui o `ed771a973d31` (DEV-r6), que não deve mais ser usado.

## Pacotes (`.atena/generated/pacotes/`)
| Arquivo | sha256 |
|---|---|
| `Dota86-30cc81c6a6df.tar` | `92d86b950915b840dfa7b8bddaf20a6969562286f75fe270b50aa09eff4b284b` |
| `Dota86-art-20261203.tar` (regravado nesta rodada: o sha mudou em relação ao DEV-r6) | `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9` |

Sobre o `bce42e6b7dc0` (no ar): migrações `0025` e `0026`, aditivas. Sem dependência, segredo ou variável nova.

## Conferências (commit 30cc81c)
| Conferência | Resultado |
|---|---|
| Motor | 199 OK |
| `npm run test:*` (11) e `tools/art_fetch.py --check` | OK; faltando 0 |
| API na imagem nova, `DJANGO_DEBUG=0`, Postgres descartável | 374 OK (1 pulado); `check` limpo; sem mudança pendente |
| Subida a partir do esquema no ar (`0024`, criado pela imagem `bce42e6`) | conta com 3 decks ficou com 3 vagas; conta sem deck, 1 |
| Volta: imagem `bce42e6` sobre o banco em `0026` | cria conta e deck; na imagem nova a conta aparece com 1 vaga |
| `tools/package_prod.py` | OK |

## Não coberto
Login real, VPS, celular real, revisão das telas pelo dono, playtest M1.4; custos das Melhorias sem simulação.
