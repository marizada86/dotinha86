Atena, vamos continuar o Dota86. Leia este contexto antes de qualquer ação.

## Projeto
- **Dota86**: jogo colecionável de combate do Marizverso, irmão do CS86 (o CS86 simula, o Dota86 compara: "super trunfo" em 3 fases). Fan game com nomes reais de heróis, itens e pros; arte própria.
- Pasta: `d:\dev\marizverso\games\dota86` (repositório git local, branch `main`, **sem remote**).
- Metodologia **ADD** em `.atena/`: `vault/canon/` (planos aprovados), `specs/`, `evidence/`, `generated/` (fora do git). Política em `.atena/add.yaml`: **commits, merge, publicação e dependências novas exigem aprovação explícita minha**; nunca dar push nem publicar sem eu pedir.
- Eu costumo responder "tudo aprovado de acordo com suas recomendações". Então sempre feche com recomendações claras e marque qual é a recomendada.

## Leia primeiro
1. `README.md` (estado e comandos)
2. `.atena/vault/canon/PLAN-DOTA86-001.md` (jogo, roadmap M0–M4, decisões Q2/Q3/Q8 em §10)
3. `.atena/vault/canon/PLAN-DOTA86-002-farm.md` (ouro, lojas inicial/fim do early/late, itens iniciais, ordem de build; r3 em §9)
4. `.atena/vault/canon/PLAN-DOTA86-003-economia-raridade.md` (Pontos × Fragmentos, 4 raridades com potencial, XP do pro em §8)
5. `.atena/specs/SPEC-DOTA86-004/spec.md` (M1: execução M1.1 e M1.2, achados e pendências)
6. Evidências mais recentes: `.atena/evidence/M0-balance-r6.md` e `.atena/evidence/ECON-r1.md`

## Estado (2026-11-30)
- **Motor offline** (`engine/dota86`, Python puro): fases early/mid/late, duelos por lane, barra de push com high ground, farm de ouro por posição e herói, três lojas, ordem de build estrita, inventário de 6, raridade com potencial (−15% por degrau abaixo do requisito; teto de nível do pro), variação de ±10% por duelo com seed, um herói por time, durabilidade só dos itens comprados, queima doa a durabilidade restante, previsão de build (`forecast.py`). Regras só em `rules.py`; economia só em `economy.py`.
- **Ferramentas**: `tools/simulate.py` (critérios A1–A8, F1–F6, E1), `tools/calibrate.py` (curvas de herói), `tools/economy_sim.py` (E2–E4). Todos os critérios passam.
- **Site local (M1)** em Docker Compose: PostgreSQL 17 + Django (`api/`, app `game`) + React/Vite (`web/`). API: carteira, baús (iniciais garantidos, grátis, comprados), carta avulsa, fusão, desmontar, queima, reparo, reparo automático com orçamento, treino de XP, decks, PvE com 5 níveis provisórios (Iniciante → Completo), partidas e replay. Front com todas as páginas do M1.2.
- Testes: 64 do motor (`python -B -m unittest discover -s tests`) e 33 da API (`docker compose run --rm api python manage.py test game`).
- **M1.3 circuito PvE (2026-11-30, aprovado)**: `engine/dota86/pve.py` (4 circuitos × 5 etapas, bot fixo por etapa, coleção inicial e "Preencher com a coleção" no motor), seeds calibradas em `data/seed/pve_bots.json` por `tools/pve_sim.py --calibrate --apply`, recompensas de 1ª vitória e de circuito em `economy.py`, API (`/api/pve/circuits`, `/api/pve/battle {deck, stage}`, `/api/decks/autofill`), página do circuito no front. Spec: `.atena/specs/SPEC-DOTA86-005/spec.md` (decisões D1–D3 em §6). Evidência: `.atena/evidence/PVE-r1.md` (P1–P4 passam). Testes: 64 do motor e 64 da API.
- **Forja (PLAN-DOTA86-005, 2026-11-30)**: item descoberto no baú pode ser forjado (cópia Comum, grátis, 1/dia, só requisito até Rara; não funde nem desmonta). ECON-r3: E2–E5 passam na seed 86; E3 oscila 0,17–0,22 entre seeds.
- **Conta Marizverso e Marizetes (PLAN-DOTA86-004 aprovado)**: padrão da Ruth (OIDC + carteira intenção → confirmação → fila → entrega); passagem para a conversa do site em `.atena/specs/SPEC-DOTA86-006/handoff-para-conversa-do-site.md`. M1.5a login e M1.5b DOTA86+ feitos do lado do Dota86 (SPEC-DOTA86-006; desligados por padrão); falta o central entregar e a integração local.
- **Catálogo beta aplicado (PLAN-DOTA86-006 r2)**: 60 heróis, 60+16 itens, 60 pros, 12 times, dados do OpenDota (`tools/opendota_import.py`, `tools/catalog_beta.py`). Posições dos pros novos aguardam confirmação do dono (`.atena/vault/drafts/CATALOGO-posicoes-para-confirmar.md`).
- **VIP (PLAN-DOTA86-007)**: 10 Marizetes/mês, progride 1,5× (ECON-r4: E3 1,50–1,56), só progressão; 3 dias de cortesia ao fechar o Amador. E5 revisto e aprovado (com a Forja ≥ 65% e ganho ≥ +5 p.p.); baú com 7 cartas aprovado.
- **A aparência do front ainda não foi verificada num navegador**; só compilação e fluxos pela API.

## Pendências
- **Conta central Marizverso**: protocolo de login (OAuth/OIDC?) ainda não definido; hoje há só login de desenvolvimento (com DEBUG).
- Curadoria com dados reais (OpenDota): custos e atributos de itens, farm, push e curvas de heróis, pools assinatura, 3 times atuais.
- Catálogo do beta: ~60 heróis, ~60 itens completos + 16 iniciais, ~60 pros em 12 times.
- Achados de balanceamento: "Farmar para o late" é a tática mais fraca (~38–45%); a durabilidade é o maior ralo da economia (por isso o reparo automático).

## Próximo passo recomendado
~~M1.3: circuito PvE em escada~~ (feito e aprovado). Agora: medir o muro Amador → Regional no simulador de economia e depois o **M1.4: playtest interno**, com a meta de o jogador novo montar o deck e vencer o 1º circuito em < 15 min. Escreva a spec, implemente com testes e me traga as recomendações.

## Dicas de ambiente
- Windows; `python` é o 3.14 local; Docker Desktop rodando (`docker compose up -d`; front em http://127.0.0.1:5173, admin em :8000/admin).
- No Bash, heredocs com aspas simples dentro às vezes quebram: grave scripts longos com a ferramenta Write no scratchpad e rode com `python -I`.
- Antes de reescrever arquivos de dados, faça cópia no scratchpad; os JSON em `data/seed/` são a fonte de verdade.
