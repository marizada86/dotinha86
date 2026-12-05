# Carreira — manifesto inicial B-003

Data: 2026-12-04. Estado: **DRAFT de evidência operacional**. B-003 aprovado pelo usuário com quatro fases de Pro Net e dez desafios por fase. Sem calibração.

## Estrutura preparada

- `data/seed/career_manifest.json` define as quatro fases e dez adversários por fase (40 desafios): aleatório sem itens; aleatório com itens; heróis nas funções certas; pros nas posições certas.
- Pro Net não usa carta de time; a quarta fase seleciona pros de organizações diferentes, nas posições registradas.
- Circuito Amador e adversários regionais usam carta de time.
- Seis trilhas estão no manifesto com eventos e equipes sustentados por snapshots já povoados: WEU 3, EEU 3, CN 3, SEA 1, SA 11, NA 1 (22 equipes).
- As trilhas estão ordenadas e prontas para progresso isolado. O recorte permanece os 35 times recomendados; a cobertura de SEA/NA é curta.
- B-003 usa estado separado do cursor linear antigo. A migration 0042 marca contas anteriores com Pro Net dispensado e trilhas abertas com progresso regional zero; `ensure_player` inicia contas novas no estágio 1 e tem fallback idempotente para estado ausente.

## Validação estrutural

`tools/validate_career_manifest.py` passou: quatro fases com 10 desafios, soma 40, seis IDs regionais únicos, 22/22 equipes existentes e snapshots com posições 1–5 completas e IDs de pro válidos. Após a implementação, também montou e validou 40 lineups Pro Net, 22 regionais e os cinco bots Amadores com carta de time (67 no total). `python -m py_compile` passou nos módulos Python alterados.

O check do Django não pôde ser executado: Django não está instalado neste ambiente. Nenhuma dependência foi instalada; a suíte de testes e calibração não foram executadas.

## Fontes e limites

- Snapshots e posições: [CARREIRA-B001-TIMES-TABELA.md](CARREIRA-B001-TIMES-TABELA.md) e [CARREIRA-B002-POPULACAO.md](CARREIRA-B002-POPULACAO.md).
- Times convidados por sub-região WEU/EEU conforme cobertura de 2026: [GosuGamers — convites e vagas regionais](https://www.gosugamers.net/dota2/news/78497-the-international-2026-direct-invites-regional-qualifier-slots-and-schedule-announced); convite oficial ao TI: [Valve no Steam](https://store.steampowered.com/news/posts/?appgroupname=Valve&appids=570&feed=steam_community_announcements).
- A qualificatória europeia de 2026 foi unificada; Spirit, PARIVISION, Nigma e L1 ficaram fora das listas WEU/EEU deste manifesto por não terem atribuição de sub-região sustentada no inventário aprovado. Não foram descartados do catálogo; permanecem disponíveis para Pro Net e uma futura expansão fundamentada.
- As 22 equipes listadas são as equipes com evento/roster rastreável já aproveitado nas trilhas; isto não transforma o conjunto de 35 cartas em calendário anual completo.
- Rankings de poder, win rate, raridade, prêmios e diferenças de dificuldade continuam sem calibração.
