---
id: PLAN-DOTA86-074
title: Menu, Loja, Oficina, Melhorias, Combate, Cartas, Elenco, Trocas e Início
status: APROVADO r3 por lote (dono, 2026-12-08: "tudo aprovado com suas recomendações, autorizo o lote a"). D1 a D14 definidas. Autorizado só o lote A.
substitui: r2 (mesmo dia)
approval_mode: per-batch
levantado em: 2026-12-08, HEAD `f9d265d`
participação: Atena, com os procedimentos de Miyazaki (design e jogo), Indiano (código) e Odin (nomes de times) consultados em sequência pelo mesmo assistente. Sem revisão independente.
---

# PLAN-DOTA86-074 · r3

## Ajustes do dono (2026-12-08)

- **Queima:** qualquer item Comum pode ser queimado por Fragmentos (§2.4). Confirmada como descrita, com D13 e D14.
- **Novo:** 1% de sorte na Forja, na Fusão e no Reparo, com aviso em tela (§2.4).
- **D2:** os baús em evidência são os **5 do pacote inicial** (§2.5).
- **D5:** Forja **5 por dia grátis, 7 com Dotinha+** (§2.4).
- **D11:** o feed mostra **Rara, Épica e Lendária**; só Comum fica fora (§2.10).

## 0. O essencial

1. **9 lotes**, do mais seguro ao mais arriscado. Os dois primeiros não dependem de decisão de economia.
2. **Dois defeitos reais encontrados:** o Baú de Itens pode entregar pro, herói ou time (Sorte acumulada); a Vitrine tem a arte por cima dos botões.
3. **Três pedidos mudam regra já aprovada:** item quebrado (PLAN-063), pro negociado voltar ao nível 1 e melhorias vendidas uma a uma.
4. **"Ativar Diamantes" não é código:** é a onda 8 do PLAN-073 e depende da conversa do site.
5. Sem calibração de números (decisão sua anterior). Todo valor novo abaixo é provisório.

## 1. O que foi conferido

| Achado | Prova |
|---|---|
| Menu com 21 itens e 6 títulos numa conta comum | tela local |
| Baú de Itens: quando a garantia dispara e a 1ª carta é item, ela vira pro, herói ou time | `services.py` `_pity` |
| Vitrine: arte maior que a caixa, cobrindo texto e botão "Disponibilizar"; com "Ninguém" os botões ficam desativados sem dizer por quê | tela local; `Trades.jsx`, `market.css` |
| Fusão recusa carta em deck ou na defesa | `services.py` `_owned(free=True)` |
| Forja: 1 por dia (2 com Dotinha+), o mesmo item pode repetir | `economy.py` `DAILY_LIMITS` |
| Troca e leilão zeram nível e XP do pro | `market.py` `transfer` |
| Pro Net: os 40 desafios se chamam "Time misto · região" | `services.py` `_career_bot_info` |
| Patrocínio já conta carta de time (2× o pro), mas sem bônus sobre os pros; o Elenco só lista pros | `sponsorship.py`, `Roster.jsx` |
| Pacote avulso: mostra tudo; pro da Carreira fica trancado até vencer a etapa; times livres | `Shop.jsx`, `locked_single_cards` |

Não conferido: o `dota86-dev` na VPS, testes automáticos, telas no celular, Preparar desafio em tela (lido só no código).

## 2. Proposta por área

### 2.1 Menu e "Competitivo"

De 21 itens para 10. Telas irmãs viram abas; nenhuma rota deixa de existir.

| Grupo | Item | Abas dentro |
|---|---|---|
| | Início | |
| Jogar | Carreira | Jogar · Histórico |
| Jogar | **Competitivo** (era Ranked) | Ranqueado · **Desafio apostado** (era "Duelo de teste") · Histórico |
| Meu time | Decks | |
| Meu time | Elenco | |
| Meu time | Coleção | |
| Meu time | Oficina | |
| Gastar | Loja | Baús · Diamantes (era Loja VIP) · Dotinha+ · Roleta |
| Social | Mercado | Trocas · Leilão |
| Social | Comunidade | Comunidade · Amigos · Conquistas · Pedir personagem · Log |

