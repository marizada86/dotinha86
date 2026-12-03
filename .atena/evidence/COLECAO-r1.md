# B-010c · Coleção em dois modos (SPEC-DOTA86-039, 2026-12-03)

Feito e conferido pelo mesmo assistente (não é revisão independente). Sem commit.

## Entregue
Interruptor Colecionador × Combate (lembrado no aparelho). Colecionador abre nas Coleções, agora com miniaturas; o
álbum vira "Todas as cartas". Combate: `GET /api/collection/combat` (`api/game/combat.py`), só o que se tem, por
posição, com poder por fase calculado por `slot_power` (Equilibrada, sem carta de time), e "Usar no deck".

## Verificado
- API 398 OK (1 pulado), 4 testes novos (números e ordem batem com o motor); 12 `npm run test:*` OK
  (`test:collection` é novo).
- 1440 px: os dois modos; "Usar no deck" troca o pro-player no rascunho sem salvar, e não se repete depois; o tutorial
  "Conhecer suas cartas" acha as marcas (passos 2 a 6 vistos) mesmo com "Combate" guardado.
- 390 px: modo Combate sem rolagem lateral, botões de 40 px; escolha lembrada após recarregar.

## Escolhas que a spec não detalhava
- Herói = melhor poder com um pro-player seu da posição; pro = com um herói seu; item = quanto soma ao melhor par
  (completo só no late). Times sem número. Pro só aparece na posição dele.
- No tutorial a Coleção abre no álbum, não nas Coleções.

## Defeitos achados e corrigidos na própria sessão
Miniaturas esticadas; "Usar no deck" não aplicava (carga dupla do React) e o endereço antigo voltava ao cancelar a saída.

## Não verificado
O ajuste final da largura da miniatura a 390 px (nome encostava nela); coleções e álbum a 390 px; teclado, leitor de
tela, desmontar e travar depois da mudança; conta com muitas cartas (tempo da rota).

Depois (antes do pacote): a 390 px a miniatura não encosta mais no nome (14 px de folga); Coleções e "Todas as cartas"
sem rolagem lateral.
