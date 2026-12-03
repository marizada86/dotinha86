---
id: SPEC-DOTA86-049
title: "Melhoria Motor da roleta (girar todas de uma vez)"
status: APPROVED r1 (2026-12-03, "Sim, aprovo o plano"); construída e aceita localmente ([evidência](../../evidence/MOTOR-r1.md))
base: PLAN-DOTA86-024 (canon, `wheel_multi`), SPEC-DOTA86-047, SPEC-DOTA86-048
papéis consultados (sequencial, mesmo assistente): Atena (plano), Miyazaki (regra e ritmo), Indiano (API)
---

# Motor da roleta

## Regra recomendada
- Melhoria `wheel_multi`, "Motor da roleta", família Quick: pede **50 giros** feitos (os já feitos contam) e **250 Fragmentos** (valores do canon).
- Libera o botão **Girar todas (N)**, que gasta todos os giros guardados (até 10).
- Sem ela, o botão aparece com cadeado e "libere na Oficina › Bancada".
- Sem animação de roda: mostra o resumo (Fragmentos somados e cada prêmio). Cartas abrem direto no resumo.
- Chances, prêmios, teto e limite do Dotinha+ iguais aos do giro um a um; sorteados na ordem.
- Com a Roleta desligada, a Melhoria não aparece na Bancada.
- Fora: a "roleta rápida" (animação curta) do canon; o Pular da roda já é livre.

## Técnica
- `POST /api/wheel/spin-all` com `request_id`: uma transação, um lançamento `wheel_spin` por giro, mesmo grupo; repetir a chave devolve o mesmo resultado sem pagar de novo.
- Progresso lido do Ledger. Sem migração, dependência ou variável nova.

## Correção junto (B-001)
`web/src/pages/Wheel.jsx` não passa `skipChest` à abertura: baús e pacotes ganhos na Roleta ficam com o Pular travado
mesmo para quem tem "Pular abertura". Está no pacote `6e91f2339bb4`.

## Lotes
| Lote | Entrega | Aceite |
|---|---|---|
| B-001 | Correção do Pular na Roleta | com a Melhoria pula; sem ela, cadeado |
| B-002 | Melhoria e API | trava; sem giros; repetição não paga duas vezes; Dotinha+ no máximo um no lote; suíte da API |
| B-003 | Botão, resumo, Manual e nota de patch | 360, 390 e 1440 px; teclado; movimento reduzido; `test:*` e build |

Commit, pacote e publicação à parte.