- Os contadores do menu (MMR, Patrocínio, giros, ponto de baú) continuam no item que passou a agrupar.
- A aba Desafio apostado só aparece onde o duelo já está ligado (hoje, só local). **Mudar de lugar não liga o duelo**; a análise jurídica continua pendente.
- "Ranked" vira "Competitivo" em telas, Guia, Manual e mensagens. Notas de atualização antigas ficam como estão.

### 2.2 Botão do topo: "Hoje"

Troca "Baú grátis" por um botão com o número de coisas a fazer. Ao abrir:

- baús grátis, do pacote inicial e de missão para abrir;
- baús que ainda dá para comprar hoje (e se os Pontos bastam);
- forjas livres, partidas com recompensa cheia, giros, janelas do Patrocínio;
- pares para fundir, itens quebrados, coleções para resgatar, votações.

Cada linha leva à tela certa; o "abrir o baú grátis num clique" continua para quem tem a melhoria. O número do botão conta só o que é grátis ou está esperando (compra não conta). **Recomendação:** a informação é livre para todos, e a melhoria Dashboard sai do catálogo.

### 2.3 Início

De cima para baixo:

1. **Um só "próximo passo"**, com um botão: abrir o pacote inicial, montar o time, escolher a região, desafiar.
2. **Hoje:** a mesma lista do botão do topo (substitui "Cotas do dia" e "Pendências").
3. **Sua trilha:** posição na Carreira e missões.
4. **Novidades:** avisos e patch recolhidos, no fim.

"Seus decks" vira uma linha com atalho. Últimas partidas ficam no Histórico.

### 2.4 Oficina

**Fundir cartas equipadas**

- A lista de fusão passa a incluir cartas em decks de ataque e de defesa, com um selo dizendo onde estão.
- Antes de fundir, um aviso lista os decks: a carta sai deles, a nova vai para a Coleção e você a coloca de volta.
- Deck que perdeu pro ou herói fica incompleto e não joga até ser completado.
- Carta da defesa: **a defesa é retirada** e o Competitivo fecha até definir outra.
- Carta travada ou anunciada no Mercado continua recusada. Fundir em lote e Quick fundir seguem só com cartas livres.

**Forja:** 5 por dia (7 com Dotinha+), sem repetir o mesmo item no dia. Vale também para "Forjar Favoritas". Pede migração pequena (itens forjados hoje).

**Queimar item por Fragmentos** (pedido do dono)

Hoje há duas ações: **Desmontar** (vira Fragmentos, Comum vale 10, recusa cópia da Forja) e **Queimar** (a carta doa durabilidade a outro item). Passa a ser:

- **Queimar:** qualquer item Comum, inclusive cópia da Forja e item quebrado, é destruído e vira Fragmentos.
- A queima que transfere durabilidade **deixa de existir** (confirmado pelo dono). Reparo passa a ser só por Fragmentos.
- Ficam protegidos: item em deck ou na defesa, travado ou anunciado no Mercado.
- Valor: **10 Fragmentos**, igual ao Desmontar de hoje, também para cópia da Forja (D13, definida).
- Item Comum usa o nome Queimar; Desmontar continua para o resto (Rara ou melhor, pros, heróis).
- Queima na Coleção (carta ou seleção) e na Oficina. "Queimar sugeridas" (Triagem) passa a queimar em lote por Fragmentos. Quick sell aceita também a cópia da Forja Comum.
- Queimar a última cópia original tira o direito de forjar aquele item: a confirmação avisa.
- "Queimar outra carta" sai da tela de reparo (o problema da lista com carta travada some junto).
- **Fornalha** (forjar e queimar no item gasto) perde a função: será retirada, com devolução do que foi pago (D14, definida).
- Ajustar missões da Oficina, Guia e Manual.
- **Atenção:** com 5/7 forjas grátis, forjar e queimar rende até 50/70 Fragmentos por dia, que servem também para fusão. Valor provisório, sem calibração agora.

**Sorte na Oficina (1% em cada)**

| Onde | O que acontece | Aviso em tela |
|---|---|---|
| Forja | sai **2** cópias do item; conta como **uma** forja do dia | "Sorte na Forja: vieram 2!" |
| Fusão | a carta nova sai e **uma das duas usadas não é gasta** | "Sorte na Fusão: uma carta voltou!" |
| Reparo | o item é reparado **sem gastar** o custo | "Sorte no Reparo: não gastou nada!" |

