---
id: FUNDADOR-r2
spec: SPEC-DOTA86-041
data: 2026-12-03
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# "Informar pagamento" e rota de avisos

## Entregue
Botão na modal, `Player.founder_reported` (migração `0030`), `POST /api/founder/report`,
`GET /api/internal/founder/v1` (desligada sem `DOTA86_FOUNDER_TOKEN`), `grant_founder --dismiss`, DEPLOY.md e o pedido ao
site em `vault/drafts/PEDIDO-para-conversa-do-site-avisos-fundador.md`. Commit local autorizado pelo dono em 2026-12-03; sem push, sem publicação.

## Verificado
- API: 386 testes OK (1 pulado), com o `engine/dota86/strength.py` modificado por outra conversa presente na árvore.
- Web: 11 `npm run test:*` OK no Windows (dentro do contêiner `web` os que leem arquivos fora de `web/` não rodam).
- Local, conta `atena_fund41` (playtester): botão na modal; depois do clique, "Aviso de pagamento enviado em 03/12/2026";
  a 375 px sem rolagem lateral.

## Não coberto
Rota com token pelo servidor de desenvolvimento (só por teste automático), a tela do painel do site, a VPS.

## Ambiente local
Migração `0030` aplicada no banco de desenvolvimento. O anúncio já estava ligado (`DOTA86_FOUNDER_ON=1`, até 2027-01-02) e
ficou assim.
