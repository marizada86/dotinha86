# Roleta — B-001 motor (SPEC-DOTA86-047 r2), 2026-12-03

**Feito:** `engine/dota86/wheel.py` e `tests/test_wheel.py` (arquivos novos; nenhum arquivo existente foi alterado).
Sem commit. Nada disso aparece no jogo ainda: não há API nem página.

**Conferido:** `PYTHONPATH=engine python -B -m pytest tests -q` — 217 passaram (205 antes, 12 da Roleta; inclui um prêmio de pacote por tema, SPEC r3). Cobre soma das
chances, troca da fatia do Dotinha+, teto de 90 dias, janelas 00h/08h/16h, acúmulo até 10, pool estável na semana,
item sempre Rara e o conteúdo de cada prêmio.

**Não conferido:** efeito na economia (D7: medir antes de ligar, quando o dono mandar). O pool automático muda se o
catálogo mudar no meio da semana; a troca manual pelo admin é do B-002.

**Próximo:** B-002 (API, migração 0034, interruptor), depois do commit das mudanças pendentes da outra conversa.
