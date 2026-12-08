# Onda 4 · Ligar o Patrocínio no dota86-dev (PLAN-DOTA86-073; ficha no PLAN-072 §6) · 2026-12-07

Autorização do dono: "Sim, prepare a onda 4" (preparar; ligar depende da leitura).

## Preparação

- Já publicado (migração `0054`); sem pacote novo. Manual e tarefa do Guia aparecem com o interruptor.
- Script `patrocinio-dota86-dev.sh` (`ver|on|off`), sha256
  `0dc0fe661ea12248aae82ce3cb488961eb8fcd5b79ed755ddf7af15808e255b1`. Ensaiado com `docker` e `curl` simulados: leitura,
  falha com volta automática, recusa sem conta que possa resgatar, ligar, desligar, recusa com o ciclo de missões. As
  consultas Django rodaram num ambiente descartável.
- Economia: só Pontos; valores sem calibração, por decisão do dono. Desligar não devolve Pontos já resgatados.
- Nota `2026-12-07.1` fica no histórico, sem destaque: anunciar por aviso no Início.

## Leitura na VPS (00:48 UTC de 08/12; saída colada pelo dono)

`PASS leitura. Nada foi alterado`; api em `b48c38990184`; 5 contas podem resgatar, 1 playtester, nenhum resgate; Loja VIP
`1`, sem ciclo de missões. Log: `dota86-dev-patrocinio-20261208T004816Z.log`.

## Execução

Rodada pelo dono; resposta dele: "Liguei, tudo certo" (ligar e telas). A saída do script não foi colada, e o aviso no
Início não foi confirmado. Voltar atrás: `sudo bash patrocinio-dota86-dev.sh off`.
