# Resposta do site ao pedido de exclusão de conta do Dota86 (rascunho, 2026-12-04)

Responde `PEDIDO-para-conversa-do-site-exclusao-de-conta-dota86.md`. **Não enviado.** Conferido no código da Central
`release/rc6h` (`eee55b48`), que está em produção. Nada foi testado excluindo uma conta, e isto não é parecer jurídico.

## Texto para colar na conversa do Dota86

> **1. Existe exclusão de conta Marizverso?** Não há exclusão automática: nenhuma tela, rota ou comando da Central apaga
> uma conta, e a Central **não avisa** o Dota86 (sem webhook, fila ou consulta para isso). O pedido chega por e-mail a
> `admin@marizverso.com`, e quem atende é o dono. Portanto, ao atender um pedido, o dono precisa tratar os dois lados à
> mão: Central e `delete_account` no jogo.
>
> **2. Excluída e recriada, volta com o mesmo `sub`?** Espera-se um `sub` novo: ele é o id da conta na Central, gerado na
> criação. Isso vale se a conta antiga for apagada ou anonimizada e o e-mail liberado. Não foi testado. O jogo não deve
> religar uma conta recriada à antiga só pelo e-mail.
>
> **3. Compras com Marizetes: prazo e o que guardar?** A Central não tem prazo definido nem rotina que apague
> lançamentos. O extrato é imutável no banco (não aceita alterar nem apagar). Para os dois lados baterem, o jogo deve
> guardar, sem dado pessoal: id da compra e da intenção, produto, quantidade, preço, data, estado da entrega e do
> estorno. O prazo legal de guarda está **em aberto** e precisa de contador ou advogado.
>
> **4. Canal de privacidade:** `admin@marizverso.com`, escrevendo a partir do e-mail da conta. A política promete
> resposta em até 15 dias e exclusão em até 30 dias.
>
> **5. A política publicada cobre o Dota86?** Só em parte. https://marizverso.com/privacidade (versão 1.2) cobre a conta,
> o login em apps do Marizverso e o vínculo opcional com o Discord do Dotinha86. **Não** descreve o que o jogo guarda
> (nick, partidas, cartas, mensagens, backups do jogo). Falta acrescentar.

## Achados para o dono (não fazem parte da resposta)

1. **A política promete apagar em até 30 dias, e não achei procedimento pronto para isso na Central.** Apagar a linha da
   conta não basta e tende a falhar em contas com extrato: `wallet_ledger` e `audit_events` recusam exclusão por gatilho
   e há muitas referências à conta. O caminho provável é um comando que anonimiza (nome, e-mail, login, sessões,
   Discord, convites) e preserva os lançamentos. Hoje, um pedido real teria de ser resolvido à mão no banco.
2. **O texto da política não cobre os dados do jogo** (item 5). Também não conferi se cobre as métricas agregadas.
3. Backups: a política diz até 30 dias, com exceção das cópias `pre-2.0-*`, a apagar até 31/12/2026. Restaurar um backup
   traz de volta contas já excluídas: é preciso repetir as exclusões.
4. A linha no Perfil do jogo (item E4) não é necessária: a SPEC-DOTA86-044 foi aprovada sem ela.
