# B-010a · Avisos e histórico (SPEC-DOTA86-039, 2026-12-03)

Feito e conferido pelo mesmo assistente (não é revisão independente). Sem commit.

## Entregue
Modelos `Notice` e `NoticeRead` (migração `0032`), `GET/POST /api/notices`, admin, comando `manage.py notice`,
seção "Avisos" no Início (até 3 não lidos, fixo primeiro), página `#/avisos`, `#/novidades` abre o Log.

## Verificado
- API 391 OK (1 pulado), com 5 testes novos; 11 `npm run test:*` OK; `0032` aplicada no local.
- Tela a 1440 e 390 px com dois avisos de exemplo (encerrados depois): fixo primeiro, "Entendi" tira do Início e o aviso
  continua em `#/avisos`; texto com `<b>` aparece como texto; sem rolagem lateral; botões e link com 40 px.

## Diferenças da spec
- **Comando além do admin:** em produção o admin do Django não é exposto; sem o comando não haveria como escrever lá.
- `#/novidades` reaproveita o Log, que já listava todos os patches.
- O histórico mostra também avisos encerrados; futuros e de outro público nunca saem.
- O aviso semanal de Marizetes (citado no PLAN-024) não entra na lista.

## Não verificado
Teclado, leitor de tela, contraste medido, tela do admin, conta DOTA86+ no navegador.
