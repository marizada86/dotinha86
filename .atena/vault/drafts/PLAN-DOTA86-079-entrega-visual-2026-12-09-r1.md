# PLAN-DOTA86-079 · Integrar a entrega visual de 2026-12-09 (r1, DRAFT)

Papéis consultados: 🦉 Atena (integração de entrega, ADD), 🔥 Prometeus (assets), 🧑‍💻 Indiano (código e patch).
Execução sequencial pelo mesmo assistente; não é revisão independente.

Origem: `C:\Users\gui-m\Downloads\Dotinha86-entrega-visual-2026-12-09.zip` (72 MB, 610 arquivos), extraído para
conferência fora do projeto. Nada foi aplicado na árvore.

## 1. O que veio no zip

Dois lotes, cada um feito sobre uma base antiga da `main`, entregues como patch + cópia dos arquivos (`fontes/`):

| Lote | Base | Atraso até o HEAD `d9791ae` | Código real | Imagens novas para o jogo | PNG mestres |
| --- | --- | --- | --- | --- | --- |
| 01 · Identidade inicial (Carreira, Decks, Coleção, Forja, Histórico, Loja, foco) | `59c1405` (2026-12-03) | 64 commits | 26 arquivos, +585 −131 | 11 WebP: `own/carreira/` (6) e `own/colecao/` (5) | 7, 13 MB |
| 02 · Main (baús temáticos, Roleta, mapa da Carreira, Loja/Elenco/Trocas) | `d82dcac` (2026-12-08) | 19 commits | 20 arquivos, +980 −107 | 36 WebP: `own/baus-tematicos/` (10), `baus-tematicos-r2/` (10), `lote-main/` (8), `lote-loja-elenco-trocas/` (6), `abertura/` (2) | 19, 38 MB |

Também vieram: prompts em `art/prompts/` (13 novos), evidências do outro projeto (`.atena/evidence/`, com capturas),
`.atena/methodology` 0.5.0 e 0.6.0, `AGENTS.md` apontando para a 0.7.0 e `VERIFICACAO.json`.

## 2. O que a conferência mostrou

- **Os dois patches aplicam limpos na própria base** (testado em worktree temporária) e **nenhum aplica no HEAD**.
- **Os patches reescrevem arquivos inteiros** (ex.: `Shop.jsx` 432/432 linhas): a geração trocou CRLF por LF. A mudança
  real é pequena (números da tabela, medidos com `--ignore-cr-at-eol`). Aplicar o patch como está apagaria a terminação
  de linha do repositório e esconderia o diff de verdade.
- **Aplicação em 3 vias no HEAD:** lote 02 conflita em 6 arquivos (`Shop.jsx`, `Challenge.jsx`, `PvpPage.jsx`,
  `BattlePlayer.jsx`, `MatchOutcome.jsx`, `ui.jsx`); lote 01 conflita em 24 dos 26, porque a Loja (PLAN-074 C),
  Carreira, Início, Decks e Coleção mudaram muito depois de 03/12.
- **Imagens:** os WebP novos não colidem com nada; os 36 que se repetem entre os lotes são o conjunto já presente.
  `tools/art_own_manifest.py` é idêntico ao do repositório; o check atual passa (36 WebP, 1051 KB).
- **PNG mestres** (51 MB) caem em `art/raw/`, que o `.gitignore` exclui de propósito (PLAN-018 §7).
- A árvore tem trabalho alheio não commitado (`battle.css`, `BattleMap.jsx`, `mapGeometry.js`, PLAN-076), e o lote 01
  mexe em `battle.css`.
- Já existe `art/Dotinha86-entrega-visual/` não rastreada: só documentos e a metodologia 0.5.0 de uma entrega anterior
  (sem imagens nem patches).
- A verificação do autor foi com API simulada; faltam API real, jogadores e leitor de tela (dito no próprio README).

## 3. Decisões (recomendação marcada ✅)

**D1 · Como trazer o código**
- ✅ A) Portar à mão, por tela, numa branch própria (`visual-077`), usando o diff real de cada lote (sem CR) como
  referência e o HEAD como base. Preserva a terminação de linha e o trabalho de 03/12 a 09/12.
- B) `git apply -3` com conversão de linha e resolver conflitos. Mais rápido no lote 02, inviável no 01.
- C) Trazer só as imagens agora e deixar o código para depois.

**D2 · Ordem dos lotes**
- ✅ A) Lote 02 primeiro (base recente, 6 conflitos, peças já aprovadas no outro projeto); depois o 01, tela por tela.
- B) Lote 01 primeiro, por ordem cronológica.

**D3 · O que entra no repositório**
- ✅ A) Só os WebP em `web/public/art/own/`, `art_own.json`, `MANIFEST.md` regenerado e os prompts em `art/prompts/`.
  PNG mestres ficam em `art/raw/` (local, ignorado); evidências do outro projeto viram **um** registro nosso
  (`evidence/VISUAL-079-*.md`) com link para o zip, sem copiar a metodologia, o `AGENTS.md` nem as capturas.
- B) Copiar também as evidências e capturas do autor para `.atena/evidence/`.

**D4 · Lote 01 contra telas que mudaram depois**
- ✅ A) Onde a tela foi refeita depois (Loja em fileiras, Carreira, Início), aproveitar as imagens e as regras de
  acessibilidade (retorno de foco, atalhos) e descartar o leiaute antigo; listar o que ficou de fora para o autor.
