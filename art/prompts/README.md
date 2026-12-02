# Prompts de imagem do Dota86 (PLAN-DOTA86-018)

Fonte de verdade da arte própria gerada. Cada peça tem um arquivo `<ID>.md` com o prompt, a referência usada,
a versão do estilo e a imagem escolhida. As imagens brutas ficam em `art/raw/<ID>/` (fora do git); a escolhida,
tratada, vai para `web/public/art/own/` com o `MANIFEST.md`.

## Como montar um prompt

Prompt final = **[ESTILO]** + **[SUJEITO]** + **[SAÍDA]** + **[NEGATIVO]**, nessa ordem, em inglês.
Os blocos fixos estão em [`_estilo.md`](_estilo.md). Se o gerador tiver campo próprio de "negative prompt",
o [NEGATIVO] vai lá (sem o prefixo "no"); se não tiver, vai no fim do texto, como está.

Depois da âncora aprovada (BAU-BASE-fechado), **toda** geração usa a imagem escolhida como referência de estilo.

## Regras (bíblia VISUAL-DOTA86-001)

- Nada de texto, número, logo ou figura na imagem: o "86" e qualquer palavra são SVG/CSS por cima (§3, §9).
- Nada de Dota, Valve, heróis, jogos ou artistas no prompt (§1.2).
- Sem brilho colorido: a cor de raridade vem do token no CSS (§2.4). Efeitos são brancos sobre preto.
- Cantos chanfrados, pedra, ferro, ouro só em detalhe (§4).
- Mudou o [ESTILO]? Sobe a versão (v1 → v2) e anota em cada peça qual versão usou.

## Registro de uma geração

No arquivo da peça, em "Gerações": data, gerador, versão do estilo, referência usada, arquivos em `art/raw/`,
e qual foi escolhida (ou por que nenhuma serviu).

## Peças

| Id | Etapa | Estado |
|---|---|---|
| [BAU-BASE-fechado](BAU-BASE-fechado.md) | IMG0 (âncora) | prompt pronto, aguardando geração |
