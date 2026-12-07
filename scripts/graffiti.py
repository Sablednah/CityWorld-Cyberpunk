"""Graffiti (owner, 2026-12-07: "we need our own graffiti for cyberpunk to show in slums even without yuu - a flat
surface covering ... If we can generate a dozen tags for it"): one block, a plate a hair thick against its wall, and a
dozen tags drawn here at thirty-two pixels to the block. The block has no state but its facing: the blockstate gives
each facing the twelve models as a list, so the game picks a tag by where the block stands (as a stepping stone picks
its outline), and a run of them along a wall is a run of different tags.

The block is a CLUTTER row in gen_blocks.py (own_model): this writes its textures, models and blockstate after that
row's own. CityWorld hangs it by the spawn files in gen_data.py (the slums' walls and alleys).
"""
import math
import os
import random

from PIL import Image, ImageDraw

MODID = "cityworld_cyberpunk"
N = 32  # pixels to the block

# A stroke alphabet on a grid four wide and six high (y down): each glyph is a list of polylines.
GLYPHS = {
    "A": [[(0, 6), (0, 2), (2, 0), (4, 2), (4, 6)], [(0, 3), (4, 3)]],
    "B": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(0, 0), (3, 0), (4, 1), (3, 3)]],
    "C": [[(4, 0), (1, 0), (0, 1), (0, 5), (1, 6), (4, 6)]],
    "D": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 1), (3, 0), (0, 0)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (4, 6), (4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(1, 0), (3, 0)], [(1, 6), (3, 6)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 4)], [(1, 3), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    "S": [[(4, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)], [(4, 1), (0, 5)]],
    "1": [[(1, 1), (2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "3": [[(0, 0), (4, 0), (2, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    "4": [[(3, 6), (3, 0), (0, 4), (4, 4)]],
    "7": [[(0, 0), (4, 0), (1, 6)]],
    "9": [[(4, 3), (1, 3), (0, 2), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6), (0, 6)]],
}

# The dozen: what each says, how it is painted (fill, outline, highlight) and in which hand.
TAGS = [
    ("R4T", (236, 64, 122), (30, 10, 40), (255, 190, 220), "bubble"),
    ("NULL", (64, 220, 255), (10, 20, 50), (210, 250, 255), "marker"),
    ("KOI", (255, 140, 40), (40, 14, 6), (255, 220, 150), "bubble"),
    ("ZER0", (170, 255, 60), (20, 40, 10), (235, 255, 200), "block"),
    ("VX9", (190, 90, 255), (24, 8, 44), (235, 200, 255), "wild"),
    ("SYN", (255, 230, 60), (50, 30, 0), (255, 250, 200), "block"),
    ("H4X", (60, 255, 170), (6, 36, 26), (200, 255, 235), "marker"),
    ("GL1T", (255, 70, 70), (40, 6, 6), (255, 200, 190), "wild"),
    ("NE0N", (255, 80, 220), (40, 6, 40), (255, 210, 245), "bubble"),
    ("D3D", (230, 230, 236), (20, 20, 26), (255, 255, 255), "block"),
    ("BYT", (90, 140, 255), (8, 14, 50), (210, 225, 255), "marker"),
    ("CHRM", (255, 190, 70), (44, 22, 4), (255, 240, 200), "wild"),
]


def _strokes(word, rnd, slant, width):
    """The word's polylines in pixels, fitted across the block with a slant and a wandering baseline."""
    gap = 1.0 if len(word) <= 3 else 1.4
    span = len(word) * 4 + (len(word) - 1) * gap
    scale = min((N - 6 - width) / span, (N - 12) / 6.0)
    x0 = (N - span * scale) / 2
    y0 = (N - 6 * scale) / 2 - 1
    lines = []
    for i, ch in enumerate(word):
        bob = rnd.uniform(-1.2, 1.2)
        tilt = rnd.uniform(-0.12, 0.12)
        for poly in GLYPHS[ch]:
            pts = []
            for gx, gy in poly:
                px = x0 + (i * (4 + gap) + gx) * scale + (6 - gy) * scale * slant + gy * tilt * scale
                py = y0 + gy * scale + bob + (gx - 2) * tilt * scale
                pts.append((px, py))
            lines.append(pts)
    return lines


def _draw(lines, width, colour):
    """The polylines at four times the size, round-ended, as a mask the size of the block."""
    big = Image.new("L", (N * 4, N * 4), 0)
    d = ImageDraw.Draw(big)
    w = max(1, round(width * 4))
    for pts in lines:
        p4 = [(x * 4, y * 4) for x, y in pts]
        d.line(p4, fill=255, width=w, joint="curve")
        for x, y in (p4[0], p4[-1]):
            d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    return big.resize((N, N), Image.BOX).point(lambda v: 255 if v >= 110 else 0)


def _grow(mask, n=1):
    out = mask.copy()
    px, src = out.load(), mask.load()
    for _ in range(n):
        src = out.copy().load()
        for y in range(N):
            for x in range(N):
                if src[x, y]:
                    continue
                if any(0 <= x + dx < N and 0 <= y + dy < N and src[x + dx, y + dy]
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = 255
    return out


def tag_image(word, fill, line, glint, hand, seed):
    rnd = random.Random("graffiti-" + word + str(seed))
    # a stroke as bold as the letters have room for: four of them across a block in the bubble hand ran together
    width = {"bubble": 3.4, "block": 2.8, "marker": 1.6, "wild": 2.3}[hand] * (1.0 if len(word) <= 3 else 0.7)
    slant = {"bubble": 0.08, "block": 0.0, "marker": 0.22, "wild": 0.18}[hand]
    lines = _strokes(word, rnd, slant, width)
    if hand == "wild":  # arrows off the ends of a few strokes
        for pts in rnd.sample(lines, min(3, len(lines))):
            (ax, ay), (bx, by) = pts[-2] if len(pts) > 1 else pts[0], pts[-1]
            ang = math.atan2(by - ay, bx - ax)
            tip = (bx + 3.2 * math.cos(ang), by + 3.2 * math.sin(ang))
            lines.append([(bx, by), tip])
            for side in (2.5, -2.5):
                lines.append([tip, (tip[0] - 2.2 * math.cos(ang + side), tip[1] - 2.2 * math.sin(ang + side))])
    core = _draw(lines, width, fill)
    outline = _grow(core, 1)
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = img.load()
    cm, om = core.load(), outline.load()
    # overspray: a faint mist round the letters, then the outline, then the fill shaded top to bottom
    for _ in range(90):
        x, y = rnd.randrange(N), rnd.randrange(N)
        near = any(0 <= x + dx < N and 0 <= y + dy < N and om[x + dx, y + dy]
                   for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2))
        if near and not om[x, y]:
            px[x, y] = fill + (90,)
    for y in range(N):
        for x in range(N):
            if om[x, y] and not cm[x, y]:
                px[x, y] = line + (255,)
            elif cm[x, y]:
                t = y / N
                c = tuple(max(0, min(255, int(v * (1.08 - 0.3 * t)) + rnd.randint(-8, 8))) for v in fill)
                px[x, y] = c + (255,)
    # a highlight on the top edge of each stroke (not for a thin marker)
    if hand != "marker":
        for y in range(1, N):
            for x in range(N):
                if cm[x, y] and not cm[x, y - 1] and rnd.random() < 0.7:
                    px[x, y] = glint + (255,)
    # drips: a few runs of paint down from the letters' feet
    for _ in range(rnd.randint(2, 4)):
        feet = [(x, y) for y in range(N - 1) for x in range(N) if cm[x, y] and not cm[x, y + 1]]
        if not feet:
            break
        x, y = rnd.choice(feet)
        for k in range(1, rnd.randint(2, 6)):
            if y + k >= N:
                break
            px[x, y + k] = fill + (255,) if k < 4 or rnd.random() < 0.5 else fill + (170,)
    return img


def graffiti(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block/graffiti")
    os.makedirs(tex, exist_ok=True)
    models = []
    for i, (word, fill, line, glint, hand) in enumerate(TAGS):
        name = f"tag_{i:02d}"
        tag_image(word, fill, line, glint, hand, i).save(os.path.join(tex, name + ".png"))
        t = f"{MODID}:block/graffiti/{name}"
        # a plate a hair thick, its back flat on the wall (+z), the picture on its front (-z): a model faces north
        write(os.path.join(assets, "models/block/graffiti", name + ".json"), {
            "parent": "minecraft:block/block", "render_type": "minecraft:cutout", "ambientocclusion": False,
            "textures": {"tag": t, "particle": t},
            "elements": [{"from": [0, 0, 15.95], "to": [16, 16, 16],
                          "faces": {"north": {"texture": "#tag", "uv": [0, 0, 16, 16]}}}]})
        models.append(f"{MODID}:block/graffiti/{name}")
    # the block's own model is the first tag; the item is a flat picture of it, as a painting's is
    write(os.path.join(assets, "models/block/graffiti.json"), {"parent": models[0]})
    write(os.path.join(assets, "models/item/graffiti.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:block/graffiti/tag_00"}})
    write(os.path.join(assets, "items/graffiti.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/graffiti"}})
    variants = {}
    for facing, rot in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        variants[f"facing={facing}"] = [dict({"model": m}, **({"y": rot} if rot else {})) for m in models]
    write(os.path.join(assets, "blockstates/graffiti.json"), {"variants": variants})
    return []


if __name__ == "__main__":  # a contact sheet, eight times the size, to look at the dozen
    sheet = Image.new("RGBA", (N * 4 * 8, N * 3 * 8), (70, 72, 76, 255))
    for i, (word, fill, line, glint, hand) in enumerate(TAGS):
        im = tag_image(word, fill, line, glint, hand, i).resize((N * 8, N * 8), Image.NEAREST)
        sheet.alpha_composite(im, ((i % 4) * N * 8, (i // 4) * N * 8))
    sheet.save(os.environ.get("OUT", "graffiti_sheet.png"))
