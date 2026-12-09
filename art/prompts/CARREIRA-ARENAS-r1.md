# Ilustrações do Modo Carreira

**Geração.** ImageGen integrado, 5 de dezembro de 2026, dois candidatos originais gerados a partir de brief textual. A estética vem da bíblia de pedra e ouro do projeto. As cenas são ambientais e ficam em revisão local. Os masters preservados em `art/raw/identidade-visual-r1/` são PNG opacos de 1672 × 941.

| Candidato | Master | SHA-256 |
| --- | --- | --- |
| Arena ao entardecer | `arena-ao-entardecer-master.png` | `d34045855baab74010a3e4eeee75184cbdb2dd979fbf71c364a492350357259` |
| Portão da arena | `portao-da-arena-master.png` | `1663a135f493b7f070203cc4361ba5a2cc9e851076d9905191d2749eaa245cbc` |

## Prompts de produção

**Arena ao entardecer**

> Use case: stylized-concept. Create an original landscape game environment painting for Dotinha86, a dark fantasy tabletop card game. Candidate Arena ao entardecer. Landscape master wide 16:9 or wider. A weathered slate arena terrace seen in three-quarter view, beveled basalt floor with a few broad paving lines, an unmistakable angular fantasy watchtower on the RIGHT, and a narrow warm amber shaft from distant dusk on the horizon. The right half is also intended as a separate near-square mobile crop; keep the entire tower and a small part of its base within an area centered at about 74% across. The left half remains dark stone atmosphere, low detail suitable beside an overlay. Restrained premium painterly matte illustration, gritty yet clear silhouettes, deep graphite charcoal and muted amber with hints of parchment light, deliberately distinct original stone shapes. Use stone in quiet large planes. One focal point. No person, character, logos, letters, emblems, UI, typography, borders, waterfalls, or theatrical laser effects. Output only the environment.

**Portão da arena**

> Use case: stylized-concept. Original landscape game environment painting for Dotinha86, a dark fantasy tabletop card game. Candidate Portão da arena. Landscape master wide 16:9 or wider. A massive close stone arena gateway carved in original asymmetric geometric slabs, positioned on the RIGHT with dark passage and a diagonal blade of muted gold light illuminating the inner stone. The entire portal shape should read within an area centered around 74% across, for a near-square mobile crop. Left half very quiet graphite shadow and large dark stone planes, enough negative space adjacent to UI. Premium painterly matte illustration, dark slate and basalt, restrained warmth and natural weathering. One clear arch silhouette distinct from medieval castle clichés. No figures, text, letters, logo, official game assets, borders, frame, or UI. Output the environment only.

## Recortes e aplicação

| Candidato | Desktop (x, y, largura, altura) | Celular (x, y, largura, altura) |
| --- | --- | --- |
| Arena ao entardecer | 0, 0, 1672, 792 | 862, 0, 800, 800 |
| Portão da arena | 0, 80, 1672, 792 | 870, 70, 800, 800 |

Os recortes foram exportados em WebP com qualidade 82, para 1520 × 720 e 640 × 640. A torre conserva a leitura em escala pequena e o recorte fica abaixo do orçamento. O Portão permanece como direção alternativa. A ilustração tem área própria sem texto por cima. Na ausência do arquivo, um fundo de pedra aparece no mesmo espaço. **Emblemas:** formas vetoriais originais, no sprite do frontend, com âncora central, fundo transparente e apresentação estática. Os nomes dos circuitos ficam no HTML.

O sprite da revisão local tem SHA-256 `2f5fcbd534fa45c314e20897e8e281085cfe1dcb629e56a1ca0ec3ee676cb23a`. A [prancha](../../.atena/evidence/IDENTIDADE-VISUAL-r1/revisao.html#emblemas) mostra os emblemas a 24, 32 e 48 px.
