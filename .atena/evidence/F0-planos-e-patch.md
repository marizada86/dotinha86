# F0 · Planos do DOTA86+ à vista e "O que mudou no último patch" (PLAN-DOTA86-024)

Data: 2026-12-02. Aprovação do dono: "recomendações aprovadas" (Q1 a Q35 do PLAN-DOTA86-024, agora em `vault/canon`). **Nada commitado.** Falta o **pacote `DEV-r4`** e a janela do dono (ver "Falta").

## Plano
- PLAN-DOTA86-024 **aprovado** (r9) e promovido para `vault/canon`; acrescentada a Melhoria **Rounds em 2x** (`replay_2x`, replay a 2×); revisadas, como o Q20 pedia, a linha de Marizetes do **PLAN-003 §4.4** e a regra do **PLAN-007** (Melhorias de conveniência).

## O que mudou no código
| Parte | Entrega |
|---|---|
| Planos do DOTA86+ | `GET /api/wallet` devolve `plans` (1, 3 e 6 meses, 5/15/30 Marizetes, `full_price` e `available`); a tela **mostra os três sempre**, com "Em breve" nos que a Central ainda não vende e a nota "Os pacotes não têm desconto". A compra continua só com a carteira ligada e o produto à venda (`DOTA86_WALLET_BUNDLES_ENABLED`) |
| Patch notes | `data/patch_notes.json` (fora de `data/seed`, porque a impressão digital do catálogo hasheia os JSON de lá e invalidaria o cache dos bots), `api/game/patch_notes.py` (valida o arquivo, relê quando muda), `GET/POST /api/patch-notes`, `Player.patch_seen` (migração **0021**, aditiva), `PatchNotes.jsx` no Início (aberto com o selo NOVO até o "Entendi", depois uma linha recolhida; "Patches anteriores"). `Dockerfile.api` e `package_prod.py` levam o arquivo |
| Primeira entrada | "Nick, abertura de baú nova e rotina mais fácil": 8 novidades, 3 ajustes (reparo a 4, Forja com posse, PvE), 1 correção (e-mail), 2 "em breve" |

## Conferências
- `game.test_patch_notes`: 6 testes (arquivo válido e do mais novo para o mais antigo; arquivo ruim recusado; jogador novo vê o patch como novo, marca e some; versão desconhecida e login; patch mais novo volta a aparecer; os 3 planos, sem desconto, com `available` certo nas duas configurações da flag).
- API **276 OK**; `makemigrations --check` sem mudanças; `test:guide`, `test:manual` e build OK.
- Navegador (conta local): o patch aparece aberto com NOVO, "Entendi" recolhe e tira o selo; DOTA86+ mostra "1 mês · 5", "3 meses · 15", "6 meses · 30", todos "Em breve".
- `tools/ui_checks.py` (1440 e 390 px, patch aberto) em Início e DOTA86+: **0 abaixo da meta de contraste**.

## Falta para fechar a F0
1. **Commit** (precisa da sua autorização, `add.yaml`).
2. **Pacote `DEV-r4`** (`tools/package_prod.py` com o commit congelado e o pacote de arte) e a evidência DEV-r4.
3. **Sua janela** na VPS e a conferência do login no dota86-dev (o e-mail some da tela com este pacote).
