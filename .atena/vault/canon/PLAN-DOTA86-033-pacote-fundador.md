---
id: PLAN-DOTA86-033
title: Pacote Fundador (anúncio fixado e modal de Pix no lançamento oficial)
status: APROVADO r1 (2026-12-02, "todas as recomendações foram aprovadas": P1 a P7; aprovação por lote). Nada implementado;
  F-001 não liberado. Sem data de lançamento nem de encerramento (dito pelo dono).
base: PLAN-DOTA86-003 §4.4, -007, -024 (Marizetes e pagamentos), -032 §2.5
papéis consultados (procedimentos lidos e aplicados em sequência pelo mesmo assistente; não é revisão independente):
  Atena (plano e gates), Miyazaki (conteúdo do pacote), Indiano (API e front), Prometeus (anúncio e QR)
origem: pedido do dono em 2026-12-02
---

# PLAN-DOTA86-033 — Pacote Fundador

## 1. Pedido do dono (decidido)
- Anúncio fixado do **Pacote Fundador**, um impulso para o lançamento oficial.
- Ao clicar para adquirir, abre uma modal com os dados do Pix.
- Preço: **R$ 29,90**.
- A modal diz para **enviar o recibo para marizada86@gmail.com**.

A **data de encerramento ainda não existe**: a janela de 30 dias conta a partir do lançamento, quando ele tiver data.
Até lá o anúncio fica desligado.

## 2. Conferência do código Pix
Origem: `Qrcode.pdf` do dono e o texto colado (iguais).

| Item | Resultado |
|---|---|
| Soma de verificação (CRC) | confere (`C210`) |
| Chave | `marizada86@gmail.com` |
| Valor | 29.90 |
| Recebedor / cidade | GUILHERME MARIZ HOLANDA / BRASILIA |
| Identificador | `Pacotefundador`, **igual para todos** (não identifica quem pagou) |
| Descrição | **cortada pelo limite do Pix**: termina em "envie comprovante de pagamento no s" |
| Imagem do QR | **não decodificada aqui**: o dono confere lendo no app do banco |

Texto oficial do código:

    00020126990014BR.GOV.BCB.PIX0120marizada86@gmail.com0253Pacote fundador - envie comprovante de pagamento no s520400005303986540529.905802BR5923GUILHERME MARIZ HOLANDA6008BRASILIA62180514Pacotefundador6304C210

Recomendação: gerar de novo no banco com uma descrição que caiba (até 53 caracteres), por exemplo
"Fundador: envie o recibo para o e-mail da chave" (47). Sem isso, o código atual funciona e a modal explica.

## 3. Antes de ligar o anúncio (BLOCKING para ligar, não para construir desligado)
| Id | Bloqueio | Por quê | Recomendação |
|---|---|---|---|
| G1 | Propriedade intelectual | é venda em dinheiro de um fan game com nomes da Valve, fotos de pro-players (Liquipedia), logos e medalhas. O PLAN-032 §2.5 já exige tirar as fotos e revisar antes de lançamento aberto | revisão com orientação jurídica; tirar as fotos |
| G2 | Venda direta × doação | o canon diz que o dinheiro entra como doação, que pagamento, estorno e idade são do site (PLAN-024) e que não há tela de pagamento dentro do jogo. Este pedido **contraria os três** | registrar exceção explícita só para o Fundador e confirmar com contador ou advogado (arrependimento em 7 dias, menores, imposto) |
| G3 | Conta que permanece | quem paga precisa de conta definitiva | login Marizverso funcionando e promessa escrita de que o lançamento não apaga o Fundador |
| G4 | Dados pessoais | a modal expõe seu nome e e-mail a quem a abrir | mostrar só para quem está logado |

## 4. Conteúdo do pacote (proposta)
| Item | Recomendação |
|---|---|
| Título e selo **Fundador**, permanentes, no nick e na Ranked | incluir |
| **DOTA86+ por 90 dias** | incluir (já é o único produto que acelera progressão, PLAN-007) |
| **Bancada completa** (todas as Melhorias ativas) | incluir (conveniência, sem poder de combate) |
| Cartas, Pontos, Fragmentos, poder | **não** (PLAN-003 §4.4) |
| Marizetes | não (na fase de testes o saldo volta a 100 toda quinta) |
| Verso de carta exclusivo | só se a arte estiver pronta no lançamento; não prometer antes |

Regras: **1 por conta**; compra única, não é assinatura; **janela de 30 dias** a partir do lançamento, com a data real de
encerramento visível. Sem contador falso nem "restam poucas unidades". Quem não comprar não perde nada que já tem.

## 5. Experiência
**Anúncio fixado**
- Faixa no topo do **Início** e destaque na **Loja**: "Pacote Fundador · R$ 29,90 · até DD/MM" e o botão "Adquirir".
- Fixa durante a janela (sem fechar); em 390 px ocupa pouco (alvo: até 96 px). Não aparece em batalha, no tutorial nem
  para quem já é Fundador.

