# Pacote `9a8b0335d3de` (2026-12-03)

Gerado por `tools/package_prod.py` numa cópia limpa do commit (um arquivo de `.atena/` de outra conversa estava
modificado na árvore principal). Feito pelo mesmo assistente que implementou. **Não publicado.**

| Verificação | Resultado |
|---|---|
| sha256 `Dota86-9a8b0335d3de.tar` | `3359dd2bfc598dbb964f18a71cbad370b8a8b4579435779554df3d3c0a45a08c`, confere |
| sha256 `Dota86-art-20261203.tar` | `e246c4b39d5982cb2019cfcf1f7482abb9699bfe65738d14ba8326c193fc1810`, confere |
| Imagens api e web construídas do pacote | OK; api sem root |
| Imagem da api em banco vazio | migrações até `0031` aplicam; desfazer até `0024` e reaplicar OK |
| Testes no commit | motor 204; API 386 (1 pulado), do mesmo conteúdo antes do commit |

Não coberto: subir o pacote inteiro com `docker-compose.prod.yml`, abrir as telas servidas pela imagem web, banco com
dados, imagem antiga depois de desfazer, `npm run test:*` repetidos todos neste commit.

## Publicado pelo dono (2026-12-03, log colado na conversa)
`bce42e6b7dc0` → `9a8b0335d3de` no dota86-dev: backup feito e restaurado em teste, migrações até `0031` (o trecho mostra
de `0026` em diante), contêineres saudáveis, sondas públicas OK. Backup:
`/root/marizverso-backups/dota86-dev-daily/dota86_dev-20261203T172456Z.dump`. O log não mostra as variáveis
`DOTA86_FOUNDER_*`: o anúncio no ar **não está conferido**. Assistente não acessou o servidor.
