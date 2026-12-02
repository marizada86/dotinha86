---
id: PLAN-DOTA86-029
title: Símbolos oficiais das patentes do Dota 2 na Ranked
status: APROVADO r1 (dono, 2026-12-02: "Aprovo por plano"; Q1–Q5 como recomendado)
date: 2026-12-02
base: PLAN-DOTA86-009 (arte com chave), PLAN-DOTA86-015 (arte de times e pros), VISUAL-DOTA86-001 §1.2, SPEC-DOTA86-019 (MMR)
---

# 1. Pedido
"Pegar os símbolos oficiais das patentes do Dota para colocar no site" (dono, 2026-12-02).

# 2. Diagnóstico
- **Site hoje:** a Ranked mostra um ícone genérico de coroa e o nome da patente (`web/src/pages/PvpPage.jsx`); a tabela
  do ranking mostra só o nome. As 8 patentes já têm os nomes do Dota (Arauto a Imortal).
- **Estrelas:** ainda não chegam ao site. A API usa o Elo provisório (`strength.RANKS`); as estrelas existem no motor
  (`strength.medal`) e só entram com a M5.2 e a M5.3.
- **Originais disponíveis:** o Dota 2 instalado nesta máquina (`D:\SteamLibrary\steamapps\common\dota 2 beta`) tem, em
  `game/dota/pak01_dir.vpk`, `panorama/images/rank_tier_icons/`: `rank0` a `rank8`, as variações de Imortal `rank8a/b/c`
  e as estrelas `pip1` a `pip7`. Conferido pelo índice e pelo cabeçalho de `rank0`, `rank1`, `rank8` e `pip3`:
  256×256, formato 28 (BGRA sem compressão, pela numeração do Source 2 usada pelo Source 2 Viewer), um nível. Nada foi extraído.
- **Mecanismo pronto:** `DOTA86_ART=official` + `web/public/art/official/` (fora do git) + `art_manifest.json` +
  pacote de arte do `tools/package_prod.py`.

# 3. Recomendação
Extrair da instalação local, com um script nosso (`tools/rank_art.py`, só biblioteca padrão), e servir pelo mesmo
caminho da arte oficial.

| Fonte | Avaliação |
|---|---|
| **a. Instalação local do Dota 2 (recomendada)** | arquivo original da Valve, 256 px, sem baixar nada, sem dependência; depende de ter o jogo instalado |
| b. Repositório `odota/web` (OpenDota) | 21 PNG prontos (`rank_icon_*`, `rank_star_*`), 10 a 133 KB; a licença MIT é do código e não cita a arte da Valve; cópia de terceiro, com nomes de um esquema antigo (7 estrelas). Plano B |
| c. Liquipedia | recusou o acesso automático (HTTP 403) na pesquisa; descartada |
| d. Extrair à mão no Source 2 Viewer | funciona, mas pede ferramenta nova e trabalho manual a cada atualização |
| e. Medalhas próprias (desenho nosso) | sem risco de IP, mas não atende o pedido de símbolo oficial |

## 3.1 O que entra
- `rank0` (sem patente / calibrando), `rank1` a `rank8` (Arauto a Imortal) e `pip1` a `pip5` (estrelas, por cima da medalha).
- Ficam fora: `rank8a/b/c` (variações de leaderboard), `pip6`, `pip7`, `mini/` e `handicap/`.
- Saída: `web/public/art/official/ranks/*.png`. `tools/art_fetch.py` passa a listar `ranks` no manifesto (ele regrava o
  arquivo inteiro; sem isso a lista se perderia).

## 3.2 Contrato do asset
| Item | Valor |
|---|---|
| Uso | cartão "Sua patente" (96 px) e linha do ranking (32 px) |
| Formato | PNG 256×256 com transparência, sem recolorir nem redesenhar |
| Composição | medalha + estrelas empilhadas no mesmo quadro |
| Acessibilidade | o nome da patente continua em texto (bíblia: nada só por imagem) |
| Sem a chave ou sem o arquivo | ícone de coroa + nome, como hoje |
| Entidade e cena | N/A: ícone de interface |

## 3.3 No site
- Componente `RankMedal(nome, estrelas opcional)`, usado em `PvpPage.jsx` (cartão e tabela). Com a API atual, sem estrelas.
- A M5.3 reaproveita o componente e passa as estrelas; `Replay.jsx` e o menu ficam para ela.
- Rodapé com a chave ligada: acrescentar as medalhas ao aviso "© Valve Corporation".

# 4. Etapas
| Etapa | Entrega | Verificação |
|---|---|---|
| S-001 | `tools/rank_art.py` e os 14 PNG | assinatura e tamanho; as 14 imagens conferidas a olho (cores, bordas da transparência, encaixe das estrelas); teste do leitor com um VPK sintético |
| S-002 | manifesto, `art.js`, `RankMedal`, Ranked, rodapé e bíblia r10 | `npm run test:*`; navegador em 1440 e 390 px, chave ligada e desligada; evidência `RANK-r1` |
| S-003 | pacote de arte com `ranks/` | conferir que o tar de arte leva os arquivos e o tar de código não leva |

Publicar no dota86-dev é aprovação separada.

## Aceite
8 patentes e "sem patente" com a medalha certa; chave desligada sem nenhuma imagem da Valve; nenhum arquivo da Valve no
git; nenhuma dependência nova; nome legível em texto; regra de quem sobe de patente inalterada.

# 5. Riscos e limites
- **Direitos:** as medalhas são arte da Valve. A política de vídeo da Steam cobre só vídeos e recusa distribuir assets
  separados; nada lido autoriza o uso em site. Mesmo enquadramento já aceito para heróis e itens: só em testes, fora do
  git, e sai antes de lançamento aberto até a revisão de IP. Não foi pesquisada uma política de fan site da Valve.
- **Árvore suja:** há trabalho sem commit de outras frentes. Nenhum arquivo deste plano está entre os modificados hoje.
- **Conflito futuro:** o B-001 do PLAN-DOTA86-026 e a M5.3 também mexem em `PvpPage.jsx`; fazer um de cada vez.
- **Atualização do jogo:** se a Valve trocar o formato, o script falha com mensagem e as PNG já extraídas continuam.

# 6. Decisões do dono
| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| Q1 | De onde vêm os símbolos? | **Instalação local do Dota 2** | OpenDota |
| Q2 | Quando entram? | **Agora, sem estrelas; estrelas na M5.3** | tudo junto na M5.3 |
| Q3 | Mesma regra da arte oficial (chave, fora do git, só em testes)? | **Sim** | sempre ligadas (não recomendo) |
| Q4 | Variações de Imortal por posição? | **Não por enquanto** | usar `rank8a/b/c` por posição |
| Q5 | Nível de aprovação | **Por plano** (escopo pequeno) | por lote; por etapa |

# 7. Fontes consultadas
- Índice e cabeçalhos do `pak01_dir.vpk` local (leitura).
- <https://api.github.com/repos/odota/web/contents/public/assets/images/dota2/rank_icons>
- <https://api.github.com/repos/odota/web/license>
- <https://store.steampowered.com/video_policy>