Leitura que adotei (corrija se for outra):

- Sorteio só no servidor, com registro no histórico, um por forja, por par fundido e por item reparado (lotes também).
- Vale na Forja avulsa e em Favoritas; no reparo avulso, em lote e automático.
- "Não gastar reparo": os Fragmentos não são cobrados.
- Fusão: os Fragmentos são cobrados normalmente. Volta a cópia com **menos XP** (pro) ou menos durabilidade (item), como estava, no lugar onde estava (se equipada, continua no deck).
- Igual para grátis e Dotinha+. O 1% aparece escrito na Oficina e no Manual.
- O aviso é destacado e fica na tela até você fechar; no reparo automático aparece depois da partida.

**Item quebrado com 20%**

- Continua equipado, entra na partida e entrega 20% de atributos, push e passiva.
- Deixa de sair do deck e **deixa de sumir em 24 h**. Substitui essa parte do PLAN-063.
- Continua sem poder ser negociado. Reparo igual a hoje.
- Mexe no motor (poder, compra, previsão, retrato). O teste da chance de vitória pode pedir novo ajuste.

### 2.5 Loja

```
[ Baú 1 ] [ Baú 2 ] [ Baú 3 ] [ Baú 4 ] [ Baú 5 ]            <- pacote inicial, em destaque
[ Baú grátis ] [ Dotinha86 ] [ Missão ]
[ Pros ] [ Heróis ] [ Itens ] [ Posição ]                    <- temáticos
[ Escolher uma carta: Pro · Herói · Time · Item ]            <- avulso
```

- Os 5 baús iniciais viram 5 baús grandes, com arte, aberto ou fechado, e "Abrir os restantes". Depois dos 5, a fileira some.

- Cada baú vira um cartão com arte, preço, botão e "Chances" sob demanda; Sorte acumulada numa faixa única.
- **Correção:** no Baú de Itens a garantia passa a ser um item. Revisar também preço, cartas e limite dos quatro contra o Manual.
- **Avulso de Pro e de Time:** a lista mostra só quem você já enfrentou na Carreira. Sem ninguém ainda, a tela explica como liberar. Herói e item não mudam. A regra vale no servidor.
- O Pro Net não tem carta de time: times só aparecem a partir do Regional.

### 2.6 Melhorias por área

Fim da venda avulsa: um pacote libera todos os botões da área.

| Pacote | Libera |
|---|---|
| **Baú** (já existe) | Mãos extras, Pular abertura, Quick abrir, Virar todas, Motor da roleta |
| **Combate** | Batalha rápida, Montador, **Limpar inventário** |
| **Oficina** | Bancada de reparo, Quick reparar, Reparo automático, Prensa, Quick fundir, Treino em grupo |
| **Coleção** | Triagem, Quick sell, Monitor de cartas, Sim tenho certeza |
| Vaga de deck | continua avulsa |
| Dashboard | vira livre (§2.2) |

- Preço: 1 Diamante por pacote (igual ao Baú de hoje) ou Fragmentos, com um só requisito de uso por pacote. **Números a propor no lote.**
- Quem já tem melhorias avulsas mantém; o pacote completa o que falta.
- Venda de melhoria avulsa em Marizetes deixa de existir: este lote entra **depois** da onda 8.

### 2.7 Combate e Cartas

- **Preparar desafio:** nome do pro e do herói **embaixo** da foto, junto de "Pos N".
- **Seus heróis** na mesma tela, na mesma grade do adversário, para comparar por posição.
- **Cor da raridade** (borda e forma da gema, não só cor) em todo lugar que mostra carta equipada: Preparar desafio, batalha, Decks, Início, Coleção no modo Combate.
- **Explicação ao passar o mouse** (e ao tocar, no celular): potencial e "requer raridade", teto de nível, assinatura, durabilidade, "resistente", Power Deck.
- **Desafiar no cartão do time:** cada etapa liberada na trilha da Carreira ganha o próprio botão. (Entendi "campo do time" assim; ver D8.)
- **Coleção > Combate** abre em **Todos**, com as posições como filtro.

### 2.8 Nomes do Pro Net

10 nomes por região, repetidos a cada uma das 4 fases de 10 desafios. Só o nome muda: heróis, pros e força seguem iguais.

