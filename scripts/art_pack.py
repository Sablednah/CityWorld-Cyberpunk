#!/usr/bin/env python3
"""The redraw packs: the textures the owner marked on the review page, in two folders (tweak, redo), each with the
picture enlarged, a drawing of a block that wears it, his note, and a prompt that states what the new one must keep.

    python3 scripts/art_pack.py <marks dir> <sheet.json> <out dir> [overrides.json]

overrides.json (optional): {"skip": {texture id: why}, "level": {texture id: "tweak"|"redo"},
"references": {texture id: [picture files to send along as the style to match]}}. A texture he wrote a note on
without choosing a mark goes in the tweak pack.

<marks dir> holds one JSON a texture, as the review page's database saves them ({texture, state, note}; or wrapped
as {data: {...}}); <sheet.json> is texture_sheet.py's output. Writes <out>/tweak, <out>/redo and a zip of each.
"""
import base64
import glob
import io
import json
import os
import shutil
import sys

from PIL import Image

RULES = {
    "building": "A full block's face. It must **tile**: its left edge meets its right and its top meets its bottom with no seam, because the block is laid in walls hundreds of blocks wide. Keep it quiet: a wall of it should read as a surface, not a pattern of tiles.",
    "lights": "Something that glows. The bright parts are the light itself: keep them the brightest pixels, with a darker housing round them.",
    "objects": "Wrapped on a model. **Keep the layout exactly**: every area of the picture is mapped to a face of the model, so a shape may be redrawn but not moved, resized or mirrored. Transparent pixels must stay transparent.",
    "loose": "Drawn by the mod's own code. **Keep the layout exactly**, and keep transparent pixels transparent.",
    "entity": "A skin laid out flat for a model. **Keep the layout exactly**: each box of the picture is a face of the model. Redraw inside the boxes; do not move them.",
    "item": "An icon shown in the hand and the inventory, on a transparent ground, with a 1 pixel dark outline.",
    "painting": "A painting. Keep the outermost pixel all round a single dark colour (#101016).",
    "billboard": "One frame of an advert. Near-black ground, two or three saturated colours, thick block capitals.",
}
PROMPT = """# Minecraft textures to {verb}: a cyberpunk city mod

These are textures from a Minecraft mod that builds a cyberpunk city: rain-dark, crowded, lit by neon. Each was drawn
by code as a placeholder. {ask}

## Rules for every picture

- **Pixel art on the picture's own grid.** A 16 x 16 texture is delivered as a 16 x 16 pattern: hard square pixels,
  no blur, no anti-aliasing, no gradients smoother than a few steps. Deliver each at 16 times its size (a 16 x 16
  texture as a 256 x 256 PNG, every pixel an exact 16 x 16 square) under the **same file name**.
- **Same size, same proportions** as the original. A 16 x 32 picture is two frames of an animation, one above the
  other: redraw both.
- A limited palette: 6 to 12 colours a texture. Dark steels, gunmetal and concrete for the city; pink, cyan, amber,
  green, violet and white for its light.
- Light comes from the top left, as in Minecraft's own textures.
- Nothing copied from another game, film or brand.

## The pictures

For each: `<name>.png` is the original, `<name>@16x.png` the same enlarged, and `<name>.context.png` (where there is
one) a drawing of a block that wears it. The note is what the mod's owner wants changed.

{rows}
"""


def main(marks_dir, sheet_path, out, overrides_path=None):
    over = json.load(open(overrides_path)) if overrides_path else {}
    skip, levels, refs = over.get("skip", {}), over.get("level", {}), over.get("references", {})
    sheet = json.load(open(sheet_path))
    by_id = {t["id"]: t for t in sheet["textures"]}
    picked = {"tweak": [], "redo": []}
    variants = []
    for path in sorted(glob.glob(os.path.join(marks_dir, "*.json"))):
        doc = json.load(open(path))
        doc = doc.get("data", doc)
        tid = doc.get("texture") or os.path.basename(path)[:-5].replace("__", "/")
        note = (doc.get("note") or "").strip()
        if "variant" in note.lower():
            variants.append(tid)
        state = levels.get(tid) or doc.get("state") or ("tweak" if note else "")
        if tid in skip:
            print("  left out:", tid, "-", skip[tid])
        elif state in picked and tid in by_id:
            picked[state].append((by_id[tid], note))
    for level, items in picked.items():
        folder = os.path.join(out, level)
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        rows = []
        for t, note in items:
            name = t["id"].replace("/", "__")
            img = Image.open(io.BytesIO(base64.b64decode(t["src"].split(",", 1)[1])))
            img.save(os.path.join(folder, name + ".png"))
            img.resize((img.width * 16, img.height * 16), Image.NEAREST).save(os.path.join(folder, name + "@16x.png"))
            for block in t["renders"][:1]:
                r = sheet["renders"][block]
                Image.open(io.BytesIO(base64.b64decode(r["src"].split(",", 1)[1]))).save(
                    os.path.join(folder, name + ".context.png"))
            shown = []
            for k, ref in enumerate(refs.get(t["id"], [])):
                ref_name = f"{name}.reference{k + 1}.png"
                img_ref = Image.open(ref).convert("RGBA")
                img_ref.resize((img_ref.width * 16, img_ref.height * 16), Image.NEAREST).save(os.path.join(folder, ref_name))
                shown.append(ref_name)
            used = ", ".join(t["usedBy"]) + (f" and {t['more']} more" if t["more"] else "")
            rows.append(f"### `{name}.png` ({t['w']} x {t['h']}" + (f", {t['frames']} frames" if t["frames"] > 1 else "") + ")\n\n"
                        + (f"- On: {used}\n" if used else "") + f"- Kind: {RULES[t['group']]}\n"
                        + f"- **Wanted:** {note or ('a polish' if level == 'tweak' else 'a new drawing')}\n"
                        + (f"- **Match the style of** {', '.join('`' + r + '`' for r in shown)} (pictures from the same family of mods, enlarged 16 times).\n" if shown else "")
                        + ("- Also draw **two more versions** of it, named `<name>_2.png` and `<name>_3.png`, the same thing with its marks, stains or contents in other places (the game picks one of the three at random for each block).\n"
                           if t["id"] in variants else ""))
        verb, ask = (("polish", "The idea of each is right. Keep its design, its colours and where everything is, and make it better drawn: cleaner shading, a clearer shape, less noise.")
                     if level == "tweak" else
                     ("redraw", "These did not work. Draw each again from nothing, to the note beside it, keeping only its size and (where its kind says so) its layout."))
        open(os.path.join(folder, "PROMPT.md"), "w").write(PROMPT.format(verb=verb, ask=ask, rows="\n".join(rows)))
        shutil.make_archive(os.path.join(out, f"cyberpunk-textures-{level}"), "zip", folder)
        print(level, len(items), "textures ->", folder)
    print("variants asked for:", variants)


if __name__ == "__main__":
    main(*sys.argv[1:5])
