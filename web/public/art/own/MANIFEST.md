# Arte própria do Dota86

## Coleção, Oficina e abertura · lotes visuais r1

| Uso | Arquivo | Dimensões | Bytes |
| --- | --- | ---: | ---: |
| Verso durante a revelação | [Verso de pedra](colecao/verso-pedra.webp) | 224 × 336 | 5.348 |
| Coleção sem cartas | [Expositor](colecao/expositor-vazio.webp) · [@2x](colecao/expositor-vazio@2x.webp) | 160 e 320 px | 6.826 e 17.120 |
| Forja sem itens disponíveis | [Bigorna](colecao/bigorna-fria.webp) · [@2x](colecao/bigorna-fria@2x.webp) | 160 e 320 px | 5.542 e 13.418 |

O verso é opaco e aparece durante a revelação. Os objetos têm transparência e acompanham mensagens em HTML. Os hashes dos exports estão no [manifesto técnico](art_own.json). [Masters e prompts](../../../../art/prompts/LOTES-VISUAIS-r1.md).

## Carreira · identidade visual r1

**Arena ao entardecer** é uma pintura ambiental original de teste para o Início e o Modo Carreira. O texto, o adversário, o deck e os controles são renderizados pela interface. A outra direção, Portão da arena, ficou no material de avaliação.

| Uso | Export | Dimensões | Bytes |
| --- | --- | --- | --- |
| Desktop | [Arena ao entardecer](carreira/arena-ao-entardecer-desktop.webp) | 1520 × 720 | 44.022 |
| Celular | [Arena ao entardecer](carreira/arena-ao-entardecer-celular.webp) | 640 × 640 | 29.532 |

Origem e masters: [ficha de produção](../../../../art/prompts/CARREIRA-ARENAS-r1.md). Os hashes dos WebP estão em [art_own.json](art_own.json). Os emblemas próprios da Carreira estão no [sprite de ícones](../../../src/icons.svg), com o nome de cada circuito ao lado na interface.

## Ilustrações dos primeiros passos · r2

| Tela | 192 × 192 | 384 × 384 |
| --- | --- | --- |
| Seu pacote inicial | [Baú](carreira/bau-pacote-inicial-r2.webp) · 11.126 bytes | [Baú @2x](carreira/bau-pacote-inicial-r2@2x.webp) · 29.260 bytes |
| Seu primeiro deck | [Cartas](carreira/cartas-primeiro-deck-r2.webp) · 10.258 bytes | [Cartas @2x](carreira/cartas-primeiro-deck-r2@2x.webp) · 24.184 bytes |

Exports WebP com transparência. [Ficha de produção, prompts e masters](../../../../art/prompts/INICIO-PRIMEIROS-PASSOS-r2.md).

| Peça | Estilo | Origem | 1x | 2x |
|---|---|---|---|---|
| BAU-BASE-fechado | v1 · âncora aprovada | ImageGen integrado · 2026-11-30 · B-001-04 | [200 × 200 WebP](BAU-BASE-fechado.webp) · 15.350 bytes | [400 × 400 WebP](BAU-BASE-fechado@2x.webp) · 46.890 bytes |

Os dois arquivos têm transparência. O [registro da peça](../../../../art/prompts/BAU-BASE-fechado.md) contém o prompt e o caminho do PNG de referência.

## Sequência de abertura · B-002

Os três quadros usam o mesmo canvas e têm a base na mesma altura. Para a sequência, use o baú fechado da pasta `abertura/`, que tem a mesma margem dos outros quadros.

| Estado | PNG de origem | 1x · 200 × 200 | 2x · 400 × 400 |
|---|---|---|---|
| Fechado | B-001-04 | [WebP](abertura/BAU-BASE-fechado.webp) · 14.088 bytes | [WebP](abertura/BAU-BASE-fechado@2x.webp) · 42.636 bytes |
| Entreaberto | B-002-02 | [WebP](abertura/BAU-BASE-entreaberto.webp) · 13.858 bytes | [WebP](abertura/BAU-BASE-entreaberto@2x.webp) · 41.174 bytes |
| Aberto | B-002-01, após renumeração | [WebP](abertura/BAU-BASE-aberto.webp) · 14.546 bytes | [WebP](abertura/BAU-BASE-aberto@2x.webp) · 42.668 bytes |

Estilo v1. Todos os WebP têm transparência. O quadro aberto foi deslocado 84 px para cima na montagem do canvas mestre, antes do redimensionamento. A leitura dos três estados foi conferida no [comparativo a 64 px](../../../../art/raw/B-002-sequencia-alinhada-64.png).

