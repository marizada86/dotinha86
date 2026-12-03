---
id: SPEC-DOTA86-039
title: B-010 · Avisos, Perfil básico e Coleção em dois modos
status: APPROVED (2026-12-03, "sim, aprovo e libero": S1 a S5 como recomendado; B-010a liberado para depois da calibração do B-008c2; b e c não liberados)
base: PLAN-DOTA86-032 §5 (B-010); PLAN-DOTA86-024 r9 §1.3, §1.4, §1.8 (parte 1), fase F3, Q8, Q9 e Q12
---

# B-010

Não muda número de jogo, economia nem motor. Três sublotes independentes, nesta ordem.

## B-010a · Avisos e histórico de patches
**Já existe:** "O que mudou no último patch" no Início, com "Entendi" (`/api/patch-notes`).
**Falta:**
- Modelo `Notice`: título, texto simples, tipo (novidade, manutenção, evento, aviso), início, fim, fixo, público
  (todos ou DOTA86+). Escrito no Django admin. Migração aditiva (a próxima livre depois da 0029).
- Modelo de leitura por jogador ("Entendi").
- `GET /api/notices` e marcar como lido.
- Seção "Avisos" no topo do Início: até 3, o fixo primeiro. Sem aviso ativo, a seção não aparece.
- Página `#/avisos` (histórico) e `#/novidades` (todos os patches).

**Aceite:** aviso criado no admin aparece; some no "Entendi" e continua no histórico; fora do período ou de outro
público não é enviado; texto nunca interpretado como HTML.

## B-010b · Perfil básico (`#/perfil`, só o próprio)
- Nick com a troca que hoje fica no cartão do menu (mesmas regras), plano DOTA86+ e validade, título, sair.
- E-mail mascarado (`g***@dominio`), mascarado no servidor; o completo nunca vai para a API.
- O cartão da conta no menu passa a abrir o Perfil.
- **Fora (F6):** perfil público, vitrine, deck favorito, privacidade, amigos.

**Aceite:** nenhum e-mail completo em tela nem em resposta da API (teste); conta sem e-mail não mostra a linha.

## B-010c · Coleção: Colecionador e Combate
- Interruptor que lembra a escolha no navegador.
- **Colecionador (padrão):** as coleções com "X/Y", barra, miniaturas, prêmio e resgate; "Todas as cartas" como
  segunda vista (o álbum atual, com filtros).
- **Combate:** só o que o jogador tem, por posição (1 a 5) e tipo, ordenado pela contribuição de poder calculada pelo
  motor, com as três fases, durabilidade, "no deck" e "Usar no deck".
- Hoje a Coleção abre no álbum, com "Coleções" como aba e "só as minhas" ligado: **a abertura muda**.

**Aceite:** a escolha é lembrada; desmontar, travar e filtrar continuam; a ordem do modo Combate bate com o motor
(teste); o Guia continua achando as marcas `colecao.*`.

## Aceite comum
Testes do motor, da API e do web; telas a 1440 e 390 px; contraste ≥ 4,5:1, alvos ≥ 40 px no celular e teclado;
evidência por sublote. Commit, merge, publicação e dependência nova seguem o `add.yaml`.

## Decisões do dono
| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| S1 | Como liberar | um sublote por vez, começando pelo B-010a | os três juntos |
| S2 | Abertura da Coleção (Q9 aprovou "Colecionador", antes da tela atual) | manter a Q9 | abrir em "Todas as cartas", como hoje |
| S3 | Onde entra o Perfil no menu | só pelo cartão da conta | item próprio em "Mais" |
| S4 | Perfil público | fica para a F6 | adiantar `#/perfil/<nick>` |
| S5 | "Objetivos" no Perfil (Q15) | fica para a F6 | incluir agora |

## Não conferido
Se a conta de desenvolvimento e a federada guardam e-mail hoje; o custo da rota do modo Combate; se `#/novidades`
já tem alguma parte pronta além do bloco do Início.
