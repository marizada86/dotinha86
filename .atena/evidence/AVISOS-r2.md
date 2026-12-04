# AVISOS-r2: SPEC-DOTA86-050 (2026-12-03)

Construção local; commit e pacote autorizados depois ("Autorizo ambos"); publicação é do dono. Mesmo assistente construiu e conferiu.

| Item | Resultado |
|---|---|
| API `game.test_notices` + `game.tests` | 117 OK |
| API completa (`test game`) | 434, 1 pulado, 2 falhas em `test_founder`: o contêiner local está com `DOTA86_FOUNDER_ON=1`; com as variáveis vazias, `test_founder` 10 OK |
| Web `npm run test:*` (12) | OK |
| `vite build` (contêiner web) | OK (aviso de tamanho de pedaço) |
| Migração `0035_notice_link` | aplicada no banco local |
| Navegador local, 1024 px e 375 px | símbolo, dois fixados sem "Entendi", assinatura; sem rolagem lateral; links com 40 px |
| "Abrir o Guia" | abre a lateral |

Os avisos de teste locais (ids 4 e 5) foram encerrados. Conta local criada: `avisos_teste`.

**Não conferido:** 1440 px, teclado, contraste medido, Pacote Fundador junto dos fixados no navegador (desligado no
local), fixados durante o tour, clique em "Vincular" e vínculo real do Discord, banco da VPS.

**Na publicação:** o aviso do Discord criado na versão atual não tem botão. Encerrar (`notice end <id>`) e recriar,
**primeiro o do Guia, depois o do Discord**, com `--link`.

**Volta:** migração aditiva; a imagem anterior ignora `link` e volta a mostrar "Entendi" nos fixados.
