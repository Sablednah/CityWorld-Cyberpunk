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
    python3 scripts/art.py unframe block/black_marble ...          # takes a one-pixel frame off pictures in art/
    python3 scripts/art.py flatten block/patched_sheet_metal       # takes the slow shading off, versions to one tone

A delivered picture is named as the redraw packs name them: its texture path with "__" for "/"
(block__furniture__leather.png). One drawn at 16 times its size is shrunk by taking each cell's middle pixel.
"""
import glob
import itertools
import json
import math
import os
import re
import shutil
import sys

from PIL import Image

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)
ART = os.path.join(ROOT, "art", "textures")
# art/weights.json: {texture id: {"weight": n, "repeats": true}} for a version that should show more often than its
# fellows (weight; 1 when not given) and may be on two faces that meet (repeats: a sheet with no patch on it).
_WEIGHTS_FILE = os.path.join(ROOT, "art", "weights.json")
WEIGHTS = json.load(open(_WEIGHTS_FILE)) if os.path.exists(_WEIGHTS_FILE) else {}


def _recolour(img, change):
    """Every pixel's hue, saturation and value through `change`; its alpha kept."""
    import colorsys
    out = img.convert("RGBA").copy()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = out.getpixel((x, y))
            h, s, v = change(*colorsys.rgb_to_hsv(r / 255, g / 255, b / 255))
            r, g, b = colorsys.hsv_to_rgb(h, min(1, s), min(1, v))
            out.putpixel((x, y), (round(r * 255), round(g * 255), round(b * 255), a))
    return out


# A texture that is another in a different colour (owner, 2026-12-01: "a black leather version with same texture -
# just darkened ... the plastic chair - a red version - same texture pattern just shift colour to red"): made from
# the picture as it stands after art/ is laid, so a redrawn leather is a redrawn black leather too.
DERIVED = {
    "block/furniture/leather_black": ("block/furniture/leather", lambda h, s, v: (h, s * 0.45, v * 0.42)),
    "block/furniture/plastic_red": ("block/furniture/plastic", lambda h, s, v: (0.005, s * 1.05, v * 0.86)),
}


def derived(tid, base_img):
    return _recolour(base_img, DERIVED[tid][1])


def _write(path, obj):
    import mc1201  # 1.20.1: as gen_blocks.write
    there = mc1201.convert(path, obj)
    if there is None:
        return
    path, obj = there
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


def _deals(all_versions, n):
    """Ways to give `n` faces (or pairs of faces) a version each, and how often each should be picked. With no
    weights: every way that gives each a different version, six at most. With weights: every way in which no
    version but a `repeats` one is used twice, weighted so that a face shows each version in proportion to its
    weight (a repeating version would otherwise show more than its share: it alone may fill a second face)."""
    info = lambda v: WEIGHTS.get(v.split(":")[1], {})
    if not any(info(v) for v in all_versions):
        return [(d, None) for d in itertools.product(all_versions, repeat=n)
                if len(set(d)) == min(n, len(all_versions))][:6]
    repeats = {v for v in all_versions if info(v).get("repeats")}
    deals = [d for d in itertools.product(all_versions, repeat=n)
             if len([v for v in d if v not in repeats]) == len({v for v in d if v not in repeats})]
    want = {v: info(v).get("weight", 1) for v in all_versions}
    share = sum(want[v] for v in repeats) / sum(want.values())

    def weigh(f):
        return [math.prod(want[v] * (f if v in repeats else 1) for v in d) for d in deals]

    lo, hi = 0.01, 100.0
    for _ in range(60):  # the factor at which a face shows a repeating version its due share of the time
        f = (lo * hi) ** 0.5
        w = weigh(f)
        got = sum(x for d, x in zip(deals, w) if d[0] in repeats) / sum(w)
        lo, hi = (f, hi) if got < share else (lo, f)
    w = weigh((lo * hi) ** 0.5)
    least = min(w)
    return [(d, max(1, round(x / least * 10))) for d, x in zip(deals, w)]


