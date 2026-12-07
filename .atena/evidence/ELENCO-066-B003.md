# ELENCO-066-B003 — Início, pílula, Manual, Guia, conquista, Coleção e nota de patch

PLAN-DOTA86-066 r1, lote B-003, liberado pelo dono em 2026-12-07. **Local, sem commit, sem publicação.**

## Entrega

- Início: painel do Patrocínio enxuto (`SponsorshipPanel compact`): valor por dia, Resgatar, janelas e "Ver no Elenco"; a tabela de cartas fica só no Elenco (E4).
- Pílula do topo leva ao Elenco.
- Guia: tarefa `sponsorship` aponta para o Elenco (`elenco.sponsorship` no lugar de `inicio.sponsorship`); a tarefa `train` já tinha mudado no B-001.
- Conquista `treinador` e o botão da Coleção ("Treinar no Elenco") levam a `#/elenco`.
- Manual: treino no Elenco, aviso de XP na fusão, Patrocínio com "Ver na tela: Elenco".
- Nota de patch `2026-12-07.3` "Elenco" (texto a aprovar pelo dono; não depende do interruptor).

## Verificação

- `test:guide` (88 marcas, 18 tarefas, 78 passos), `test:manual`, `test:workshop`, `test:achievements`, `test:collection`, `test:account`, `test:clock`, `test:unseen`, `test:weekly` OK; `vite build` compila.
- API (`DOTA86_FOUNDER_ON=` vazio): `test_sponsorship test_patch_notes test_manual tests.GuideTests` = 41 OK.
- Navegador, `atena_patro`: o Início mostra o painel enxuto, sem a tabela, com "Ver no Elenco"; a pílula aponta para `#/elenco`; a nota "Elenco" aparece no Início.
- **Não vistos:** o "Saiba mais"/"Ver na tela" do Manual, o "Mostrar como" das duas tarefas, o botão da conquista e o da Coleção (cobertos só pelas checagens e pela leitura do código).

## Próximo

B-004: playtest do dono. O PLAN-065 foi commitado por outra sessão (`ca1797d`, `828d3f7`) sem nenhuma linha do Elenco; o que está modificado na árvore agora é deste plano.
