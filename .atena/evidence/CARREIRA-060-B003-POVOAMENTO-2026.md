# Carreira · PLAN-DOTA86-060 r3 · Povoamento de 2026

Autorização registrada em 05/12/2026. Recorte implementado localmente: cinco classificatórias fechadas do TI, o TI a partir da fase de grupos e a Esports World Cup a partir da fase de grupos. Os dois torneios internacionais são jogáveis como sequências de adversários do jogo.

| Campeonato e recorte | Esperadas | Escalações completas e adversários jogáveis |
| --- | ---: | ---: |
| TI · Classificatória fechada da China | 8 | 8 |
| TI · Classificatória fechada da América do Sul | 10 | 10 |
| TI · Classificatória fechada do Sudeste Asiático | 10 | 10 |
| TI · Classificatória fechada da América do Norte | 4 | 4 |
| TI · Classificatória europeia unificada | 16 | 16 |
| The International | 16 | 16 |
| Esports World Cup | 24 | 24 |
| **Total de participações** | **88** | **88** |

As equipes podem aparecer em eventos diferentes. A versão local tem 67 cartas de time e 517 cartas de pros. Esta entrega acrescentou 32 times, 162 cartas de pros e 88 registros de escalação por fase à base anterior. O validador conferiu 97 adversários nas seis trilhas e nos circuitos complementares. Somando 40 do Pro Net e cinco do Amador, são 142 adversários.

WEU e EEU retêm seus cursores e dão acesso à mesma classificatória europeia. Concluir uma das cinco classificatórias libera TI e EWC, com progresso independente. Os números existentes das etapas foram mantidos, com novas etapas acrescentadas às trilhas e novos circuitos no fim do manifesto. Cada equipe mantém a identidade do catálogo, e o adversário mostra o nome de competição e usa o roster daquela fase. Exemplo: LGD joga com TaiLung na classificatória e Topson no TI. A EWC usa sua escalação própria, incluindo Zayac no L1GA.

Fontes de escalação e contagem por fase estão no [manifesto pesquisado](../../data/research/circuitos/career_2026_phases.json). A [página oficial da EWC](https://ewc-web.prod.esf-systems.com/en/competitions/2026/dota2) e a [cobertura do TI](https://dotesports.com/dota-2/news/dota-2-ti-2026-schedule-results) confirmam o recorte internacional. Novas cartas sem dados de heróis de assinatura usam campo vazio e arte padrão do catálogo.

## Verificações

- O validador comparou equipes e escalações de cada fase com o manifesto de origem e montou os 142 bots.
- Os 14 testes Django focados de Carreira passaram em SQLite isolado. Incluem uma sequência de vitórias controladas na NA até o primeiro desafio do TI, gates do circuito europeu e testes de troca de escalação, nome de competição e liberação de avulsa em qualquer rota válida.
- O importador foi executado novamente e manteve SHA-256 idênticos nos quatro arquivos de saída. Todos os IDs do HEAD de times e de pros permanecem presentes, dentro do limite de 128 caracteres.
- Build web e checks de Guia e Manual passaram. O playtest de dificuldade e progressão entre os campeonatos permanece pendente.

As qualificatórias abertas e os demais torneios do inventário anual ficam fora deste recorte jogável de 2026. A calibração das trilhas e o ensaio de atualização anual seguem pendentes no fechamento do B-003.