## Objetos aprovados para teste · B-003

Os WebP transparentes de 200 e 400 px incluem o envelope r3, o estojo r3 e as duas variantes aprovadas para teste de moeda, cristal e vinheta.

| Variante | 200 × 200 | 400 × 400 |
|---|---|---|
| PACOTE 01 · envelope r3 | [WebP](objetos/PACOTE-BASE-01.webp) · 6.926 bytes | [WebP](objetos/PACOTE-BASE-01@2x.webp) · 22.920 bytes |
| PACOTE 02 · estojo r3 | [WebP](objetos/PACOTE-BASE-02.webp) · 7.948 bytes | [WebP](objetos/PACOTE-BASE-02@2x.webp) · 25.210 bytes |
| MOEDA 01 | [WebP](objetos/MOEDA-BASE-01.webp) · 10.554 bytes | [WebP](objetos/MOEDA-BASE-01@2x.webp) · 30.474 bytes |
| MOEDA 02 | [WebP](objetos/MOEDA-BASE-02.webp) · 11.132 bytes | [WebP](objetos/MOEDA-BASE-02@2x.webp) · 32.562 bytes |
| CRISTAL 01 | [WebP](objetos/CRISTAL-BASE-01.webp) · 10.068 bytes | [WebP](objetos/CRISTAL-BASE-01@2x.webp) · 27.662 bytes |
| CRISTAL 02 | [WebP](objetos/CRISTAL-BASE-02.webp) · 11.302 bytes | [WebP](objetos/CRISTAL-BASE-02@2x.webp) · 32.252 bytes |
| VINHETA 01 | [WebP](objetos/VINHETA-BASE-01.webp) · 6.602 bytes | [WebP](objetos/VINHETA-BASE-01@2x.webp) · 19.212 bytes |
| VINHETA 02 | [WebP](objetos/VINHETA-BASE-02.webp) · 5.310 bytes | [WebP](objetos/VINHETA-BASE-02@2x.webp) · 15.766 bytes |

A aplicação dos assets e a avaliação na interface do jogo ficam pendentes.

## Faíscas de abertura aprovadas · B-004

| Uso previsto | Candidata | 200 × 200 | 400 × 400 |
|---|---|---|---|
| Drops comuns | 01 · Leque contido | [WebP](efeitos/FX-FAISCAS-ABERTURA-comum.webp) · 566 bytes | [WebP](efeitos/FX-FAISCAS-ABERTURA-comum@2x.webp) · 1.072 bytes |
| Drops de maior raridade | 02 · Leque amplo | [WebP](efeitos/FX-FAISCAS-ABERTURA-maior-raridade.webp) · 1.154 bytes | [WebP](efeitos/FX-FAISCAS-ABERTURA-maior-raridade@2x.webp) · 2.406 bytes |

WebP sem perdas, com os canais RGB iguais e fundo preto. Usar com composição aditiva ou modo tela. A regra de acionamento por raridade está registrada para integração. O teste em jogo permanece pendente.

## Luz combinada de abertura aprovada · B-004

Efeito r3 em WebP sem perdas, com luminância neutra sobre preto. Os atlas contêm só a camada de luz para composição em modo tela sobre a sequência alinhada do baú.

| Atlas | Tamanho da célula | Dimensões do arquivo |
|---|---|---|
| [1x](efeitos/FX-LUZ-ABERTURA.webp) · 10.708 bytes | 200 × 200 px | 1000 × 800 px |
| [2x](efeitos/FX-LUZ-ABERTURA@2x.webp) · 18.926 bytes | 400 × 400 px | 2000 × 1600 px |

A grade tem cinco colunas por quatro linhas. Ler as primeiras 17 células da esquerda para a direita, de cima para baixo. Reproduzir a 25 quadros por segundo, uma vez por abertura. Com a sequência aprovada, mostrar o baú entreaberto em 280 ms, começar o efeito em 320 ms, trocar para o baú aberto em 480 ms e retirar a luz em 1.000 ms. Os quadros 1 a 4 do atlas acompanham o baú entreaberto. Os quadros 5 a 17 acompanham o baú aberto. Usar a mesma posição e escala do sprite.

A composição dos 17 quadros foi comparada com a prévia aprovada. A integração e o teste em jogo seguem pendentes.

## Cenários aprovados · B-005

| Cena | Candidata | WebP · 2560 × 1440 |
|---|---|---|
| Altar | 01 · Câmara chanfrada | [CENA-ALTAR-01.webp](cenarios/CENA-ALTAR-01.webp) · 251.944 bytes |
| Entrada | 01 · Pórtico de ferro | [CENA-ENTRADA-01.webp](cenarios/CENA-ENTRADA-01.webp) · 251.320 bytes |

