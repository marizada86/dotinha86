# Lista de bloqueio de nicks (2026-12-03)

Aprovada pelo dono ("Sim, aplique"); aplicada em `api/game/nick.py`. Feito e conferido pelo mesmo assistente.

- Trechos bloqueados em qualquer parte; termos curtos só como nick inteiro; lê números como letras e reduz repetições.
- API 401 OK (1 pulado), com 3 testes novos (disfarces, nomes inocentes, nomes do catálogo).
- Não coberto: outras línguas; nicks já registrados não são revalidados nem foram conferidos no dota86-dev.
- No ar só no próximo pacote.