| Região | Nomes propostos |
|---|---|
| Europa Ocidental | Alliance, Team Secret, Tundra Esports, Gaimin Gladiators, Ninjas in Pyjamas, Entity, Kaipi, No Tidehunter, 4 Anchors + Sea Captain, mTw |
| Europa Oriental | Team Empire, Vega Squadron, HellRaisers, Gambit Esports, RoX.KIS, Winstrike, Moscow Five, DTS, VP.Polar, Team Unique |
| China | Invictus Gaming, EHOME, Newbee, Wings Gaming, CDEC, TongFu, DK, Royal Never Give Up, Keen Gaming, Team Aster |
| Sudeste Asiático | Fnatic, TNC Predator, Mineski, BOOM Esports, T1, Talon Esports, Geek Fam, Neon Esports, MVP Phoenix, Orange Esports |
| América do Sul | paiN Gaming, Infamous, beastcoast, Thunder Awaken, SG esports, HEROIC, Tempest, Vicious Gaming, FURIA, NoPing |
| América do Norte | Evil Geniuses, Quincy Crew, compLexity, OpTic Gaming, Digital Chaos, Cloud9, Team NP, Chaos Esports Club, nouns, Shopify Rebellion |

**Confiança:** a busca confirmou só parte (Infamous, beastcoast, Thunder Awaken, Tempest, Vicious, HEROIC; iG, EHOME, Newbee, Wings; Fnatic, TNC, Mineski, BOOM; EG, Quincy Crew, compLexity; Virtus.pro, Empire, Vega). Os demais vêm do meu conhecimento e **precisam ser verificados na Liquipedia antes de entrar**. Newbee foi banida por manipulação de resultados: recomendo tirar. Nomes reais aumentam a pendência de propriedade intelectual antes da estreia.

