# N3 · DOTA86+ no menu esquerdo (PLAN-DOTA86-022 §9, Q10)

Data: 2026-12-02. Aprovação do dono: "Sim, seguir N3" (Q10 como recomendado: cartão com validade e aviso a 3 dias do vencimento). **Nada commitado.** Só web; nenhuma linha de Python mudou (o `/api/me` já trazia `vip` e `subscriber_until`).

## O que mudou
| Parte | Entrega |
|---|---|
| Cartão da conta | `AccountCard.jsx` + `account.css`, no topo do menu, abaixo da marca: **nick** (botão que abre a troca, "trocar") e o **plano** |
| Assinante | coroa em ouro + "DOTA86+ ativo" + "até dd/mm/aaaa · faltam N dias" (ou "sem data de vencimento" quando a assinatura foi concedida sem prazo) |
| Vencendo | com 3 dias ou menos: borda em ouro e o link **"Vence em breve · Renovar"** (leva a "DOTA86+ e Marizetes", onde a compra vale quando a carteira estiver ligada, PLAN-021) |
| Gratuito | "Plano gratuito" + "Conhecer o DOTA86+"; se já foi assinante, "DOTA86+ venceu em dd/mm/aaaa" + "Renovar o DOTA86+" |
| Item do menu | vira **"DOTA86+"** com a coroa em ouro para assinante; segue "DOTA86+ e Marizetes" para quem não assina |
| Rodapé | o botão "Nick: …" saiu daqui (agora no cartão); ficou só "Sair" |
| Regra | `web/src/account.js` (`planOf`, função pura) e `npm run test:account` (gratuito, vencido, ativo, 4 dias, 3 dias, 1 dia, sem data, flag fixa com data velha) |

## Conferências
- `test:account`, `test:guide`, `test:manual` e `vite build` OK.
- Navegador (conta de teste local, trocando o estado no banco): **gratuito** (cartão com o convite), **ativo** ("DOTA86+ ativo · até 12/01/2027 · faltam 42 dias", item do menu "DOTA86+" com a coroa dourada) e **vencendo** ("faltam 2 dias" com o link "Vence em breve · Renovar"). Clicar no nick abre "Trocar o nick".
- 390 px (gaveta do menu): o cartão cabe, com os três estados legíveis; contraste do ouro sobre a pedra conferido a olho.
- `tools/ui_checks.py` no Início a 1440 e 390 px: **0 abaixo da meta de contraste** (57 medidos a 1440; a 390 o menu é gaveta e o cartão não entra na medição automática).
- Os estados "vencido" e "sem vencimento" foram conferidos só pelo `test:account`, não em tela.
- "Faltam N dias" arredonda para cima (41 dias e 3 horas aparecem como 42) e usa o relógio do navegador.

## Limites e pendências
- O cartão **não distingue cortesia** (3 dias do Amador) de assinatura comprada: o servidor guarda só a data. Se quiser o rótulo "cortesia", o `/api/me` precisa de um campo novo.
- "Renovar" só leva à página; a compra em si depende da carteira do central (PLAN-021).
- A conta de teste `atena_auditoria2` ficou como assinante com 2 dias (só no banco local).

## Fechamento do adendo §9
N1 (nick), N2 (excluir deck) e N3 (DOTA86+ no menu) estão feitos; ver [N1-nick](N1-nick.md) e [N2-excluir-deck](N2-excluir-deck.md).
