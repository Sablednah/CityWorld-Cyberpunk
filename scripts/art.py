#!/usr/bin/env python3
"""Hand-made art, kept apart from what the scripts draw.

The scripts in this folder draw every texture as a placeholder and write it afresh each run. A picture someone drew
lives under art/textures/ at the same path the game reads it from, and is laid over the placeholder at the end of
every run (gen_blocks.py calls apply()). So redrawn art survives regeneration, and deleting a file from art/ brings
the placeholder back.

**Variants.** A picture beside its base named <name>_2.png, <name>_3.png ... is another version of the same
texture. For every block whose models wear the base, the block's states pick one of the versions by the block's
place (a blockstate variant list, in the game since 1.8): a wall of patched sheet metal is not one patch repeated.

    python3 scripts/art.py import <folder of delivered pictures>   # copies them into art/textures/
    python3 scripts/art.py apply                                   # what gen_blocks.py does at its end

A delivered picture is named as the redraw packs name them: its texture path with "__" for "/"
(block__furniture__leather.png). One drawn at 16 times its size is shrunk by taking each cell's middle pixel.
"""
import glob
import json
import os
import re
import shutil
import sys

from PIL import Image

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)
ART = os.path.join(ROOT, "art", "textures")


def _write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def import_folder(folder, sizes=None):
    """Delivered pictures into art/textures/. `sizes` (texture id -> (w, h)) says what each must measure; without
    it, the placeholder now in the assets does (a variant measures as its base)."""
    done = []
    for path in sorted(glob.glob(os.path.join(folder, "*.png"))):
        tid = os.path.basename(path)[:-4].replace("__", "/")
        base = re.sub(r"_[2-9]$", "", tid)
        want = (sizes or {}).get(tid) or (sizes or {}).get(base)
        if want is None:
            for candidate in (tid, base):
                placed = os.path.join(ASSETS, "textures", candidate + ".png")
                if os.path.exists(placed):
                    want = Image.open(placed).size
                    break
        img = Image.open(path).convert("RGBA")
        if want and img.size != want:
            if img.width % want[0] == 0 and img.height % want[1] == 0 and img.width // want[0] == img.height // want[1]:
                k = img.width // want[0]  # an enlargement: each cell's middle pixel
                small = Image.new("RGBA", want)
                for y in range(want[1]):
                    for x in range(want[0]):
                        small.putpixel((x, y), img.getpixel((x * k + k // 2, y * k + k // 2)))
                img = small
            else:
                print(f"  NOT imported: {tid} is {img.size}, the texture is {want}")
                continue
        out = os.path.join(ART, tid + ".png")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.save(out)
        done.append(tid)
    print(len(done), "pictures in art/textures:", ", ".join(done))
    return done


def _models_of(node, out):
    if isinstance(node, dict):
        if isinstance(node.get("model"), str):
            out.append(node)
        for v in node.values():
            _models_of(v, out)
    elif isinstance(node, list):
        for v in node:
            _models_of(v, out)


_known = {}


def _textures(model, seen=None):
    """A model's texture names, its parents' included: {key: value}. Remembered: a sign's block state names its
    models hundreds of times, and each look was a file read."""
    if model in _known:
        return _known[model]
    seen = seen or set()
    if not model.startswith(MODID + ":") or model in seen:
        return {}
    seen.add(model)
    path = os.path.join(ASSETS, "models", model.split(":")[1] + ".json")
    if not os.path.exists(path):
        return {}
    data = json.load(open(path))
    out = dict(_textures(data["parent"], seen)) if "parent" in data else {}
    out.update(data.get("textures", {}))
    _known[model] = out
    return out


def apply():
    """Lay art/textures over the assets, then make every block that wears a texture with versions pick among them."""
    laid, versions = 0, {}
    for path in sorted(glob.glob(os.path.join(ART, "**", "*.png"), recursive=True)):
        rel = os.path.relpath(path, ART).replace(os.sep, "/")
        out = os.path.join(ASSETS, "textures", rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copyfile(path, out)
        meta = out + ".mcmeta"  # a drawn picture is one frame: the placeholder's animation does not apply to it
        if os.path.exists(meta) and Image.open(path).height == Image.open(path).width:
            os.remove(meta)
        laid += 1
        m = re.match(r"(.*)_([2-9])\.png$", rel)
        if m and os.path.exists(os.path.join(ART, m.group(1) + ".png")):
            versions.setdefault(m.group(1), []).append(m.group(1) + "_" + m.group(2))
    states, written = 0, set()
    for path in sorted(glob.glob(os.path.join(ASSETS, "blockstates", "*.json"))):
        state = json.load(open(path))
        changed = False

        def widen(node):
            """A model entry, or a list of them, with a version of each that wears a versioned texture."""
            nonlocal changed
            entries = node if isinstance(node, list) else [node]
            # (a state file the scripts did not write afresh still holds the last run's versions: start from its own)
            entries = [e for e in entries if not (isinstance(e, dict) and "__v" in str(e.get("model", "")))]
            out = []
            for e in entries:
                out.append(e)
                if not isinstance(e, dict) or not isinstance(e.get("model"), str):
                    continue
                keys = {k: v for k, v in _textures(e["model"]).items()
                        if isinstance(v, str) and v.startswith(MODID + ":") and v.split(":")[1] in versions}
                if not keys:
                    continue
                most = max(len(versions[v.split(":")[1]]) for v in keys.values())
                for n in range(most):
                    name = e["model"].split(":")[1] + f"__v{n + 2}"
                    swapped = {}
                    for k, v in keys.items():
                        alts = versions[v.split(":")[1]]
                        swapped[k] = f"{MODID}:{alts[n % len(alts)]}"
                    if name not in written:  # once a model, however many states and turns name it
                        written.add(name)
                        _write(os.path.join(ASSETS, "models", name + ".json"), {"parent": e["model"], "textures": swapped})
                    out.append(dict(e, model=f"{MODID}:{name}"))
                changed = True
            return out if len(out) > 1 else (out[0] if out else node)

        if "variants" in state:
            state["variants"] = {k: widen(v) for k, v in state["variants"].items()}
        for part in state.get("multipart", []):
            if "apply" in part:
                part["apply"] = widen(part["apply"])
        if changed:
            _write(path, state)
            states += 1
    print(f"art: {laid} pictures laid over the placeholders; {len(versions)} with versions, in {states} block states")


if __name__ == "__main__":
    if sys.argv[1:2] == ["import"]:
        import_folder(sys.argv[2])
    else:
        apply()
