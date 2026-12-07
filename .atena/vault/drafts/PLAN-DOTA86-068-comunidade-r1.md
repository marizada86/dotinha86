---
id: PLAN-DOTA86-068
title: Página Comunidade (avisos, votações e Pacote Fundador fixado)
status: APROVADO r1 (2026-12-07, "aprovado por plano": C1 a C8 como recomendado, Pillow incluído; C9 = por plano). Implementado local; playtest aceito em 2026-12-07.
approval_mode: per-plan
base: PLAN-DOTA86-037 r2 (Avisos, canon), PLAN-DOTA86-033 (Pacote Fundador, canon), PLAN-DOTA86-019 B-007 (pedidos de carta)
papéis consultados (execução sequencial no mesmo assistente, sem revisão independente): Atena, Miyazaki, Indiano
---

# PLAN-DOTA86-068 · Comunidade

Pedido do dono (2026-12-07): página da Comunidade com votações e avisos; o Pacote Fundador pode ficar fixado lá; os admins
criam votações de decisões do jogo e de design/imagens de cartas.

## 1. Hoje (verificado no código)

- Avisos: modelo `Notice`, quadro no Início e `#/avisos` (fora do menu). Escritos só por `manage.py notice` ou admin local.
- Pacote Fundador: `FounderBanner` fixado no Início, em `#/avisos`, na Loja e em Dotinha+. Só playtester vê, até 2027-01-02.
- Votação: não existe. O mais próximo é o +1 em "Pedir personagem".
- Painel: grupo `Dotinha86 · Admin` com permissão própria; menu "Painel" no site.
- Imagens: não há envio pelo site, nem biblioteca de imagem no servidor, nem volume de mídia; o contêiner é somente leitura
  e o nginx aceita pedidos de até 1 MB.

## 2. Proposta

### 2.1 Página `#/comunidade`
Grupo **Social** do menu, primeiro item. Ordem na tela:

1. **Fixados:** Pacote Fundador (para quem o vê) e avisos fixados.
2. **Votações abertas:** cartões com prazo; as que faltam votar primeiro.
3. **Avisos:** do mais novo ao mais antigo.
4. **Encerradas:** resultado e, se houver, a **decisão** escrita pela equipe.

`#/avisos` passa a abrir a Comunidade. O quadro de Avisos do Início continua como está (canon PLAN-037) e ganha uma linha
"Há N votação(ões) esperando o seu voto". O item do menu mostra o mesmo número.

### 2.2 Votações
- Dois formatos: **texto** (decisão do jogo) e **imagem** (design/arte de carta), 2 a 6 opções, uma escolha.
- Título, explicação curta, prazo de encerramento.
- Um voto por conta; pode trocar até encerrar.
- Parcial aparece **depois de votar**; ao encerrar, todos veem. Só totais e porcentagens: ninguém vê o voto de outro.
- **Consultiva:** a tela diz "A votação orienta a equipe; a decisão final é da equipe Marizverso".
- Depois do primeiro voto, pergunta e opções não se editam. Dá para encerrar antes ou cancelar com motivo visível.
- Voto igual para todos: Dotinha+ e Fundador não pesam. Sem prêmio por votar (prêmio convida conta duplicada).
- Texto sempre puro, como nos avisos.

### 2.3 Imagem na votação
- O admin envia o arquivo pelo painel. O servidor valida, reduz, regrava em WebP (sem metadados) e guarda **no banco**.
- No banco: sem volume novo, sem mudar o compose do site nem o nginx, e entra no mesmo backup.
- Limites: PNG, JPEG ou WebP; até 900 KB no envio; lado maior 1024 px.
- Na tela: imagens lado a lado (uma coluna no celular), com texto alternativo obrigatório e botão de ampliar.
- Opção de ver a imagem **dentro da moldura da carta** escolhida, para o voto de arte parecer com o jogo.
- Pede **dependência nova: Pillow** (aprovação própria, `add.yaml`).

### 2.4 Painel `#/painel/comunidade`
Permissão nova `manage_community`, dada ao grupo Admin (Moderador não recebe).
- Votações: rascunho, prévia, publicar, encerrar, cancelar, registrar a decisão.
- Avisos: criar e encerrar, com os campos que já existem (`manage.py notice` continua).
- Registro de quem criou, publicou, encerrou e cancelou.

