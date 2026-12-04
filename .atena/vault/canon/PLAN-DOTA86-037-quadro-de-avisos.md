---
id: PLAN-DOTA86-037
title: Quadro de Avisos do Início · símbolo, assinatura e avisos fixados
revision: r2
status: APPROVED (2026-12-03: "todos veem o aviso do guia, do discord [...] Aviso fixado deve ficar fixado no Início e não é possível minimizá-lo, ele é fixo. as outras recomendações estão aprovadas")
approval_mode: per-plan
base: r1 (draft), SPEC-DOTA86-039, SPEC-DOTA86-041, PLAN-DOTA86-034 r2
---

# PLAN-DOTA86-037 r2

## Aprovado
- D0 A: avisos fixados no banco. D1 símbolo `marizverso-symbol.png`, sem redesenho, 28 px.
- D2 e D3 (mudou): **todos** veem o aviso do Guia e o do Discord. O público playtester saiu do escopo.
- D4 (mudou): o aviso do Discord entra **já**, na versão publicada, para os jogadores testarem. O vínculo real ainda não
  foi conferido.
- D5 não some para quem já vinculou. D6 o texto do Guia aponta o canal 🪲-bugs. D7 assinatura só no quadro. D8 por plano.
- **Fixado é fixo:** sem "Entendi", sem minimizar, fora do limite de 3, também durante o tour do Guia (inclui o
  Pacote Fundador no Início). Quem já deu "Entendi" volta a ver.
- Ordem: Fundador, depois fixados do banco do mais antigo ao mais novo.

## Escopo
`web/src/Notices.jsx`, `notices.css`, `Founder.jsx`, `web/public/marizverso/`; `api/game/models.py`, migração `0035`
(`link`, `link_label`), `notices.py`, comando `notice.py`, `test_notices.py`; `DEPLOY.md`. Spec:
[SPEC-DOTA86-050](../../specs/SPEC-DOTA86-050/spec.md).

Commit, pacote e publicação continuam pedindo autorização.

A análise e as alternativas estão na r1 abaixo (histórico; onde diferir, vale a r2).

---

## r1 (histórico)

# Quadro de Avisos

Pedido do dono: símbolo do Marizverso ao lado de "Avisos" no lugar do ícone atual; "Atenciosamente, equipe
Marizverso."; três avisos fixados (Pacote Fundador, playtesters testarem o Guia, vincular o Discord).

Papéis consultados em sequência, pelo mesmo assistente: Miyazaki (telas e uso da marca), Stanley (escopo e contrato) e
Tolkien (textos). Sem revisão independente.

## 1. Como está hoje
- `web/src/Notices.jsx`: título com `<Glyph id="alert">`; o Fundador fica fixado por código (`FounderBanner pinned`);
  depois vêm até 3 avisos não lidos, todos com "Entendi".
- `api/game/notices.py`: `pinned` só ordena. **Um aviso "fixo" some no "Entendi"** e disputa as 3 vagas.
- `Notice.audience` só tem `all` e `vip`: **não há público playtester**.
- O texto é puro (sem link nem botão).
- O Fundador só aparece para playtester, na janela, e some durante o tour do Guia.
- `https://marizverso.com/discord/dotinha` **responde no ar** (conferido hoje: 200 com a tela de vínculo; um endereço
  inexistente dá 404). O HANDOFF ainda diz que depende da conversa do site. O vínculo de ponta a ponta com Discord
  real **não foi conferido por mim**.

## 2. Recomendação
**Opção A (recomendada): "fixo" passa a ser fixo de verdade, e os dois avisos novos são registros no banco.**
O texto muda ou sai do ar com `manage.py notice`, sem publicar de novo.

| Opção | O que é | Custo | Problema |
|---|---|---|---|
| **A (recomendada)** | `pinned` sem "Entendi", público playtester, botão com link | migração `0035`, API e web | publicação com migração |
| B | os dois avisos escritos no `Notices.jsx`, como o Fundador | só web | cada mudança de texto exige pacote e publicação |
| C | só `manage.py notice add --pin`, sem código | nenhum | some no "Entendi", sem link, sem público playtester |

