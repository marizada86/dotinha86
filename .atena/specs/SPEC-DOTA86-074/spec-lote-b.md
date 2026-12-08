---
id: SPEC-DOTA86-074-B
plan: PLAN-DOTA86-074 r3 (§2.1, §2.2, §2.3)
status: APPROVED (dono, 2026-12-08: "Sim, abrir o lote B")
batch: B-002 (lote B, menu e Início)
---

# Lote B · Menu e Início (sem migração)

## B1. Menu de 10 itens

| Grupo | Item (rota do menu) | Abas (rota de cada uma) |
|---|---|---|
| | Início (`inicio`) | |
| Jogar | Carreira (`pve`) | Jogar · Histórico (como hoje) |
| Jogar | Competitivo (`pvp`) | Ranqueado (`pvp`) · Desafio apostado (`pvp-diamantes`) · Histórico (`pvp?aba=historico`) |
| Meu time | Decks, Elenco, Coleção, Oficina | |
| Gastar | Loja (`loja`) | Baús · Diamantes (`loja-vip`) · Dotinha+ (`marizetes`) · Roleta (`roleta`) |
| Social | Mercado (`trocas`) | Trocas · Leilão (`leilao`) |
| Social | Comunidade (`comunidade`) | Comunidade · Amigos · Conquistas · Pedir personagem · Log |

- Nenhuma rota deixa de existir. Apelidos novos: `competitivo`, `mercado`.
- Desafio apostado, Diamantes e Roleta só aparecem onde já estão ligados. Mover o duelo de lugar não o liga
  (análise jurídica pendente). Com a Comunidade desligada, a primeira aba se chama Avisos.
- Contadores: MMR em Competitivo; giros e ponto de baú na Loja; votações em Comunidade; Patrocínio segue no Elenco.
- Grupos "Teste" e "Painel" (contas com permissão) não mudam.
- "Ranked" vira "Competitivo" em telas, Guia, Manual, conquistas e mensagens do servidor; "Loja VIP" vira a aba
  "Diamantes". Notas de atualização antigas ficam como estão. Ids internos não mudam.

## B2. Botão "Agora" no topo

O plano chamava o botão de "Hoje"; o dono trocou para "Agora" (2026-12-08: "Troque o botão \"Hoje\" para \"Agora\"").
Vale também para o título da lista no Início, o Guia e o Manual.

Substitui o contador "Baú grátis". Abre ao passar o mouse (e ao clicar ou tocar). Cada linha leva à tela certa.

| Linha | Conta no número? |
|---|---|
| Baú grátis do dia (um clique abre com Quick abrir), pacote inicial, baús de missão | sim |
| Forjas livres (só com item que dá para forjar) | sim |
| Partidas com recompensa cheia (Carreira aberta) | sim |
| Giros da Roleta; janelas do Patrocínio | sim |
| Itens quebrados; coleções para resgatar; votações; respostas de pedidos | sim |
| Pares para fundir (custa Fragmentos) | não |
| Baús que dá para comprar hoje, e se os Pontos bastam | não |

O número é a **quantidade de linhas** que contam (não a soma das unidades).

A informação é livre para todos. A Melhoria **Dashboard sai da venda** (Fragmentos, Marizetes e Diamantes). Quem já
tem continua com o registro, sem efeito. Monitor de cartas, que pedia o Dashboard, passa a pedir o mesmo uso que o
Dashboard pedia (3 dias abrindo o baú grátis).

**Em aberto (não bloqueia):** devolver o que foi pago pelo Dashboard. Sem devolução neste lote (exigiria migração).

## B3. Início

1. Um só "próximo passo", com um botão, nesta ordem: pacote inicial; montar o time (Carreira ainda trancada ou sem
   deck); escolher a região; deck de ataque; desafiar (ou Carreira completa).
2. Agora: a mesma lista do botão do topo (substitui Cotas do dia, Pendências, o aviso de pedidos e o painel do
   Patrocínio).
3. Sua trilha: posição na Carreira e missões diárias; ciclo e prêmios recolhidos (abertos se houver o que resgatar).
4. Seus decks: uma linha com atalho. Novidades (avisos e patch) recolhidas no fim, com selo quando há algo novo.

Saem do Início: últimas partidas (ficam no Histórico) e o cartão "Próximo passo do guia". O convite do primeiro
acesso vira um link dentro do próximo passo.

## Aceite

- Todas as rotas antigas continuam abrindo.
- `test:guide`, `test:manual`, `test:menu` (novo: rotas e lista Agora), demais testes e build passam.
- Tela: computador (inclusive 1366×650) e celular.
- Playtest do dono no computador e no celular.

## Fora

Loja (lote C), Oficina (lote D), pacotes de Melhorias (lote H), motor de combate, economia, migração, dependências,
nota de atualização publicada. Commit local, merge, push e publicação exigem, cada um, autorização própria do dono.
