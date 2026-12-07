---
id: PLAN-DOTA86-064
status: DRAFT r2 (2026-12-06); B-001 a B-004 feitos e aceitos, B-005 aberto (2026-12-07). Ajustes do dono sobre a r1 em 2026-12-06 (conferência das regras do cartinha): faixas decrescentes, janelas e cópias repetidas rendem. Aguarda aprovação do conjunto
origem: pedido do dono em 2026-12-06 ("sistema de Patrocínio: cartas de time e de pro player rendem pontos passivamente para a conta")
papéis consultados: Atena (coordenação), Miyazaki (design da mecânica), Indiano (contrato de API e testes). Sequenciais, no mesmo assistente; sem revisão independente.
aprovação proposta: por lote, checkpoint no B-001
---

# PLAN-DOTA86-064 — Patrocínio: renda passiva das cartas de time e de pro-player

## 1. Evidência lida

- O nome e a ideia já são canon: PLAN-019 D6 (aprovado r2) chama de **Patrocínio** a renda da coleção, paga em **Pontos**, com
  faixas fixas, teto de ~20% dos Pontos diários de quem joga, VIP igual e patrocinadores fictícios.
- [ECON-r10](../../evidence/ECON-r10.md) já simulou uma versão: ×0,13 ≈ 9% dos Pontos de partidas (≈ 18 Pontos/dia) passa em E2–E6;
  ×0,27 (~18%) deixa E3 e E6 no limite. **Aquela versão pagava pelo valor da coleção inteira, em 4 janelas por dia.** O pedido novo
  é diferente: **só times e pros rendem**, e a renda é passiva. Os números do ECON-r10 servem de teto de ordem de grandeza, não de calibração.
- Hoje não há agendador no servidor (o `broken_expire` está pendente por isso). Portanto a renda tem de ser **calculada na hora da
  coleta, pelo tempo decorrido**, sem tarefa de fundo.
- Uma carta transferida (Trocas, Leilão, Mercado) é a **mesma linha** com outro dono (`market.transfer`); o `Card.created` não
  serve para saber desde quando o jogador a tem. A regra anti-exploit precisa funcionar sem isso (D5).
- Pro e time **não têm durabilidade** (só item), então "quebrado" não interfere.
- Modelo a copiar: a Roleta (`api/game/wheel.py`): estado por conta, `Ledger` com `operation_id`/`request` idempotente, interruptor
  `DOTA86_*_ON` desligado por padrão, conta `playtester` fora, `S._locked` para serializar.
- Memórias do dono: **não calibrar agora** (verificar que funciona; medir equilíbrio só se ele pedir) e **sempre fechar com recomendação marcada**.

- **Conferido em 2026-12-06** em https://cartinha.net/regras (aba Renda, com login do dono no navegador embutido): 4 janelas (00, 08, 14, 20 h), 1 atrasada guardada, botão Resgatar, renda por carta com ×3 por nível, faixas decrescentes sobre a mediana (100% a 2%), piso fixo de 100 por janela, bônus de obra completa. A página não diz se há proteção contra comprar antes do resgate. Não copiamos textos, números nem arte; o piso fixo e a mediana ficam de fora.

## 2. Mecânica proposta (resumo em uma frase)

Cada carta de time ou pro que a conta possui (**cópias repetidas também rendem**) soma à taxa diária da conta; a taxa passa por **faixas decrescentes** e é paga em **4 janelas por dia** (00, 08, 14 e 20 h, hora do jogo), com **1 janela atrasada guardada**;
o jogador toca em **Coletar** e os Pontos entram num lançamento só.

## 3. Decisões (cada uma com a recomendada marcada)

