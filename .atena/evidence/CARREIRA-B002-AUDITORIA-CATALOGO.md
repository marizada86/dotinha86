# Carreira — auditoria do catálogo frente aos rosters (B-002 proposto)

Data: 2026-12-04. Estado: **DRAFT de pesquisa**, não autoriza edição de seeds. Escopo da conferência: comparar as 35 equipes e os registros de jogador atualmente em `data/seed/teams.json` e `data/seed/pros.json` com os snapshots documentados em [CARREIRA-B001-TIMES-TABELA.md](CARREIRA-B001-TIMES-TABELA.md).

## Contagem atual

- `teams.json`: 35 cartas de time.
- `pros.json`: 175 cartas, cinco por cada um dos 35 times.
- Portanto, a lacuna não é simplesmente “faltam cinco jogadores por time”: há nomes, aliases, posições e alguns elencos que divergem dos dados pesquisados.

## Divergências observadas

| Time/carta | Divergência entre o seed atual e o snapshot pesquisado |
|---|---|
| Alliance TI3 | EGM e Akke estão nas posições 5 e 4 no seed; snapshot indica EGM 4 e Akke 5. |
| Amaru Gaming | Seed usa Pandaboo; snapshot registra Panda. Confirmar alias antes de renomear. |
| Aurora Gaming | Seed tem skiter na posição 1; snapshot de Aurora registra Nightfall. |
| BetBoom Team | Seed omite o sufixo `~` de Kiritych~ e gpk~. |
| Estar Backs | Seed tem duas posições 1 e jogadores que não correspondem ao snapshot (Snufy, Sadk1D); snapshot indica Parker, S1RENM, Snufy, Michael e Accel. |
| GamerLegion | Posições 4 e 5 estão invertidas: seed Speeed 4/Bignum 5; snapshot Bignum 4/Speeed 5. |
| Hokori | O seed coloca Vitaly 1 e Lumière 3; snapshot documenta Lumière 1 e Vitaly 3. |
| L1. / L1GA / HULIGANI | Seed contém Vazya, que corresponde ao qualifier; a escalação do evento principal tem Corrupted na posição 3. É preciso distinguir snapshots. |
| LGD Gaming | Seed corresponde ao snapshot do evento principal; a qualificatória tem TaiLung no lugar de Topson. |
| Lindorfitos | Seed atribui posição 4 a MonHty e StingeR; snapshot documenta Monhty 4 e Stinger 5. |
| Team Liquid TI13 | Seed tem zai na posição 3; snapshot pesquisado tem 33. |
| Nigma Galaxy | Seed inverte OmaR e GH nas posições 4 e 5. |
| PlayTime | Seed inverte Scofield e Elmisho nas posições 4 e 5. |
| Rebeldes | Seed contém tearsfallconstantly, Mandy, tavo, gamer123 e fill the void in my heart; nenhum dos dois snapshots documentados corresponde a esse conjunto. |
| Red Hot Chili Pibble | Seed atribui posição 5 tanto a Mjz como a Prada; snapshot indica Mjz 4 e Prada 5. |
| RisingRage | Seed atribui posição 2 tanto a Jam3s como a Hermit; snapshot indica jAM3S 2 e Hermit 3. |
| Team Spirit 2026 | Seed contém Batyuk na posição 3 e not_me na 5; snapshot pesquisado indica Collapse 3, not me 4 e rue 5. |
| Alias/caixa de nome | Há variações de grafia/capitalização em 1win, Team DK, Liquid, PARIVISION, OG, X5 Gaming e outros. Confirmar identidade antes de normalizar nomes. |

## Impacto técnico

O catálogo usa IDs de carta para referenciar jogadores, exige exatamente uma escolha útil por posição ao montar alguns lineups e mantém `art_key`/pools de assinatura associados ao registro. Em [builders.py](../../engine/dota86/builders.py), `smart_lineup` pega o primeiro jogador do time que corresponde à posição. Posições duplicadas podem, assim, deixar um jogador fora da escalação do bot.

Trocar o nome de um registro existente pode preservar o ID usado por coleções e decks, mas também pode atribuir ao novo nome a foto, a arte e o pool de heróis do jogador antigo. Trocar IDs ou remover registros, por outro lado, pode quebrar referências persistidas. O modelo atual também associa cada carta de jogador a um único `team`; ele não representa diretamente o mesmo jogador em snapshots diferentes de uma equipe.

## Próximo lote proposto — B-002

1. Resolver a política de identidade das cartas: atualizar registros existentes mantendo IDs; criar IDs por snapshot/evento e compatibilidade para cartas existentes; ou limitar este lote à correção de posições/aliases comprovados e adiar substituições de jogadores.
2. Com a decisão registrada, reconciliar somente as 35 equipes recomendadas e os snapshots de roster já documentados. Não inventar participações adicionais nem inferir função/região.
3. Manter snapshots alternativos de LGD, L1 e Rebeldes separados; não colapsar esses elencos em um roster anual.
4. Atualizar regiões apenas conforme a tabela regional aprovada e a evidência disponível; convites diretos não determinam por si só uma região de qualificatória.
5. Não criar adversários/circuitos neste lote e não calibrar bots.

Critério de saída sugerido: cada roster de B-001 fica representado de forma inequívoca; IDs e referências existentes permanecem íntegros ou contam com compatibilidade deliberada; cada time usado pelo montador tem um jogador válido em cada posição 1–5; lacunas e aliases incertos continuam explícitos.

**Checkpoint B-002 permanece pendente de aprovação do escopo e da política de identidade.**