def _parent(model):
    """The first parent in a model's chain that is not this mod's own."""
    while model.startswith(MODID + ":"):
        path = os.path.join(ASSETS, "models", model.split(":")[1] + ".json")
        if not os.path.exists(path):
            return ""
        model = json.load(open(path)).get("parent", "")
    return model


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
    for tid, (base, _change) in DERIVED.items():
        src = os.path.join(ASSETS, "textures", base + ".png")
        if os.path.exists(src):
            derived(tid, Image.open(src)).save(os.path.join(ASSETS, "textures", tid + ".png"))
    for stale in glob.glob(os.path.join(ASSETS, "models", "block", "*__[vm][0-9]*.json")):
        os.remove(stale)
    states, written = 0, set()
    for path in sorted(glob.glob(os.path.join(ASSETS, "blockstates", "*.json"))):
        state = json.load(open(path))
        changed = False

        def widen(node):
            """A model entry, or a list of them, with a version of each that wears a versioned texture."""
            nonlocal changed
            entries = node if isinstance(node, list) else [node]
            # (a state file the scripts did not write afresh still holds the last run's versions: start from its own)
            entries = [e for e in entries if not (isinstance(e, dict) and re.search(r"__[vm]\d+$", str(e.get("model", ""))))]
            out = []
            for e in entries:
                if not isinstance(e, dict) or not isinstance(e.get("model"), str):
                    out.append(e)
                    continue
                keys = {k: v for k, v in _textures(e["model"]).items()
                        if isinstance(v, str) and v.startswith(MODID + ":") and v.split(":")[1] in versions}
                faces = {k: v for k, v in keys.items() if k != "particle"}
                same = len(set(faces.values())) == 1 and faces
                base = e["model"].split(":")[1]
                made = []
                if same and (_parent(e["model"]) == "minecraft:block/cube_all" or len(faces) >= 2):
                    # One texture on several faces: a version to each face, so the top of a block is not its side
                    # again (owner, 2026-12-01, of a parapet of patched sheet metal: "edge here with same panels
                    # next to each other isn't working"). A full cube's opposite faces share a version and its
                    # three pairs take three different ones, so no two faces that meet at an edge match; a model
                    # with its own face names (a slab's top, bottom and side) has them dealt round those.
                    tex = next(iter(faces.values()))
                    all_versions = [tex] + [f"{MODID}:{v}" for v in versions[tex.split(":")[1]]]
                    cube = _parent(e["model"]) == "minecraft:block/cube_all"
                    groups = [("down", "up"), ("north", "south"), ("west", "east")] if cube else [(k,) for k in sorted(faces)]
                    for n, (deal, weight) in enumerate(_deals(all_versions, len(groups))):
                        name = f"{base}__m{n + 1}"
                        textures = {face: deal[g] for g, group in enumerate(groups) for face in group}
                        textures["particle"] = tex
                        if name not in written:
                            written.add(name)
                            _write(os.path.join(ASSETS, "models", name + ".json"),
                                   {"parent": "minecraft:block/cube" if cube else e["model"], "textures": textures})
                        made.append(dict(e, model=f"{MODID}:{name}", **({"weight": weight} if weight else {})))
                elif keys:
                    made.append(e)
                    most = max(len(versions[v.split(":")[1]]) for v in keys.values())
                    for n in range(most):
                        name = f"{base}__v{n + 2}"
                        swapped = {}
                        for k, v in keys.items():
                            alts = versions[v.split(":")[1]]
                            swapped[k] = f"{MODID}:{alts[n % len(alts)]}"
                        if name not in written:  # once a model, however many states and turns name it
                            written.add(name)
                            _write(os.path.join(ASSETS, "models", name + ".json"), {"parent": e["model"], "textures": swapped})
                        made.append(dict(e, model=f"{MODID}:{name}"))
                if made:
                    out += made
                    changed = True
                else:
                    out.append(e)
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


def unframe(tids):
    """Take the one-pixel frame off pictures in art/textures: each edge pixel becomes the pixel just inside it, so a
    wall of the block is one surface and whatever reaches the last pixel but one (a marble's vein) runs to the edge.
    (Owner, 2026-12-01, of the marbles and the patched sheet metal, after the artist's second try: "asked it to
    remove the 1px tonal borders ... still there ... just so they merge ... and the cracks in marble continue to
    edge".) Each version of a texture is done with it."""
    for tid in tids:
        versions = [] if re.search(r"_[2-9]$", tid) else sorted(glob.glob(os.path.join(ART, tid + "_[2-9].png")))
        for path in [os.path.join(ART, tid + ".png")] + versions:
            img = Image.open(path).convert("RGBA")
            w, h = img.size
            out = img.copy()
            for y in range(h):
                for x in range(w):
                    if x in (0, w - 1) or y in (0, h - 1):
                        out.putpixel((x, y), img.getpixel((min(max(x, 1), w - 2), min(max(y, 1), h - 2))))
            out.save(path)
            print("  unframed", os.path.relpath(path, ART))