| # | Decisão | Opções | Recomendação |
|---|---|---|---|
| D1 | O que rende | **(a) qualquer time/pro na coleção** · (b) só o que está no deck ativo | **(a)**. É renda do colecionador; (b) misturaria com o Combate e puniria quem guarda cartas fora do deck |
| D2 | Cópias repetidas | ~~distinta~~ **DECIDIDO (dono, 2026-12-06): cada cópia rende** | Como no cartinha. As faixas (D6) limitam o efeito de empilhar repetidas; a Fusão continua subindo a taxa (2 Comuns 0,32 → 1 Rara 0,5; 2 Raras 1,0 → 1 Épica 1,4; 2 Épicas 2,8 → 1 Lendária 4,3) |
| D3 | Quanto rende | tabela por raridade, **time = 2× pro** (time é 1,5× mais raro no baú e só cabe 1 por deck), reaproveitando a proporção de `economy.card_value` (10/30/90/270) | ver §4 |
| D4 | Como cai | **DECIDIDO (dono, 2026-12-06): janelas.** 4 por dia (00, 08, 14, 20 h), pagas por botão **Resgatar** no Início; janela perdida vai junto no próximo resgate, **só uma fica guardada** (máx. 2 janelas pendentes) | Idêntico ao cartinha e ao ECON-r10. Cada janela paga 1/4 da taxa diária. Sem agendador: o servidor conta as janelas desde o último resgate |
| D5 | Anti-exploit (comprar carta cara antes de resgatar) | **(a) o resgate vale a MENOR taxa entre o resgate anterior e o atual**; carta nova só conta a partir do resgate seguinte · (b) recibo por carta | **(a)**. Não depende de `created`, não precisa de gancho em baú/fusão/troca/leilão. Fusão e compra fazem a taxa subir só no resgate seguinte |
| D6 | Limite de renda | **DECIDIDO (dono, 2026-12-06): faixas decrescentes fixas**, "como imposto de renda": 100% · 90% · 80% · 60% · 50% · 40% · 30% · 20% · 8% · 4% · 2% sobre a parte da taxa que cai em cada faixa; limites em 0,5 · 0,75 · 1 · 1,25 · 1,5 · 2 · 2,5 · 3 · 4 · 5 × a régua | Mesma forma do cartinha, com **régua fixa de 20 Pontos/dia** (o cartinha usa a mediana; aqui não há jogadores para isso, PLAN-019 D6). Sem teto duro: carta nova sempre rende algo |
| D7 | Dotinha+ | **(a) igual ao gratuito** · (b) janelas guardadas a mais ou ×1,5 | **(a)**. É o que o PLAN-019 D6 e o ECON-r10 pressupõem; o Dotinha+ já tem ×1,5 nas partidas |
| D8 | Elenco (pro + o próprio time = bônus) | (a) incluir já · **(b) deixar para depois do playtest** | **(b)**. É o gancho natural (o Patrocínio é "o time patrocina o pro"), mas dobra o escopo e a explicação na tela |
| D9 | Carta anunciada em Trocas/Leilão | **(a) continua rendendo até sair; ao sair, a taxa cai (D5)** · (b) para de render | **(a)**. Sem regra especial, sem estado novo |
| D10 | Moedas | **Só Pontos.** Nunca Fragmentos, Diamantes nem Marizetes | Fixo (Diamantes seguem sob análise jurídica; ver HANDOFF) |
| D11 | Interruptor e contas | `DOTA86_SPONSORSHIP_ON` desligado por padrão; `playtester` não coleta | Mesmo padrão da Roleta e do resgate de coleções |

## 4. Números provisórios (sem calibração, por decisão do dono)

Taxa por carta distinta, em **centésimos de Ponto por dia** (inteiros, sem ponto flutuante no servidor):

| Raridade | Pro | Time |
|---|---|---|
| Comum | 16 (0,16) | 32 |
| Rara | 50 | 100 |
| Épica | 140 | 280 |
| Lendária | 430 | 860 |

(≈ 1,6% do valor de desmontar por dia no pro, 3,2% no time; a progressão ×3 por raridade é a mesma do Desmontar e a do cartinha, ×3 por nível.)

**Taxa bruta da conta** = soma de todas as cópias de time e pro. **Paga por dia** = a taxa passada pelas faixas da D6 (régua 20):

| Taxa bruta (Pontos/dia) | Paga por dia | Por janela (÷4) |
|---|---|---|
| 1,6 | 1,6 | 0,4 |
| 10 | 10 | 2,5 |
| 24 | 21 | 5,3 |
| 100 | 35,4 | 8,9 |
| 300 | 39,4 | 9,9 |
| 1.050 | 54,4 | 13,6 |

O resgate paga a parte inteira e guarda o resto fracionário (centésimos) para o resgate seguinte. Pendentes: no máximo 2 janelas.

Ordem de grandeza (aritmética minha, **não simulada**; cópias repetidas somam, então o real tende a ficar acima):
- conta recém-aberta (pacote inicial, ~6 pros e ~2 times, quase todos Comuns): ≈ 1,6 Ponto/dia;
- meio de jogo (60 pros: 45 C, 12 R, 3 E; 10 times: 7 C, 2 R, 1 E): bruto ≈ 24, **paga ≈ 21 Pontos/dia**, perto dos ≈ 18 do ECON-r10 ×0,13;
- coleção avançada: a curva achata (100 bruto paga ≈ 35; 1.050 paga ≈ 54, a cauda de 2% nunca zera).

