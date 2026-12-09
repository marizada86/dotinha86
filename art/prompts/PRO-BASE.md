# PRO-BASE · arte própria das cartas de pro player

- DRAFT r2 · 2026-12-07 · estilo v1 (`_estilo.md`) · gerador: Gemini
- Referência de estilo: [baú fechado nº 4](../raw/BAU-BASE-fechado/B-001-04.png)
- Referência de identidade: a foto do jogador, anexada pelo dono a cada pedido
- Escopo da r2: as 113 fotos de `web/public/art/official/pros/` (o arquivo tem o nome do `art_key`)
- Base: bíblia `VISUAL-DOTA86-001` (essência, materiais, luz, cartas §6)
- Catálogo: 517 cartas, 346 nicks diferentes ([lista](PRO-LISTA.md)), em `data/seed/pros.json` (cores dos times em `data/seed/teams.json`)

## Pendência antes de usar no jogo

A bíblia (§1.2, r9) e o `PLAN-DOTA86-015` só permitem a imagem de pro como **foto original durante os testes** e não
recomendam desenho parecido com a pessoa. Estas artes são rascunho: entram no jogo só depois de uma revisão da
bíblia aprovada pelo dono. Antes de lançamento aberto, falta a autorização de uso de imagem de cada jogador (e a
foto de referência tem direito do fotógrafo).

## Como usar

1. Abra uma conversa nova no Gemini, anexe o baú de referência e cole o **Prompt 1**.
2. Para cada jogador, anexe só a foto dele e cole o **Prompt 2**. Não precisa preencher nada.
3. Depois do primeiro jogador aprovado, anexe-o junto nos próximos como estilo, dizendo qual imagem é qual.
4. A cada 8 jogadores, abra outra conversa e repita o passo 1: em conversa longa os rostos começam a se parecer.
5. Salve o bruto em `art/raw/PRO-<art_key>/` e anote a escolha em "Gerações".

O nick não vai no prompt: a foto é a única fonte do rosto. Uma foto serve a todas as cartas do mesmo `art_key`.
Várias fotos são atuais; para uma carta histórica (ex.: TI1) ter o rosto da época, mande outra referência.
Se o Gemini recusar um rosto real, registre em "Gerações" e deixe o jogador pendente.

## Prompt 1 (abertura da conversa)

