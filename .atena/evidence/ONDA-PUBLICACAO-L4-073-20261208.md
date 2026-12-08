# PLAN-DOTA86-073 · publicação do L4 e do "Limpar inventário" (conversão desligada)

Data: 2026-12-08. Autorização do dono: "Sim, autorizo" (nota do botão, suíte, push e pacote).

## Conteúdo
- De `b48c38990184` (publicado) para `7023bc2cfbfb`: `26b17ae` (Limpar inventário e pro-players do adversário),
  `0b4c480` (L4, invisível com a porta dos Diamantes fechada), `7023bc2` (nota "Preparar desafio") e registros.
- Sem migração nova, sem mudança de Dockerfile, compose ou dependências.

## Verificações
- API: 722 testes OK (1 pulado), sem migração pendente.
- Web: build e todos os `test:*` OK.
- Engine: 269 OK (também no clone limpo).
- Push: `877d7b9..7023bc2`, varredura de segredos sem achados.

## Pacote (clone limpo, com arte oficial)
- `Dota86-7023bc2cfbfb.tar` sha256 `97458155a45c29f5b64a3c39e047c6e468b8e0b1b33e1504f22413c437ec9329`
- `Dota86-art-20261208.tar` sha256 `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9`
- Manifesto contra o de `b48c38990184`: mudam só commit, nome, data e nome do pacote de arte (fora os hashes).
- Sem `.env`, `.atena` ou arte oficial dentro do pacote do código. Clone temporário apagado.

## Publicação
Feita pelo dono em 2026-12-08, 09:47–09:50 UTC (saída colada na conversa).
- `PASS dota86-dev atualizado: b48c38990184 -> 7023bc2cfbfb`; sem migração aplicada; 273 arquivos de arte.
- Backup antes da troca: `dota86_dev-20261208T094728Z.dump` (839721 bytes, restauração conferida, cópia externa ok).
- Sondas públicas ok. `PASS sobreposições reaplicadas`: todos os serviços da aplicação em `7023bc2cfbfb`, banco saudável.
- Ligados na lista da sobreposição: Comunidade, Mural, Mercado, Fundador, carteira e Roleta.

Leitura das chaves (10:08 UTC, `PASS leitura`): API em `7023bc2cfbfb`, `DOTA86_VIP_SHOP_ENABLED=1`, `DOTA86_SPONSORSHIP_ON=1`,
sem `DIAMOND_SOURCE` nem `WHEEL_DIAMONDS`; 0 lançamentos de Diamante; compras em Marizetes: 64 entregues, 1 `registered`.

Pendente: conferência das telas pelo dono.
