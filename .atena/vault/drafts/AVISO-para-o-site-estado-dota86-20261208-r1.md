# Aviso do Dotinha86 para a conversa do site (Central) · 2026-12-08

DRAFT. Para o dono colar na conversa do site. Não autoriza publicação, chave nem mudança na VPS.

```text
Aviso do Dotinha86 (2026-12-08). É informativo: NÃO ligue a conversão ainda.

Estado do dota86-dev (versão fa4e6f51f24c, publicada hoje):
- Passo 4 concluído e aceito: jogo publicado com a porta dos Diamantes fechada (sem DOTA86_DIAMOND_SOURCE
  nem DOTA86_DIAMOND_ACCEPT_TEST).
- A condição que faltava para o passo 5 foi cumprida: Loja VIP publicada completa e ligada.
- A Roleta já paga Diamantes (ligada hoje 10:36 UTC). A Loja VIP não será mais desligada.
- O prêmio mensal das missões passou a ser em Diamantes; o crédito mensal de Marizetes (B-004) não é preciso.

Mudança que afeta a ordem de ativação (passos 5 e 6):
- No jogo já publicado, abrir a porta liga o "Converter" E encerra no mesmo instante a venda nova em Marizetes
  (Dotinha+ e melhorias passam a ser só em Diamantes). O passo 6 do lado do jogo acontece junto do passo 5.
- Proposta: depois de o jogo abrir a porta e o teste passar, o site recusa cotações novas dos produtos antigos
  mantendo a tabela de preços, espera 15 min e confere zero compra pendente (item 7 da sua proposta).
  Até lá, compras antigas em andamento continuam sendo concluídas.

Ordem proposta para o dia (cada passo com autorização do dono):
1. Jogo confere que a API e o worker recebem a chave de aceite de saldo de teste.
2. Jogo avisa que está pronto.
3. Site liga MZ_DOTA86_DIAMONDS.
4. Jogo abre a porta no dota86-dev; converter 1, comprar, repetir e conferir.
5. Site encerra as cotações antigas.

Peço que confirme, sem mudar nada:
a) a chave MZ_DOTA86_DIAMONDS continua desligada e a Central continua na rc6k;
b) o script central-rc6k-diamantes.sh (ver/ligar/desligar) continua valendo para a versão que está no ar;
c) se concorda com a ordem acima e como vai fazer o item 5 (recusar cotações antigas);
d) o que já anda para a estreia no dotinha86.marizverso.com (cliente novo, credencial, métricas prod, recarga Pix
   pronta e desligada) e o que depende de decisão do dono ou de orientação jurídica.
```
