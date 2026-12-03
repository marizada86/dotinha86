# Pacote `6e91f2339bb4` (2026-12-03)

`b12c1b9ab9ac` mais Pular abertura (`58cefbc`), Roleta (`9aa54dd`) e a nota de patch dela. Migração nova: `0034`, aditiva.
A Roleta só aparece com `DOTA86_WHEEL_ON=1` no serviço `api`; o kit do site ainda precisa passar a variável. **Publicado depois** (o log de [DEV-r16](DEV-r16.md) mostra este commit no ar).

- `Dota86-6e91f2339bb4.tar` · `25b50c4ab5352826d7c2865bad9e6355c02e62936f693a3d8626337852b7a2f7`
- `Dota86-art-20261203.tar` · `74bb40ef8ef997d6ee37c87db616e9a17d2cf2e434219342d6ada64529478c09` (refeito)
- Cópia limpa antes do commit: motor 217, API 428 (1 pulado), 12 checagens web; imagens construídas pelo `package_prod.py`.
- Sem ensaio de atualização `0033` → `0034` sobre a versão no ar. O script do site faz backup antes de migrar.

Voltar: imagens `b12c1b9ab9ac`.
