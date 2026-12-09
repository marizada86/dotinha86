# PLAN-DOTA86-075 · Playtest final do combate novo · roteiro de conferência · r1

Para o dono conferir de ponta a ponta antes de decidir ligar a chave. Nada aqui altera o jogo; é só olhar e anotar.

## Ambiente

- Endereço: `http://localhost:5195/` (abra por `localhost`). Combate novo **ligado** nesse ambiente (`DOTA86_COMBAT_V2=1`); o jogo normal, sem a chave, não foi tocado.
- Conta de teste: `carreira075` (login de desenvolvimento, só o nome de usuário). Estado: Pro Net, etapa 4 de 10 a jogar; 580 Pontos;
  o Competitivo já está aberto (MMR 1.000); sem defesa salva; 1 deck ("gasto").
- A API de desenvolvimento é lenta (uns 2 s por chamada) e a primeira tela de cada página pode demorar até uns 30 s. Se a página ficar em branco
  ou com erro de módulo depois de eu mexer no código, recarregue por inteiro (`localhost:5195`).
- O Competitivo precisa de oponente: com poucos jogadores a lista é completada por bots do circuito. Não consegui criar uma conta
  defensora de teste (o auxiliar de testes não monta deck com o catálogo novo), então o duelo contra humano não está coberto.
- Dois custos esperados nesse ambiente: a **primeira** lista de oponentes e a **primeira** batalha com um deck novo levam uns 10 s a mais
  (o índice de força do deck é calculado uma vez e guardado).

## O que olhar

### A. Carreira (partida completa)
1. Carreira → Desafiar. Na preparação, o painel **Vantagens entre heróis** aparece embaixo, com os pares, o motivo e "você ±X%".
2. As marcas ▲/▼ ao lado das posições batem com o painel.
3. Iniciar partida e deixar rodar em 1×. No log à direita: cada luta lista os abates com o ouro, e os anúncios (primeiro abate, multi-abates,
   sequências) aparecem **logo abaixo do abate**, nunca no topo do mapa.
4. No mapa: barraca por trilha; ao cair uma, os creeps daquela trilha viram super; com as três, mega. O ancient tem high-ground (indicador "HG")
   enquanto houver barraca do defensor em pé.
5. Fim da partida: resumo, placar por fase e "Ver a batalha" (replay) funcionam; a partida dura perto de 50 min em 1×, como a nota de patch diz.

### B. Competitivo
1. Competitivo → escolher o deck e buscar oponentes. A lista aparece (bots do circuito completam).
2. Desafiar um dos oponentes e ver a batalha: mesmos pontos do item A (log, anúncios, barracas).
3. A tela não trava por mais que uns 10 s na primeira busca (índice do deck sendo medido).

### C. Guia
1. Guia → Tarefas → "Entender o combate novo" (último da lista). Mostrar como: 8 passos.
2. Passos 1 a 4 (Carreira, Desafiar, painel de vantagens, marca ▲/▼) foram vistos por mim. **Olhe os passos 5 a 8**: Iniciar partida, log da luta,
   mapa com as barracas e o Manual. O destaque deve cair no elemento certo e o texto caber no balão.
3. Ao chegar ao fim, a tarefa fica como feita ("Feita").

### D. Manual e nota de patch
1. Guia → Manual: a seção **Barracas, ancient e vantagens** (logo depois de "A partida") e os cinco termos no glossário (Ancient, Barraca,
   High-ground, Mega creeps, Vantagem entre heróis). Os números citados (3%, 6%, teto de 12%, ×1,25, 75%, 50%) batem com o que vê no jogo.
2. Início → Novidades: patch **2026-12-09.1**, "Combate novo: barracas, ancient e vantagens entre heróis" (4 novidades e 1 ajuste).

### E. Sem a chave (só se quiser conferir que nada vaza)
Em outro ambiente com a chave desligada: nenhuma dessas telas, seções, tarefas ou notas aparece, e a partida é a de antes.

## O que anotar

- Qualquer texto confuso, número que não bate, destaque do Guia no lugar errado, trava ou erro na tela.
- Se a duração (cerca de 50 min em 1×) e o ritmo do log estão bons para você.
- Se o balanceamento das táticas ainda atrapalha o teste (você deixou para depois).

## Depois do playtest

Decisões que são suas: balancear as táticas; ligar a chave em produção (hoje `settings.py` só aceita com `DEBUG`, então pede mudança de código);
push, pacote e publicação, cada um com a sua autorização.