Fontes: [Infamous](https://liquipedia.net/dota2/Infamous), [times peruanos](https://liquipedia.net/dota2/Category:Peruvian_Teams), [Invictus Gaming](https://liquipedia.net/dota2/Invictus_Gaming), [Newbee](https://liquipedia.net/dota2/Newbee/History), [TNC](https://liquipedia.net/dota2/TNC_Gaming), [Evil Geniuses](https://liquipedia.net/dota2/Evil_Geniuses), [Virtus.pro](https://liquipedia.net/dota2/Virtus.pro).

### 2.9 Elenco

- Pro **Comum** não mostra barra de XP.
- **Cartas de time entram no Elenco**, numa seção própria.
- **Passiva:** o time aumenta o Patrocínio dos pros **daquele time**: Comum +10%, Rara +20%, Épica +35%, Lendária +50% (provisório). Vale uma carta por time, a melhor. As faixas decrescentes continuam por cima.

### 2.10 Trocas

Quatro abas: **Feed · Vitrines · Minha vitrine · Propostas**.

- **Feed:** cartas **Raras, Épicas e Lendárias** que outros jogadores tiraram de baús, com filtro por raridade, mais recentes primeiro (guardando os últimos 7 dias), com nick, carta e hora, e atalho para a vitrine da pessoa. Respeita bloqueios; playtester fica fora; quem quiser pode se ocultar. Pede tabela nova; só conta dali em diante.
- **Vitrines:** busca por nick e lista de quem aceita propostas.
- **Minha vitrine:** cartas no formato padrão, filtros, "Quem pode propor" no topo e o motivo quando o botão não funciona.
- **Propostas:** Recebidas, Enviadas e Histórico, com miniatura das cartas.
- **Progresso mantido:** pro negociado leva nível e XP, em Trocas **e no Leilão**. O treino já usado no dia vai junto. Carta de time não tem nível hoje: nada a perder. Risco: treinar em conta secundária e transferir.

### 2.11 Diamantes por Marizetes (onda 8)

Entendo como **converter Marizetes em Diamantes**. O código está publicado (L3 e L4), com a porta fechada. A ordem está em [RESPOSTA-do-site](RESPOSTA-do-site-ativacao-diamantes-20261208-r1.md):

1. você autoriza o site a publicar a chave nova (sem acionar) e o jogo a preparar o comando da porta;
2. conferência (`ver`) dos dois lados;
3. o site liga a chave dele; o jogo abre a porta; converter 1, comprar, repetir;
4. o site recusa as cotações antigas.

Cada passo com a sua autorização. O sentido contrário (Diamante virar Marizete) não está previsto e **não recomendo**.

## 3. Lotes

| Lote | Entrega | Migração | Aceite |
|---|---|---|---|
| **A** Correções | Baú de Itens, arte da Vitrine, Combate em "Todos", barra de XP, nomes embaixo, seus heróis, cor de raridade, explicações | não | teste que força a garantia no Baú de Itens; seu playtest |
| **B** Menu e Início | menu de 10 itens, Competitivo, botão Hoje, Início novo, Guia e Manual | não | todas as rotas antigas abrem; `test:guide` e `test:manual`; seu playtest no PC e no celular |
| **C** Loja | layout novo e avulso só com enfrentados | talvez | conta nova não vê pro nem time; o servidor recusa compra fora da lista |
| **D** Oficina | queima por Fragmentos, fundir equipada, 5/7 forjas, sorte de 1%, item quebrado 20% | sim | nenhum deck aponta para carta apagada; defesa retirada com aviso; testes forçando a sorte (acontece e não acontece); testes do motor; queima recusa item protegido ou não Comum |
| **E** Pro Net e Desafiar | nomes por região e botão na etapa | não | nomes verificados; força dos bots idêntica |
| **F** Elenco | times no Elenco e passiva | não | Patrocínio sem time igual ao de hoje |
| **G** Trocas | página nova, feed, progresso mantido | sim | troca e leilão preservam XP; feed respeita bloqueio |
| **H** Melhorias | pacotes por área | sim | ninguém perde melhoria nem paga duas vezes |
| **I** Diamantes | onda 8 (operação, §2.11) | não | 1 conversão chega a `delivered` |

Ordem: **A → B → C → D → E → F → G → H**. O lote I corre em paralelo, quando o site estiver pronto, e precisa vir antes do H.

Em todo lote: spec curta, testes, evidência, nota de atualização e roteiro de playtest. Commit, push e publicação continuam só com a sua autorização.

## 4. Decisões suas

Todas aprovadas conforme a coluna Recomendação em 2026-12-08.

| # | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Como aprovar | **Por lote** | por plano |
| D2 | Baús em evidência | **DEFINIDO:** os 5 do pacote inicial | |
| D3 | "Os temáticos não estão corretos, estão vindo…" a frase ficou incompleta. O que veio errado? | **Corrigir a garantia no Baú de Itens**; se foi outra coisa, me diga | |
| D4 | "Enfrentou" no avulso | **Jogou contra, vencendo ou não** | só venceu (regra atual dos pros) |
| D5 | Forja por dia | **DEFINIDO:** 5 grátis, 7 com Dotinha+ | |
| D6 | Item quebrado | **Fica equipado, 20%, sem sumir** | 20%, mas ainda some em 24 h |
| D7 | Melhorias | **4 pacotes do §2.6**, 1 Diamante cada | outra divisão ou preço |
| D8 | "Botão de desafiar no campo do time" | **No cartão de cada etapa da Carreira** | no quadro do adversário em outra tela (diga qual) |
| D9 | Nomes do Pro Net | **Lista do §2.8, sem Newbee, após verificação** | nomes inventados; ou você manda a lista |
| D10 | Passiva do time | **Só os pros do próprio time** | todos os pros da conta, com valor menor |
| D11 | Feed | **DEFINIDO:** Rara ou melhor. Mantenho a opção de se ocultar | sem opção de se ocultar |
| D12 | Menu | **10 itens do §2.1** | manter Roleta e Loja VIP soltas |
| D13 | Queima de cópia da Forja | **DEFINIDO:** 10 Fragmentos, como qualquer Comum | |
| D14 | Fornalha | **DEFINIDO:** retirar e devolver o pago | |

## 5. Pendências

- **BLOCKING para começar qualquer lote:** D1 e a aprovação do lote.
- **BLOCKING por lote:** A: nenhuma. B: D12. C: D3, D4. D: D6. E: D8, D9. F: D10. G: nenhuma. H: D7 e lote I. I: autorizações do §2.11.
- **DEFERRED:** calibração (Forja, item quebrado, pacotes, passiva, Diamantes), análise jurídica do duelo, propriedade intelectual.
- Os arquivos sem commit que já estavam na árvore antes deste plano continuam como estavam.
