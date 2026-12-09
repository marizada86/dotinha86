---
id: ROTEIRO-PLAN-081-ONDA3
title: Ligar o combate novo no dota86-dev (DOTA86_COMBAT_V2=1)
status: DRAFT r1 (2026-12-09). Nada executado. Cada passo pede autorização do dono.
depende de: Onda 1 publicada (`6736bb4076a2`, 2026-12-09 19:43 UTC) e conferida em tela; aviso da Gema entregue ao site
---

# Roteiro · Onda 3: ligar o combate novo

## 0. Antes de começar (três conferências, sem mudar nada)

1. **Onda 1 conferida em tela** como jogador (Loja, Gema, arte, nota `2026-12-09.2`).
2. **`start_period` do healthcheck da API no `compose.yaml` do kit do site.** No repositório o `docker-compose.prod.yml` espera até 600 s
   porque a primeira subida com o combate novo roda o `warm_index` (alguns minutos para os 25 bots). O `compose.yaml` da VPS é outro
   arquivo (kit do site) e pode ter prazo menor: com prazo curto, `up -d --wait` marca a API como não saudável antes de ela abrir.
   **Se for menor que ~600 s, rodar o aquecimento à mão (passo 3, opção B) em vez de depender da subida.**
3. **Janela:** fora do pico. A API fica indisponível enquanto recria. Avisar quem estiver jogando; partidas em andamento terminam no motor em que começaram, mas o jogo muda de regras e de preços logo depois.

## 1. O que muda para o jogador ao ligar

Preços do patch 7.42 e venda pela metade; regras de build por função; quatro fases; economia de partida; barracas, ancient, high-ground, farm e streaks;
vantagens entre heróis; Manual com a seção do combate novo; nota `2026-12-09.1`; tarefa do Guia "Entender o combate novo"; chance de vitória e índice de força do combate novo.
Partidas duram em torno de 52 min (mediana). **Táticas não equilibradas** (Farmar 81%, Push 30%): decisão do dono, "depois a gente equilibra".

## 2. Ligar a chave (VPS, com sudo)

Cópia de segurança do arquivo de segredos e a chave em `secrets/api.env`, que a API e o worker leem (mesmo caminho do Fundador e da Roleta):

```bash
sudo sh -c 'f=/opt/dota86-dev/secrets/api.env; cp -p $f $f.pre-combate-v2-$(date -u +%Y%m%dT%H%M%SZ); if grep -q "^DOTA86_COMBAT_V2=" $f; then sed -i "s/^DOTA86_COMBAT_V2=.*/DOTA86_COMBAT_V2=1/" $f; else echo DOTA86_COMBAT_V2=1 >> $f; fi; grep "^DOTA86_COMBAT_V2=" $f'
```

## 3. Subir e aquecer

**Opção A (prazo do healthcheck ≥ 600 s):** recriar a API e o worker; o `warm_index` roda antes do gunicorn.

```bash
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env up -d --wait api worker
```

**Opção B (prazo menor):** recriar sem esperar e acompanhar.

```bash
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env up -d api worker
```

```bash
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env logs -f api
```

Esperar o log mostrar o gunicorn escutando (depois do `warm_index`, que leva alguns minutos). `Ctrl+C` sai do log sem parar a API.

## 4. Reindexar as defesas já salvas

Defesas salvas com o motor antigo têm índice do motor antigo. Só depois de a API estar de pé:

```bash
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env exec -T api python manage.py warm_index --reindex
```

Pode demorar (~10 s por deck salvo). Cole a saída.

## 5. Conferir

Na VPS:

```bash
sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env exec -T api printenv DOTA86_COMBAT_V2
```

Deve imprimir `1`. Depois, em tela, com uma conta de teste:

1. Manual: seção "Barracas, ancient e vantagens"; Início: nota `2026-12-09.1`; Guia: tarefa "Entender o combate novo".
2. Preparar desafio: marcas ▲/▼ e o painel "Vantagens entre heróis", sem quebrar a tela no celular.
3. Uma partida de Carreira: mapa com escada → T3 → barraca → torres do ancient; log da luta legível; resultado no fim (~50 min; pode usar o replay).
4. Loja e Oficina com os preços novos; venda pela metade.
5. Competitivo: salvar defesa e abrir a lista de oponentes sem lentidão.

Se alguma tela quebrar, pare e me mande a captura.

## 6. Voltar atrás

Tirar a chave e recriar:

```bash
sudo sed -i 's/^DOTA86_COMBAT_V2=.*/DOTA86_COMBAT_V2=0/' /opt/dota86-dev/secrets/api.env && sudo docker compose --project-directory /opt/dota86-dev -f /opt/dota86-dev/compose.yaml --env-file /opt/dota86-dev/.env up -d --wait api worker
```

Sem migração envolvida. Se houver defesas salvas depois da volta, rodar de novo o `warm_index --reindex` (passo 4). Partidas já gravadas com o combate novo continuam com o replay delas.

## 7. Riscos

| Risco | Gravidade | Resposta |
|---|---|---|
| `start_period` curto: API não saudável durante o aquecimento | média | conferência 2; opção B |
| Primeira subida lenta (índice dos bots) | média | janela fora do pico; fica em `/tmp` (some ao recriar; a próxima subida refaz) |
| Economia dos jogadores muda (preços, venda pela metade) | média | decisão do dono; reversão pela chave |
| Táticas desequilibradas | baixa | já decidido adiar |
| Chave só na API e não no worker | baixa | ambos leem `secrets/api.env`; o passo 5 confere a API, conferir o worker também se a Carteira usar índice |

## 8. O que o dono autoriza

Passo a passo: 2 (editar segredos), 3 (recriar API e worker), 4 (reindexar). Eu só registro o resultado e confiro as telas.
