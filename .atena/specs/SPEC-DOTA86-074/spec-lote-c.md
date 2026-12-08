---
id: SPEC-DOTA86-074-C
plan: PLAN-DOTA86-074 r3 (§2.5, D3, D4)
status: APPROVED (dono, 2026-12-08: "Sim, abrir o lote C")
batch: B-003 (lote C, Loja)
---

# Lote C · Loja (sem migração)

## C1. Layout

De cima para baixo, aba Baús:

1. **Pacote inicial**: 5 baús grandes com arte, aberto ou fechado, "Abrir o baú N" e "Abrir os restantes". Some depois do 5º.
2. **Baú grátis · Baú Dotinha86 · Baús de missão**, um cartão cada.
3. **Temáticos**: Pro-players · Heróis · Itens · Posição, um cartão cada.
4. **Escolher uma carta**: Pro · Herói · Time · Item.

- Cada cartão tem arte, preço e botão. "Chances" aparece ao passar o mouse (ou foco).
- Sorte acumulada numa faixa única, para todos os baús.
- Regras de compra, preços, limites, confirmações e a abertura não mudam.
- Computador: sem rolagem na tela padrão (1366×650, com o pacote inicial já aberto). Celular: uma coluna, com rolagem.

## C2. Avulso de Pro-player e Time: só depois de vencer (D4, alterada)

**A D4 mudou** (dono, 2026-12-08: "Atualize a regra: É necessário ganhar do pro-player e do time para liberar ele no
avulso"). Antes: "jogou contra, vencendo ou não". Substitui a D4 do plano.

- Vale para **Pro-player e Time**. Herói e Item não mudam.
- Libera: vencer uma etapa da Carreira cujo adversário tem aquela carta (Pro Net por região, trilhas do Regional ao
  TI e a escada antiga). **Derrota não libera.**
- Não contam: Competitivo, partida de teste (casual) e as etapas do Pro Net dispensadas a contas antigas.
- **Quem não é adversário em nenhuma etapa da Carreira é vendido livre** (dono, "Sim, liberar e subir"): 113
  pro-players e 12 times no catálogo de 2026-12-08. Não haveria como vencê-los.
- **Vitórias antigas contam** (estão no progresso gravado).
- Pro Net não tem carta de time.
- O servidor recusa a compra fora da lista. `GET /api/me` troca `single_locks` por `single_allowed {pro: [], team: []}`.
- **Sem migração:** conta antiga que vence um desafio dispensado tem a vitória anotada em
  `career_progress.pro_net_won` (JSON já existente).

## C3. D3 (garantia no Baú de Itens)

Tratada no lote A. Conferir o restante dos quatro temáticos (preço, cartas, limite) contra o Manual.

## Limites conhecidos

- Conta antiga: vitória no Pro Net dispensado anterior a este lote não guardou a região; precisa vencer de novo.

## Aceite

- Conta nova não vê na compra avulsa nenhum pro-player nem time que jogue na Carreira.
- O servidor recusa compra fora da lista. Derrota não libera; vitória libera.
- Quem não joga na Carreira pode ser comprado.
- Testes da API, motor, web `test:*` e build passam.
- Nota de atualização em `data/patch_notes.json`; Manual e Guia atualizados.
- Playtest do dono.

## Fora

Oficina (lote D), melhorias (lote H), economia, motor de combate, migração, dependências. Commit local, merge, push e
publicação exigem, cada um, autorização própria do dono.
