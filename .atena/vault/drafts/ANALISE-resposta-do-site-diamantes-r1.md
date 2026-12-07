# Análise da resposta do site ao pedido r2 (PLAN-DOTA86-073) · 2026-12-07

DRAFT. Nada implementado, publicado ou mudado. Fonte (rascunho do site, fora deste repositório):
`D:\dev\marizverso.com\.atena\vault\drafts\dota86-diamantes-20261207\PROPOSTA-DIAMANTES-DOTA86-r1.md`.
O ensaio e o verificador **não foram executados aqui**; as 43 conferências são relato do site.

## Compatibilidade com o jogo

- Contrato compatível com o desenho atual: evento de conversão com `funding` a mais (`wallet.py` já espera os 8 campos
  mais `funding`), sem erros novos.
- O L3 precisa: ligar `conversion_provider` a um provedor, aceitar `paid` no domínio novo, sair da trava `LOCAL`,
  creditar na carteira normal e separar as chaves `conversion_*` nas métricas.
- A leitura da VPS da Central (`leitura-vps-carteira.sh`) foi lida: só consulta (SQLite em modo leitura). As variáveis que
  ela imprime (`MZ_WALLET_*`, `MZ_DOTA86_WALLET_*`, `MZ_PIX_*`) são chaves, datas e um caminho de arquivo nos fontes
  consultados; nenhum segredo encontrado entre elas (busca parcial na árvore, completa na branch `feat/deposito-pix`).

## Pontos para o dono

| # | Assunto | Recomendação |
|---|---|---|
| S1 | Saldo de teste na estreia | **Separar por origem, sem zerar** (proposta do site). Substitui a nossa D7 aprovada ("a Central zera"): o objetivo se mantém e a Ruth não é afetada |
| S2 | Crédito manual conta como pago? | Não; só lançamento com recibo |
| S3 | Sem recarga Pix, o jogo novo não tem o que converter | Estrear só quando a recarga puder ser ligada logo em seguida (depende da análise jurídica); caso contrário, estrear sabendo que não há venda |
| S4 | Contestação, métricas, domínio (D4 a D6 do site) | Aceitar: tratamento manual, chaves separadas, cliente novo com credencial própria. Contestação e reembolso precisam de orientação jurídica |

Pergunta de fato (D3 do site): alguém já pagou e recebeu Marizetes por crédito manual?

## Cuidados

- **Não apagar `.atena/generated/b004-central-price/`:** segundo o site, é onde está o remendo 3/9/18 que roda na Central
  e não está nas branches.
- Atualizar o painel de métricas regrava ao menos os últimos 7 dias, inclusive os anteriores ao reset.
- Ordem: o L3 continua sem autorização. O L0 (aprovado no plano) e o L1 não dependem do site.

## Leitura da Central (2026-12-07, saída colada pelo dono)

- Imagem `2.0-rc6j-b004-precos-qa-r2`, saudável; preços 3/9/18. Carteira do Dota86 e renovação semanal ligadas
  (desde 2026-12-03).
- Nenhum recibo de pagamento e **nenhum crédito manual** (responde a D3 do site).
- 14 carteiras, soma 1318, maior 100. Extrato: 14 renovações (1400) e 8 compras do Dota86 (-82).
- 8 compras entregues (4 `dota86_vip`, 1 `_3m`, 2 `_6m`, 1 `repair_all`); **0 presas**: o reset do dev não deixa conta
  bloqueada.

## Decisão do dono (2026-12-07)

S1 a S4 aprovadas: o dono enviou ao site os fatos e as decisões ("mandei os 2"), incluindo a liberação do passo 1 do site
(só git local). A construção da conversão não foi autorizada.

## Atualização do site: proposta r2 (2026-12-07, colada pelo dono)

- Usar `PROPOSTA-DIAMANTES-DOTA86-r2.md`; o contrato (§2) não mudou.
- Passo 1 feito: branch local `release/rc6j-b004` (`db131f99`). Conferido aqui que a branch existe e que o último commit é
  o dos preços 3/9/18. Não foi enviada ao remoto. O `b004-central-price/` deixa de ser a única cópia.
- Ordem da estreia mudou: recarga Pix pronta, publicada e desligada antes de marcar; na janela, desligar a renovação,
  estrear aceitando só `paid` e ligar o Pix; depois um Pix real pequeno de conferência.
- Conversão no site ainda não autorizada; nada de publicação, merge ou VPS.
