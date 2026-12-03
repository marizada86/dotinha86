# Pacote `b12c1b9ab9ac` (2026-12-03)

Lotes B-001 a B-003 do [PLAN-DOTA86-036 r3](../specs/SPEC-DOTA86-046/plan.md): marcas Dotinha86 e Dotinha+, Batalha
rápida e baú comum de 6 cartas com 20% de chance da sétima. Também leva o commit `785320c`. Migração nova: `0033`.
Sem dependência ou variável nova. Nota de patch 2026-12-03.4. A Roleta não vai neste pacote. **Não publicado.**

- `Dota86-b12c1b9ab9ac.tar` · `7d118b3f155da60772974055c90ecdabd3d341e8afedf281eade97c961764709` (confere)
- `Dota86-art-20261203.tar` · `7a5a272f05f1d3e9b3e70da682f45166d521aaa72195d05711c2d17c270ffccf` (confere; refeito)
- Gerado pelo `package_prod.py` numa `git worktree` limpa do commit; imagens construídas.
- Antes do commit: motor 205, API 412 (1 pulado, Fundador desligado no contêiner), web 12 checagens e build.
- Ensaio em contêineres descartáveis: banco migrado pela imagem `871b85ad1092` (até `0032`), `0033` aplicada pela
  imagem nova, `check` da antiga sem problemas sobre o esquema novo, `/api/health` ok, título Dotinha86 e arte no build.
  O ensaio rodou com `DJANGO_DEBUG=1` e não exercitou login nem partidas. No log, o gunicorn registrou
  `Control server error: Permission denied: '/nonexistent'`; a API respondeu normalmente. Não conferi se a versão no
  ar registra o mesmo.

Voltar: trocar as imagens para `871b85ad1092`. A coluna `Match.watched` tem padrão no banco, então a imagem antiga
convive com ela. O `dota86-dev-atualizar.sh` restaura o backup se falhar depois de migrar.

## Publicado pelo dono (2026-12-03, log colado na conversa)
`871b85ad1092` → `b12c1b9ab9ac` (o "Não publicado" acima é de antes): os dois sha256 conferidos, backup restaurado em
teste e enviado ao Drive, `0033_match_watched` aplicada, `DEBUG=False`, API, web, banco saudáveis e worker com a imagem
nova, Central alcançada, arte oficial e sondas públicas OK. Dump de segurança:
`/root/marizverso-backups/dota86-dev-daily/dota86_dev-20261203T224631Z.dump`. O backup contou 9 usuários.
Log na VPS: `/home/samanta-admin/atena-ops/dota86-dev-atualizar-20261203T224604Z.log`.
Falta a conferência no uso: login, marcas, baú e Batalha rápida. O playtest não foi feito.

## Conferência no uso (2026-12-03)
Relato do dono depois de ser pedido a conferir login, baú e Batalha rápida: "tudo funcinou". Não é o playtest M1.4.
