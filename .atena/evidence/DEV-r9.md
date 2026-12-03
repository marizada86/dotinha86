# Pacote `9d7fac4fb27a` (2026-12-03)

Gerado por `tools/package_prod.py` numa cópia limpa do commit. Mesmo assistente que implementou. **Não publicado.**

| Verificação | Resultado |
|---|---|
| sha256 `Dota86-9d7fac4fb27a.tar` | `14fe9d1d6e0d8e873bd594ee7a562279c0553df399c253286c743699d6557da3`, confere |
| sha256 `Dota86-art-20261203.tar` | `f974c558132b6766f7543a3d5a2197e3cf8f41fe413cf71f685884a43a22341f`, confere (refeito; difere do da DEV-r8) |
| Imagem da api em banco vazio | migrações até `0032`; desfazer e reaplicar a `0032`; `notice list` roda |
| Testes do conteúdo | API 394 (1 pulado), 11 `npm run test:*` (antes do commit) |

Não coberto: subir o pacote inteiro, telas servidas pela imagem web, banco com dados. **Sem nota de patch** para as
mudanças deste pacote.

## Publicado pelo dono (2026-12-03, log colado na conversa)
`9a8b0335d3de` → `9d7fac4fb27a`: backup restaurado em teste, `0032` aplicada, contêineres saudáveis, sondas OK. Backup:
`/root/marizverso-backups/dota86-dev-daily/dota86_dev-20261203T175046Z.dump`. Foi sem a nota 2026-12-03.2, que vai no
pacote seguinte. Telas no ar não conferidas pelo assistente.
