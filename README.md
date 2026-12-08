# Dotinha86

Jogo colecionável de combate do Marizverso, irmão do CS86.
Fan game sem afiliação com a Valve.

**Estado (2026-12-03):** no ar em `dota86-dev.marizverso.com` o pacote `871b85ad1092`
([DEV-r13](.atena/evidence/DEV-r13.md)), migrações até `0032`. É um ambiente de teste: os dados podem ser zerados.

O que o jogo tem:
- coleção, baús e Loja, Forja, Oficina com Melhorias, decks;
- Modo Carreira com **25 etapas** em 5 circuitos (Amador, Qualificatória Aberta, Qualificatória Regional, Tier 1 e
  The International), bots calibrados ([PVE-r10](.atena/evidence/PVE-r10.md));
- partida **por lutas** em três trilhas, com torres e trono, vista numa janela de batalha;
- Ranked (PvP assíncrono) por índice de força de 0 a 25, conquistas, Guia, Manual, conta Marizverso;
- quadro de Avisos, notas de patch, Perfil, Coleção nos modos Colecionador e Combate;
- assinatura Dotinha+ e Melhorias por Marizetes ou, na Loja VIP, por Diamantes (com a porta dos Diamantes aberta, só por Diamantes);
- Pacote Fundador por Pix, visível só para contas playtester (liberação manual).

Catálogo: 346 cartas (60 heróis, 60 itens completos e 16 iniciais, 175 pro-players, 35 times).

**Pendente:** playtest com pessoas (nunca feito; [roteiro](.atena/specs/SPEC-DOTA86-007/roteiro-playtest-2026-12.md)),
MMR novo ([revisão](.atena/specs/SPEC-DOTA86-019/revisao-r2.md)), bônus do baú
([SPEC-042](.atena/specs/SPEC-DOTA86-042/spec.md)). Antes de um lançamento aberto: tirar as fotos dos pro-players e
revisar propriedade intelectual e a venda do Fundador.

Roteiro: [PLAN-DOTA86-032](.atena/vault/canon/PLAN-DOTA86-032-menu-pendencias-e-roteiro.md). Histórico e contexto:
[.atena/HANDOFF.md](.atena/HANDOFF.md) (partes antigas podem estar vencidas). Método: [ADD](AGENTS.md); commit, merge,
publicação e dependência nova só com autorização do dono (`.atena/add.yaml`). Há um `origin` privado no GitHub; push só
com autorização.

## Rodar no local

Requer Docker Desktop.

    docker compose up -d       # db + api + web
    docker compose down        # parar (os dados ficam no volume)

Site: http://127.0.0.1:5173 · admin do Django: http://127.0.0.1:8000/admin. O login de desenvolvimento só funciona com
DEBUG. A API aplica as migrações ao subir: depois de criar uma, reinicie-a (`docker compose restart api`).

Opcionais, num `.env` na raiz (fora do git): `DOTA86_FOUNDER_ON=1` e `DOTA86_FOUNDER_UNTIL=AAAA-MM-DD` ligam o anúncio
do Fundador. Conta Marizverso e carteira: copie `.env.central.example` para `.env.central` e suba com
`docker compose --profile central up -d`.

## Testes

    $env:PYTHONPATH="engine"; python -B -m pytest tests -q -p no:cacheprovider     # motor (PowerShell)
    docker compose run --rm api python manage.py test game                         # API

Web, dentro de `web/`: `npm run test:<nome>`, com `battle`, `cards`, `guide`, `sandbox`, `trace`, `report`, `manual`,
`weekly`, `account`, `achievements`, `workshop` e `collection`.

## Estrutura

- `data/seed/`: catálogo e bots do circuito (`pve_bots.json`), fonte de verdade. `data/patch_notes.json`: notas de patch.
- `engine/dota86/`: motor em Python puro. Regras em `rules.py`, economia em `economy.py`, partida em `fights.py`,
  circuito em `pve.py`, índice de força em `strength.py`.
- `api/`: Django (app `game`). `web/`: React + Vite.
- `tools/`: simulações, calibrações, arte e pacote.
- `discord/`: configuração do servidor de Discord.

## Ferramentas de medição

    python -B tools/pve_sim.py                        # circuito: critérios P1–P4; --rev N grava a evidência
    python -B tools/pve_sim.py --calibrate --jobs 6   # recalibra os bots (só mostra; --apply grava)
    python -B tools/pve_sim.py --search 11-15 --jobs 6   # nível e itens, quando a semente não basta
    python -B tools/index_sim.py                      # o índice de força prevê quem vence?
    python -B tools/economy_sim.py --players 100 --days 180
    python -B tools/mmr_sim.py                        # MMR (precisa ser rodado de novo na escala atual)

`--calibrate --apply` muda a dificuldade para quem já joga e o índice de força: só com decisão do dono.

## Publicar

`python -I tools/package_prod.py` gera, de um commit sem mudanças pendentes, o pacote e o de arte em
`.atena/generated/pacotes/`. A publicação é feita pelo dono na VPS. Perfil de produção, variáveis e comandos de
administração (avisos, Fundador): [DEPLOY.md](DEPLOY.md). Antes de voltar uma versão, confira se houve migração.
