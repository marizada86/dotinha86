# PATROCINIO-064-B001 — Motor do Patrocínio

PLAN-DOTA86-064 r2 ([rascunho](../vault/drafts/PLAN-DOTA86-064-patrocinio-r1.md)), lote B-001, aprovado pelo dono em 2026-12-06. **Local, sem commit, sem publicação.**

## Entrega

- `engine/dota86/sponsorship.py` (novo, puro, só inteiros em centésimos de Ponto): taxa por carta (pro 16/50/140/430 cP por dia, time 2×; herói e item = 0),
  cópias somam, faixas decrescentes com régua fixa de 20 Pontos por dia (100% a 2%), 4 janelas (00, 08, 14, 20 h) com 1 guardada
  (no máximo 2 pendentes), regra do mínimo entre o resgate anterior e o atual (D5), resto fracionário em quartos de cP.
- `tests/test_sponsorship.py` (novo): 28 testes.
- Desvio do rascunho: as constantes `SPONSORSHIP_*` ficaram no módulo novo, não em `economy.py` (arquivo com alterações alheias; a Roleta também guarda as dela em `wheel.py`).

## Verificação

- `PYTHONPATH=engine python -B -m unittest tests.test_sponsorship`: 28 OK.
- `PYTHONPATH=engine python -B -m pytest tests -q`: 262 passaram, 99 subtestes.
- Cobertos: só time e pro pagam; cópias somam; Fusão sobe a taxa; valores da tabela do §4 (24 bruto paga 21,1; 100 paga 35,4; 1.050 paga 54,4); a curva nunca paga mais que o bruto
  e a taxa marginal nunca sobe; janelas nos limites de dia, mês e ano; relógio para trás não paga; mesma janela duas vezes não paga; só uma janela fica guardada; comprar antes do
  resgate não rende; vender reduz; sem perda por arredondamento em 100 dias (160 Pontos exatos); quem resgata 1×/dia leva ~metade das janelas; determinismo.

## Limite conhecido (não é erro)

Na cauda de 2%, uma carta de 16 cP rende 0,32 cP por dia, abaixo da resolução inteira (a conta é arredondada para baixo uma vez, no total).
Uma Comum nova num álbum já enorme pode não mudar o pago; uma Lendária muda. Aceitável: é a ponta da curva e o valor é provisório.

## Próximo

B-002 (API: `SponsorshipState`, migração, `GET /api/sponsorship` e `POST /api/sponsorship/claim`, Ledger, interruptor `DOTA86_SPONSORSHIP_ON`), com aprovação.