- B) Forçar o leiaute do lote 01 por cima das telas novas.

**D5 · Interruptor**
- ✅ A) Sem interruptor: é só visual e não muda regra. Mapa da Carreira e Roleta nova entram direto na branch.
- B) Atrás de uma chave `VISUAL_079`, como o COMBAT_V2.

**D6 · Pasta não rastreada `art/Dotinha86-entrega-visual/`**
- ✅ A) Substituir pela referência ao zip no registro de evidência e apagar a pasta antiga (pede sua confirmação, pois
  é exclusão).
- B) Mantê-la como está.

## 4. Lotes (cada um com aprovação própria)

**A · Preparação (sem tocar em `web/`)**
1. Branch `visual-077` numa worktree a partir do HEAD, para não misturar com o trabalho do PLAN-076 na árvore.
2. Copiar os 11 + 36 WebP para `web/public/art/own/` e os 13 prompts para `art/prompts/`; PNG mestres para `art/raw/`.
3. Juntar os dois `art_own.json` (lote 02 + entradas `carreira`/`colecao` do 01) e rodar
   `python -B tools/art_own_manifest.py` e `--check`.
Pronto quando: check passa, orçamento informado (≈1,5 MB em WebP), nenhuma tela mudou.

**B · Lote 02 portado** (Roleta e baús temáticos, mapa da Carreira/`RegionPicker`, ChestOpening, Loja/Elenco/Trocas)
- Arquivos novos sem conflito entram direto: `career-world-map.svg`, `region-picker.css`, `wheel.css`, `own-art.css`.
- Os 6 conflitantes são portados à mão sobre o HEAD (Shop.jsx com cuidado redobrado: PLAN-074 C).
Pronto quando: `npm run build` e as `test:*` do web passam; roteiro do README do autor reproduzido com a API real local
(girar 1 e todas, movimento reduzido, mapa no celular e desktop, Loja em fileiras intacta).

**C · Lote 01 portado, por tela** (Decks, Coleção, Forja, Histórico, Carreira, Início, Loja, Perfil, batalha)
- Uma tela por vez, aplicando D4; `battle.css` só depois que o PLAN-076 for commitado ou com a sua decisão.
Pronto quando: build e testes passam; foco volta ao fechar a abertura; lista do que foi descartado.

**D · Conferência e registro**
- Capturas desktop/celular em `evidence/VISUAL-079-*.md`, nota de patch proposta (sem publicar), playtest do dono.
Pronto quando: o dono aceita no playtest. Commit, merge e publicação seguem `add.yaml` (autorização a cada vez).

## 5. Riscos

- Portar à mão pode perder detalhe visual: mitigado comparando com as capturas do autor em cada tela.
- Imagens geradas por IA ("ImageGen integrado") somam ao ponto jurídico já aberto antes do lançamento aberto.
- Nenhuma dependência nova é necessária (verificado no diff: só arquivos de `web/src` e `web/public`).

## 6. Pedido de aprovação

Recomendado: **D1-A, D2-A, D3-A, D4-A, D5-A, D6-A e liberar o Lote A.** Os Lotes B a D pedem aprovação depois do A.

## 7. Registro

- 2026-12-09: o dono aprovou D1 a D6 (opção A) e liberou o Lote A ("Aprovo e libero o A").
- 2026-12-09: Lote A feito na branch `visual-077`, sem commit ([VISUAL-079-A](../../evidence/VISUAL-079-A.md), na
  worktree). D6 adiado: a pasta antiga guarda `HISTORICO.md` e `METODOLOGIA.md` que o zip cita e não traz.
- 2026-12-09: o dono liberou o Lote B ("Libero o B"). Feito na mesma branch, sem commit
  ([VISUAL-079-B](../../evidence/VISUAL-079-B.md), na worktree): 1 conflito (Shop.jsx) resolvido mantendo a Loja em
  fileiras; build, 23 testes e conferência em tela com API real local.
- 2026-12-09: o dono liberou o Lote C ("Libero o C"). Feito na mesma branch, sem commit
  ([VISUAL-079-C](../../evidence/VISUAL-079-C.md), na worktree): arte e acessibilidade nas telas atuais; batalha e
  leiautes antigos ficaram de fora (lista na evidência).
- 2026-12-09: o dono liberou o Lote D ("Libero o D"). Conferência no celular (1 ajuste de recuo no Início), nota de
  patch proposta (`NOTA-PATCH-079-visual-r1.md`) e roteiro do playtest ([VISUAL-079-D](../../evidence/VISUAL-079-D.md),
  na worktree). Falta o playtest do dono.
- 2026-12-09: **playtest aceito pelo dono ("Aceito")**. Lotes A a D concluídos na branch `visual-077`, sem commit.
  Falta, com autorização própria: commit, merge na `main` e publicação (com a nota de patch).
- 2026-12-09: commit local `023e369` na branch, autorizado pelo dono. Renumerado de 077 para **079** a pedido do dono,
  porque outra conversa já usava PLAN-DOTA86-077 (farm por herói) e a 078 também estava tomada. A branch, a worktree,
  o Docker `visual077` e as contas de teste mantêm o nome antigo; a mensagem do commit `023e369` cita PLAN-077.
