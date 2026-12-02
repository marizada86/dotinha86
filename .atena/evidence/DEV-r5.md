# DEV-r5 · Preparação do pacote 0e58cd9d8dfe para o dota86-dev (2026-12-02)

Pedido do dono: "Sim, preparar". **Nada foi publicado.** **Não publicar este pacote ainda**: ver "Problema na volta".

## Pacotes (`.atena/generated/pacotes/`)
| Arquivo | sha256 |
|---|---|
| `Dota86-0e58cd9d8dfe.tar` | `9e66c2ce35b7a85afeb9fe3cc7494e27bac5f4584be8a1aa49d1d02824101c78` |
| `Dota86-art-20261202.tar` | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` (igual ao DEV-r4) |

Último pacote registrado no ar: `3b43ce13bcee` (DEV-r4); confirmar na janela. Migrações novas: 0022, 0023 e 0024.
`DOTA86_METRICS_TOKEN` é opcional (vazio = métricas desligadas).

## Conferências
| Conferência | Resultado |
|---|---|
| Motor (pytest e unittest) | 174 OK |
| API na imagem de produção, `DJANGO_DEBUG=0`, raiz somente leitura, Postgres descartável | 352 OK (1 pulado); `check` limpo; migrações do zero até 0024; sem mudança pendente |
| `npm run test:` cards, guide, sandbox, trace, report, manual, weekly, account | OK |
| `tools/package_prod.py` (imagens, conteúdo proibido, arte) | OK |
| Local, 1366×768: "Pular" no pacote | pula o envelope; carta no centro; sem aviso "Comprada" |
| Local: movimento reduzido (simulado por JavaScript) | mostra a carta direto; o envelope chega a existir por um instante antes |

## Problema na volta
A `0024_singles_window` cria `game_player.singles_window` NOT NULL **sem padrão no banco**. Se for preciso voltar às imagens
antigas, o código antigo não preenche a coluna e **criar conta nova falha**. Correção proposta (antes de publicar):
`db_default=0` no campo e na 0024 (ainda não publicada), gerar o pacote de novo e repetir as conferências.

## Não coberto
Login real e aparência na VPS; celular; kit do site na VPS.
