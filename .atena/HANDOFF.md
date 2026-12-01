Atena, vamos continuar o Dota86. Leia este contexto antes de qualquer ação.

## Projeto
- **Dota86**: jogo colecionável de combate do Marizverso, irmão do CS86 (o CS86 simula, o Dota86 compara: "super trunfo" em 3 fases). Fan game com nomes reais de heróis, itens e pros; arte própria. A revisão de propriedade intelectual fica para depois (decisão do dono).
- Pasta: `d:\dev\marizverso\games\dota86` (git local, branch `main`, **sem remote**).
- Metodologia **ADD** em `.atena/`: `vault/canon/` (planos aprovados), `vault/drafts/`, `specs/`, `evidence/`, `generated/` (fora do git). Política em `.atena/add.yaml`: **commits, merge, publicação e dependências novas exigem aprovação explícita minha**; nunca dar push nem publicar sem eu pedir.
- Eu costumo responder "recomendações aprovadas". Sempre feche com recomendações claras, marcando a recomendada.

## Leia primeiro
1. `README.md` (estado e comandos)
2. Planos em `.atena/vault/canon/`:
   - `PLAN-DOTA86-001` (jogo, roadmap M0–M4), `-002-farm` (ouro, lojas, ordem de build), `-003-economia-raridade` (Pontos × Fragmentos, 4 raridades com potencial, XP do pro)
   - `-004-conta-marizetes` (login OIDC e compras no padrão da Ruth; Marizetes vêm de **doações**)
   - `-005-forja` (item descoberto no baú pode ser forjado: cópia Comum, grátis, 1/dia, só requisito até Rara; não funde nem desmonta)
   - `-006-catalogo-beta` (r2 pelos dados do OpenDota, §9–§10)
   - `-007-vip` (VIP 10 Marizetes/mês, **única forma de pay-to-win**, progride 1,5×, só progressão)
3. Specs: `SPEC-DOTA86-004` (M1), `-005` (circuito PvE), `-006` (conta e carteira + `handoff-para-conversa-do-site.md`), `-007` (roteiro do playtest M1.4, DRAFT)
4. Evidências mais recentes: `M0-balance-r7`, `ECON-r4`, `PVE-r4`

## Estado (2026-11-30, último commit `9dc3021`)
- **Motor** (`engine/dota86`, Python puro): fases early/mid/late, barra de push com high ground, farm, três lojas (inicial, fim do early, late), ordem de build estrita, **sem receitas** (compra o item final com o ouro), raridade com potencial, variação ±10% por duelo com seed. Regras só em `rules.py`; economia só em `economy.py` (inclui a tabela `DAILY_LIMITS` gratuito × VIP e o produto `dota86_vip`).
- **Catálogo beta** (`data/seed/`, fonte de verdade): 60 heróis, 60 itens completos + 16 iniciais, 60 pros, 12 times (9 campeões históricos do TI + Team Spirit, Team Yandex e Aurora atuais). Gerado por `tools/catalog_beta.py` a partir de `tools/opendota_import.py` (dados brutos em `data/raw/`, fora do git).
- **Circuito PvE** (`engine/dota86/pve.py`): 4 circuitos × 5 etapas, bot fixo por etapa calibrado por taxa de vitória (`tools/pve_sim.py --calibrate --apply` → `data/seed/pve_bots.json`); Amador sem desgaste; 1ª vitória e fecho de circuito dão recompensa; ponte Amador → Regional calibrada contra o deck do 3º dia.
- **Economia**: baú com **7 cartas**; Forja grátis 1/dia (VIP 2); VIP com recompensa ×1,5 e limites maiores; 3 dias de VIP de cortesia ao fechar o Amador.
- **Site local** (Docker Compose: PostgreSQL 17 + Django `api/` + React/Vite `web/`): coleção, lojas, Forja, decks com "Preencher com a coleção" (pelo motor), circuito PvE com replay, página "VIP e Marizetes". Login com a conta Marizverso (OIDC) e compra do VIP com Marizetes implementados do lado do Dota86, **desligados por padrão** (`.env.central`, ver `.env.central.example`); login de desenvolvimento só com DEBUG.
- **Critérios**: A1–A8, F1–F6, E1 (combate); E2–E5 (economia; E3 = VIP 1,50–1,56×; E5 revisto); P1–P4 (circuito). Todos passam.
- **Testes**: 68 do motor (`python -B -m unittest discover -s tests`) e 66 da API (`docker compose run --rm api python manage.py test game`).

