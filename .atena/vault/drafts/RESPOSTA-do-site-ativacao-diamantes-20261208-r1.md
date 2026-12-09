# Resposta do site ao aviso de 2026-12-08: ativação dos Diamantes e estreia

DRAFT. Nada implementado, publicado ou ligado. Complementa o PLAN-DOTA86-073 r2 (onda 8 e onda 9).
Fonte: resposta da conversa do site, colada pelo dono em 2026-12-08. O que vem dela é relato; a VPS e o código da
Central não foram consultados aqui.

## O que o site respondeu

- Central na rc6k, `MZ_DOTA86_DIAMONDS` desligada, carteira do Dota86 ligada (último registro dele: 07/12 22:28 UTC;
  não conferido na VPS hoje). O dono confirma com o modo `ver` antes de qualquer passo.
- `central-rc6k-diamantes.sh` vale só para a rc6k (inclusive para desligar). O `ver` conta conversões, não as compras
  antigas pendentes.
- Concorda com os passos 1 a 4. O passo 5 exige **chave nova na Central** (não construída): recusa cotação nova e
  renovação de produto antigo com `invalid_product` (409); cotação aberta ainda confirma até vencer. Depois, 16 min e
  conferência de 0 cotações antigas abertas e 0 compras em `pending_delivery` ou `void_pending`.
- Propõe publicar a chave, sem acionar, antes do dia.
- Passo 4: conferir que a conversão chegou a `delivered`.
- Estreia: pronto só a conversão e a regra de origem. Não começados: cliente de login e credencial próprios, métricas
  prod, domínio e proxy, texto de privacidade, script para desligar a renovação semanal. **A recarga Pix não está
  publicada** (só em `feat/deposito-pix`, base antiga).

## Atualização do site (08/12, mais tarde)

A chave do passo 5 se chama `MZ_DOTA86_LEGACY_CLOSED`: construída e testada só no computador, fora do ar. Faltam o
pacote `2.0-rc6l` e a publicação, cada um com autorização do dono. O comando da porta do jogo está preparado
(`evidence/ONDA8-PREPARACAO-PORTA-073-20261208.md`).

## Atualização do site (08/12, 12:15 UTC)

Relato do site: Central em produção na `2.0-rc6l`, `MZ_DOTA86_DIAMONDS` desligada, venda antiga aberta. O script das
chaves é `central-rc6l-diamantes.sh` (`ver`, `ligar`, `desligar`, `encerrar`, `reabrir`). Aguarda o aviso de pronto.

Conferido na cópia local do script (sha256 `71d64db6...dc8f`, não executado): usa as chaves que o comando do jogo lê;
`encerrar` exige a conversão ligada e ao menos uma conversão entregue; `desligar` não reabre a venda antiga, então a
volta completa depois do passo 5 é `desligar` no jogo e `reabrir` no site (mais `desligar` no site, se for parar a
conversão).

Falta antes do aviso de pronto: `ver` e `preparar` do jogo na VPS.

## Conferido no código do jogo (somente leitura)

| Ponto | Resultado |
|---|---|
| Recusa das cotações antigas | Não pede mudança no jogo. Com a porta aberta, o jogo nem consulta a Central para esses produtos (`wallet_product_migrated`) |
| Porta fechada de novo com a chave do site acionada | Confirma o alerta: o jogo ofereceria a compra e o jogador veria erro de carteira indisponível. Reabrir a chave junto |
| Cotação antiga aberta antes de abrir a porta | O jogo permite confirmar (`confirm` não recusa produto migrado) |
| Porta fechada com conversão já cobrada | A entrega continua, **desde que `DOTA86_DIAMOND_ACCEPT_TEST` siga ligada** na API e no worker |
| Conversão pendente bloqueando a Loja VIP | No jogo não bloqueia. O bloqueio citado pelo site seria do lado da Central (não conferido) |
| Chave Pix | O Pacote Fundador do jogo usa a chave atual no código copia e cola (`DOTA86_FOUNDER_PIX`, com padrão em `settings.py`) e no QR `web/public/founder/pix-fundador.png`. **Trocar a chave exige trocar os dois no jogo** (a imagem pede pacote da web) |

## Ordem ajustada do dia (cada passo com autorização)

0. Antes do dia: site publica a chave nova sem acionar; jogo prepara o comando da porta (`ver`, `ligar`, `desligar`).
1. Modo `ver` dos dois lados. Jogo: API e worker com `DOTA86_DIAMOND_ACCEPT_TEST`, compras antigas em aberto,
   conversões pendentes.
2. Jogo avisa que está pronto.
3. Site liga `MZ_DOTA86_DIAMONDS`.
4. Jogo abre a porta; converter 1, conferir `delivered`, comprar, repetir.
5. Site aciona a recusa das cotações antigas; 16 min; conferir zero abertas e zero pendentes.

**Volta atrás:** tirar só `DOTA86_DIAMOND_SOURCE`. Manter `ACCEPT_TEST` até não haver conversão pendente. Se o passo 5 já
foi feito, o site reabre a chave junto. Débito já feito não é desfeito por desligar.

## Pendências do dono

- Autorizar o pacote da chave nova no site.
- Autorizar o comando da porta no jogo (não existe em `.atena/generated/reset-dev/`).
- Chave Pix aleatória: planejar a troca no jogo antes de desativar a chave atual.
- Estreia: pacotes e doação sem teto (valores diferentes por R$ 35), Catarse, validade e transferência, limites e
  prazos; orientação jurídica ou contábil sobre reembolso, menores, "doação" ou "compra", imposto e privacidade.
