# DEV-r5 · Pacote bce42e6b7dc0 para o dota86-dev (2026-12-02)

Pedido do dono: "Sim, preparar" e "Sim, pode" (corrigir a 0024). Publicado pelo dono em 2026-12-02 (ver a última seção).
O pacote `0e58cd9d8dfe`, gerado antes da correção, **não deve ser usado**.

## Pacotes (`.atena/generated/pacotes/`)
| Arquivo | sha256 |
|---|---|
| `Dota86-bce42e6b7dc0.tar` | `5313341bb3bfe67b5fdf88fbb89c74b9e68d948e7fc9e7ed62980124ca7f1b76` |
| `Dota86-art-20261202.tar` | `a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604` (igual ao DEV-r4) |

Migrações novas sobre o `3b43ce13bcee` (último registrado no ar): 0022, 0023 e 0024, aditivas.
`DOTA86_METRICS_TOKEN` é opcional (vazio = métricas desligadas). Sem outra variável, segredo ou dependência nova.

## Conferências
| Conferência | Resultado |
|---|---|
| Motor | 174 OK |
| API na imagem `bce42e6b7dc0`, `DJANGO_DEBUG=0`, Postgres descartável | 352 OK (1 pulado); `check` limpo; migrações do zero até 0024; sem mudança pendente |
| Volta: imagem `3b43ce13bcee` sobre o banco já migrado | cria conta e jogador normalmente |
| `npm run test:*` (8) sobre o commit anterior (a correção não toca a web) | OK |
| `tools/package_prod.py` | OK; sha256 conferido |
| Local, 1366×768: "Pular" no pacote | pula; carta no centro; sem aviso "Comprada" |
| Local: movimento reduzido (simulado por JavaScript) | carta direto; o envelope existe por um instante antes |

## Janela (do dono)
No PC (PowerShell):

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-bce42e6b7dc0.tar marizada-vps:~/
```

```powershell
scp D:\dev\marizverso\games\dota86\.atena\generated\pacotes\Dota86-art-20261202.tar marizada-vps:~/
```

Na VPS:

```
sha256sum ~/Dota86-bce42e6b7dc0.tar ~/Dota86-art-20261202.tar
sudo bash ~/atena-ops/dota86-dev-atualizar.sh ~/Dota86-bce42e6b7dc0.tar 5313341bb3bfe67b5fdf88fbb89c74b9e68d948e7fc9e7ed62980124ca7f1b76 ~/Dota86-art-20261202.tar a5f22a36ac460578bcfa38a5fac77e1ea654f520510ecd1537ebce9417dad604
```

O script faz o backup antes das migrações. O primeiro passo mostra o commit no ar: se não for `3b43ce13bcee`, parar e conferir.

## Depois da janela
1. Log mostra o patch 2026-12-02.2.
2. Loja: "Avulsos 0/2" (0/3 no DOTA86+) e o horário de renovação; um pro da Carreira aparece bloqueado com a etapa.
3. Comprar um pacote: envelope, rasgo e carta no centro (conferir também no celular).
4. Se falhar, não corrigir na VPS: voltar às imagens anteriores (comando no log do script) e avisar.

## Não coberto
Login real e aparência na VPS; celular real; kit do site na VPS.

## Janela no dota86-dev (2026-12-02 19:43–19:46 UTC): publicado pelo dono
- Log colado pelo dono. Antes: `3b43ce13bcee`. Depois: **`bce42e6b7dc0`** (api, web e worker healthy).
- sha256 dos dois tar OK; backup `dota86_dev-20261202T194427Z.dump` (259.110 bytes, restaurado no teste: auth_user=9).
- Migrações 0022, 0023 e 0024 aplicadas; `DEBUG=False`; `DOTA86_ART=official`; carteira no `.env`: 1.
- Sondas públicas todas ok. Resultado: `PASS dota86-dev atualizado`.
- Volta: para este pacote, trocar só as imagens (testado: a imagem antiga cria conta no banco migrado). Restaurar o dump apagaria o que
  for criado depois das 19:44 UTC; só em caso de dano aos dados.
- **Conferência do dono no navegador (2026-12-02):** "tudo certo". Não foi dito quais itens, aparelhos ou contas foram cobertos.
