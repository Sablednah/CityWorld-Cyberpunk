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

## How each kind gets into the mod

| Kind | Where it goes | Notes |
|---|---|---|
| Billboard advert | `scripts/billboards.py` builds the built-in sheets; a still or GIF dropped in `config/cityworld_cyberpunk/billboards/` is picked up as it is | Screens show the whole picture: copies on a long screen, a stretch of up to a fifth, dark edges past that |
| Neon sign design | `scripts/gen_blocks.py` (`sign_texture`): eight designs a colour today, drawn by code | A drawn design is tinted to each colour by the script |
| Painting | `scripts/paintings.py`: 32 pixels a block, a `painting_variant` each, tagged for the look | A delivered picture is shrunk by 8 and given its dark edge |
| Video | `config/cityworld_cyberpunk/billboards/videos.txt`, one address a line | Played only with WATERMeDIA installed; not shipped in the jar (its licence is the owner's open decision) |
