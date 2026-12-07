---
id: PLAN-DOTA86-071
title: Mural da comunidade (dicas e imagens dos jogadores, com curtidas)
status: APROVADO r1 (2026-12-07, "Aprovo, eu modero": M1 a M11 como recomendado, Lote A liberado; o dono modera).
approval_mode: per-batch
base: PLAN-DOTA86-068 (Comunidade, implementada local, desligada), moderação do chat
revisa: PLAN-DOTA86-068 §5, que deixou "envio de arte por jogadores" fora do escopo
papéis consultados (execução sequencial no mesmo assistente, sem revisão independente): Atena, Miyazaki, Indiano
---

# PLAN-DOTA86-071 · Mural da comunidade

Pedido do dono (2026-12-07): os jogadores postam dicas e imagens na página da Comunidade; os mais curtidos ficam no
topo; é a forma de a comunidade falar com o jogo.

## 1. Hoje (verificado no código)

- A Comunidade (PLAN-068) tem fixados, votações, avisos e encerradas. Está commitada, desligada e não publicada.
- Só o painel envia imagem. `community_images.convert` valida, reduz a 1024 px, regrava em WebP sem metadados e a
  imagem fica no banco. Limite de 900 KB; o nginx aceita 1 MB.
- O chat tem filtro de texto (recusa links e palavras bloqueadas), limite de frequência, denúncia, fila de moderação,
  bloqueio entre jogadores e grupo `Dotinha86 · Moderador`. O chat é só para convidados.
- `ban_account` desativa a conta; a exclusão de conta já apaga votos e mensagens.
- Não encontrei em `web/src` página de regras ou termos para conteúdo enviado por jogador.

## 2. Proposta

### 2.1 Na tela
`#/comunidade` ganha duas abas, com os fixados acima delas:
- **Mural** (abre por padrão): posts dos jogadores e o botão "Publicar".
- **Equipe:** votações, avisos e encerradas, como hoje. A aba mostra o número de votações pendentes.

Ordem do Mural:
- **Em alta** (padrão): mais curtidos entre os posts dos últimos 30 dias; empate, o mais novo.
- **Novos:** por data. É onde o post sem curtida é visto.
- **De sempre:** mais curtidos sem limite de data.

Sem o corte de 30 dias, os primeiros posts populares ficariam no topo para sempre.

### 2.2 O post
- Dois tipos: **Dica** e **Ideia para o jogo**, com filtro por tipo.
- Título (60), texto (600) e **uma imagem** opcional, com descrição obrigatória quando há imagem.
- Texto puro, sem links, com o filtro de palavras do chat.
- Autor aparece pelo nick. Não se edita: o autor apaga e envia outro (evita trocar o conteúdo já aprovado).
- Até 2 envios por dia e 3 aguardando análise por conta.
- Para enviar, aceitar as regras curtas do Mural (arte própria ou autorizada, sem dados de terceiros, sem ofensa).

### 2.3 Curtidas
Uma por conta por post, pode desfazer, sem "não gostei", sem curtir o próprio post. Só o total aparece. Curtida não dá
Pontos nem item; Dotinha+ e Fundador não pesam.

### 2.4 A resposta do jogo
É o que fecha a conversa. No painel, a equipe pode marcar um post com **Vista pela equipe**, **Em análise**,
**Entrou no jogo** ou **Não vai entrar**, e escrever uma resposta oficial (400). O autor e todos veem. Há o filtro
"Respondidas". Curtidas orientam; nada muda no jogo sozinho.

### 2.5 Moderação
- **Aprovação prévia:** o post fica "Aguardando análise", visível só ao autor, até Admin ou Moderador aprovar.
- Recusar ou remover exige motivo, que o autor vê. O texto e a imagem removidos são apagados.
- Botão **Denunciar** (ofensa, spam, imagem imprópria, outro). Com 3 contas diferentes, o post sai do ar até revisão.
- Suspender uma conta só de postar; conta banida ou bloqueada por quem lê não aparece para ele.
- Exclusão de conta apaga posts, imagens e curtidas; as denúncias que ela fez ficam sem autor.
- Permissão nova `moderate_posts` para Admin e Moderador. Resposta oficial: só Admin.