## Pendências
- **Acesso (decisão de 2026-11-30)**: qualquer conta Marizverso pode testar, inclusive num `dota86-dev.marizverso.com`; sem aprovação de playtester, cargo ou Discord (o playtest do site, DEC-001, é fechado por aprovação: o cliente `dota86` não deve herdar isso). Já está na passagem para o site.
- **Conta e carteira no central** (conferido em 2026-11-30: o central ainda não tem nada do Dota86): a passagem `.atena/specs/SPEC-DOTA86-006/handoff-para-conversa-do-site.md` precisa ser levada pelo dono à conversa do site (cliente OIDC `dota86`, escopo `dota86:purchase`, carteira `/api/internal/dota86-wallet/v1`, produto `dota86_vip`). Depois: integração local ponta a ponta.
- **Posições dos 30 pros novos**: aprovadas como estão (2026-11-30): `.atena/vault/canon/CATALOGO-DOTA86-posicoes-beta.md`. Palos no lugar de skiter fica para uma revisão de temporada.
- **Rodada do dono no navegador (2026-11-30)**: [PLAYTEST-M14-2026-11-30](evidence/PLAYTEST-M14-2026-11-30.md); corrigidos login 403 (CSRF), deck incompleto com mensagem enganosa, ordem da coleção (raridade e poder) e saldo de Marizetes com o símbolo oficial no topo. Falta conferir no celular.
- **Playtest M1.4** (`SPEC-DOTA86-007`): meta de o jogador novo montar o deck e vencer o 1º circuito em < 15 min; precisa de pessoas e, pela decisão do dono, da conta Marizverso funcionando.
- Pontos de observação: Push cedo aparece muito nos bots; "Farmar para o late" foi a tática mais fraca no pool antigo.
- Roadmap depois do M1: M2 (PvP assíncrono e ranking; medir antes de confiar no poder efetivo para o matchmaking), M3 (mercado), M4 (temporadas, passe, cosméticos), beta (VPS e domínio, só com aprovação).

- **M2 (PvP assíncrono e ranking)**: `.atena/specs/SPEC-DOTA86-008/spec.md` (APROVADA r1). **M2.0 feito** ([PVP-r1](evidence/PVP-r1.md), [PVP-r2](evidence/PVP-r2.md)). Decisão (§10): buscar oponente pelo **índice de força** (±1,5, abrindo até ±3, depois bots); teste de confronto fica de fora; MM1 revisto (mediana |vitória − 50%| ≤ 20 p.p.; índice dá 18). **M2.1 feito** (motor: `find_opponents`, `rating_update`, `rank_name` em `strength.py`). Retrato congelado do deck pronto (`snapshot.py`) e desenho da API no §12 da spec. Próximo: **M2.2** (API), **só quando a API estiver livre** (a frente de UI/replay está mexendo em `api/game/` e na migração 0007).

- **Guia e modo tutorial** (`PLAN-DOTA86-010`, APROVADO; execução em `SPEC-DOTA86-011`): G1 feita ([GUIDE-r1](evidence/GUIDE-r1.md)): holofote + balão + tarefa "Montar o primeiro time" (botão provisório no Início). G0 feita (54 marcas `data-guide`, inclusive Coleção, Loja e Oficina depois do `faf7c0c`). Próximo: ok do dono no visual → G2 (API `/api/guide`, migração 0008, página `#/guia`), **antes do M2.2** (Q8). Checagem: `npm run test:guide`; percurso: `python tools/guide_shots.py`.

- **Plano único das frentes** (`.atena/vault/canon/COORD-DOTA86-001-ordem-das-frentes.md`, APROVADO r2 em 2026-12-01): conta começa sem cartas com pacote inicial de 5 baús, baús temáticos, guia com o caminho do colecionável (Forja, Fusão…) antes da Missão 1 (primeiro combate), UI fase 7, ordem das migrações 0008–0012. Siga a §4 dele.

## Próximo passo recomendado
Se o site já entregou a carteira: integração local ponta a ponta e depois o playtest M1.4. Se não: preparar o M2 (spec de PvP assíncrono) ou revisar a tabela de posições comigo.

## Dicas de ambiente
- Windows; `python` é o 3.14 local; Docker Desktop (`docker compose up -d`; front em http://127.0.0.1:5173, admin em :8000/admin).
- **`docker compose build` falha com "failed to execute bake"**: gere a imagem com `docker build -t dota86-api api`.
- No Bash, heredocs com aspas simples ou crases dentro quebram: grave scripts no scratchpad com a ferramenta Write e rode com `python -I`.
- O console do Windows é cp1252: em scripts que imprimem nomes de pros, use `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`.
- OpenDota limita chamadas (HTTP 429): o importador já espera e tenta de novo.
- Calibrações longas (`pve_sim.py --calibrate`, `economy_sim.py` com 100 jogadores) levam minutos: rode em segundo plano.
- Antes de reescrever dados, copie `data/seed/` para o scratchpad.
