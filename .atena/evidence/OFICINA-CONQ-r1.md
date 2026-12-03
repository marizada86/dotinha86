# OFICINA-CONQ-r1 — PLAN-DOTA86-031, lotes B-003 (Conquistas) e B-001 (defeitos da Oficina)

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), Edge sem janela via Playwright, contas de dev novas
(`atena_b003*`, `atena_b001*`, apagáveis). Aprovação: por plano; o dono mandou começar pelo B-003. O B-001 veio depois
de a SPEC-DOTA86-025 ser commitada (`ad51686`), que era o pré-requisito. A tabela de aceitação do §5 do plano serviu de
spec; não foi criada uma SPEC à parte.

## B-003 · Conquistas

Entregue: "Próximas" como abertura (um passo primeiro, depois o maior progresso; em cadeia só o próximo degrau; 6 à
vista e "Ver as outras"); botão "Ir para …" em cada uma; título trocável no alto, com a prévia do nome; progresso com
unidade ("11% de 25% das cartas", "5 de 10 etapas"); categorias como filtro com contagem; feitas em linha compacta com
data e "Nova"; "?" para o Manual (seção Progressão). Arquivos: `Achievements.jsx`, `achievementsPlan.js` (novo),
`achievements.css`, `Collection.jsx` (aceita `#/colecao?sets`), `guide/manual.js` (uma entrada em `HELP_PLACES`).

| Verificação | Resultado |
|---|---|
| `npm run test:achievements` (novo) | cadeias, ordem, unidades e "Nova" OK |
| `tests/test_achievements_web.py` (novo) | as 35 não secretas do motor têm destino |
| Os 8 destinos, clicados em 1440 px | cada um abriu a tela ou a aba certa |
| Trocar título (mouse e teclado) | prévia e topo atualizados |
| Altura em 360 px | abertura 1523 px antes de recolher o seletor (era 5709); 1ª próxima a 512 px do topo |
| `ui_checks` 360 e 1440 | sem transbordo nem contraste abaixo da meta |

"Todas" continua longa em 360 px (cerca de 5600 px); deixou de ser a abertura. "Nova" usa a última visita guardada no
navegador (sem registro: últimos 7 dias), então não acompanha a conta entre aparelhos. Os 6 "fora do Tab" do
`ui_checks` são os títulos dentro do seletor fechado; aberto, o teclado chega neles.

Ícones próprios e o nome da raridade à vista (C7) ficam para o B-004.

## B-001 · Defeitos da Oficina

| Id | Entregue | Verificado |
|---|---|---|
| X1 | uma ação por vez, com 600 ms de intervalo mínimo | clique duplo e dois cliques a 150 e 450 ms: um pedido só (Treino); clique duplo em Reparo, Fusão e Forja: um pedido |
| X2 | feito no B-003 | "11% de 25% das cartas" |
| X3 | a aba acompanha o endereço | link para Reparo troca a aba; "voltar" retorna a Forja |
| X4 | faixa "Forja de hoje usada. Volta em …", e o mesmo no Reparo | conta que usou a Forja |
| X5 | erro fixo no alto da área visível | falha simulada no fim da lista, 360 e 1440 px |
| — | "Gastar N Fragmentos" | rótulo conferido |

A Bancada usa a mesma trava, mas o clique duplo nela **não foi testado** (pede 20 baús abertos).

## Suíte
Motor 199 OK (`pytest tests`, com o teste novo); os `npm run test:*` OK; `vite build` OK. API não mudou e os testes dela
não foram repetidos. Capturas em `.atena/generated/conquistas-b003/` e `oficina-b001/` (fora do git).

## Achado fora do escopo (não corrigido)
Em 360 px, com um título em uso, o topo quebra em duas linhas e o título vira um alvo de 23 px de altura
(`header.top > a.top-title`, `main.jsx`). Já era assim antes; aparece para quem escolheu título.

## Pendente
Dono ver as duas telas; playtest (depois do B-002); B-002 e B-004.

## Git
Commit local autorizado pelo dono em 2026-12-02. Sem push nem publicação.
