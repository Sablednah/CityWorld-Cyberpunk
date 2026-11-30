#!/usr/bin/env python3
"""Every texture the mod ships, as one JSON a review page reads: the picture itself, what uses it, and a drawing of
a block that wears it (model_view's isometric picture). For the owner to mark which need a tweak and which a redo.

    python3 scripts/texture_sheet.py <out.json>
"""
import base64
import glob
import io
import json
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_view as mv

MODID = mv.MODID
ASSETS = mv.ASSETS
LANG = json.load(open(os.path.join(ASSETS, "lang/en_us.json")))


def uri(img):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def models_of(state):
    """Every model a blockstate file names, in the file's order."""
    out = []

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("model"), str):
                out.append(node["model"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(state)
    return list(dict.fromkeys(out))


def textures_of(model, seen=None):
    """The mod's own textures a model (and its parents) names."""
    seen = seen or set()
    if not model.startswith(MODID + ":") or model in seen:
        return set()
    seen.add(model)
    path = os.path.join(ASSETS, "models", model.split(":")[1] + ".json")
    if not os.path.exists(path):
        return set()
    data = json.load(open(path))
    out = {v.split(":")[1] for v in data.get("textures", {}).values() if isinstance(v, str) and v.startswith(MODID + ":")}
    if "parent" in data:
        out |= textures_of(data["parent"], seen)
    return out


def main(out_path):
    used, renders, cube = {}, {}, set()
    for path in sorted(glob.glob(os.path.join(ASSETS, "blockstates/*.json"))):
        block = os.path.basename(path)[:-5]
        name = LANG.get(f"block.{MODID}.{block}", block.replace("_", " ").title())
        models = models_of(json.load(open(path)))
        texs = set()
        for m in models:
            texs |= textures_of(m)
        picture, whole = None, False
        for m in models[:6]:
            try:
                _, elements = mv.load_model(m)
                if not elements:
                    continue
                img = mv.draw([(m, 0, 0, 0, 0)], 1, 5)
                if img.width > 20:
                    picture = img
                    whole = len(elements) == 1 and elements[0]["from"] == [0, 0, 0] and elements[0]["to"] == [16, 16, 16]
                    break
            except Exception:  # a parent this viewer does not know: the flat texture is shown alone
                continue
        if picture is not None:
            renders[block] = {"name": name, "src": uri(picture), "w": picture.width, "h": picture.height}
        for t in texs:
            used.setdefault(t, []).append((block, name))
            if whole:
                cube.add(t)
    billboards = {}
    for path in glob.glob(os.path.join(ASSETS, "billboards/*.json")):
        d = json.load(open(path))
        billboards[d["texture"].split(":")[1][len("textures/"):-4]] = d
    textures = []
    root = os.path.join(ASSETS, "textures")
    for path in sorted(glob.glob(os.path.join(root, "**/*.png"), recursive=True)):
        tid = os.path.relpath(path, root)[:-4].replace(os.sep, "/")
        folder = tid.split("/")[0]
        img = Image.open(path).convert("RGBA")
        frames = 1
        if os.path.exists(path + ".mcmeta") and img.height > img.width and img.height % img.width == 0:
            frames = img.height // img.width
        shown = img
        if tid in billboards:  # a sheet of frames: the first is the picture
            b = billboards[tid]
            shown = img.crop((0, 0, b["frame_width"], b["frame_height"]))
            frames = b.get("frames", 1)
        users = used.get(tid, [])
        if folder == "block":
            if not users:
                group = "loose"
            elif re.search(r"neon|lamp|light|bulb|glow|screen|billboard|holo|festoon|lens", tid):
                group = "lights"
            elif tid in cube:
                group = "building"
            else:
                group = "objects"
        else:
            group = {"entity": "entity", "item": "item", "painting": "painting", "billboard": "billboard"}.get(folder, "loose")
        textures.append({
            "id": tid, "group": group, "w": shown.width, "h": shown.height, "frames": frames, "src": uri(shown),
            "usedBy": [n for _, n in users][:8], "more": max(0, len(users) - 8),
            "renders": [b for b, _ in users if b in renders][:2],
        })
    groups = [
        {"id": "building", "title": "Building blocks", "note": "Full cubes: walls, panels, plating, paving. Shown tiled two by two, so a seam shows."},
        {"id": "lights", "title": "Neon, lamps and screens", "note": "Anything that glows."},
        {"id": "objects", "title": "Shaped blocks and objects", "note": "Furniture, street kit, wall kit, stalls, cages: textures wrapped on a model. The drawing beside each is one block that wears it."},
        {"id": "loose", "title": "Drawn by code", "note": "Textures no block model names: cables, beams, holograms, fonts, the hover car's parts."},
        {"id": "entity", "title": "Creatures and vehicles", "note": "Skins laid out flat for a model: the hover car's five paints and its glass, the rat."},
        {"id": "item", "title": "Item icons", "note": "The hand-drawn icons. Most items show their block instead."},
        {"id": "painting", "title": "Paintings", "note": "The forty that hang in buildings."},
        {"id": "billboard", "title": "Billboard adverts", "note": "The first frame of each built-in animation."},
    ]
    json.dump({"groups": groups, "textures": textures, "renders": renders}, open(out_path, "w"), separators=(",", ":"))
    by = {}
    for t in textures:
        by[t["group"]] = by.get(t["group"], 0) + 1
    print(len(textures), "textures", by, len(renders), "drawings", os.path.getsize(out_path) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