### 2.1 Quadro proposto
```
[símbolo] Avisos
  FIXADO  Pacote Fundador · R$ … · até …                    [Adquirir]      (como hoje)
  FIXADO  Playtesters: foquem no Guia                       [Abrir o Guia]  (só playtester)
  FIXADO  Vincule seu Discord                               [Vincular]      (todos)
  … até 3 avisos comuns não lidos, com "Entendi"
Ver todos os avisos                              Atenciosamente, equipe Marizverso.
```

Textos propostos (editáveis):
- **Playtesters: foquem no Guia** · "Playtesters, por favor, foquem em testar o Guia. Contem o que travou ou ficou
  confuso."
- **Vincule seu Discord** · "Ligue sua conta Marizverso ao Discord para ver os canais da comunidade do Dotinha86. O
  jogo não exige Discord."

### 2.2 Regras
- Ordem dos fixados: Fundador, depois os do banco por data de início. Publicar o do Discord **antes** do Guia, para
  sair Fundador, Guia, Discord (a ordem atual é do mais novo para o mais antigo).
- Fixado: sem "Entendi", fora do limite de 3; sai com `notice end` ou `--days`.
- Link aceito só em lista fechada, validada no servidor: `#/…` interno ou `https://marizverso.com/…`. Fora do site abre
  em nova aba com `rel="noopener"`. O texto continua puro.
- "Abrir o Guia" usa `#/guia`, que já abre a lateral (`web/src/main.jsx`).
- A assinatura fica uma vez no rodapé do quadro, não em cada aviso. Aparece também com o quadro sem avisos.
- Selo "Fixado" igual nos três.

### 2.3 Símbolo (origem)
- **Master:** `D:\dev\marizverso.com\public\marizverso-symbol.png` (rosto com óculos e barba), 1254×1254 RGBA,
  641405 bytes, sha256 `4e4d66cddb581fb28633a192b99d27b55b8f6486ec42e72bc0b4e977ff30b88f`. Idêntico ao da Central
  (`workspace/marizverso-2.0/repo-2.0/apps/central/public/`). É o do cabeçalho do site.
- O canon do site (`LAUNCHER-BRANDING-approved-r1`) o chama de símbolo oficial e manda **não redesenhar**; só
  redimensionar. Essa regra foi aprovada para o launcher; o uso no jogo precisa do seu sim (D1).
- Não existe cópia dele no repositório do jogo (`web/public/marizete/` é o símbolo da moeda, outra arte).
- Proposta: `web/public/marizverso/` com `symbol-1x/2x/4x.png` (28, 56, 112 px) e `MANIFEST.md` com origem e hashes,
  no mesmo padrão da Marizete. Redução LANCZOS, sem mudar cor.
- Tamanho: **28 px**. Prévia feita em fundo escuro: legível a 28 px; a 16 px (tamanho do ícone atual) não testei e o
  detalhe dos óculos tende a sumir. `alt=""` (decorativo; o título já diz "Avisos").

## 3. Arquivos afetados

| Arquivo | Mudança |
|---|---|
| `web/src/Notices.jsx` | símbolo no título; fixados sem "Entendi" e com botão de link; assinatura; "Nenhum aviso novo" só quando não houver fixado nem comum; `#/avisos` sem botão de dispensar (como hoje) |
| `web/src/notices.css` | símbolo, rodapé com assinatura, botão do fixado, 390 px |
| `web/src/Founder.jsx` | só se precisar alinhar o selo e o botão com os outros fixados |
| `web/public/marizverso/` (novo) | três PNG e `MANIFEST.md` |
| `api/game/models.py` | `AUDIENCES` ganha playtester (`"pt"`); campos `link` e `link_label` |
| `api/game/migrations/0035_*.py` (novo) | aditiva |
| `api/game/notices.py` | filtro por público playtester; `home` = fixados + até 3 não lidos; `mark_read` recusa fixado ativo; validação do link |
| `api/game/management/commands/notice.py` | `--playtest`, `--link`, `--link-label` |
| `api/game/admin.py` | só os campos novos, se a lista precisar |
| `api/game/test_notices.py` | fixado não se dispensa; público playtester; link recusado; limite de 3 só nos comuns (`test_home_has_three_pinned_first` muda) |
| `DEPLOY.md` | linha "Avisos do Início" com as opções novas |

