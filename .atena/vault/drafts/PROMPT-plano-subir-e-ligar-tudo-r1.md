Atena, quero um plano para subir e ligar tudo que ainda falta no Dotinha86 (`D:\dev\marizverso\games\dota86`). Trabalhei em vários chats paralelos e perdi a visão do conjunto. Nesta conversa o pedido é **só o plano, com as suas recomendações**: não mude código, não faça commit, push, publicação nem mexa na VPS ou em interruptores antes de eu aprovar. Responda em português, em linguagem simples.

## 1. Primeiro, levante o estado real

Não confie num documento só. O `.atena/HANDOFF.md` está desatualizado em vários blocos (diz "sem commit" ou "sem publicação" para coisas que já saíram). Quando fontes divergirem, vale o git, o código e a evidência mais recente; aponte a divergência.

- `git status`, `git log origin/main..HEAD`, `git branch -a` e `git worktree list` (existe a linha `release/b005-dev`).
- `.atena/state/conversations/*/plan.yaml`, `.atena/vault/drafts/`, `.atena/specs/` e `.atena/evidence/`: planos abertos, lotes aprovados e não feitos, feitos e não aceitos, aceitos e não commitados.
- As outras sessões deste projeto (liste e pesquise as conversas, se tiver essa ferramenta). Diga quais ainda estão editando arquivos.
- `DEPLOY.md` e `api/dota86_api/settings.py`: todos os interruptores e o que cada um exige.

## 2. O que eu sei em 07/12/2026 (confirme antes de usar)

- **No ar no dota86-dev:** commit `3191fc4` (migrações até `0057`), com a Carreira até o TI. Aceito por mim. Evidência: `.atena/evidence/PUBLICACAO-070-3191fc4.md`; roteiro usado: `.atena/vault/drafts/ROTEIRO-PUBLICACAO-2026-12-07-r2.md`.
- **Ligado:** Roleta, Mercado aberto a todos, carteira (com pacotes e melhorias).
- **Publicado e desligado:** Comunidade (`DOTA86_COMMUNITY_ON`), Patrocínio (`DOTA86_SPONSORSHIP_ON`), Loja VIP (`DOTA86_VIP_SHOP_ENABLED`), ciclo de missões com Diamantes (`DOTA86_MISSIONS_CYCLE_START` vazio), Pacote Fundador (`DOTA86_FOUNDER_ON`, confira o estado real).
- **Não publicado:** Mural da comunidade (PLAN-DOTA86-071), sem commit, feito em outra sessão; migrações `0058` e `0059`; depende da Comunidade.
- **Git:** a `main` está à frente do GitHub (19 commits) e nunca recebeu push desta leva. Há arquivos sem commit: Mural, `art/prompts/*`, uma evidência de limpeza da VPS e o `HANDOFF.md`.
- **Travado por fora ou por decisão:** conversão de Marizetes em Diamantes e crédito mensal das missões (dependem da Central); duelo com Diamantes (análise jurídica antes de abrir); demais grupos de melhoria do B-012 (preços a aprovar).
- **Adiado por mim:** calibração da Carreira (lote 3 do PLAN-DOTA86-070). **Arte (SPEC-DOTA86-061):** confira o que falta.
- **Ferramenta desatualizada:** `tools/import_career_phases.py` (não rodar).

## 3. O que o plano precisa trazer

1. **Inventário** em tabela: cada funcionalidade ou pendência, onde está (sem commit, commitada, no GitHub, publicada, ligada), o que prova isso e o que trava.
2. **Para cada coisa a ligar:** o que o jogador passa a ver, interruptor e como ele chega ao contêiner na VPS, pré-requisitos (dados, grupos de permissão, tarefas de fundo, nota de atualização, Manual e Guia), efeito na economia, como conferir e como desligar ou voltar atrás.
3. **Ordem em ondas**, da mais segura para a mais arriscada, cada onda com aceite e autorização próprios. Diga o que entra junto e o que não pode entrar junto.
4. **O que você recomenda NÃO ligar agora** e por quê.
5. **Decisões que são minhas**, numeradas, cada uma com a sua recomendação marcada, e no fim uma única pergunta.

Salve o plano em `.atena/vault/drafts/`.

## 4. Cuidados já aprendidos

- `.atena/add.yaml`: commit, merge, publicação e dependência nova pedem minha aprovação, por lote. Nunca faça stage de arquivos de outra sessão.
- O empacotador (`tools/package_prod.py`) exige árvore limpa; com trabalho alheio na árvore, gere de um clone limpo.
- O SSH do assistente para a VPS é recusado: eu rodo os comandos. Entregue o bloco de PowerShell só com `cd` e `scp` (sem `ssh`) e os comandos da VPS em bloco separado.
- O atualizador `~/atena-ops/dota86-dev-atualizar.sh` usa só o `compose.yaml` (kit do site). Depois dele, reaplicar `compose.pilot-dev.yml` e `compose.wheel-dev.yml` com `.env.pilot-social` e o perfil `pilot-social` (serviços `pilot-operations` e `janitor`). **Não** reaplicar `compose.b004-wallet-pause.yml`.
- O `compose.yaml` da VPS é o do kit, não o `docker-compose.prod.yml` do repositório: verifique se cada interruptor novo chega à API ou se precisa de sobreposição.
- Peça leitura da VPS (somente comandos de consulta, escondendo segredos) antes de montar comandos que alteram algo.
- Reset das contas: só quando eu pedir. Não calibre nem rebalanceie nada sem eu pedir.