```
You are the portrait artist for our collectible card game about esports. In this conversation you will paint our own version of player cards, one player per message. For each one I will attach a REFERENCE photo of the player.

The image attached now (a chest) is the STYLE ANCHOR. Use it only for material finish, lighting, palette mood and rendering. Never draw the chest.

GOAL
A faithful painted portrait: someone who follows this player must recognize them instantly, even at thumbnail size. It must read clearly as an illustration, not as a photograph. All portraits must look like one set, even though the reference photos are very different from each other.

PRIORITY WHEN RULES CONFLICT
1. Fidelity to the person in the reference.
2. Our art direction.
3. Your own taste: do not use it to redesign, improve or idealize anyone.

THE REFERENCE PHOTOS
They come in different kinds. In all of them, use only the person and what they wear:
- Studio cut-outs on a black, white or grey backdrop, often half or full body: crop to head and upper chest. Ignore jagged or colored edges left by the cut-out.
- Stage photos at a computer, often seen from the side: remove desk, monitor, keyboard, mouse, chair and stage lights.
- Close-ups, selfies, interview or talk-show shots: remove microphone, table, flags and anything that is not clothing.
- If more than one person appears, paint only the main one: in focus, nearest to the center and foreground. Ignore everyone else.

FIDELITY (the reference decides)
- Keep the face shape, jaw, chin, nose, eyes, eyebrows, mouth, ears and the distances between them.
- Keep the apparent age, skin tone, body build and neck width.
- Keep the hair: cut, length, volume, parting, hairline and color, including dyed hair.
- Keep facial hair, glasses (same frame shape), piercings, moles, scars and visible tattoos.
- Keep the expression and the direction the head and eyes are turned. If the photo shows a profile or three-quarter view, paint that same view: do not rotate the face to the front or invent the hidden side.
- Keep headphones, headset, earphones or cap only if they are in the reference.
- Keep the clothing: same garment, cut, collar, colors and large color shapes or patterns.
- Replace the photo's colored stage light with our light, so skin, hair and clothing show their natural colors.
- Do not beautify: no smoothing of skin, no slimming, no younger or more heroic version, no added smile or frown.
- Never draw from memory or mix in other photos you may know. If something is hidden, blurred or too small to read, keep it simple.

ART DIRECTION: "stone, gold and three phases"
Dark fantasy game illustration, painterly digital painting with visible but controlled brushwork and crisp readable edges. Low-key lighting from the upper left, warm parchment highlights (#ece4d4), deep charcoal shadows (#0d0e10). Muted, heavy, solemn. Natural skin colors: do not tint the face. The fantasy mood comes from light, paint and background only: the person stays a modern esports player, with no armor, weapons, magic or costume.

BACKGROUND (identical for every player)
A plain, dark, carved slate stone wall (#14161a to #252930), softly out of focus, with a gentle dark vignette. A thin, restrained warm rim light separates hair and shoulders from the stone. Nothing from the photo's background. No scenery, no color tint.

COMPOSITION (the card crops the image to a wide band)
- Landscape 16:9, highest resolution available, even when the reference is vertical.
- One person, head and upper chest, centered horizontally.
- Top of the hair or cap about 10% from the top edge, eyes about 38% from the top, chin above 65%.
- Head fully visible and large, same size in every portrait; shoulders may leave the sides and bottom.
- Edge to edge: no frame, no border, no card layout, no rounded corners. The game draws the card frame, name, position and rarity by itself.

NEVER
No text, letters, numbers, name captions, team logos, sponsor logos, betting brands, event watermarks or signatures: where clothing or headphones have a logo or print, paint plain material in the same colors. No neon, lens flare, glossy plastic, anime, caricature, big-head or cartoon outlines. No rarity glow or aura.

Do not generate anything yet. Reply with a short confirmation and wait for the first reference.
```

## Prompt 2 (um por jogador, sempre igual)

```
The attached photo is the REFERENCE of a new player. Paint our version following every rule above: same face, hair, accessories, expression, head angle and clothing colors; our painterly finish; same dark slate background; landscape 16:9; no text, no logos, no frame. Do not carry over any trait from previous players.
After the image, list in one line anything you had to guess or changed. If the face in the photo is too small or blurred to be faithful, say so instead of pretending.
```

Se a foto não mostrar o uniforme do time da carta e você quiser o uniforme, acrescente:
`Replace the clothing with an esports jersey in <cor 1> and <cor 2>, plain, no logos.`

## Ajustes (quando sair errado)

```
Not faithful enough. Compare with the reference again and fix only: <traço que mudou>. Keep the style, background and framing.
```

```
Too idealized. Restore the real proportions, skin texture and age from the reference. Change nothing else.
```

```
The style drifted. Keep the person exactly as they are and match the lighting, brushwork and background of the style anchor and of the first approved player.
```

```
Reframe only: eyes about 38% from the top, head fully visible, person centered, landscape 16:9.
```

## Conferência antes de aprovar

- A foto é mesmo do jogador do `art_key`?
- Reconhece o jogador sem ler o nome, em tamanho de carta (160 × 72)?
- Rosto, cabelo, barba, óculos e idade batem com a foto, lado a lado?
- Cabeça inteira depois do corte para 2,2:1?
- Sem logo, texto, número ou moldura?
- Fundo e luz iguais aos dos jogadores já aprovados?

## Gerações

| Data | Jogador (`art_key`) | Candidata | PNG bruto | Dimensões | Escolhida |
|---|---|---|---|---|---|