Sem mudança: `views.py`, `urls.py`, motor, economia. Sem dependência nova.

Efeito colateral: avisos que **já estão** no ar com `--pin` deixam de ter "Entendi". Conferir com `notice list` na VPS
antes de publicar.

## 4. Lote único e aceite
SPEC-DOTA86-050 escrita após a aprovação.

1. Símbolo do Marizverso ao lado de "Avisos"; o ícone antigo sai.
2. "Atenciosamente, equipe Marizverso." no rodapé do quadro.
3. Conta playtester vê os três fixados, na ordem; conta comum vê só o do Discord (e o Fundador se o público dele for
   `all`).
4. Fixado não se dispensa; comum continua com "Entendi" e limite de 3.
5. Link fora da lista é recusado pelo comando e pelo admin.
6. Testes da API e `npm run test:*`; telas a 1440 e 390 px, alvos ≥ 40 px, teclado, contraste. O Guia continua achando
   as marcas do Início.

**Checkpoint:** parar com evidência local. Commit, pacote, publicação e os dois `notice add` na VPS pedem autorização
própria. **Volta:** a migração é aditiva; voltar a imagem não exige restaurar o banco, e os avisos novos precisam ser
encerrados antes (a versão antiga os mostraria sem botão e com público `pt` para todos).

Comandos previstos depois de publicar (na VPS, dentro do serviço `api`):
```text
python manage.py notice add "Vincule seu Discord" "Ligue sua conta Marizverso ao Discord para ver os canais da comunidade do Dotinha86. O jogo não exige Discord." --pin --link https://marizverso.com/discord/dotinha --link-label "Vincular"
python manage.py notice add "Playtesters: foquem no Guia" "Playtesters, por favor, foquem em testar o Guia. Contem o que travou ou ficou confuso." --pin --playtest --link "#/guia" --link-label "Abrir o Guia"
```

## 5. Decisões do dono

| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D0 | Caminho | **A** (banco) | B (fixo no código) |
| D1 | Usar `marizverso-symbol.png` no jogo, sem redesenho, branco | **sim** | você indica outra arte |
| D2 | Quem vê o aviso do Guia | **só playtester** | todos |
| D3 | Quem vê o aviso do Discord | **todos** | só playtester |
| D4 | O Discord já pode ser anunciado? | **só depois de você fazer um vínculo real de ponta a ponta** (runbook `RUNBOOK-JANELA-DISCORD-DOTINHA-20261203` do site, §5) | anunciar já |
| D5 | Aviso do Discord some para quem já vinculou? | **não nesta versão**: o jogo não sabe quem vinculou, exigiria pedido ao site | pedir o sinal ao site |
| D6 | Onde se diz o que reportar sobre o Guia | **no Discord** (`🪲-bugs`, para quem tem `Membro`) citado no texto | e-mail, ou não dizer |
| D7 | Assinatura também em `#/avisos` | **não**, só no quadro | nos dois |
| D8 | Aprovação | **por plano** | por lote ou por etapa |

D6, se aceita, acrescenta ao texto do Guia: "Mandem pelo canal 🪲-bugs do Discord."

**Resposta curta possível:** "recomendações aprovadas" (A, D1–D8 como marcado). A D4 deixa o `notice add` do Discord
esperando o seu teste.

## 6. Fora do escopo (visto de passagem)
- `discord/messages/regras.md` ainda diz que a liberação do `Membro` é manual e que a automática "vem depois"; com a
  página no ar, esse texto fica velho.
- `HANDOFF.md` ainda trata o vínculo como pendente da conversa do site.

## 7. Não conferido
Banco da VPS (avisos já publicados), vínculo real do Discord, o quadro renderizado no navegador, e se o
`marizverso-symbol.png` tem ressalva de uso fora do site e do launcher.
