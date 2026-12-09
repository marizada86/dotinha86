# ITEM-BASE · arte própria das cartas de item

- DRAFT r1 · 2026-12-07 · estilo v1 (`_estilo.md`) · gerador: Gemini
- Referência de estilo: [baú fechado nº 4](../raw/BAU-BASE-fechado/B-001-04.png)
- Referência de forma: o ícone original do item, anexado pelo dono a cada pedido
- Catálogo: 76 itens de `data/seed/items.json`

## Como usar

1. Abra uma conversa nova no Gemini, anexe o baú de referência e cole o **Prompt 1**.
2. Para cada item, anexe o ícone original e cole o **Prompt 2** com o nome preenchido.
3. Depois do primeiro item aprovado, anexe-o junto nos próximos, como segunda referência de estilo.
4. Conversa longa começa a fugir do estilo: a cada 10 itens, abra outra e repita o passo 1.
5. Salve o bruto em `art/raw/ITEM-<art_key>/` e anote a escolha em "Gerações".

## Prompt 1 (abertura da conversa)

```
You are the item artist for our card game. In this conversation you will repaint game items as our own versions, one item per message. For each one I will attach a REFERENCE image of the original item.

The image attached now (a chest) is the STYLE ANCHOR. Use it only for material finish, lighting, palette mood and rendering. Never draw the chest.

GOAL
A faithful repaint: a player who knows the original must recognize the item instantly, even at thumbnail size. It is our own painting, not a new design and not a pixel copy.

PRIORITY WHEN RULES CONFLICT
1. Fidelity to the reference item.
2. Our art direction.
3. Your own taste: do not use it to redesign anything.

FIDELITY (the reference decides)
- Keep the same silhouette, proportions, orientation, viewing angle and tilt.
- Keep the same parts, in the same count and the same places: blades, spikes, gems, straps, wings, handles, holes.
- Keep the item's own colors and where each color sits. Do not recolor it to match our palette.
- Keep its materials, and any glow, flame, lightning or liquid that is part of the item itself.
- If the item has a face, skull or creature as part of it, keep it.
- If the item is made of several objects, keep all of them in the same arrangement.
- Add nothing: no extra ornament, runes, gems or effects. Remove nothing.
- The reference is small and low resolution: sharpen and add surface detail, without inventing new shapes. If a part is unreadable, keep it simple and tell me which part you had to guess.

ART DIRECTION: "stone, gold and three phases"
Dark fantasy game asset, painterly digital illustration with crisp readable edges. Low-key lighting from the upper left, warm parchment highlights (#ece4d4), deep charcoal shadows (#0d0e10). Muted, heavy, ancient, solemn. Strong silhouette readable at small size. The look of an old carved stone board.

BACKGROUND (same for every item, so the collection looks like one set)
A plain, dark, carved slate stone surface (#14161a to #252930), softly out of focus, with a gentle dark vignette and a soft contact shadow behind the item. No scenery, no other objects, no color tint.

OUTPUT
- One image, landscape 4:3, highest resolution available.
- The item centered, filling about 80% of the height, whole item visible, a small safe margin on all sides (the edges get cropped slightly).
- Edge to edge: no frame, no border, no card layout, no rounded corners. The game draws the card frame, name, numbers and rarity by itself.

NEVER
No text, letters, numbers, logo, watermark or signature. No hands or characters holding the item. No interface elements. No neon, lens flare, glossy plastic or cartoon outlines. No aura or rarity glow around the item that is not in the reference.

OUR ITEM CATALOG (display name = file key). Names only identify the item; never write them in the image. The attached reference is always the authority on how the item looks: never draw an item from memory or from its name.
STRENGTH items (18): Heart of Tarrasque = heart; Black King Bar = black_king_bar; Assault Cuirass = assault; Satanic = satanic; Abyssal Blade = abyssal_blade; Radiance = radiance; Heaven's Halberd = heavens_halberd; Crimson Guard = crimson_guard; Blade Mail = blade_mail; Armlet of Mordiggian = armlet; Vanguard = vanguard; Sange = sange; Bracer = bracer; Soul Ring = soul_ring; Poor Man's Shield = poor_mans_shield; Echo Sabre = echo_sabre; Sange and Yasha = sange_and_yasha; Overwhelming Blink = overwhelming_blink.
AGILITY items (19): Butterfly = butterfly; Daedalus = greater_crit; Eye of Skadi = skadi; Manta Style = manta; Desolator = desolator; Monkey King Bar = monkey_king_bar; Battle Fury = bfury; Mjollnir = mjollnir; Diffusal Blade = diffusal_blade; Yasha = yasha; Disperser = disperser; Swift Blink = swift_blink; Wraith Band = wraith_band; Orb of Corrosion = orb_of_corrosion; Phase Boots = phase_boots; Nullifier = nullifier; Hurricane Pike = hurricane_pike; Ethereal Blade = ethereal_blade; Silver Edge = silver_edge.
INTELLIGENCE items (17): Aghanim's Scepter = ultimate_scepter; Refresher Orb = refresher; Scythe of Vyse = sheepstick; Octarine Core = octarine_core; Bloodstone = bloodstone; Shiva's Guard = shivas_guard; Kaya = kaya; Dagon = dagon; Eul's Scepter = cyclone; Aether Lens = aether_lens; Glimmer Cape = glimmer_cape; Force Staff = force_staff; Null Talisman = null_talisman; Arcane Boots = arcane_boots; Kaya and Sange = kaya_and_sange; Bloodthorn = bloodthorn; Arcane Blink = arcane_blink.
UNIVERSAL items (22): Blink Dagger = blink; Boots of Travel = travel_boots; Necronomicon = necronomicon; Helm of the Dominator = helm_of_the_dominator; Vladmir's Offering = vladmir; Drum of Endurance = ancient_janggo; Guardian Greaves = guardian_greaves; Pipe of Insight = pipe; Linken's Sphere = sphere; Aeon Disk = aeon_disk; Solar Crest = solar_crest; Mekansm = mekansm; Iron Branch = branches; Tango = tango; Healing Salve = flask; Magic Wand = magic_wand; Boots of Speed = boots; Urn of Shadows = urn_of_shadows; Tranquil Boots = tranquil_boots; Power Treads = power_treads; Spirit Vessel = spirit_vessel; Lotus Orb = lotus_orb.

Do not generate anything yet. Reply with a short confirmation and wait for the first reference.
```

## Prompt 2 (um por item)

```
Item: <NOME DO ITEM>
The attached image is the REFERENCE of the original item. Repaint it as our version, following every rule above: same silhouette, angle, parts and colors; our painterly dark fantasy finish; dark slate background; landscape 4:3; no text, no frame.
After the image, list in one line any detail you had to guess or changed.
```

## Ajustes (quando sair errado)

```
Too far from the reference. Keep this rendering style, but match the original exactly in: <o que mudou>. Change nothing else.
```

```
The style drifted. Keep the item exactly as it is and match the lighting, finish and background of the style anchor and of the first approved item.
```

## Conferência antes de aprovar

- Reconhece o item a 56 × 40 px (tamanho da miniatura)?
- Mesma silhueta, ângulo, número de peças e cores do original?
- Sem texto, moldura, mão ou elemento inventado?
- Fundo igual ao dos itens já aprovados?
- O item sobrevive ao corte de 4:3 para 11:8 (moldura atual do ícone na carta)?

## Gerações

| Data | Item (`art_key`) | Candidata | PNG bruto | Dimensões | Escolhida |
|---|---|---|---|---|---|
