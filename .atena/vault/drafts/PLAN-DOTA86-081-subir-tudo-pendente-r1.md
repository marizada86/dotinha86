---
id: PLAN-DOTA86-081
title: Subir para o dota86-dev tudo o que está pendente (pós-playtest do combate novo)
status: DRAFT r1 (2026-12-09). Nada aprovado nem executado.
approval_mode: per-batch (cada onda com autorização e aceite próprios; ligar chave é onda à parte)
papéis consultados: Atena (plano), Indiano (pacote, interruptores, migração), Miyazaki (ordem para o jogador). Execução em sequência pelo mesmo assistente.
---

# PLAN-DOTA86-081 · Subir o que está pendente

## 0. Resumo

- **No ar (último registro):** `e67083ae97d3` = lote B do PLAN-074 (menu de 10 itens), publicado em 2026-12-08 21:09 UTC. Ele saiu de um ramo
  de cherry-picks (`publicacao/074-lote-b`) e **não é ancestral da `main`**: a `main` tem os mesmos commits, mas com outros hashes.
- **Pacote pronto e não publicado:** `Dota86-31ff563ff6d3` (lote C do 074: Loja em fileiras e avulso após vencer, nota `2026-12-08.8`). Registro: "Publicação: pendente".
- **`origin/main` está em `faadca5`** (push feito hoje). O que a `main` tem a mais que o ar:

| Item | Efeito para o jogador | Interruptor | Migração |
|---|---|---|---|
| PLAN-074 lote C (Loja) | visível | nenhum | não |
| PLAN-078 Diamante vira Gema (texto) | visível, em todo o jogo | nenhum | não |
| PLAN-079 entrega visual (47 WebP, Roleta, baús, mapa da Carreira) | visível | nenhum | não |
| PLAN-075/076/077 combate novo, mapa, farm | **nada** com a chave desligada | `DOTA86_COMBAT_V2` (padrão 0) | não |
| PLAN-080 Feed de drops | **nada** desligado | `DOTA86_MARKET_FEED_ON` (padrão 0) | **`0060_drop_feed`** |

- Conferido hoje: `0060` é a única migração depois do lote B; sem dependência nova; sem Docker novo.
- **Não consultei a VPS.** O que está ligado no servidor sai do log do dono.

## 1. Pendências que travam ou atrasam

| # | Pendência | Situação | Quem resolve |
|---|---|---|---|
| P1 | Nota de patch do visual (079) | rascunho em `NOTA-PATCH-079-visual-r1.md`, fora de `patch_notes.json` | Atena, com seu OK |
| P2 | Aviso da Gema para a conversa do site | rascunho `AVISO-para-o-site-gema-20261209-r1.md`; **não foi colado** | você, na conversa do site |
| P3 | Feed de drops (080) | sem playtest, sem nota de patch, texto de privacidade do Manual sem revisão, frequência e custo por baú sem medir | você + Atena |
| P4 | Pacote `8acd868a8606` (B-006, outra frente, nota `.6`) | evidência avisa que parte da mesma base do lote B; ancestral da `main`, mas não confirmei se foi publicado | você confirma no log |
| P5 | Árvore com arquivos alheios sem commit (`LOTE-C-074.md`, `plan.yaml` das melhorias, PLAN-073 r2, `package-lock.json`) | o pacote exige árvore limpa | gerar em worktree do HEAD (já testado hoje) |
| P6 | Tarefa e chance de vitória do combate novo | só valem com a chave ligada | ligar é a Onda 3 |

## 2. Recomendação

**Publicar em duas ondas, a segunda só com a chave desligada, e ligar o combate novo numa terceira, separada.**
O motivo: o pacote da `main` junta três mudanças visíveis (Loja, Gema, visual) com migração e código novo atrás de chave. Se algo
quebrar, quanto menos coisa visível junta, mais fácil achar. Mas dividir em muitos pacotes pesa, porque `main` e ar já divergem de hash.

### Onda 1 · Um pacote da `main` (HEAD `faadca5` ou o commit seguinte), tudo desligado