Risco que fica registrado, sem trava: Roleta (orçamento declarado ~9%), prêmios de coleção (3,5–5,5%), Missões (55 Fragmentos) e agora o
Patrocínio **somam** sobre os Pontos de partidas, e o ECON-r10 mediu o Patrocínio sozinho. Medir o conjunto só quando o dono pedir (`tools/economy_sim.py`
ainda modela a renda por valor da coleção toda; adaptar para "só time e pro" é parte dessa medição, não deste plano).

## 5. Lotes (aprovação por lote; commit só com autorização por rodada)

| Lote | Entrega | Arquivos prováveis | Pronto quando |
|---|---|---|---|
| **B-001 · Motor** | `engine/dota86/sponsorship.py` puro: taxa por carta (cópias somam), faixas da D6, janelas 00/08/14/20 h com 1 guardada, regra do mínimo (D5), resto fracionário; constantes em `economy.py` (`SPONSORSHIP_*`) | `engine/dota86/`, `tests/test_sponsorship.py` | Testes do motor: determinístico, cópia repetida soma, faixas (valores da tabela do §4), janela perdida guardada (só uma), compra antes de resgatar não rende, vender reduz, tudo inteiro |
| **B-002 · API** | Modelo `SponsorshipState` (conta, janela do último resgate, taxa nesse resgate, resto), migração (a próxima livre; hoje a `0053` é a última no disco, conferir contra a árvore local), `GET /api/sponsorship` e `POST /api/sponsorship/claim` (Resgatar) com `request_id` idempotente, ação `sponsorship` no `Ledger`, interruptor e conta `playtester` fora | `api/game/sponsorship.py`, `models.py`, `urls.py`, `views.py`, `settings.py`, `test_sponsorship.py` | Testes da API: duplo resgate com o mesmo pedido, corrida de dois resgates, troca/leilão no meio, conta playtester recusada, interruptor desligado = 404/503, `Ledger` com Pontos e sem Fragmentos |
| **B-003 · Telas, Manual e Guia** | Botão no Início ("Resgatar +N", como o do cartinha), painel do Patrocínio (cartas que rendem, taxa por dia, próxima janela, janela guardada, faixa atual), selo "+x/dia" no detalhe da carta de time/pro, seção do Manual, tarefa do Guia, nota de patch | `web/src/` (Início, Coleção, `Card.jsx`), `engine/dota86/manual.py` + fixture, `guide.py`, `patch_notes` | `npm run test:manual` e `test:guide` verdes, fixtures regeneradas, vistas no navegador em desktop e celular |
| **B-004 · Playtest do dono** | Roteiro curto: abrir, esperar a janela, resgatar, trocar carta e ver a taxa mudar | `.atena/evidence/PATROCINIO-064.md` | **Aceito em 2026-12-07** (evidência `PATROCINIO-064-B004.md`; ajuste: pílula +X/dia na barra superior) |
| **B-005 · Guia, nota de patch e ligar no dev** | Filtro de tarefa do Guia por recurso ligado (`guide.py`, `tasks.js`, testes de contagem) e a tarefa do Patrocínio; nota em `data/patch_notes.json` (texto na evidência do B-003); ligar o interruptor no dev só com autorização própria | `api/game/guide.py`, `web/src/guide/tasks.js`, `data/patch_notes.json`, testes do Guia | `test:guide` e testes do Guia da API verdes com o Patrocínio ligado e desligado; tarefa e nota só aparecem com ele ligado; vistas no navegador |

Dependências: nenhum pacote novo. Publicação, migração no dev e ligar o interruptor ficam com autorização própria (HANDOFF; `add.yaml`).

## 6. Gaps

- **BLOCKING:** nenhum.
- **RESOLVABLE (decididos pela recomendação, se o dono aprovar):** D1, D3, D5, D7, D9 e D11. **Decididos pelo dono:** D2, D4 e D6.
- **DEFERRED:** elenco (D8); medir o orçamento conjunto de Pontos; ícone e arte própria do Patrocínio (usar `Icons.jsx` até lá); linhas do Patrocínio
  no contrato `metrics/v1` do site; agendador (não é necessário aqui, o cálculo é preguiçoso).

## 7. Cuidados de execução

- A árvore está com ~150 arquivos modificados por outras frentes (Diamantes, Mercado, Missões…), inclusive `models.py`, `services.py`, `urls.py`,
  `views.py` e `settings.py`: conferir `git status` antes de cada lote e commitar só os arquivos deste plano.
- Rodar a API com `DOTA86_FOUNDER_ON=` (o `.env` local liga o Fundador e derruba 2 testes alheios).
- Nenhuma dessas ações foi executada: este documento é só o rascunho. Nada foi implementado, commitado ou publicado.
