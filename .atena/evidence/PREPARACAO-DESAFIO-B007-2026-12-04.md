# Preparação do desafio · B-007 · evidência · 04/12/2026

## Resultado

Implementados os três ajustes solicitados nas capturas: miniaturas/nome/posição dos cinco heróis adversários em Carreira e Ranked; Power Deck do jogador em verde e o poder adversário disponível em vermelho; fases com altura estável de 320 px e rolagem acessível.

## Validação

- Build web: `npm run build` concluiu; Vite transformou 140 módulos. Permaneceu o aviso existente de bundle JavaScript acima de 500 kB.
- API: `manage.py check` sem problemas; `py_compile` de `api/game/services.py` passou.
- Carreira e Ranked: cinco miniaturas e nomes visíveis em cada modal. Carreira mostra Power Deck do jogador em `rgb(76, 175, 99)` e adversário em `rgb(232, 101, 77)`; Ranked mostra o Power Deck do jogador em verde. Ranked não fornece um valor de Power Deck do oponente neste payload.
- Em 1440, 768 e 360 px, todas as três fases mediram 320 px e a modal não teve overflow horizontal. O teste de Tab confirmou foco dentro do diálogo nos dois modos. Nenhuma partida foi iniciada durante esta verificação visual.
- As capturas estão em [`screenshots`](B006-2026-12-04-ui/screenshots/); o relatório com dimensões, nomes, cores e teclado está em [`b007-visual-check.json`](B006-2026-12-04-ui/b007-visual-check.json).

## Arquivos e limites

- `api/game/services.py`: resposta de Carreira inclui `hero_ids`, mantendo `heroes` com nomes.
- `web/src/pages/Challenge.jsx`, `web/src/challenge.css`, `web/src/pages/Pve.jsx` e `web/src/pages/PvpPage.jsx`: apresentação das miniaturas, cores semânticas e tamanhos estáveis.
- A arte usa `CardArt` existente e seu fallback; nenhuma imagem/dependência nova foi criada. Testei visualmente com arte disponível; não forcei falha de arquivo de arte.
- O relatório de B-006 permanece em [`PREPARACAO-DESAFIO-B006-PARCIAL-2026-12-04.md`](PREPARACAO-DESAFIO-B006-PARCIAL-2026-12-04.md); ali estão os fluxos Career/Ranked, reabertura e checks dirigidos.
