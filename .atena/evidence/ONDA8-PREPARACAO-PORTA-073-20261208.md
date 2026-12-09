# PLAN-DOTA86-073 · onda 8 (porta dos Diamantes) · preparação do comando

Data: 2026-12-08. Autorização do dono: "Sim, prepare". **Preparado no computador; não enviado à VPS, nada ligado.**

## Comando

`.atena/generated/reset-dev/porta-diamantes-dota86-dev.sh` (fora do git), sha256
`90bfbcb3a03d5b73bd63fd9e76097d2db93b88b03d01e1dbfe0505b5dfb30584`.

| Modo | Faz |
|---|---|
| `ver` | só lê: chaves da API, do worker e duas da Central; compras antigas e conversões no jogo |
| `preparar` | `DOTA86_DIAMOND_ACCEPT_TEST=1`, porta fechada |
| `ligar` | exige o preparo e `MZ_DOTA86_DIAMONDS=1` na Central, pede `LIGAR`, faz backup e define `DOTA86_DIAMOND_SOURCE=marizetes` |
| `desligar` | tira só a porta; mantém o aceite de teste; avisa conversões sem entrega e `MZ_DOTA86_LEGACY_CLOSED` |

Muda só `secrets/api.env` (com cópia) e recria só `api` e `worker`. Se `preparar` ou `ligar` falhar depois da mudança,
volta a cópia. Se `desligar` falhar, não volta (reabriria a porta).

## Ensaio

- Com Docker falso, 18 execuções: os quatro modos, repetições, recusas (sem preparo, Central desligada ou ilegível, sem
  confirmação, porta já aberta, Loja VIP desligada), falha de saúde ao ligar e ao desligar, e compose que não repassa a
  variável. Resultados como esperado; o segredo de exemplo não foi impresso.
- Consultas do script rodadas no código real, em banco local descartável (projeto `porta-qa`, apagado depois):
  responderam. Com banco vazio; não exercitam contagens diferentes de zero.

## Não verificado

- Nada rodou na VPS. Nomes dos contêineres, compose e perfil `wallet` vêm do kit do site
  (`B-D4-dota86-dev/compose.yaml`, cópia local) e dos comandos anteriores. `compose.wheel-dev.yml` não foi lido.
- A leitura da Central (`docker compose ... ps -q central` e `printenv`) segue o script do site, sem execução real.

## Central (relato do site, 2026-12-08)

`MZ_DOTA86_LEGACY_CLOSED` construída e testada só no computador. Faltam o pacote `2.0-rc6l` e a publicação, cada um com
autorização do dono. `central-rc6k-diamantes.sh` recusa outra imagem: depois da rc6l é preciso o script novo do site.

## Ativação e teste (08/12, saídas coladas pelo dono)

- 12:55 UTC, `ver`: API e worker em `fa4e6f51f24c`, aceite de teste já ligado nos dois, porta fechada, Central com a
  conversão ligada. A saída do `preparar` e a do `ligar` não foram coladas.
- 12:57 UTC: porta aberta (API e worker com `DOTA86_DIAMOND_SOURCE=marizetes`).
- 13:00 UTC, jogo e Central: **1 conversão `delivered`, 16 Marizetes, atestado `sandbox`** (12:59:15 UTC); 0 cotações
  abertas, 0 pendências, 0 estornos, 0 débitos divergentes. Venda antiga aberta na Central (74 entregues).
- Dono: "O resto está testado e aprovado" (conversão, repetição da confirmação e compra). Os itens do teste não foram
  descritos um a um.
- Pendente: passo 5 (`encerrar` no site), com autorização, e conferência 16 minutos depois.
- Achado: botões de confirmar (PLAN-073 §18).

## Encerramento da venda antiga (passo 5) e fim da onda 8

13:17 UTC, `central-rc6l-diamantes.sh ver` (saída colada pelo dono): Central `2.0-rc6l` saudável, conversão ligada,
venda antiga **ENCERRADA**, 0 cotações abertas, 0 compras por entregar ou anular, 74 antigas entregues:
**ENCERRAMENTO CONCLUÍDO**. A saída do `encerrar` não foi colada.

**Onda 8 concluída no dota86-dev.** Volta: `desligar` no comando do jogo e `reabrir` no da Central (e `desligar` lá, se
for parar a conversão). `DOTA86_DIAMOND_ACCEPT_TEST` fica ligada enquanto houver conversão sem entrega.

Observação: na ativação o `ligar` do jogo e o `encerrar` do site foram rodados pelo dono.
