# COMUNIDADE-068 · implementação local (2026-12-07)

Plano: `vault/drafts/PLAN-DOTA86-068-comunidade-r1.md` (aprovado por plano). Código em commit local `598b8f5`, autorizado pelo dono; sem push nem publicação.

## Entregue
- Servidor: `community.py`, `community_images.py`, `community_views.py`, migração `0057` (aditiva; dá `manage_community`
  ao grupo `Dotinha86 · Admin`), votos incluídos na exclusão de conta, interruptor `DOTA86_COMMUNITY_ON` (desligado).
- Dependência nova aprovada: `Pillow==13.0.0`.
- Telas: `#/comunidade` (`#/avisos` abre a mesma quando ligada), item no grupo Social com contador, linha no Início,
  `#/painel/comunidade`, moldura de carta e ampliação nas votações de imagem.
- Manual, nota de patch `2026-12-07.4` (só com o interruptor ligado) e `DEPLOY.md`.

## Verificado
- API: suíte completa 664 testes, OK, 1 pulado (`DOTA86_FOUNDER_ON=` vazio), 13 deles em `test_community`.
  Depois dela só mudou a parcial do rascunho no painel (`test_community` rodado de novo).
- Web: os 20 `npm run test:*` e `vite build`.
- Navegador, ambiente isolado 5192: criar, salvar e publicar votação de texto pela tela; votar e ver a parcial;
  fixados (Fundador e aviso); votação de imagem com moldura e ampliação; linha no Início; campo de envio após salvar
  o rascunho; 390 px sem rolagem lateral e sem alvo menor que 40 px na Comunidade.

## Antes do commit
`HEAD` + só a Comunidade, numa cópia fora do repositório (sem Elenco nem Defesa reservada): API 643 testes, OK, 1 pulado;
`makemigrations --check` sem mudanças; os 20 `npm run test:*` e o build passaram.

## Limites
- A votação de imagem e os avisos do teste foram criados por chamada à API a partir da página, não pelo formulário.
- O seletor de arquivo do sistema não foi acionado (o envio foi testado pela API e pela suíte).
- Não conferidos em tela: 1440 px, navegação só por teclado, contraste medido, conta federada sem nick, encerrar,
  cancelar e registrar decisão pelos botões (cobertos nos testes da API).
- Não conferidos: imagem de produção (`Dockerfile.api`), nginx de produção e o compose do site.
- No dev (5173) a API foi recriada com a imagem nova e aplicou a `0057`; a Comunidade segue desligada lá.

## Playtest do dono
**Aceito em 2026-12-07** ("aprovado"), em resposta ao roteiro abaixo. Sem observações registradas.

## Roteiro de playtest
Build: árvore local, ambiente `http://127.0.0.1:5192` (banco próprio, Fundador aberto a todos só neste ambiente).
Contas pelo login de desenvolvimento: `qa-com-admin` (painel) e `qa-com-ana` (jogadora).

1. Com `qa-com-admin`, em Painel → Comunidade: crie uma votação de arte com duas imagens suas (até 900 KB) e moldura
   de uma carta; publique. Publique um aviso fixado.
2. Com `qa-com-ana`: veja o número no menu e a linha no Início; vote, troque o voto, amplie as imagens.
3. Volte ao admin: encerre, registre a decisão e confira como a jogadora vê.

Observar: se a ordem da página faz sentido, se a imagem na moldura ajuda a escolher, se o limite de 900 KB atrapalha.
Retorno esperado: aceito ou o que mudar.
