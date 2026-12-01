# Art: what needs making, and how it gets in

The mod's textures were all drawn by code (`scripts/*.py`), as placeholders good enough to build with. This folder
is the hand-over to whoever draws the real ones.

- **Texture review** (the page the owner marks up): `scripts/texture_sheet.py` gathers every texture, what uses it
  and a drawing of a block that wears it; the page keeps a Fine / Tweak / Redo mark and a note for each.
- **Packs for redrawing** (`scripts/art_pack.py`, once the marks are in): one folder for Tweak and one for Redo,
  each texture enlarged with its note and a prompt that states the rules it must keep (its size, its layout,
  whether it tiles).
- **Briefs for new art**: `brief-billboards.md`, `brief-neon-signs.md`, `brief-paintings.md`, `brief-videos.md`.
  Each is written to be handed over whole.

## Art that comes back

`python3 scripts/art.py import <folder>` copies delivered pictures into `art/textures/` (named as the packs name
them: the texture's path with `__` for `/`; one drawn at 16 times its size is shrunk). `gen_blocks.py` lays
everything in `art/textures/` over the placeholders at the end of every run, so drawn art survives regeneration.
A picture beside its base named `<name>_2.png`, `<name>_3.png` is another version of it: every block that wears
the base then picks one of the versions by its place.

First batch, 2026-12-01 (the redo pack): worn fabric and patched sheet metal in three versions each, leather,
the circuit and visor paintings at both sizes, the rat spawn egg and the rat tube (those two came as one sheet on
a finer grid than 16 pixels, about 19 by 23 and 23 by 22, so they sit on 32-pixel icons at their own size).

Second batch, 2026-12-01 (the tweak pack): all 32, with the two extra versions of the 27 asked for in three: the
marbles, concretes, tiles and paving, the fences, the stall's and kiosk's goods, vending machines, screens, bins
and boxes. With the first batch, 29 textures have versions, on 33 block states.

Then, the same day, by hand and by `art.py`:

- `art.py unframe`: the one-pixel frames off black, white and green marble and patched sheet metal (the artist's
  second try left them on). Each edge pixel is the pixel inside it, so veins run to the edge.
- A fourth patched sheet metal with no patch (`_4`), at twice the odds and allowed on faces that meet
  (`art/weights.json`).
- Grimy and stained concrete redrawn without banding, and `art.py streaks` added three, five and one streaks to
  the three versions of each.
- The leather rolled two right and four down so its seams cross in the middle; black leather and red plastic are
  recolours of the drawn pictures (`art.py` `DERIVED`).
- Where a texture with versions is on several faces of a block, each face takes a different one.

## How each kind gets into the mod

| Kind | Where it goes | Notes |
|---|---|---|
| Billboard advert | `scripts/billboards.py` builds the built-in sheets; a still or GIF dropped in `config/cityworld_cyberpunk/billboards/` is picked up as it is | Screens show the whole picture: copies on a long screen, a stretch of up to a fifth, dark edges past that |
| Neon sign design | `scripts/gen_blocks.py` (`sign_texture`): eight designs a colour today, drawn by code | A drawn design is tinted to each colour by the script |
| Painting | `scripts/paintings.py`: 32 pixels a block, a `painting_variant` each, tagged for the look | A delivered picture is shrunk by 8 and given its dark edge |
| Video | `config/cityworld_cyberpunk/billboards/videos.txt`, one address a line | Played only with WATERMeDIA installed; not shipped in the jar (its licence is the owner's open decision) |
