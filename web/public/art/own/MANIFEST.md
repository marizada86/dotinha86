# Arte própria do Dota86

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
