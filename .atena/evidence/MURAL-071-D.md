# MURAL-071-D · Lote D (fechamento) · 2026-12-07

Plano: `vault/drafts/PLAN-DOTA86-071-mural-da-comunidade-r1.md` (aprovação: "Libero o Lote D"). Sem commit nem
publicação.

## Entregue
- Manual: seção "Mural da comunidade", só com o Mural ligado; os limites vêm de `posts.py`.
- Nota de patch `2026-12-07.6`, só com o Mural ligado. **O texto precisa do aceite do dono.**
- Regras do Mural no formulário e no Manual. `DEPLOY.md` com `DOTA86_POSTS_ON`, `0058` e `0059`.

## Verificado (`HEAD 3191fc4` + Mural, árvore de trabalho)
- API: `makemigrations --check` sem mudanças; 694 testes, OK, 1 pulado.
- Motor: 268 testes, OK. Web: os 21 `npm run test:*` e o build (o `test:manual` precisou aprender os números novos).
- Tela (`:5193`): seção do Manual com os números preenchidos e a nota de patch no Início.

## Playtest do dono
**Aceito em 2026-12-07** ("tudo certo"), em resposta ao roteiro abaixo e à nota de patch. Sem observações nem relato
passo a passo.

## Roteiro de playtest
Build: `HEAD 3191fc4` + Mural, cópia em `.atena/generated/mural-071-build`, site `http://127.0.0.1:5193`, banco próprio.
Contas pelo login de desenvolvimento: `qa-mural-adm` (modera), `qa-mural-cris` (sem envios), `qa-mural-bia` e
`qa-mural-ana`. A `ana` já gastou os 2 envios do dia.

Objetivo: ver se publicar, curtir e moderar fazem sentido e se a moderação cabe na sua rotina.

1. `cris`: publique uma dica com uma foto ou captura sua (de preferência uma foto de celular, em pé).
2. `adm`, Painel → Mural: aprove essa, responda e marque uma situação.
3. `cris`: publique uma segunda; `adm`: recuse com motivo; `cris`: veja o motivo em "Meus posts".
4. `ana`, `bia` e `adm`: denunciem o primeiro post da `cris`; na terceira ele sai do ar. `adm`: devolva ou remova.
5. `adm`: suspenda a `cris`, confira que ela não publica, e libere.
6. Curta posts com contas diferentes e confira a ordem em "Em alta".

Observar: se "Em alta" como padrão funciona; se a espera pela aprovação fica clara; se 2 envios por dia é suficiente;
se a imagem fica legível; quanto trabalho a fila dá.
Retorno esperado: aceito ou o que mudar.

## Limites
- Só pelos testes, não vistos em tela: recusar, remover até o fim, suspender, retenção por denúncias, "Carregar mais".
- Não testados: foto real de celular, nginx de produção, compose da VPS.
- Sem análise jurídica para abrir ao público (§6 do plano).
