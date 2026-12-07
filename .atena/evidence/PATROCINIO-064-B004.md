# PATROCINIO-064-B004 — Roteiro do playtest do dono

PLAN-DOTA86-064 r2, lote B-004. **Local, sem commit, sem publicação.** Ambiente: `http://localhost:5173`, API com `DOTA86_SPONSORSHIP_ON=1`.
Contas descartáveis `atena_patro` (16 cartas de time e pro, 1 janela pronta) e `atena_patro2` (vazia, para receber carta). A senha está em `.env.local` (ignorado pelo git).

Subir o ambiente (se estiver parado): `$env:DOTA86_SPONSORSHIP_ON="1"; docker compose up -d api web`

## Roteiro

1. Entre com `atena_patro`. No **Início**, abaixo das Diárias, deve haver o painel **Patrocínio** com botão **Resgatar +4** e "1 janela pronta", e a pílula **+16,61 /dia** na barra superior (com um ponto dourado enquanto houver janela pronta; clicar nela leva ao Início).
2. Abra **Cartas que rendem**: 7 linhas (pro/time por raridade), total antes das faixas 17,64 e depois 16,61 Pontos por dia.
3. Toque em **Resgatar**: o saldo sobe 4 Pontos, o botão vira "Nada para resgatar" e aparece a próxima janela (08:00).
4. Atualize a página e tente de novo: não deve pagar duas vezes.
5. **Coleção**: abra uma Lendária de pro; cada cópia mostra o selo `+4,3/dia`. Heróis e itens não mostram selo.
6. **Troca**: ofereça uma carta de time ou pro a `atena_patro2` (Trocas), aceite com a outra conta e volte à `atena_patro`: o painel deve mostrar a renda menor.
7. Com `atena_patro2`: o painel aparece vazio ("Você ainda não tem nenhuma") e, ao receber a carta, só rende no resgate seguinte.
8. Abra o **Manual > Patrocínio** (link "Saiba mais"): os números devem bater com o painel.
9. Para ver uma janela nova: espere 08h, 14h ou 20h (Brasília) e confira que o botão reaparece sozinho.

## O que anotar
- Texto confuso, número que não bate, botão que não faz o esperado.
- Se a renda (16,6 Pontos/dia com 16 cartas) parece pouca ou muita — **sem calibrar agora**, só registrar.

## Resultado
**Aceito pelo dono em 2026-12-07** ("aprovado", confirmado com "registrar"). Ajuste feito durante o playtest: pílula **+X/dia** na barra superior, com ponto dourado quando há janela pronta (aprovada como está).
Sem ajustes pendentes. Resta para a publicação: tarefa do Guia (filtro por recurso), nota de patch, ligar o interruptor no dev e commit (migração 0054 junto com a 0055 da outra frente). Commit e publicação seguem exigindo autorização explícita.
