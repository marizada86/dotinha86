---
id: PLAN-MZ-PENDENCIAS-20261203
revision: r1
status: APROVADO POR LOTE (B-001 liberado e feito; ver evidence/MZ-PENDENCIAS-B001.md)
date: 2026-12-03
approval: { mode: per-batch, approved: [B-001], by: usuário, at: 2026-12-03 }
base: SPEC-DOTA86-046/marizverso.md e pendências registradas do site (D:/dev/marizverso.com/.atena)
roles: Atena (coordenação). Nenhum outro papel consultado.
---
# Plano: passagem do Dotinha86 e pendências do Marizverso

## 1. Recomendação

Primeiro proteger o código da Central. Depois publicar o que já está pronto (Roleta e Discord), fechar a compra real
com Marizetes e só então construir coisa nova. Pix fica desligado e o painel do Fundador fica para depois.

## 2. Situação conferida em 2026-12-03, ~20h10

Fontes: código local, evidências dos dois repositórios e consultas GET públicas sem credencial.

| Item | Situação | Como sei |
|---|---|---|
| Código da Central em produção | `marizverso-2.0`, `release/rc6e`, `release/rc6f`, `feat/discord-dotinha` e `feat/deposito-pix` **sem upstream**; `464f2b07` não está em `origin/main`; `workspace/` (kit e pacotes) fora do git | git; `origin` é privado, último push em 29/09 |
| Preços Dotinha+ 5/15/30, mesmos IDs | **Feito** | `dota86-wallet-lab.mjs`; evidência da janela de 02/12 |
| Nome Dotinha+ na Central | Não há "Dota86+" em texto público. O histórico da carteira mostra `purchase`/`refund`, sem o nome do produto (corrigido em 03/12; a versão anterior citava `dota86-purchase:<id>`) | leitura da `rc6f-clean` |
| Carteira do Dota86 | **Ligada** nos dois lados desde 02/12; pacotes de 3 e 6 meses desligados; compra real nunca feita | evidência; snapshot responde 401 |
| Melhorias por Marizetes | Não existe produto no jogo nem na Central | `MARIZETE_PRODUCTS` e `PRICES` só têm o VIP |
| Dotinha+ ganho na Roleta | Compra soma ao que restar; a Central não mostra validade | `wallet.py:270`, `wheel.py:147` |
| Roleta | Commit `9aa54dd`, não publicada (`/api/wheel` 404). O kit do site **não** passa `DOTA86_WHEEL_ON`. Outra conversa está preparando nota de patch e pacote | GET; `compose.yaml` do kit; conversa em andamento |
| Discord | Pacote `rc6f` pronto; página **404** em produção | GET; EVID rc6f |
| Fundador | Rota de avisos **desligada** (503, sem token). A oferta é só para playtester, que não recebe o pacote | GET; HANDOFF do jogo |
| Métricas | Rota **desligada** (503). Painel e coletor estão no **site antigo**, sem commit; a Central não tem nenhum dos dois | GET; `lib/metrics` na raiz; busca na `rc6f` |
| Pix | Pronto e desligado, não publicado | GET 404; SPEC-DEPOSITO-PIX |
| MMR | Esperava 5 defesas ativas (última contagem registrada: 2) | CONCLUSAO-r3 |

Não conferido: VPS por dentro, valor atual dos arquivos de ambiente, primeira renovação semanal (prevista para hoje
00h de Brasília) e estado da Ruth depois de 01/12.

## 3. Lotes

| Lote | Entrega | Quem | Aceite |
|---|---|---|---|
| **B-001 Cópia de segurança** | Push das cinco branches para o `origin` privado, sem merge. Antes, varredura de segredos no que vai subir. Cópia do `workspace/*/B-D*` fora desta máquina, sem arquivos de segredo | eu, com aprovação do push | hashes remotos iguais aos locais |
| **B-002 Roleta no ar** | Kit: `DOTA86_WHEEL_ON: ${DOTA86_WHEEL_ON:-0}` na `api`, `SHA256SUMS` novo, conferindo as duas cópias do kit na VPS. Dono põe `=1` no `.env` e publica o pacote da outra conversa | eu (kit); dono (VPS) | página no grupo Loja e um giro |
| **B-003 Discord** | Janela `rc6f` pelo roteiro; teste das regras não aceitas e aceitas, desvincular e voltar; bot com `Manage Roles` no lugar de Administrator; link em `discord/messages/regras.md` | dono; eu (link e evidência) | `Membro` entra e sai como descrito |
| **B-004 Compra real** | Conta comum: saldo 100 da renovação, compra de 1 mês, validade, estorno antes da entrega se der, recarregar após 15 min. Se passar, ligar 3 e 6 meses | dono; eu leio os logs | uma compra entregue uma única vez |
| **B-005 Central `rc6g`** | A partir da `rc6f`: histórico mostra "Dotinha+ · 30/90/180 dias" e "Estorno Dotinha+"; texto da carteira cita o Dotinha+. Sem migração | eu; dono (janela) | verificadores e leitura da tela |
| **B-006 Métricas** | a) Token e coleta diária simples na VPS, guardando o JSON. b) Depois, portar o painel para a Central, já com `mmr_buckets` | eu; dono (token e janela) | a) um arquivo por dia; b) painel mostra o Dota86 |
| **B-007 Pendências antigas** | Ver §4 | misto | item a item |