O Pacote Fundador continua ligado só por variável de ambiente; o painel não o controla.

### 2.5 Técnica
- Modelos novos: `Poll`, `PollOption` (com os bytes da imagem), `PollVote` (único por votação e conta), registro de ações.
- Migração aditiva (próxima livre; hoje a última é `0056`).
- Rotas: `GET /api/community`, `POST /api/community/polls/<id>/vote`, imagem da opção com cache (só logado) e
  `panel/community/*`.
- Exclusão de conta apaga os votos junto (`account_delete.py`).
- Interruptor `DOTA86_COMMUNITY_ON`, desligado por padrão, como Roleta e Patrocínio. Desligado, `#/avisos` fica como hoje.

## 3. Lotes e aceite

| Lote | Entrega | Aceite |
|---|---|---|
| **A** servidor | modelos, voto, regras de §2.2, permissão, rotas, testes | um voto por conta mesmo com pedidos repetidos; encerrada recusa; sem permissão recebe 403; opções travam após o 1º voto; desligado = 404 |
| **B** telas | Comunidade, menu, linha no Início, painel com votação de texto e avisos | capturas a 1440 e 390 px, teclado, contraste; Fundador fixado para quem o vê; `npm run test:*` |
| **C** imagem | Pillow, envio, moldura de carta, ampliar | arquivo inválido ou grande é recusado com mensagem; metadados removidos; imagem some junto da votação apagada em rascunho |
| **D** fechamento | Manual, nota de patch condicionada ao interruptor, playtest do dono | roteiro entregue antes; critérios de uso só com o seu retorno |

Aprovação por plano: seguir os lotes sem parar entre eles, com evidência em `.atena/evidence/`. Commit, push, publicação e ligar o interruptor pedem
autorização própria.

## 4. Decisões do dono

| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| C1 | Pacote Fundador | **fixar também na Comunidade**, mantendo Início, Loja e Dotinha+ | mover: sai dos outros lugares (revisa canon 037 e 033) |
| C2 | Quadro de Avisos do Início | **continua** | sai e a Comunidade vira o único lugar |
| C3 | Quem vota | **toda conta com nick**, playtesters incluídos | só contas com N dias ou 1 partida |
| C4 | Parcial | **depois de votar** | só ao encerrar; ou sempre visível |
| C5 | Imagens | **envio pelo painel, guardadas no banco (com Pillow)** | imagens versionadas no repositório: sem dependência, mas cada votação de arte exige publicação |
| C6 | Quem cria | **só Admin** | Admin e Moderador |
| C7 | Prêmio por votar | **não** | Pontos simbólicos |
| C8 | Prazo padrão | **7 dias**, editável | sem prazo, encerra à mão |
| C9 | Aprovação | **por lote** | por plano ou por etapa |

**Resposta curta possível:** "recomendações aprovadas, pode o Lote A" (C1 a C9 como marcado, inclusive Pillow).

## 5. Fora do escopo

Comentários nas votações (o chat e o Discord já cobrem), envio de arte por jogadores, aplicar o resultado sozinho no
catálogo, mais de uma escolha ou ranking de opções, métricas no painel do site.

## 6. Pendências e riscos

- **BLOCKING para o Lote A:** C3, C4, C6. **Para o B:** C1, C2. **Para o C:** C5 (dependência).
- **Direitos de imagem:** só enviar arte própria ou autorizada. A arte fã-made (SPEC-061) segue em rascunho, e a revisão
  de propriedade intelectual continua adiada pelo dono.
- **Conta duplicada** pode distorcer o resultado; por isso a votação é consultiva e sem prêmio.
- **Árvore suja:** há trabalho não commitado de outros planos em `main.jsx`, `Manual.jsx` e outros arquivos que o Lote B
  também toca. Recomendo resolver o commit deles antes do Lote B.
- O público atual do Fundador é só playtester: conta comum não verá nada dele na Comunidade.

## 7. Não conferido

Nada foi executado nem visto em tela. O banco da VPS (avisos no ar, contas no grupo Admin) não foi consultado, e o compose
usado pelo site é outro (não está neste repositório).
