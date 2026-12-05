#!/usr/bin/env python3
"""Draw block models to a PNG without the game: an isometric picture, texel by texel, painter-sorted. For judging a
model's shape and its textures' placement before anyone opens a client.

    python3 scripts/model_view.py out.png  model[@dx,dy,dz[,yrot]] ...  [--view N] [--scale S]

A model is a name under this mod's models/block (stall/red_frame, crane_hook). Several placed together make a
multi-block thing: dx,dy,dz in blocks, yrot in degrees as a blockstate turns it. --view 0..3 turns the camera in
quarter turns (0 looks at the north and west faces from above). Four views side by side with --view all.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)
FACES = {  # face -> (normal, the two axes its texture's u and v run along, each with a sign)
    "up": ((0, 1, 0), ("x", 1), ("z", 1)), "down": ((0, -1, 0), ("x", 1), ("z", -1)),
    "north": ((0, 0, -1), ("x", -1), ("y", -1)), "south": ((0, 0, 1), ("x", 1), ("y", -1)),
    "west": ((-1, 0, 0), ("z", 1), ("y", -1)), "east": ((1, 0, 0), ("z", -1), ("y", -1)),
}
BUILTIN = {
    "minecraft:block/cube_all": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {f: {"texture": "#all"} for f in FACES}}],
    "minecraft:block/cube_bottom_top": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {
        "up": {"texture": "#top"}, "down": {"texture": "#bottom"}, **{f: {"texture": "#side"} for f in ("north", "south", "west", "east")}}}],
    "minecraft:block/slab": [{"from": [0, 0, 0], "to": [16, 8, 16], "faces": {
        "up": {"texture": "#top"}, "down": {"texture": "#bottom"}, **{f: {"texture": "#side"} for f in ("north", "south", "west", "east")}}}],
}
_tex = {}


def load_model(name):
    if ":" not in name:
        name = f"{MODID}:block/{name}"
    if name in BUILTIN:
        return {}, BUILTIN[name]
    ns, path = name.split(":")
    if ns != MODID:
        return {}, []
    model = json.load(open(os.path.join(ASSETS, "models", path + ".json")))
    textures, elements = {}, []
    if "parent" in model:
        textures, elements = load_model(model["parent"])
        textures = dict(textures)
    textures.update(model.get("textures", {}))
    return textures, model.get("elements", elements)


def texture(textures, ref):
    seen = 0
    while ref.startswith("#") and seen < 8:
        ref = textures.get(ref[1:], "")
        seen += 1
    if ":" not in ref:
        return None
    ns, path = ref.split(":")
    if ref not in _tex:
        try:
            img = Image.open(os.path.join(ROOT, "src/main/resources/assets", ns, "textures", path + ".png")).convert("RGBA")
            _tex[ref] = img.crop((0, 0, img.width, img.width)) if img.height > img.width else img  # an animation's first frame
        except OSError:
            _tex[ref] = None
    return _tex[ref]


def rot_y(p, deg, origin=(8, 8, 8)):
    a = math.radians(-deg)  # a blockstate's y turns clockwise seen from above
    x, y, z = p[0] - origin[0], p[1], p[2] - origin[2]
    return (x * math.cos(a) + z * math.sin(a) + origin[0], y, -x * math.sin(a) + z * math.cos(a) + origin[2])


def rot_axis(p, axis, deg, origin):
    a = math.radians(deg)
    x, y, z = (p[i] - origin[i] for i in range(3))
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        y, z = y * c - z * s, y * s + z * c
    elif axis == "y":
        x, z = x * c + z * s, -x * s + z * c
    else:
        x, y = x * c - y * s, x * s + y * c
    return (x + origin[0], y + origin[1], z + origin[2])


def quads(name, dx=0, dy=0, dz=0, yrot=0):
    textures, elements = load_model(name)
    out = []
    for e in elements:
        lo, hi = e["from"], e["to"]
        for face, f in e.get("faces", {}).items():
            img = texture(textures, f["texture"])
            normal, (ua, us), (va, vs) = FACES[face]
            fixed = "xyz"[[abs(n) for n in normal].index(1)]
            at = hi["xyz".index(fixed)] if sum(normal) > 0 else lo["xyz".index(fixed)]
            ulo, uhi = lo["xyz".index(ua)], hi["xyz".index(ua)]
            vlo, vhi = lo["xyz".index(va)], hi["xyz".index(va)]
            if uhi - ulo <= 0 or vhi - vlo <= 0:
                continue
            uv = f.get("uv")
            if uv is None:  # the model's default: the face's own place in the block
                u0, u1 = (ulo, uhi) if us > 0 else (16 - uhi, 16 - ulo)
                v0, v1 = (vlo, vhi) if vs > 0 else (16 - vhi, 16 - vlo)
                uv = [u0, v0, u1, v1]
            nu, nv = max(1, round(abs(uv[2] - uv[0]))), max(1, round(abs(uv[3] - uv[1])))
            nu, nv = min(nu, 32), min(nv, 32)
            for i in range(nu):
                for j in range(nv):
                    tu = uv[0] + (uv[2] - uv[0]) * (i + 0.5) / nu
                    tv = uv[1] + (uv[3] - uv[1]) * (j + 0.5) / nv
                    if img is None:
                        rgba = (200, 0, 200, 255)
                    else:
                        rgba = img.getpixel((min(img.width - 1, max(0, int(tu * img.width / 16))),
                                             min(img.height - 1, max(0, int(tv * img.height / 16)))))
                    if rgba[3] < 30:
                        continue
                    corners = []
                    for (a, b) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        fu, fv = a / nu, b / nv
                        p = {fixed: at}
                        p[ua] = (ulo + (uhi - ulo) * fu) if us > 0 else (uhi - (uhi - ulo) * fu)
                        p[va] = (vlo + (vhi - vlo) * fv) if vs > 0 else (vhi - (vhi - vlo) * fv)
                        q = (p["x"], p["y"], p["z"])
                        r = e.get("rotation")
                        if r:
                            q = rot_axis(q, r["axis"], r["angle"], r["origin"])
                        q = rot_y(q, yrot)
                        corners.append((q[0] + dx * 16, q[1] + dy * 16, q[2] + dz * 16))
                    n = normal
                    r = e.get("rotation")
                    if r:
                        n = rot_axis(n, r["axis"], r["angle"], (0, 0, 0))
                    n = rot_y(n, yrot, (0, 0, 0))
                    shade = 1.0 if e.get("shade") is False or e.get("shade_direction_override") else 0.62 + 0.38 * max(0.0, n[1]) + 0.12 * n[0] - 0.1 * abs(n[2])
                    out.append((corners, n, tuple(min(255, int(c * shade)) for c in rgba[:3])))
    return out


def draw(placed, view, scale):
    cam = [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)][view]  # where the camera sits, as signs
    ex = (cam[2], 0, -cam[0])  # screen right
    todo = []
    for name, dx, dy, dz, yrot in placed:
        for corners, n, rgb in quads(name, dx, dy, dz, yrot):
            if n[0] * cam[0] + n[1] * cam[1] + n[2] * cam[2] <= 0.01:
                continue
            depth = sum(c[0] * cam[0] + c[1] * cam[1] * 0.8 + c[2] * cam[2] for c in corners) / 4
            # nearer the camera is lower on the screen
            pts = [((c[0] * ex[0] + c[2] * ex[2]) * 0.866 * scale,
                    (-c[1] + (c[0] * cam[0] + c[2] * cam[2]) * 0.5) * scale) for c in corners]
            todo.append((depth, pts, rgb))
    if not todo:
        return Image.new("RGBA", (16, 16))
    xs = [p[0] for _, pts, _ in todo for p in pts]
    ys = [p[1] for _, pts, _ in todo for p in pts]
    w, h = int(max(xs) - min(xs)) + 8, int(max(ys) - min(ys)) + 8
    img = Image.new("RGBA", (w, h), (24, 26, 32, 255))
    d = ImageDraw.Draw(img)
    for _, pts, rgb in sorted(todo, key=lambda t: t[0]):
        d.polygon([(p[0] - min(xs) + 4, p[1] - min(ys) + 4) for p in pts], fill=rgb + (255,))
    return img


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = sys.argv[1:]
    view = opts[opts.index("--view") + 1] if "--view" in opts else "all"
    scale = float(opts[opts.index("--scale") + 1]) if "--scale" in opts else 6
    args = [a for a in args if a not in (view, str(scale), opts[opts.index("--scale") + 1] if "--scale" in opts else None)]
    out, placed = args[0], []
    for spec in args[1:]:
        name, _, at = spec.partition("@")
        nums = [float(v) for v in at.split(",")] if at else []
        nums += [0] * (4 - len(nums))
        placed.append((name, nums[0], nums[1], nums[2], nums[3]))
    views = [0, 1, 2, 3] if view == "all" else [int(view)]
    imgs = [draw(placed, v, scale) for v in views]
    sheet = Image.new("RGBA", (sum(i.width for i in imgs) + 8 * len(imgs), max(i.height for i in imgs)), (24, 26, 32, 255))
    x = 0
    for i in imgs:
        sheet.paste(i, (x, sheet.height - i.height))
        x += i.width + 8
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
