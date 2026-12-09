# PLAN-DOTA86-078 · Diamante vira Gema · r1

DRAFT, 2026-12-09. **Recomendações aprovadas pelo dono em 2026-12-09** (as quatro decisões abaixo, na opção
recomendada). Implementação local em andamento, sem commit. Pedido do dono: trocar o nome da moeda premium de **Diamante** para **Gema**,
mais temático, com a imagem anexada na conversa como referência (pedra lapidada em brasa, espiral laranja, num
engaste de metal).

## Recomendação em uma linha

Trocar **só o que o jogador vê** (textos, manual, notas de patch, ícone), manter **todos os identificadores
internos** como estão (`diamond*` em modelos, API, SKUs, chaves de ambiente, contrato com a Central) e fazer isso
**antes da estreia**, num lote único com um aviso ao site para a Central trocar o nome do lado dela.

## Por que não renomear por dentro

O mapeamento achou cerca de 450 ocorrências em 62 arquivos. Boa parte é contrato ou histórico:

| Camada | Exemplos | Risco de renomear |
|---|---|---|
| Banco | migrações `0048_diamond_wallet`, `0051_diamond_duel`, campos em `models.py` | Migração de renome sem ganho para o jogador; migrações antigas não se editam |
| Contrato com a Central | `MZ_DOTA86_DIAMONDS`, `MZ_DOTA86_LEGACY_CLOSED`, produto da conversão, script `central-rc6l-diamantes.sh` | Exige mudança coordenada no site já em produção (rc6l) e reabre a ordem do dia da onda 8 |
| Ambiente e flags | `DOTA86_DIAMOND_ACCEPT_TEST`, `diamonds_only`, `wheel_diamonds` | Quebra VPS, worker e notas de patch condicionadas |
| API e rotas | `diamond_pvp_views`, `#/pvp-diamantes`, chaves JSON (`diamond_lost`, `vip_shop`) | Links salvos e cliente antigo em cache |
| Comandos | `diamond_export`, `diamond_pvp_expire` | Cron e runbooks da VPS |

Trocar o nome exibido resolve o tema sem tocar em nada disso. Fica registrado em comentário curto onde preciso:
"Gema no jogo; `diamond` no código".

## O que muda (o que o jogador vê)

1. **Web**: textos em `main.jsx` (selo do saldo e aba da Loja), `OpeningOverlay.jsx`, `MissionPanel.jsx`,
   `MatchOutcome.jsx`, `pages/VipShop.jsx`, `pages/DiamondPvp.jsx`, `pages/Marizetes.jsx`, `pages/Wheel.jsx`,
   `pages/workshop/Bench.jsx` e `PerkLock.jsx`, mensagens de erro em `api.js`, `sections.js`.
2. **Manual**: `guide/manual.js` e `engine/dota86/manual.py`, incluindo os pares de substituição exata das linhas
   ~380 a 398 (os dois lados do par mudam juntos, senão a troca deixa de casar sem erro) e
   `tests/fixtures/manual_numbers.json`.
3. **API**: textos visíveis em `missions.py` (ex.: `currency: "Diamantes"`), `vip_shop.py`, `wallet.py`,
   `wheel.py`, `patch_notes.py` e `data/patch_notes.json`.
4. **Ícone**: hoje o saldo usa o glifo `crystal`. Trocar por um glifo `gem` novo (ver Arte).
5. **Rota visível**: manter `#/pvp-diamantes` e `#/loja-vip`; opcional criar `#/pvp-gemas` como apelido. Recomendo
   **não** mexer agora.

### Gramática: o ponto que mais quebra

Diamante é masculino, Gema é feminino. Não dá para fazer troca cega:

| Antes | Depois |
|---|---|
| um Diamante / 1 Diamante | uma Gema / 1 Gema |
| nenhum Diamante de teste mudou | nenhuma Gema de teste mudou |
| Porta dos Diamantes | Porta das Gemas |
| os Diamantes voltam a ficar disponíveis | as Gemas voltam a ficar disponíveis |
| Diamantes de verdade | Gemas de verdade |

Recomendo revisar frase a frase (lista gerada por busca, edição manual) e adicionar uma checagem em
`web/scripts/check_manual.mjs` e `check_menu.mjs` que falhe se "Diamante" aparecer em texto visível.

## Arte

- A referência anexada serve como **direção de clima**: pedra lapidada, núcleo em brasa laranja com espiral, engaste
  de metal escuro. Ela parece arte de outro jogo; recomendo **não copiar nem decalcar**, só gerar uma peça original
  no pipeline de `art/prompts/` (novo `GEMA-BASE.md`, irmão de `CRISTAL-BASE.md` e `MOEDA-BASE.md`).
- Conflito com o estilo v1: `_estilo.md` e os prompts proíbem "colored magic glow". Recomendo abrir **uma exceção
  contida** para a Gema: brilho laranja **só dentro da pedra** (brasa), engaste de ferro enegrecido com filete de
  ouro velho, fundo transparente, sem raios nem halo. Assim ela fica premium sem fugir do resto.
- Saídas: ícone grande (Loja, Roleta, confirmações) e glifo pequeno de 18 px para o selo do saldo, legível em
  silhueta.
- Colisão de nome: as cartas já têm uma "gema" de raridade (`Card.jsx`, `.gem`). É só visual e o rótulo diz a
  raridade, então o risco é baixo; recomendo renomear o comentário interno para "selo de raridade" para evitar
  confusão no código.

## Site e Central

A Central (rc6l) mostra a conversão "Marizetes → Diamantes" do lado dela. Recomendo um aviso ao site (draft
`AVISO-para-o-site-gema-r1.md`) pedindo **só a troca do nome exibido**, mantendo `MZ_DOTA86_DIAMONDS`, produto e
script como estão. Isso não altera a ordem do dia da onda 8.

## Notas de patch

Conferir se alguma nota que fala em Diamantes já apareceu para jogador em produção.
- **Se não apareceu** (esperado: tudo de Diamantes está atrás de chave e a estreia não aconteceu): reescrever as
  notas direto com Gema.
- **Se apareceu**: manter o histórico e somar uma nota "Diamantes agora se chamam Gemas. Seu saldo continua o
  mesmo."

Contas: nada muda no saldo, então não há migração nem reset ligado a isto.

## Lotes

| Lote | Conteúdo | Pronto quando |
|---|---|---|
| A | Arte: `GEMA-BASE.md`, 2 ou 3 candidatas, escolha do dono, glifo `gem` | Dono escolhe a candidata |
| B | Textos web, manual, API e notas de patch, com a checagem anti-"Diamante" | Suítes web e API verdes, busca por "Diamant" sem ocorrência em texto visível |
| C | Ícone novo no selo, Loja, Roleta e abertura do baú | Conferido no navegador, celular e desktop |
| D | Aviso ao site | Site confirma a troca do nome na Central |

A e B correm em paralelo; C depende de A; D pode sair junto de B.

## Decisões do dono

1. **Escopo**: só nome exibido, identificadores internos ficam (recomendado) **ou** renome completo.
2. **Arte**: exceção contida de brilho só na pedra (recomendado) **ou** gema sem brilho, dentro do estilo v1.
3. **Quando**: antes da estreia, junto da onda 8 (recomendado) **ou** depois.
4. **Site**: enviar o aviso de troca de nome (recomendado).

## Gates

Commit, merge, publicação e qualquer dependência nova seguem `.atena/add.yaml`: aprovação explícita do dono a cada
rodada.
