# MURAL-071-C · Lote C (imagens) · 2026-12-07

Plano: `vault/drafts/PLAN-DOTA86-071-mural-da-comunidade-r1.md` (aprovação: "Libero o Lote C"). Sem commit nem
publicação.

## Entregue
- Servidor: modelo `PostImage` (migração `0059_post_images`), envio junto do post (multipart), rota
  `posts/<id>/image`, remoção com o post ou a conta. `community_images.convert` aceita lado e limite de pixels (o painel
  segue em 1024 px e 16 milhões).
- Web: `postImage.js` (redução no navegador), `PostPicture.jsx` (ampliar), formulário, Mural e moderação; motivo de
  denúncia "Imagem imprópria" quando há imagem.
- Limites: PNG, JPEG ou WebP; 900 KB no pedido; 1600 px; 8 milhões de pixels; descrição obrigatória (120).

## Verificado
- `HEAD dc2e7bb` + só o Mural, cópia fora do repositório: sem mudança de modelo pendente; 684 testes da API, OK,
  1 pulado.
- Depois que a Carreira foi commitada (`HEAD 3191fc4`), na árvore de trabalho: `test_posts`, `test_community` e
  `test_moderation`, 35 testes, OK; `makemigrations --check` sem mudanças.
- Os 21 `npm run test:*` e o build.
- Aceite do lote nos testes: arquivo inválido ou grande recusado sem criar post, metadados removidos, imagem pendente
  só para autor e moderação, imagem apagada ao remover post ou conta.
- Tela (`:5193`): PNG de 6272 KB virou WebP de 575 KB (1600 × 923) no navegador, enviado, aprovado pelo painel, visto
  no Mural a 390 px sem rolagem lateral, ampliado e fechado pelo teclado.
- Memória: converter o pior caso aceito (8 milhões de pixels com transparência) levou o processo de 96 MB a 186 MB, em
  0,73 s. Há uma conversão por vez em cada processo (2 processos): até cerca de 180 MB a mais. A API não tem
  `mem_limit` nos compose do repositório.

## Limites
- No teste de tela o arquivo foi posto no campo por script; o seletor do sistema não foi acionado.
- Não testados: foto de celular real com rotação, navegador sem WebP (caminho JPEG), envio passando pelo nginx de
  produção.
- A suíte completa da API não rodou sobre o `HEAD` novo.
- Imagem publicada fica até 1 hora no cache de quem já viu, mesmo se removida.
- Medida de memória feita no ambiente local, não na VPS.