Estilo v1, formato 16:9. Os PNGs de origem medem 1672 × 941 px e foram ampliados para a resolução de entrega. A avaliação com a interface do jogo segue pendente.

## Raios e poeira aprovados · B-004

| Variante | 200 × 200 | 400 × 400 |
|---|---|---|
| Raios 03 · Luz pela fresta | [WebP](efeitos/FX-RAIOS-ABERTURA-03.webp) · 1.108 bytes | [WebP](efeitos/FX-RAIOS-ABERTURA-03@2x.webp) · 3.274 bytes |
| Poeira 03 · Grãos suspensos | [WebP](efeitos/FX-POEIRA-ABERTURA-03.webp) · 348 bytes | [WebP](efeitos/FX-POEIRA-ABERTURA-03@2x.webp) · 760 bytes |

Os efeitos estáticos são WebP sem perdas, em cinza neutro sobre preto. A posição aprovada foi incorporada ao canvas de cada efeito. Usar composição em modo tela e a mesma posição e escala do [baú aberto](abertura/BAU-BASE-aberto.webp). A avaliação em jogo segue pendente.

> **Conferência técnica** (PLAN-DOTA86-022 A1): `python -B tools/art_own_manifest.py` grava `art_own.json` (bytes, sha256 e dimensões de cada WebP) e confere o orçamento e o par 1x/2x; `--check` só confere. A pasta `objetos/` era `teste-b003/`.

## Preparação, defesa e resultado · lote main r1

| Arte | WebP 96 × 96 | WebP 192 × 192 |
| --- | ---: | ---: |
| Mesa tática | 3.580 bytes | 9.468 bytes |
| Escudo de defesa | 3.154 bytes | 8.122 bytes |
| Insígnia de vitória | 4.466 bytes | 12.056 bytes |
| Insígnia de derrota | 4.084 bytes | 10.638 bytes |

Lote experimental com alfa e sem animação. O resultado carrega somente a insígnia correspondente. [Prompts e proveniência](../../../../art/prompts/LOTE-MAIN-VISUAL-r1.md).

## Loja, Elenco e Trocas · lote main r1

| Arte | WebP 96 × 96 | WebP 192 × 192 |
| --- | ---: | ---: |
| Baú de Itens | 3.572 bytes | 8.250 bytes |
| Elenco vazio | 3.070 bytes | 7.070 bytes |
| Vitrine de trocas | 3.132 bytes | 7.362 bytes |

Ilustrações estáticas, com alfa. [Prompts e proveniência](../../../../art/prompts/LOTE-MAIN-LOJA-ELENCO-TROCAS-r1.md).

## Tranca e baús temáticos · r1

| Arte | WebP 1× | WebP 2× |
| --- | ---: | ---: |
| Baú-base entreaberto r2 | 200 px · 13.520 bytes | 400 px · 40.188 bytes |
| Placa Pros | 80 px · 2.602 bytes | 160 px · 6.996 bytes |
| Placa Heróis | 80 px · 3.032 bytes | 160 px · 8.664 bytes |
| Placa Itens | 80 px · 2.616 bytes | 160 px · 7.168 bytes |
| Placa Posição | 80 px · 2.522 bytes | 160 px · 6.676 bytes |
| Placa Roleta | 80 px · 2.986 bytes | 160 px · 8.272 bytes |

A placa acompanha o corpo usando a mesma transformação em cada quadro. O quadro entreaberto anterior fica disponível para comparação. A aplicação usa a r2. [Prompts e proveniência](../../../../art/prompts/BAUS-TEMATICOS-r1.md).

## Baús e Roleta · r2

| Arte | WebP 1× | WebP 2× |
| --- | ---: | ---: |
| Painel Pro-players | 2.762 bytes | 8.256 bytes |
| Painel Heróis | 2.588 bytes | 8.164 bytes |
| Painel Itens | 2.440 bytes | 7.556 bytes |
| Painel Posição | 2.436 bytes | 7.492 bytes |
| Aro da Roleta | 17.692 bytes | 48.380 bytes |

Painéis em 96 × 44 e 192 × 88, com transparência. Aro em 256 × 256 e 512 × 512, com centro vazado. O aro é desenhado dentro do disco existente e gira com as fatias. As primeiras placas foram mantidas como registro da r1. [Prompts e masters](../../../../art/prompts/BAUS-ROLETA-r2.md).