Ordem: B-001, B-002, B-003, B-004, B-005, B-006. O B-007 tem datas próprias. B-002 e B-003 não vão na mesma janela.

**Urgência do B-002:** publicar o pacote antes do kit anuncia na nota de patch uma Roleta que não aparece.

**B-006a:** as séries podem ser consultadas depois, mas o retrato diário (coleção, ranking, assinantes) só congela se
alguém consultar até 36 h depois da meia-noite. Cada dia sem coleta se perde.

### Adiado, com motivo
- **Painel de avisos do Fundador:** hoje a fila só teria contas que não devem ser liberadas. Fazer antes de abrir a
  oferta (`AUDIENCE=all`). O compose já lê `api.env`, então ligar o token não exige mudar o kit.
- **Melhorias por Marizetes:** manter só Fragmentos. Criar produto exige spec, preço e contrato novo.
- **Pix:** manter desligado até encerrar a renovação semanal e responder Q1–Q9. Quando voltar, rebasear sobre a
  release mais nova (conflitos esperados em `site.mjs`, `account-lab.mjs`, `runtime-config.mjs`) e deixar a F3.1 de
  fora. Rever: doação sem teto; R$ 35 dá 35 por doação e 50 no pacote.
- **Faixas do MMR:** decidir junto do B-006b; o jogo não liga o MMR antes disso.

## 4. Pendências antigas (B-007)

| Quando | Item |
|---|---|
| já | Confirmar que a cópia do `dota86-wallet.json` saiu da pasta Downloads |
| já | Responder o pedido de exclusão de conta (5 perguntas): hoje é manual, por e-mail |
| já | Ruth: aceite do M3 no QA, depois produção em dois estágios e o aviso semanal (L2) |
| a partir de 07/12 | Retirar o site antigo e `ruth-fichas-api`; limpezas F.2, F.4, F.5. **Antes**, decidir o que salvar do painel e das centenas de mudanças sem commit na raiz |
| até 31/12 | Apagar `pre-2.0-*` e `ruth-pre-limpeza-2.0-*`, como a privacidade promete |
| antes de 02/01/2027 | Decidir o fim ou a extensão do Fundador |
| janela própria | VPS: reinício pendente e disco em 78% (medidos em 01/12) |
| quando liberar o arquivo | Mover Nottcard e vault Nottgard para a pasta-mãe |
| antes de abrir ao público | Revisão jurídica: Fundador, Roleta e Dotinha+ grátis, Discord, nomes, fotos e logos |

Fora deste plano: playtest M1.4 e MMR (já no PLAN-DOTA86-036) e os itens do Launcher e de conteúdo da triagem de 01/12.

## 5. Decisões do dono (com o padrão que recomendo)

| ID | Decisão | Padrão | Trava |
|---|---|---|---|
| D1 | Backup por push no `origin` privado ou por `git bundle` em outro disco | push | B-001 |
| D2 | Nível de aprovação | por lote | tudo |
| D3 | Ligar 3 e 6 meses depois da compra de 1 mês | sim | B-004 |
| D4 | Métricas: coleta simples antes do painel | sim | B-006 |
| D5 | Fundador sem painel enquanto a oferta for só de playtester | sim | nada |

Nenhum lote autoriza sozinho publicação, VPS ou merge: cada janela tem seu próprio sim.

## 6. Cuidados
- Outras conversas estão usando as mesmas árvores. Este arquivo está sem commit.
- Todo pacote novo da Central parte da `rc6f` depois da janela do Discord, senão apaga a página.
- Trabalho de site vai em `apps/central`, nunca na raiz do `marizverso.com`.