**Modal "Pacote Fundador"**, nesta ordem
1. O que vem no pacote, preço e data de encerramento.
2. QR do Pix, "Pix copia e cola" com botão **Copiar** e o nome do recebedor, para conferir no banco.
3. **"Depois de pagar, envie o recibo para marizada86@gmail.com com o seu nick: `<nick>`."** Botão de copiar o e-mail e
   link `mailto:` com o assunto "Pacote Fundador - <nick>" (anexar o recibo é com a pessoa).
4. "A liberação é manual, em até 48 h." · reembolso em 7 dias · menor de idade só com o responsável.

Fecha com Esc e no botão; foco preso; usa o `<dialog class="modal">` que o jogo já tem.

## 6. Técnica (menor caminho)
- **Chave de ligar**: variáveis no servidor (ligado, data de fim, código Pix, e-mail), **desligado por padrão**. Entra
  variável nova no deploy.
- **Banco**: `Player.founder_since` (nulo = não é), migração aditiva. DOTA86+ pelo `subscriber_until`, somando ao que houver.
- **Liberação**: comando `manage.py grant_founder <nick>` na VPS, com registro no `Ledger`, sem duplicar; e o
  `--revoke` para reembolso. O admin do Django **não fica exposto** em produção (DEPLOY.md), por isso comando.
- **Conferência do pagamento**: no **extrato do banco**, nunca só pelo comprovante (pode ser forjado).
- **QR**: imagem do PDF do banco como arquivo do site. Sem biblioteca nova. Trocar o código exige trocar a imagem junto.
- Sem confirmação automática, sem webhook, sem dado de pagamento guardado.

## 7. Lotes
| Lote | Entrega | Aceite |
|---|---|---|
| **F-001** | construir desligado: faixa, modal, chave, migração, comandos, título, Manual | desligado não aparece nada; ligado no local: capturas a 1440 e 390 px, teclado, copiar funciona, comando libera uma vez e revoga; testes passam |
| **F-002** | conferência do dono | textos aprovados; o dono lê o QR no app do banco e confere nome e valor |
| **F-003** | ligar no lançamento | G1 a G4 resolvidos; nota de patch; publicação pelo plano do site |

Ordem recomendada: F-001 **depois do B-007** do PLAN-032 e antes do lançamento. Não depende da escada nem do MMR.

## 8. Decisões do dono
| Id | Pergunta | Recomendação |
|---|---|---|
| P1 | Conteúdo (§4) | título e selo + 90 dias de DOTA86+ + Bancada completa |
| P2 | Janela | 30 dias, 1 por conta |
| P3 | Exceção ao canon de pagamentos (G2) | sim, só para o Fundador |
| P4 | Onde liberar | comando na VPS (alternativa: o painel admin novo do site, que fica dependendo da outra conversa) |
| P5 | Prazo de liberação | 48 h |
| P6 | Descrição do Pix | gerar de novo no banco |
| P7 | Nível de aprovação | por lote |

**Pendências do plano**: BLOCKING para o F-001: P1 e P3. BLOCKING só para ligar: G1 a G4 e a data do lançamento.
RESOLVABLE: textos finais. DEFERRED: verso exclusivo.

## 9. Emenda de 2026-12-03: Fundador na fase de teste, para playtesters
Pedido do dono: "o pacote fundador já vai ser implementado agora, para os playtesters também ajudarem"; sobre a proposta:
"sim, pode preparar. Ignore os riscos, depois resolverei isso".
- Quem vê: só contas playtester (`DOTA86_FOUNDER_AUDIENCE`; `all` no lançamento).
- Prazo: 30 dias a partir do dia em que ligar.
- **Revisado no mesmo dia** ("Coloque um aviso de que contas de playtester não receberão pacote fundador, caso comprar
  será apenas para ajudar o lançamento do dotinha86"): a modal avisa isso no topo; saem a promessa de manter o
  Fundador e a frase da liberação; o parágrafo do Manual fica de fora nesta fase. **Não rodar `grant_founder`** para
  pagamento de conta playtester.
- G1 e G2: **não resolvidos**; o dono assumiu o risco e vai tratar depois. G3: não se aplica a quem não recebe o pacote. Continua desligado até o dono mandar ligar.

## 10. Decisão de 2026-12-03: lançar como está
Dono, depois de usar o ambiente no ar: "O fundador vai lançar desse jeito mesmo, vou assumir os riscos". Vale o que está
publicado (só playtesters, com o aviso de que não recebem o pacote; até 2027-01-02). G1 e G2 seguem **sem solução**, por
conta e risco do dono; a recomendação do assistente de consultar a área jurídica ou contábil antes foi ouvida.