- Em vez de publicar o `31ff563ff6d3` (ramo antigo) e depois outro, **gerar um pacote só, da `main`**, que já traz o lote C. O `31ff563ff6d3` fica descartado.
- Antes de gerar: P1 (nota do visual, versão escolhida na hora, depois de `2026-12-09.1`) e P3 decidido: **Feed fica no pacote, desligado**, ou sai. Recomendo **ficar desligado**: a migração `0060` é aditiva (tabela nova) e o pacote não muda sem a chave.
- Gerar em worktree limpa com build e pacote de arte (`package_prod.py` sem `--no-build`).
- Publicar pelo caminho de sempre (`scp` e o atualizador na VPS); o log `PASS` é a prova.
- **Conferir no ar (sem chave):** Loja nova, "Gema" no texto, Roleta e mapa da Carreira com arte, nenhuma aba de Feed, nenhuma seção de combate novo, patch notes sem a nota `combat_v2`.
- **Reversão:** voltar ao pacote anterior (`e67083ae97d3`). Como há migração `0060` aditiva, o backup do atualizador cobre; confirmar antes se o retorno de versão exige restaurar o backup.

### Onda 2 · Coordenar a Gema com o site (junto da Onda 1, antes de ligar nada)

- Você cola o aviso da Gema (P2) na conversa do site **antes** de publicar a Onda 1. Só muda nome exibido; chaves `MZ_DOTA86_*` e produtos não mudam.
- Sem isso, a Central pode mostrar "Diamantes" enquanto o jogo diz "Gemas".

### Onda 3 · Ligar o combate novo no dota86-dev (só depois da Onda 1 aceita)

Ordem, cada passo com a sua autorização:
1. `DOTA86_COMBAT_V2=1` no arquivo de segredos da VPS.
2. Subir a API. O `warm_index` roda antes do gunicorn (primeira subida demora; o healthcheck espera até 600 s).
3. Com defesas salvas: `python manage.py warm_index --reindex`.
4. Conferir: uma partida de Carreira (~52 min de mediana), mapa com escada → T3 → barraca → ancient, nota `2026-12-09.1`, tarefa "Entender o combate novo" no Guia.
5. **Aviso:** ligar muda preços (patch 7.42, venda pela metade), regras de build e a duração das partidas. Quem tem partida em andamento convém avisar. Táticas seguem **sem equilibrar** (Farmar 81%, Push 30%), por decisão sua.
6. **Reversão:** tirar a chave e reiniciar a API; o motor volta ao hash anterior. Defesas salvas com a chave ligada precisam de `warm_index --reindex` ao voltar.

### Onda 4 · Feed de drops (ligar depois)

Só com: playtest seu, nota de patch, revisão do texto de privacidade do Manual e medição de frequência e custo por baú. Interruptores `DOTA86_MARKET_ENABLED=1` e `DOTA86_MARKET_FEED_ON=1`.

## 3. O que fica fora

- Ligar Loja VIP, conversão de Diamantes e porta dos Diamantes: plano do site (PLAN-073/072), outra frente.
- Calibrar táticas e escala do índice de força: "depois a gente equilibra".
- Abrir ao público o Mural e a Comunidade (análise jurídica das imagens pendente).
- Reset de contas: só na estreia em dotinha86.marizverso.com, quando você pedir.

## 4. Riscos

| Risco | Gravidade | Resposta |
|---|---|---|
| Hash da `main` diferente do ar: pacote novo traz commits "repetidos" | baixa | conteúdo igual; conferir `MANIFEST` contra o anterior |
| Gema aparece antes de a Central saber | média | Onda 2 antes da Onda 1 |
| Primeira subida com a chave ligada lenta | média | `warm_index` + `start_period` 600 s; fazer fora de hora de pico |
| Ligar o combate novo muda a economia dos jogadores atuais | média | decisão sua, onda separada, com reversão por chave |
| Árvore suja: pacote falha | baixa | worktree limpa (testado hoje) |

## 5. O que preciso que você decida

1. **Onda 1 num pacote só da `main`** (descartando o `31ff563ff6d3`)? Recomendo sim.
2. **Feed (080) entra desligado** nesse pacote ou espera a Onda 4? Recomendo entrar desligado.
3. **Você cola o aviso da Gema** na conversa do site antes de publicar? Recomendo sim.
4. **Quando ligar o combate novo:** logo após a Onda 1 aceita, ou numa janela marcada? Recomendo janela marcada, fora do pico.
5. Confirmar no log da VPS o que está no ar (P4: se o `8acd868a8606` foi publicado).
