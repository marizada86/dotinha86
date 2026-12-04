# PLAN-MZ-PENDENCIAS-20261203 · B-006b (painel de métricas na Central), 2026-12-03

Aprovação do dono no chat: "b-006b aprovado com commit local". Push, pacote e janela **não** aprovados.

## Cópia do painel antigo (antes de portar)
`D:/dev/marizverso/backup-kit-20261203/painel-metricas-site-antigo-20261204.zip`: 107 arquivos mais o diff dos
rastreados, sha256 `a22730e5ee51a491600fe8cd027cbf457ca571455bd25dc3631b00720e3e78a9`. Seleção do painel e vizinhança;
**não** é cópia de todas as mudanças sem commit da raiz.

## Feito
Commit local `eee55b48`, branch `release/rc6h` (sobre `efced212`, worktree `rc6g-clean`).
- `/conta/metricas`: só admin com MFA; link na área Equipe; PT e EN.
- Coletor: botão "Atualizar agora" consulta o dota86-dev (primeira vez 30 dias; depois 7 ou o que faltar).
- Migração `0020-metrics` (2 tabelas novas). Validação do contrato metrics/v1 e supressão de 1 a 4.
- `mmr_buckets` mostrado quando o jogo mandar; antes disso, `rating_buckets`.
- Sem `MZ_METRICS_FILE` a página abre e não consulta nada.

## Diferenças para o painel antigo
- Só Dota86. Ficaram de fora os coletores de dados do site/launcher, a importação por arquivo e a lista dos outros jogos.
- Sem atualização automática na Central (o retrato diário já é garantido pelo B-006a).
- HTML do servidor com SVG; sem recharts nem JavaScript.

## Verificação
- `verify-metrics.mjs`: PASS, 37 conferências (jogo simulado). `npm run build` saiu 0.
- 15 verificadores passam; `verify-entrypoint` e `verify-oidc-web` falham como já falhavam.
- Não conferido: a tela no navegador; a consulta contra o dota86-dev real.

## Falta (precisa de sim)
Push; pacote `rc6h`; levar o token do dota86-dev para um arquivo de segredo da Central na VPS; janela (tem migração).

## Push e pacote (2026-12-03)
Dono: "Sim, enviar e montar". `release/rc6h` em `origin` = `eee55b4880e9d2d51eabe33d3450e88bf0dc16db` (conferido).
Pacote `D:/dev/marizverso.com/workspace/marizverso-2.0/B-D1-Central-rc6h/`:
`Central-rc6h-eee55b48.tar` (`d0f80bf4aa653e18b0c61a0568e4814a02eff6f8e423babfd9c0c06761bc7160`), `central-metricas-segredo.py`,
`rc6h-compose.py`, `central-rc6h.sh`, `central-rc6h-rollback.sh`, `central-rc6h-flags.sh`, `SHA256SUMS.rc6h`.
Conferido: `sha256sum -c`, `bash -n`, sintaxe Python, editor do compose (aplicar, reverter idêntico, recusar repetição)
num compose de exemplo. Não executado: segredo, janela, rollback, imagem Docker.
`public/local.css` nunca foi substituído por pacote anterior: se a base da imagem diferir, a janela para antes da troca.

## Publicado pelo dono (2026-12-04 UTC, log colado na conversa)
Substitui o "Não executado" para segredo e janela. `PASS rc6h em produção` às 00:19:41. Base conferida, 7 verificadores na imagem
(métricas: 37), ensaio, backup `central-20261204T001913Z.tar` (Drive ok), sondas OK, 10 contas preservadas, consulta real de
métricas ao dota86-dev: 200. Imagem `sha256:ace75f08…`. Anterior: `compose.yaml.rc6g`. Log: `central-rc6h-20261204T001750Z.log`.
Pendente: o dono abrir `/conta/metricas` e usar "Atualizar agora". Rollback não executado.

Aceite: o dono confirmou o painel em `/conta/metricas` ("Sim, apareceu assim"). **B-006b concluído; B-006 concluído.**
