# MURAL-071-B · Lote B (telas) · 2026-12-07

Plano: `vault/drafts/PLAN-DOTA86-071-mural-da-comunidade-r1.md` (aprovação: "Libero o Lote B"). Sem commit nem
publicação.

## Entregue
- `web/src/Wall.jsx`: Mural (ordens, filtro por tipo, publicar, curtir, denunciar, apagar, resposta da equipe).
- `web/src/pages/Community.jsx`: com o Mural ligado, fixados acima das abas Mural e Equipe; desligado, página igual à
  anterior. `#/avisos` e o link de votação do Início (`?aba=equipe`) abrem a Equipe.
- `web/src/pages/PanelPosts.jsx`: `#/painel/mural` (fila, no ar, aprovar, recusar, remover, suspender, responder), com
  contador no menu.
- Alterados: `main.jsx`, `navMarks.jsx`, `Notices.jsx`, `community.js`, `community.css`, `check_community.mjs`.

## Verificado
- Os 21 `npm run test:*` e `vite build` na árvore de trabalho (depois do ajuste de estilo, `test:community` e build).
- Ambiente isolado `http://127.0.0.1:5193` (`.atena/generated/mural-071-qa.yml`; `HEAD dc2e7bb` + só o Mural):
  - pela tela: enviar, ver "Aguardando análise", aprovar, responder, ver a resposta com outra conta, curtir,
    denunciar, manter no ar, abrir a confirmação de remover (cancelada);
  - 1440 px; 390 px no Mural e na moderação, sem rolagem lateral e sem controle com menos de 40 px;
  - setas trocam de aba e o rascunho continua; menor contraste de texto medido no formulário: 6,3:1.

## Limites
- Contas e permissões do teste foram preparadas por comando no banco isolado; o motivo de denúncia e o motivo de
  remoção foram preenchidos por script na página.
- Não vistos em tela: recusar e remover até o fim, suspender e liberar autor, "Carregar mais", post retido por 3
  denúncias, conta com menos de 3 dias, link do Início para a Equipe, Mural desligado (coberto: servidor).
- Navegação por teclado conferida no formulário e nas abas, não na moderação.
- Web testada na árvore de trabalho, que tem alterações de outra conversa; no isolado não rodei os testes nem o build.
- Os únicos erros no console são do primeiro carregamento, enquanto o ambiente subia.
- O Manual e a nota de patch são do Lote D. Imagens são o Lote C (o motivo "Imagem imprópria" fica oculto até lá).