### 2.6 Técnica
- Modelos novos: `Post`, `PostImage` (bytes separados da lista), `PostLike`, `PostReport`, registro de moderação.
- Migração aditiva (hoje a última é `0057`).
- Reaproveita a conversão de imagem, com lado maior de **1600 px** para capturas de tela continuarem legíveis.
- O navegador reduz a imagem antes de enviar, para caber nos 900 KB sem mudar o nginx. O servidor valida e regrava
  de novo; limite de pixels menor que o do painel (8 milhões), porque agora qualquer conta envia.
- Lista paginada de 20 em 20, imagens carregadas sob demanda.
- Estimativa, não medida: 200 a 400 KB por imagem; mil posts com imagem ocupam 0,2 a 0,4 GB no banco e no backup.
- Interruptor próprio `DOTA86_POSTS_ON`, desligado; só vale com `DOTA86_COMMUNITY_ON` ligado.
- Sem dependência nova.

## 3. Lotes e aceite

| Lote | Entrega | Aceite |
|---|---|---|
| **A** servidor (texto) | modelos, envio, curtida, ordens, aprovação, denúncia, permissões, exclusão de conta, testes | curtida única mesmo com pedido repetido; pendente invisível a terceiros; limites recusam; sem permissão, 403; desligado, 404 |
| **B** telas | abas, Mural, envio, curtir, denunciar, painel de fila e resposta | capturas a 1440 e 390 px, teclado, contraste; `npm run test:*` e build |
| **C** imagem | redução no navegador, envio, ampliar | arquivo inválido ou grande recusado; metadados removidos; imagem some ao remover post ou conta; imagem pendente só ao autor e à moderação |
| **D** fechamento | Manual, regras do Mural, `DEPLOY.md`, nota de patch condicionada, playtest | roteiro entregue antes; critérios de uso só com o retorno do dono |

Evidência de cada lote em `.atena/evidence/`. Commit, push, publicação e ligar o interruptor pedem autorização própria.

## 4. Decisões do dono

| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| M1 | Moderação | **aprovar antes de aparecer** | publicar na hora e remover por denúncia (menos trabalho, imagem imprópria fica visível) |
| M2 | Quem posta | **conta com nick, com 3 dias ou mais** | toda conta com nick; só playtesters no início |
| M3 | Quem curte e denuncia | **toda conta com nick** | mesma regra de quem posta |
| M4 | Ordem padrão | **Em alta (30 dias)** | de sempre |
| M5 | Tipos | **Dica e Ideia para o jogo** | sem tipo; um terceiro, Arte |
| M6 | Imagens por post | **uma** | até três |
| M7 | Resposta oficial e status | **sim** | só curtidas |
| M8 | Comentários | **não nesta versão** | respostas curtas (pede moderação própria) |
| M9 | Prêmio por curtidas | **não** | selo no Perfil para ideia que entrou no jogo |
| M10 | Entrada na tela | **abas, Mural primeiro** | Mural abaixo das votações |
| M11 | Aprovação | **por lote** | por plano ou por etapa |

## 5. Fora do escopo

Comentários, vídeo, links, edição de post, notificações, publicação automática no Discord, mudar "Pedir personagem".

## 6. Pendências e riscos

- **BLOCKING para o Lote A:** M1, M2, M7, M11 e quem fará a moderação no dia a dia (sem isso, a fila para).
- **Antes de ligar para o público:** conteúdo de terceiros traz responsabilidade para o site (direitos de imagem,
  dados pessoais, público menor de idade). Não fiz análise jurídica nem pesquisei a legislação; recomendo fazê-la
  junto da revisão de propriedade intelectual, que segue adiada.
- **Árvore suja:** há trabalho não commitado de outros planos (069 e 070), inclusive em `views.py`, `urls.py` e
  `manual.js`, que este plano também tocaria. Recomendo fechar o commit deles antes do Lote A.
- **Publicação pendente:** o roteiro de 2026-12-07 já leva as migrações até `0057`. Recomendo publicar aquilo
  antes; o Mural não precisa entrar no mesmo pacote.
- **Memória da API:** várias imagens convertidas ao mesmo tempo pesam. O Lote C mede antes de fechar.

## 7. Não conferido

Nada foi executado nem visto em tela. O banco e o compose da VPS não foram consultados.
