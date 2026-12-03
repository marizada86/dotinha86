# Pedido para a conversa do site: exclusão de conta e o Dota86

Rascunho para o dono colar na conversa do site (decisão E5 da SPEC-DOTA86-044). **Nada foi enviado.**

> O Dota86 vai ter como apagar os dados de uma conta, a pedido da pessoa: um comando que o dono roda na VPS
> (`manage.py delete_account`). Sem compra nem Fundador, apaga tudo; com registro financeiro, anonimiza e guarda só as
> compras e os lançamentos. O nome da pessoa também sai das partidas dos outros jogadores. A conta Marizverso não é
> tocada pelo jogo.
>
> **Preciso saber:**
> 1. Hoje existe exclusão de conta Marizverso? Se existe, ela avisa os produtos ligados (webhook, fila, consulta)? Se
>    não avisa, como o dono fica sabendo de um pedido?
> 2. Depois de excluída e recriada, a pessoa volta com o mesmo identificador (`sub`) ou com outro?
> 3. Compras com Marizetes: por quanto tempo a Central guarda os registros, e o que o jogo deve guardar do lado dele
>    para os dois baterem?
> 4. Qual e-mail ou canal o Marizverso já usa para pedidos de exclusão e privacidade? O Dota86 vai mostrá-lo no Perfil.
> 5. Existe política de privacidade publicada que cubra o Dota86 (nick, e-mail, partidas, backups)? Se sim, o link.
>
> Não é urgente para publicar o comando, mas o item 4 trava a linha que vai aparecer no jogo.