def flatten(tids):
    """Take the slow shading off a picture in art/textures and bring its versions to one tone. Its plain surface is
    found (what lies within five of the plane that best fits it: not a patch, a rivet or a shadow); the shading is
    that surface averaged over seven pixels square; each pixel is moved by how far the shading there is from the
    one level every version is set to. What is small stays as it was: the grain, a patch and its shadow, a rust
    mark; of the plain surface, what stands more than two off the level is drawn in toward it.
    (Owner, 2026-12-02, of the patched sheet metal, each version of which darkened toward its lower right
    corner: "the dark area stands out in a wall ... if we can have it tonally match - and just be the odd
    darker/grime". Taking the plane itself out was tried first and put a slope into what had been flat.)"""
    def lum(c):
        return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]

    def shading(img):
        w, h = img.size
        pts = [(x, y, lum(img.getpixel((x, y)))) for y in range(h) for x in range(w)]
        a = b = 0.0
        c = sum(p[2] for p in pts) / len(pts)
        keep = pts
        for _ in range(6):  # least squares, over again without what stands off the plane by more than five
            keep = [p for p in pts if abs(p[2] - (a * p[0] + b * p[1] + c)) <= 5] or pts
            n = len(keep)
            mx, my, ml = (sum(p[i] for p in keep) / n for i in range(3))
            sxx = sum((p[0] - mx) ** 2 for p in keep)
            syy = sum((p[1] - my) ** 2 for p in keep)
            sxy = sum((p[0] - mx) * (p[1] - my) for p in keep)
            sxl = sum((p[0] - mx) * (p[2] - ml) for p in keep)
            syl = sum((p[1] - my) * (p[2] - ml) for p in keep)
            det = sxx * syy - sxy * sxy
            a, b = ((sxl * syy - syl * sxy) / det, (syl * sxx - sxl * sxy) / det) if det else (0.0, 0.0)
            c = ml - a * mx - b * my
        plain = {(p[0], p[1]): p[2] for p in keep}
        field = {}
        for y in range(h):
            for x in range(w):
                near = [plain[(i, j)] for j in range(y - 3, y + 4) for i in range(x - 3, x + 4) if (i, j) in plain]
                field[(x, y)] = sum(near) / len(near) if near else a * x + b * y + c
        return field, sum(plain.values()) / len(plain), plain

    for tid in tids:
        versions = [] if re.search(r"_[2-9]$", tid) else sorted(glob.glob(os.path.join(ART, tid + "_[2-9].png")))
        paths = [os.path.join(ART, tid + ".png")] + versions
        done = []
        for path in paths:
            img = Image.open(path).convert("RGBA")
            done.append((img,) + shading(img))
        level = sum(d[2] for d in done) / len(done)
        for path, (img, field, was, plain) in zip(paths, done):
            lo, hi = min(field.values()), max(field.values())
            for (x, y), f in field.items():
                r, g, bl, al = img.getpixel((x, y))
                shift = level - f
                if (x, y) in plain:
                    # the plain surface keeps its grain, but what stands more than two off the level stands less
                    # (a lighter corner the same in every block shows as a grid of dots across a wall)
                    off = plain[(x, y)] - f
                    if abs(off) > 2:
                        shift -= (abs(off) - 2) * 0.6 * (1 if off > 0 else -1)
                img.putpixel((x, y), tuple(max(0, min(255, round(v + shift))) for v in (r, g, bl)) + (al,))
            img.save(path)
            print(f"  flattened {os.path.relpath(path, ART)}: shading {lo:.1f} to {hi:.1f}, plain level {was:.1f} -> {level:.1f}")


def streaks(tid, count, tone, seed):
    """Drip streaks down a picture in art/textures: `count` of them, each a column one pixel wide and four to nine
    long, starting anywhere in the upper two thirds, strongest at its head and fading down; `tone` is the colour
    it stains toward ("dark", or r,g,b). (Owner, 2026-12-01, of the concretes as redrawn: "good but it's cleaned
    off some of the grime - can you take that - and put some more streak lines in on some".)"""
    import random
    path = os.path.join(ART, tid + ".png")
    img = Image.open(path).convert("RGBA")
    rnd = random.Random(f"{tid}-{seed}")
    stain = None if tone == "dark" else tuple(int(v) for v in tone.split(","))
    used = set()
    for _ in range(count):
        for _try in range(20):
            x = rnd.randrange(1, img.width - 1)
            if not ({x - 1, x, x + 1} & used):
                break
        used.add(x)
        y0, length = rnd.randrange(0, 10), rnd.randint(4, 9)
        for k in range(length):
            y = y0 + k
            if y >= img.height:
                break
            strength = (0.30 if stain else 0.20) * (1 - 0.7 * k / length)
            r, g, b, a = img.getpixel((x, y))
            if stain:
                r, g, b = (round(c + (t - c) * strength) for c, t in zip((r, g, b), stain))
            else:
                r, g, b = (round(c * (1 - strength)) for c in (r, g, b))
            img.putpixel((x, y), (r, g, b, a))
    img.save(path)
    print(f"  {count} streaks on {tid}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["streaks"]:
        streaks(sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else "1")
    elif sys.argv[1:2] == ["unframe"]:
        unframe(sys.argv[2:])
    elif sys.argv[1:2] == ["flatten"]:
        flatten(sys.argv[2:])
    elif sys.argv[1:2] == ["import"]:
        import_folder(sys.argv[2])
    else:
        apply()
