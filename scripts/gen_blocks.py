#!/usr/bin/env python3
"""Generate every plain block of the mod from ONE table: the 16x16 textures (drawn here, seeded, so a re-run
gives the same pixels), blockstates, block and item models, loot tables, the mineable tag, the lang file and
the Java registry class. Run from the repo root:  python3 scripts/gen_blocks.py

The textures are placeholders drawn by code: readable shapes and the right colours, so the city can be judged
before anyone paints. Replace a PNG by hand and mark the block  "art": "hand"  below, and a re-run leaves it be.
"""
import json
import os
import random

from PIL import Image

import fire_escape
import wall_kit
import rail_kit
import street_kit
import halls
import hover_shells
import chemicals
import roadside
import rooms
import strip_lights
import trains
import billboards
import text_signs

MODID = "cityworld_cyberpunk"
PKG = "com/sablednah/cityworldcyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)
DATA = os.path.join(ROOT, "src/main/resources/data")
JAVA = os.path.join(ROOT, "src/main/java/com/sablednah/cityworldcyberpunk")
# the City Kit's eight chemicals, as this look has them: a name, a tint, the colour a map shows
CHEMICALS = {
    "green": ("Green", (120, 255, 60), "COLOR_LIGHT_GREEN"), "yellow": ("Yellow", (255, 240, 60), "COLOR_YELLOW"),
    "orange": ("Orange", (255, 150, 40), "COLOR_ORANGE"), "red": ("Red", (255, 56, 64), "COLOR_RED"),
    "pink": ("Pink", (255, 96, 200), "COLOR_MAGENTA"), "purple": ("Purple", (186, 92, 255), "COLOR_PURPLE"),
    "blue": ("Blue", (56, 104, 255), "COLOR_BLUE"), "cyan": ("Cyan", (70, 240, 255), "COLOR_CYAN"),
}

# kind: metal | concrete | glass | neon.  light: block light level.  The palette roles are what the datapack's
# tags use the block for (see scripts/gen_data.py); nothing here knows about CityWorld.
BLOCKS = [
    # -- towers and corporate
    dict(id="dark_metal_panel", name="Dark Metal Panel", kind="metal", draw="panel", base=(38, 42, 52)),
    dict(id="gunmetal_plating", name="Gunmetal Plating", kind="metal", draw="plating", base=(58, 62, 70)),
    dict(id="ribbed_steel", name="Ribbed Steel", kind="metal", draw="ribbed", base=(72, 78, 86)),
    dict(id="carbon_panel", name="Carbon Panel", kind="metal", draw="carbon", base=(22, 23, 27)),
    dict(id="smoked_glass", name="Smoked Glass", kind="glass", draw="glass", base=(18, 20, 26), alpha=150),
    dict(id="corporate_glass", name="Corporate Glass", kind="glass", draw="glass", base=(14, 28, 46), alpha=165),
    dict(id="amber_glass", name="Amber Glass", kind="glass", draw="glass", base=(92, 54, 14), alpha=150),
    # clear, and no edge to a pane of it: blocks of it side by side are one sheet (owner, 2026-11-27: "make up a
    # seamless glass ... a pane and a block version for building use"; its pane is scripts/hologram.py's)
    dict(id="seamless_glass", name="Seamless Glass", kind="glass", draw="seamless", base=(176, 214, 232), alpha=36),
    # -- the wealthy districts: clean, bright, seamless (owner, 2026-11-26: "more sleek ... so the zoning is clearer")
    dict(id="white_composite_panel", name="White Composite Panel", kind="metal", draw="sleek", base=(224, 228, 232)),
    dict(id="chrome_plating", name="Chrome Plating", kind="metal", draw="sleek", base=(170, 180, 192)),
    dict(id="obsidian_panel", name="Obsidian Panel", kind="metal", draw="sleek", base=(20, 22, 30)),
    dict(id="mirror_glass", name="Mirror Glass", kind="glass", draw="glass", base=(120, 160, 190), alpha=185),
    # -- the sprawl
    dict(id="grimy_concrete", name="Grimy Concrete", kind="concrete", draw="grime", base=(96, 96, 92)),
    dict(id="dark_concrete", name="Dark Concrete", kind="concrete", draw="grime", base=(54, 55, 58)),
    dict(id="stained_concrete", name="Stained Concrete", kind="concrete", draw="stained", base=(84, 82, 74)),
    dict(id="grimy_tiles", name="Grimy Tiles", kind="concrete", draw="tiles", base=(104, 110, 108)),
    dict(id="rusted_panel", name="Rusted Panel", kind="metal", draw="rust", base=(104, 62, 38)),
    dict(id="rusted_ribbed_steel", name="Rusted Ribbed Steel", kind="metal", draw="rustribbed", base=(96, 70, 52)),
    dict(id="patched_sheet_metal", name="Patched Sheet Metal", kind="metal", draw="patched", base=(86, 90, 92)),
    dict(id="vent_grille", name="Vent Grille", kind="metal", draw="grille", base=(46, 48, 54)),
    # -- streets: the road is the kit CityWorld finds by name from its surface (asphalt -> asphalt_manhole ...)
    dict(id="asphalt", name="Asphalt", kind="concrete", draw="asphalt", base=(30, 31, 34)),
    dict(id="asphalt_manhole", name="Asphalt Manhole", kind="metal", draw="manhole", base=(30, 31, 34)),
    # -- the railway: what a train in automatic mode stops over (entity/RailTrainEntity; scripts/trains.py's STOPS).
    # CityWorld lays one under the rail at every stop of this look's worlds (gen_data.py's POOLS): the bed's own
    # dark concrete with a line of the track's light let into it, cyan where a train goes on, amber where it turns
    dict(id="station_marker", name="Guideway Stop Marker", kind="concrete", draw="stopmark", base=(54, 55, 58),
         mark=(80, 235, 255)),
    dict(id="terminus_marker", name="Guideway Terminus Marker", kind="concrete", draw="stopmark", base=(54, 55, 58),
         mark=(255, 150, 40), barred=True),
    dict(id="paving_slabs", name="Paving Slabs", kind="concrete", draw="paving", base=(92, 94, 98)),
    dict(id="market_paving", name="Market Paving", kind="concrete", draw="setts", base=(84, 70, 66)),
    # -- municipal: marble for the civic buildings (owner: "sometimes a nice marble look")
    dict(id="white_marble", name="White Marble", kind="concrete", draw="marble", base=(226, 224, 218)),
    dict(id="polished_white_marble", name="Polished White Marble", kind="concrete", draw="marble_polished",
         base=(232, 230, 226)),
    dict(id="black_marble", name="Black Marble", kind="concrete", draw="marble", base=(30, 30, 34)),
    dict(id="polished_black_marble", name="Polished Black Marble", kind="concrete", draw="marble_polished",
         base=(24, 24, 28)),
    dict(id="green_marble", name="Green Marble", kind="concrete", draw="marble", base=(46, 84, 68)),
    # -- girder work
    dict(id="steel_truss", name="Steel Truss", kind="truss", draw="truss", base=(84, 90, 98)),
    dict(id="rusty_truss", name="Rusty Truss", kind="truss", draw="truss", base=(110, 72, 48)),
    # -- neon: full-bright colour blocks, the tube shows as a lighter core
    dict(id="pink_neon", name="Pink Neon", kind="neon", draw="neon", base=(255, 60, 170), light=15),
    dict(id="cyan_neon", name="Cyan Neon", kind="neon", draw="neon", base=(40, 235, 255), light=15),
    dict(id="purple_neon", name="Purple Neon", kind="neon", draw="neon", base=(170, 70, 255), light=15),
    dict(id="green_neon", name="Green Neon", kind="neon", draw="neon", base=(70, 255, 110), light=15),
    dict(id="amber_neon", name="Amber Neon", kind="neon", draw="neon", base=(255, 170, 40), light=15),
    dict(id="red_neon", name="Red Neon", kind="neon", draw="neon", base=(255, 50, 50), light=15),
    dict(id="blue_neon", name="Blue Neon", kind="neon", draw="neon", base=(60, 110, 255), light=15),
    dict(id="white_neon", name="White Neon", kind="neon", draw="neon", base=(235, 240, 255), light=15),
]


def clamp(v):
    return max(0, min(255, int(v)))


def shade(c, d):
    return tuple(clamp(x + d) for x in c)


def mix(a, b, t):
    return tuple(clamp(a[i] * (1 - t) + b[i] * t) for i in range(3))


def texture(block):
    rnd = random.Random(block["id"])
    base = block["base"]
    alpha = block.get("alpha", 255)
    px = [[base for _ in range(16)] for _ in range(16)]
    draw = block["draw"]

    def noise(amount):
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(px[y][x], rnd.randint(-amount, amount))

    if draw in ("panel", "carbon"):
        noise(4)
        for i in range(16):  # a seam round the edge and one across
            for (x, y) in ((i, 0), (0, i)):
                px[y][x] = shade(base, 14)
            for (x, y) in ((i, 15), (15, i)):
                px[y][x] = shade(base, -16)
            px[8][i] = shade(base, -10)
        for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):  # rivets
            px[y][x] = shade(base, 30)
        if draw == "carbon":
            for y in range(16):
                for x in range(16):
                    if (x + y) % 4 == 0:
                        px[y][x] = shade(px[y][x], 9)
    elif draw == "plating":
        noise(5)
        for y in range(16):
            for x in range(16):
                if x % 8 == 0 or y % 8 == 0:
                    px[y][x] = shade(base, -18)
                elif x % 8 == 1 or y % 8 == 1:
                    px[y][x] = shade(base, 12)
    elif draw in ("ribbed", "rustribbed"):
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, (10, 18, 4, -14)[x % 4])
        noise(4)
        if draw == "rustribbed":
            rust = (120, 62, 30)
            for _ in range(26):
                x, y = rnd.randrange(16), rnd.randrange(16)
                for dy in range(rnd.randint(1, 5)):
                    if y + dy < 16:
                        px[y + dy][x] = mix(px[y + dy][x], rust, 0.7)
    elif draw == "rust":
        noise(14)
        dark = (60, 34, 22)
        for _ in range(18):
            x, y = rnd.randrange(16), rnd.randrange(16)
            for dy in range(rnd.randint(1, 4)):
                for dx in range(rnd.randint(1, 3)):
                    px[(y + dy) % 16][(x + dx) % 16] = mix(px[(y + dy) % 16][(x + dx) % 16], dark, 0.6)
        for i in range(16):
            px[0][i] = shade(px[0][i], -22)
            px[i][0] = shade(px[i][0], -12)
    elif draw == "patched":
        noise(6)
        for (x0, y0, w, h, d) in ((1, 1, 7, 6, 12), (9, 3, 6, 8, -12), (2, 9, 6, 6, -6)):
            for y in range(y0, min(16, y0 + h)):
                for x in range(x0, min(16, x0 + w)):
                    edge = x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1)
                    px[y][x] = shade(base, d - (16 if edge else 0))
    elif draw == "grille":
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, 14 if y % 3 == 0 else (-26 if y % 3 == 1 else -6))
        for i in range(16):
            for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
                px[y][x] = shade(base, 22)
    elif draw in ("grime", "stained"):
        noise(7)
        streak = shade(base, -34) if draw == "grime" else (70, 58, 34)
        for _ in range(7 if draw == "grime" else 11):  # drips down from the top
            x = rnd.randrange(16)
            for y in range(rnd.randint(3, 12)):
                px[y][x] = mix(px[y][x], streak, 0.55 - y * 0.03)
    elif draw == "stopmark":
        noise(7)
        dim = mix(base, block["mark"], 0.7)
        for i in range(3, 13):  # a square of light let into the concrete (and at a terminus a bar across it)
            for (x, y) in ((i, 3), (i, 12), (3, i), (12, i)):
                px[y][x] = dim
        for i in range(6, 10):
            for j in range(6, 10):
                px[j][i] = block["mark"]
        if block.get("barred"):
            for i in range(3, 13):
                px[7][i] = px[8][i] = block["mark"]
    elif draw == "tiles":
        noise(5)
        for y in range(16):
            for x in range(16):
                if x % 4 == 0 or y % 4 == 0:
                    px[y][x] = shade(base, -40)
        for _ in range(5):
            x, y = rnd.randrange(4) * 4 + 1, rnd.randrange(4) * 4 + 1
            for dy in range(3):
                for dx in range(3):
                    px[y + dy][x + dx] = shade(px[y + dy][x + dx], -22)
    elif draw in ("marble", "marble_polished"):
        noise(3)
        vein = shade(base, -60) if base[0] > 128 else shade(base, 70)
        if base[1] > base[0] + 20:
            vein = (200, 214, 200)
        for _ in range(3):  # veins wandering across
            x, y = rnd.randrange(16), 0
            while y < 16:
                px[y][x % 16] = mix(px[y][x % 16], vein, 0.55)
                x += rnd.choice((-1, 0, 1, 1))
                y += 1
        if draw == "marble_polished":
            for i in range(16):
                for (x, y) in ((i, 0), (0, i)):
                    px[y][x] = shade(px[y][x], 18)
                for (x, y) in ((i, 15), (15, i)):
                    px[y][x] = shade(px[y][x], -18)
    elif draw == "asphalt":
        noise(5)
        for _ in range(30):  # stones in the tar
            x, y = rnd.randrange(16), rnd.randrange(16)
            px[y][x] = shade(base, rnd.choice((14, 20, -8)))
    elif draw == "manhole":
        for y in range(16):
            for x in range(16):
                px[y][x] = shade((30, 31, 34), rnd.randint(-4, 4))
                d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
                if d < 6.5:
                    px[y][x] = shade((52, 52, 54), 10 if (x + y) % 3 == 0 else -4)
                if 6.5 <= d < 7.5:
                    px[y][x] = (70, 70, 72)
    elif draw == "paving":
        noise(4)
        for y in range(16):
            for x in range(16):
                if x % 8 == 0 or y % 8 == 0:
                    px[y][x] = shade(base, -30)
                elif x % 8 == 1 or y % 8 == 1:
                    px[y][x] = shade(base, 8)
        for _ in range(6):  # chewing gum and stains
            x, y = rnd.randrange(16), rnd.randrange(16)
            px[y][x] = shade(base, -22)
    elif draw == "setts":
        noise(6)
        for y in range(16):
            for x in range(16):
                offset = 2 if (y // 4) % 2 else 0
                if y % 4 == 0 or (x + offset) % 4 == 0:
                    px[y][x] = shade(base, -34)
    elif draw == "sleek":  # a clean panel: a soft sheen top to bottom, one hairline seam, nothing else
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, 8 - y + rnd.randint(-1, 1))
        for i in range(16):
            px[15][i] = shade(base, -22)
            px[i][15] = shade(base, -14)
            px[0][i] = shade(base, 16)
    elif draw == "truss":
        for y in range(16):
            for x in range(16):
                frame = x < 2 or x > 13 or y < 2 or y > 13
                brace = abs(x - y) < 2 or abs(x - (15 - y)) < 2
                px[y][x] = shade(base, rnd.randint(-5, 5) + (10 if frame else 0)) if (frame or brace) else None
                if px[y][x] is not None and base[0] > base[2] and rnd.random() < 0.3:
                    px[y][x] = mix(px[y][x], (96, 50, 26), 0.6)
    elif draw == "glass":
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, 4 if (x + y) % 7 == 0 else 0)
        for i in range(16):
            for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
                px[y][x] = shade(base, -10)
        for i in range(3, 7):  # one glint
            px[i][12 - i + 3] = shade(base, 40)
    elif draw == "seamless":  # one even tint, a glint, nothing at the edges
        for y in range(16):
            for x in range(16):
                px[y][x] = base
        for i in range(4, 8):
            px[i][15 - i] = shade(base, 30)
    elif draw == "neon":
        glow = mix(base, (255, 255, 255), 0.55)
        for y in range(16):
            for x in range(16):
                d = min(x, y, 15 - x, 15 - y)
                px[y][x] = mix(shade(base, -40), base, min(1.0, d / 2.0)) if d < 2 else (glow if 5 <= d else base)
    img = Image.new("RGBA", (16, 16))
    edge_alpha = 255 if draw != "glass" else min(255, alpha + 70)
    for y in range(16):
        for x in range(16):
            a = edge_alpha if (draw == "glass" and (x in (0, 15) or y in (0, 15))) else alpha
            img.putpixel((x, y), (0, 0, 0, 0) if px[y][x] is None else px[y][x] + (a,))
    return img


# Neon signs: one block per colour, DESIGNS designs each (a block state). Strokes on a clear ground, drawn by code.
SIGN_COLOURS = [("pink", (255, 60, 170)), ("cyan", (40, 235, 255)), ("purple", (170, 70, 255)),
                ("green", (70, 255, 110)), ("amber", (255, 170, 40)), ("red", (255, 50, 50)),
                ("blue", (60, 110, 255)), ("white", (235, 240, 255))]
# ...and designs someone drew (art/signs/*.png: white tube, grey edge, clear ground; the first batch 2026-12-01,
# forty pictograms and marks), each tinted to every colour. A design is a block state, so the count goes to the
# Java too (CyberBlocks.SIGN_DESIGNS, which block/NeonSignBlock reads).
DRAWN_SIGNS = sorted(__import__("glob").glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "signs", "*.png")))
CODE_SIGNS = 8
SIGN_DESIGNS = CODE_SIGNS + len(DRAWN_SIGNS)
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))


def sign_texture(colour, design):
    """Strokes that read as writing without being any: two or three made-up characters, some designs framed.
    Past the eight drawn here, a design someone drew, its white the tube's bright core and its grey the tube."""
    if design >= CODE_SIGNS:
        art = Image.open(DRAWN_SIGNS[design - CODE_SIGNS]).convert("RGBA")
        out = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        core, tube = mix(colour, (255, 255, 255), 0.6), mix(colour, (0, 0, 0), 0.2)
        for y in range(16):
            for x in range(16):
                r, g, b, a = art.getpixel((x, y))
                if a > 127:
                    out.putpixel((x, y), (core if r > 220 else tube) + (255,))
        return out
    rnd = random.Random(f"sign-{design}")  # the same strokes in every colour
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    lit = set()

    def stroke(x0, y0, x1, y1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                if 0 <= x < 16 and 0 <= y < 16:
                    lit.add((x, y))

    framed = False  # the frame is the board's now: drawn round its outside edges (sign_models)
    vertical = design % 2 == 1  # a column of characters, as on a blade sign
    lo, hi = (2, 13) if framed else (1, 14)
    if framed:
        stroke(0, 0, 15, 0), stroke(0, 15, 15, 15), stroke(0, 0, 0, 15), stroke(15, 0, 15, 15)
    count = 3 if not framed else 2
    span = (hi - lo + 1) // count
    for k in range(count):
        a0 = lo + k * span
        a1 = a0 + span - 2
        b0, b1 = (lo + 2, hi - 2) if vertical else (lo, hi)
        # a character: a few bars inside its cell
        for _ in range(rnd.randint(3, 5)):
            if rnd.random() < 0.5:  # a bar along the cell
                t = rnd.randint(b0, b1)
                c0, c1 = sorted((rnd.randint(a0, a1), rnd.randint(a0, a1)))
                c1 = max(c1, c0 + 1)
                stroke(*((t, c0, t, min(c1, a1)) if vertical else (c0, t, min(c1, a1), t)))
            else:  # a bar across it
                t = rnd.randint(a0, a1)
                c0, c1 = sorted((rnd.randint(b0, b1), rnd.randint(b0, b1)))
                c1 = max(c1, c0 + 2)
                stroke(*((c0, t, min(c1, b1), t) if vertical else (t, c0, t, min(c1, b1))))
    core = mix(colour, (255, 255, 255), 0.6)
    for (x, y) in lit:
        img.putpixel((x, y), core + (255,))
    for (x, y) in lit:  # a dimmer halo beside each stroke, so a tube has a glow and thin strokes do not vanish
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 16 and 0 <= ny < 16 and (nx, ny) not in lit:
                img.putpixel((nx, ny), mix(colour, (0, 0, 0), 0.35) + (255,))
    return img


def signs(lang):
    """One block per colour: eight designs, and the edges a board of several shares (NeonSignBlock)."""
    ids = []
    back = os.path.join(ASSETS, "textures/block/sign/backing.png")
    os.makedirs(os.path.dirname(back), exist_ok=True)
    rnd = random.Random("sign-backing")
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), shade((20, 21, 26), rnd.randint(-3, 3)) + (255,))
    img.save(back)
    backing = f"{MODID}:block/sign/backing"
    # the edges, facing north (front toward -z): left is the viewer's, clockwise of north = east = +x
    edges = {"up": (0, 15, 14.8, 16, 16, 15), "down": (0, 0, 14.8, 16, 1, 15),
             "left": (15, 0, 14.8, 16, 16, 15), "right": (0, 0, 14.8, 1, 16, 15)}
    for name, colour in SIGN_COLOURS:
        bid = f"{name}_neon_sign"
        ids.append(bid)
        tube = os.path.join(ASSETS, "textures/block/sign", f"{name}_tube.png")
        Image.new("RGBA", (16, 16), mix(colour, (255, 255, 255), 0.55) + (255,)).save(tube)
        parts = []
        for d in range(SIGN_DESIGNS):
            tex = os.path.join(ASSETS, "textures/block/sign", f"{name}_{d}.png")
            sign_texture(colour, d).save(tex)
            # a dark plate against the wall and the lit strokes a hair in front of it
            write(os.path.join(ASSETS, "models/block/sign", f"{name}_{d}.json"), {
                "parent": "minecraft:block/block",
                "render_type": "minecraft:cutout",
                "textures": {"face": f"{MODID}:block/sign/{name}_{d}", "back": backing, "particle": backing},
                "elements": [
                    {"from": [0, 0, 15], "to": [16, 16, 16],
                     "faces": {f: {"texture": "#back"} for f in ("north", "south", "up", "down", "west", "east")}},
                    {"from": [0, 0, 14.9], "to": [16, 16, 14.9], "light_emission": 15, "shade": False,
                     "faces": {"north": {"texture": "#face"}}},
                ],
            })
            # a failing sign (its tube stutters two or three times and holds): the same design on a texture of
            # two frames, lit and dim, on the slow beat the failing neon blocks keep. Not red; and with "steady
            # lights" the resource pack inside the jar lays a still copy over it (see flicker()).
            failing = name != "red"
            if failing:
                lit = sign_texture(colour, d)
                strip = Image.new("RGBA", (16, 32))
                strip.paste(lit, (0, 0))
                dim = Image.new("RGBA", (16, 16))
                for y in range(16):
                    for x in range(16):
                        r, g, b, a = lit.getpixel((x, y))
                        dim.putpixel((x, y), (r * 22 // 100, g * 22 // 100, b * 22 // 100, a))
                strip.paste(dim, (0, 16))
                strip.save(os.path.join(ASSETS, "textures/block/sign", f"{name}_{d}_failing.png"))
                frames = [(0, 70), (1, 4), (0, 4), (1, 4), (0, 78)] if d % 2 == 0 else [(0, 20), (1, 4), (0, 4), (1, 4),
                                                                                    (0, 4), (1, 4), (0, 120)]
                write(os.path.join(ASSETS, "textures/block/sign", f"{name}_{d}_failing.png.mcmeta"),
                      {"animation": {"frames": [{"index": i, "time": t} for i, t in frames]}})
                still = os.path.join(ROOT, "src/main/resources/resourcepacks/steady_lights/assets", MODID,
                                     "textures/block/sign")
                os.makedirs(still, exist_ok=True)
                lit.save(os.path.join(still, f"{name}_{d}_failing.png"))
                write(os.path.join(ASSETS, "models/block/sign", f"{name}_{d}_failing.json"), {
                    "parent": f"{MODID}:block/sign/{name}_{d}",
                    "textures": {"face": f"{MODID}:block/sign/{name}_{d}_failing"}})
            for facing, rot in FACINGS:
                for fails in ("false", "true"):
                    model = f"{MODID}:block/sign/{name}_{d}" + ("_failing" if fails == "true" and failing else "")
                    part = {"when": {"design": str(d), "facing": facing, "failing": fails}, "apply": {"model": model}}
                    if rot:
                        part["apply"]["y"] = rot
                    parts.append(part)
        for edge, box in edges.items():
            x0, y0, z0, x1, y1, z1 = box
            write(os.path.join(ASSETS, "models/block/sign", f"{name}_edge_{edge}.json"), {
                "parent": "minecraft:block/block",
                "textures": {"tube": f"{MODID}:block/sign/{name}_tube", "particle": f"{MODID}:block/sign/{name}_tube"},
                "elements": [{"from": [x0, y0, z0], "to": [x1, y1, z1], "light_emission": 15, "shade": False,
                              "faces": {f: {"texture": "#tube"} for f in ("north", "up", "down", "west", "east")}}],
            })
            for facing, rot in FACINGS:
                part = {"when": {edge: "false", "facing": facing}, "apply": {"model": f"{MODID}:block/sign/{name}_edge_{edge}"}}
                if rot:
                    part["apply"]["y"] = rot
                parts.append(part)
        write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"multipart": parts})
        write(os.path.join(ASSETS, "models/item", bid + ".json"),
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:block/sign/{name}_0"}})
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = name.capitalize() + " Neon Sign"
    return ids


# Street clutter: a box with a front, given facing north (front toward -z; a wall piece's back against +z = 16).
# faces: which drawn texture each face of the box takes.
CLUTTER = [
    dict(id="air_conditioner", name="Air Conditioner", box=(1, 3, 9, 15, 13, 16), light=0,
         front="ac_front", side="ac_side", top="ac_side"),
    # the small one: on a wall at head height (the tall one is VENDING below)
    dict(id="wall_vending_machine", name="Wall Vending Machine", box=(2, 1, 10, 14, 15, 16), light=8,
         front="vending_front", side="vending_side", top="vending_side", glow_front=True),
    # own_model: textures and model by wall_kit.py (a dish on its mast, aerials, boxes with vents)
    dict(id="satellite_dish", name="Satellite Dish", box=(3, 0, 5, 13, 14, 15), light=0, own_model=True),
    dict(id="whip_aerial", name="Whip Aerial", box=(5, 0, 9, 11, 16, 15), light=0, own_model=True),
    dict(id="yagi_aerial", name="Yagi Aerial", box=(6, 0, 11, 10, 13, 15), light=0, own_model=True),
    dict(id="vent_box", name="Vent Box", box=(3, 3, 10, 13, 12, 16), light=0, own_model=True),
    dict(id="exhaust_fan", name="Exhaust Fan", box=(1, 1, 9, 15, 15, 16), light=0, own_model=True),
    dict(id="junction_box", name="Junction Box", box=(4, 0, 12, 12, 14, 16), light=0, own_model=True),
    # whole: the whole picture on each face, squeezed to it. A crate is a little smaller than a block, and with
    # the picture cut to the face its straps sat off-centre and its edge boards were lost (owner, 2026-12-01:
    # "the crate lines don't line up ... full block textures on something SLIGHTLY smaller than a block").
    dict(id="crate_stack", name="Crate Stack", box=(1, 0, 1, 15, 13, 15), light=0,
         front="crate", side="crate", top="crate", whole=True),
    # (the road kit's kerb, sidewalk_step, is scripts/halls.py's: it turns corners)
    dict(id="flattened_cardboard", name="Flattened Cardboard", box=(1, 0, 1, 15, 1, 15), light=0,
         front="cardboard", side="cardboard", top="cardboard_flat"),
    # pipes and cables: a pipe runs along its wall (a row), a cable away from it (a row run across, to the far wall)
    dict(id="wall_pipe", name="Wall Pipe", box=(0, 10, 12, 16, 14, 16), light=0,
         front="pipe", side="pipe_end", top="pipe"),
    dict(id="power_cable", name="Power Cable", box=(7.5, 7, 0, 8.5, 8, 16), light=0,
         front="cable", side="cable", top="cable"),
    # what hangs from a crane, and the warning lamp on its head (models by street_kit.py): CityWorld 7.4's pools
    # fittings/crane_hook, fittings/crane_line and light/warning
    dict(id="crane_cable", name="Crane Cable", box=(7, 0, 7, 9, 16, 9), light=0, own_model=True),
    dict(id="crane_hook", name="Crane Hook", box=(5, 1, 6, 12, 16, 10), light=0, own_model=True),
    dict(id="crane_magnet", name="Lifting Magnet", box=(1, 2, 1, 15, 16, 15), light=0, own_model=True),
    dict(id="crane_grab", name="Crane Grab", box=(1, 1, 1, 15, 16, 15), light=0, own_model=True),
    dict(id="warning_light", name="Warning Light", box=(5, 0, 5, 11, 10, 11), light=7, own_model=True),
    # graffiti (owner, 2026-12-07): a plate a hair thick on its wall, one of a dozen tags by where it stands; the
    # textures, models and blockstate are graffiti.py's
    dict(id="graffiti", name="Graffiti", box=(0, 0, 15.5, 16, 16, 16), light=0, own_model=True),
    dict(id="kiosk_stool", name="Stool", box=(4, 0, 4, 12, 10, 12), light=0, own_model=True, kind="seat", seat=10),
]


import furniture
import paintings
import hologram
import creatures
import garden
import sky
import graffiti
CLUTTER += furniture.FURNITURE


def clutter_texture(kind):
    rnd = random.Random("clutter-" + kind)
    px = [[(0, 0, 0)] * 16 for _ in range(16)]

    def fill(c, jitter=5):
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(c, rnd.randint(-jitter, jitter))

    def frame(c):
        for i in range(16):
            for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
                px[y][x] = c

    if kind == "ac_front":
        fill((176, 178, 172))
        for y in range(3, 13):
            for x in range(2, 14):
                px[y][x] = (60, 62, 66) if y % 2 else (120, 122, 120)
        frame((120, 122, 118))
        px[13][12] = (60, 200, 90)
    elif kind == "ac_side":
        fill((168, 170, 164))
        frame((118, 120, 116))
        for _ in range(5):
            x = rnd.randrange(2, 14)
            for y in range(rnd.randint(4, 9), 15):
                px[y][x] = mix(px[y][x], (110, 80, 50), 0.5)
    elif kind in ("dumpster_side", "dumpster_lid"):
        base = (38, 86, 62) if kind == "dumpster_side" else (30, 34, 38)
        fill(base, 7)
        frame(shade(base, -22))
        if kind == "dumpster_side":
            for x in range(16):
                px[5][x] = shade(base, -18)
                px[10][x] = shade(base, 14)
            for _ in range(10):
                x, y = rnd.randrange(16), rnd.randrange(16)
                px[y][x] = (110, 68, 40)
    elif kind == "bag":
        fill((26, 27, 30), 4)
        for _ in range(16):
            x, y = rnd.randrange(16), rnd.randrange(16)
            px[y][x] = (62, 64, 70)
        for i in range(16):
            px[i][(i * 3) % 16] = (48, 50, 56)
    elif kind == "vending_front":
        fill((28, 30, 44), 3)
        frame((90, 96, 120))
        cans = [(255, 70, 110), (60, 220, 255), (255, 200, 60), (120, 255, 140)]
        for row in range(3):
            for col in range(4):
                c = cans[(row + col) % 4]
                for dy in range(2):
                    for dx in range(2):
                        px[2 + row * 3 + dy][2 + col * 3 + dx] = c
        for x in range(2, 14):
            px[12][x] = (200, 230, 255)
            px[13][x] = (16, 16, 22)
    elif kind == "vending_side":
        fill((34, 36, 52), 5)
        frame((70, 74, 96))
    elif kind == "bin_wall":  # the inside of a bin: dark, stained metal
        fill((44, 46, 48), 6)
        for _ in range(8):
            x = rnd.randrange(16)
            for y in range(rnd.randint(6, 12), 16):
                px[y][x] = (58, 50, 38)
    elif kind == "bin_rubbish":  # what fills it: black bags, paper, a can, a bottle
        fill((26, 27, 29), 6)
        for _ in range(7):
            cx, cy, r = rnd.randrange(16), rnd.randrange(16), rnd.randint(2, 4)
            for y in range(max(0, cy - r), min(16, cy + r)):
                for x in range(max(0, cx - r), min(16, cx + r)):
                    if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                        px[y][x] = shade((40, 42, 46), (x - cx) * 3 - (y - cy) * 3)
        for colour in ((214, 210, 196), (200, 190, 150), (120, 150, 90), (170, 60, 50), (90, 140, 170), (214, 210, 196)):
            x, y = rnd.randrange(1, 14), rnd.randrange(1, 14)
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1))[:rnd.randint(2, 4)]:
                px[y + dy][x + dx] = shade(colour, rnd.randint(-10, 10))
    elif kind == "duct":
        for y in range(16):
            for x in range(16):
                px[y][x] = shade((122, 126, 130), (12, 4, -10, -2)[x % 4] + rnd.randint(-3, 3))
        for x in range(16):
            px[0][x] = px[8][x] = (84, 88, 92)
    elif kind in ("dish", "dish_top"):
        fill((196, 198, 200), 4)
        frame((140, 142, 146))
        if kind == "dish_top":
            for y in range(4, 12):
                for x in range(4, 12):
                    d = abs(x - 7.5) + abs(y - 7.5)
                    px[y][x] = shade((170, 172, 176), int(-d * 6))
            px[7][7] = px[8][8] = (60, 62, 66)
    elif kind in ("stall_front", "stall_side", "stall_awning"):
        stripe_a, stripe_b = (190, 46, 60), (228, 222, 204)
        if kind == "stall_awning":
            for y in range(16):
                for x in range(16):
                    px[y][x] = shade(stripe_a if (x // 2) % 2 else stripe_b, rnd.randint(-6, 6))
        else:
            fill((70, 50, 36), 6)  # the counter's boards
            for y in range(0, 4):  # the awning's edge across the top
                for x in range(16):
                    px[y][x] = shade(stripe_a if (x // 2) % 2 else stripe_b, rnd.randint(-6, 6))
            for x in range(16):
                px[10][x] = (44, 30, 22)
            if kind == "stall_front":
                for y in range(4, 10):  # the lit opening over the counter
                    for x in range(1, 15):
                        px[y][x] = (255, 214, 130) if (x + y) % 5 else (255, 240, 190)
                for x in (3, 7, 11):  # what is on sale
                    px[9][x] = (230, 80, 60)
                    px[9][x + 1] = (90, 200, 120)
    elif kind == "can_rim":
        fill((132, 138, 140), 4)
        for x in range(16):
            px[0][x] = (168, 172, 174)
            px[15][x] = (70, 74, 76)
    elif kind in ("can_side", "can_lid"):
        base = (104, 110, 112)
        fill(base, 6)
        if kind == "can_side":
            for y in range(16):
                for x in range(16):
                    px[y][x] = shade(base, (10, 2, -10, -2)[x % 4] + rnd.randint(-3, 3))
            for x in range(16):
                px[5][x] = shade(base, -30)  # the band under the lid (the body shows rows 4-16)
                px[6][x] = shade(base, 14)
                px[15][x] = shade(base, -34)  # the foot
        else:
            frame(shade(base, -22))
            for x in range(5, 11):
                px[7][x] = px[8][x] = shade(base, 24)  # the handle
        for _ in range(8):
            x, y = rnd.randrange(16), rnd.randrange(16)
            px[y][x] = mix(px[y][x], (96, 70, 44), 0.5)
    elif kind == "vending_upper":
        fill((28, 30, 44), 3)
        frame((90, 96, 120))
        for y in range(3, 9):  # the lit name panel
            for x in range(2, 14):
                px[y][x] = (255, 70, 150) if (x + y) % 7 else (255, 180, 220)
        for y in range(10, 14):
            for x in range(3, 13):
                px[y][x] = (40, 200, 255) if x % 3 else (16, 16, 22)
    elif kind in ("cardboard", "cardboard_flat", "cardboard_crumpled"):
        base = (164, 124, 78)
        fill(base, 8)
        for x in range(16):
            px[7][x] = shade(base, -30)  # the tape / the fold
        if kind == "cardboard_crumpled":
            for _ in range(10):
                x, y = rnd.randrange(16), rnd.randrange(16)
                for d in range(rnd.randint(2, 5)):
                    if x + d < 16:
                        px[y][x + d] = shade(base, -36)
            for _ in range(6):
                x, y = rnd.randrange(16), rnd.randrange(16)
                px[y][x] = (84, 70, 52)  # wet
        if kind == "cardboard_flat":
            for y in range(16):
                px[y][7] = shade(base, -24)
    elif kind in ("pipe", "pipe_end"):
        base = (88, 92, 96)
        fill(base, 4)
        if kind == "pipe":
            for x in range(16):
                for y in range(16):
                    px[y][x] = shade(base, (14, 8, 0, -8, -16, -10, 0, 6)[y % 8] + rnd.randint(-3, 3))
            for y in range(16):
                px[y][12] = shade(base, -30)  # a joint
        else:
            frame((60, 62, 66))
    elif kind == "cable":
        fill((16, 16, 18), 3)
    elif kind in ("stall_canopy", "stall_banner", "stall_counter", "stall_goods", "stall_light"):
        stripe_a, stripe_b = (170, 34, 46), (40, 40, 48)
        if kind == "stall_canopy":
            for y in range(16):
                for x in range(16):
                    px[y][x] = shade(stripe_a if (x // 4) % 2 else stripe_b, rnd.randint(-6, 6))
        elif kind == "stall_banner":
            fill((60, 24, 30), 4)
            for y in range(4, 12):  # a character on the cloth
                for x in range(5, 11):
                    if x == 7 or y in (6, 9) or (x == 9 and y > 8):
                        px[y][x] = (228, 210, 170)
        elif kind == "stall_counter":
            fill((62, 58, 56), 5)
            for x in range(16):
                px[0][x] = (150, 140, 120)
                px[1][x] = (110, 100, 86)
        elif kind == "stall_goods":
            fill((40, 30, 24), 4)
            cols = [(230, 80, 60), (90, 200, 120), (255, 200, 60), (240, 240, 230)]
            for x in range(1, 15, 3):
                for y in range(4, 12, 3):
                    c = cols[(x + y) % 4]
                    px[y][x] = px[y][x + 1] = px[y + 1][x] = px[y + 1][x + 1] = c
        else:
            fill((255, 226, 170), 3)
    elif kind == "crate":
        fill((120, 88, 52), 6)
        frame((74, 52, 30))
        for i in range(16):
            px[i][7] = px[7][i] = (84, 60, 34)
            px[i][i] = shade(px[i][i], -18)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), px[y][x] + (255,))
    return img


def clutter(lang):
    ids = []
    drawn = set()
    for c in CLUTTER:
        bid = c["id"]
        ids.append(bid)
        if c.get("own_model"):
            write_clutter_state(lang, bid, c["name"], c.get("kind"))
            continue
        for kind in (c["front"], c["side"], c["top"]):
            if kind not in drawn:
                drawn.add(kind)
                tex = os.path.join(ASSETS, "textures/block/clutter", kind + ".png")
                os.makedirs(os.path.dirname(tex), exist_ok=True)
                clutter_texture(kind).save(tex)
        x0, y0, z0, x1, y1, z1 = c["box"]
        t = lambda k: f"{MODID}:block/clutter/{c[k]}"
        uv = {"uv": [0, 0, 16, 16]} if c.get("whole") else {}
        front = dict({"texture": "#front"}, **uv)
        element = {
            "from": [x0, y0, z0], "to": [x1, y1, z1],
            "faces": {"north": front, "south": dict({"texture": "#side"}, **uv), "west": dict({"texture": "#side"}, **uv),
                      "east": dict({"texture": "#side"}, **uv), "up": dict({"texture": "#top"}, **uv),
                      "down": dict({"texture": "#top"}, **uv)},
        }
        elements = [element]
        if c.get("glow_front"):  # the lit front as its own full-bright element, a hair proud of the box (a hundredth of
            # a pixel is too little: across a street the game cannot tell the two apart, and the front flickers)
            elements.append({"from": [x0, y0, z0 - 0.06], "to": [x1, y1, z0], "light_emission": 15, "shade": False,
                             "faces": {"north": front}})
        write(os.path.join(ASSETS, "models/block", bid + ".json"), {
            "parent": "minecraft:block/block",
            "textures": {"front": t("front"), "side": t("side"), "top": t("top"), "particle": t("side")},
            "elements": elements,
        })
        write_clutter_state(lang, bid, c["name"])
    return ids


def clutter_line(c):
    """The registration of one clutter row: a plain piece, or by its kind a seat, a sofa or a storage piece."""
    box = ", ".join(str(n) for n in c["box"])
    kind = c.get("kind")
    if kind in ("seat", "sofa"):
        return '        %s("%s", %d, %s, %s);' % (kind, c["id"], c["light"], c["seat"], box)
    if kind == "storage":
        return '        storage("%s", %d, %s);' % (c["id"], c["light"], box)
    return '        clutter("%s", %d, %s);' % (c["id"], c["light"], box)


def write_clutter_state(lang, bid, name, kind=None):
    variants = {}
    # a storage piece has an open and a shut model; a sofa one for each way it turns a corner
    extra = {"storage": [("open=false", ""), ("open=true", "_open")],
             "sofa": [("shape=" + s, "" if s == "straight" else "_" + s)
                      for s in ("straight", "inner_left", "inner_right", "outer_left", "outer_right")]}.get(kind, [("", "")])
    for facing, rot in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        for state, suffix in extra:
            v = {"model": f"{MODID}:block/{bid}{suffix}"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing}" + ("," + state if state else "")] = v
    write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", bid + ".json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
    write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
    })
    lang[f"block.{MODID}.{bid}"] = name


# Fences: thin panels that join up like iron bars (the block IS vanilla's bars block with our textures). Three
# makes in three conditions, to use as an area degrades.
FENCES = [(make, cond) for make in ("chainlink", "sheet", "corrugated") for cond in ("", "worn", "rusty")]


def fence_id(make, cond):
    return (cond + "_" if cond else "") + make + "_fence"


def fence_texture(make, cond):
    rnd = random.Random(f"fence-{make}-{cond}")
    steel = {"": (150, 156, 162), "worn": (128, 130, 128), "rusty": (122, 84, 56)}[cond]
    rust = (112, 62, 34)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            if make == "chainlink":
                wire = (x + y) % 4 == 0 or (x - y) % 4 == 0
                frame = y in (0, 15)
                if not (wire or frame):
                    continue
                c = shade(steel, 18 if frame else rnd.randint(-8, 8))
            elif make == "sheet":
                c = shade(steel, rnd.randint(-5, 5) - (14 if x in (0, 15) or y in (0, 15) else 0))
                if x in (5, 10) and y not in (0, 15):
                    c = shade(c, -10)
            else:  # corrugated
                c = shade(steel, (12, 4, -12, -2)[x % 4] + rnd.randint(-3, 3))
            if cond == "worn" and rnd.random() < 0.10:
                c = mix(c, rust, 0.6)
            if cond == "rusty" and rnd.random() < 0.35:
                c = mix(c, rust, 0.7)
            img.putpixel((x, y), c + (255,))
    if cond in ("worn", "rusty") and make != "chainlink":  # streaks running down from the top edge
        for _ in range(4 if cond == "worn" else 8):
            x = rnd.randrange(16)
            for y in range(rnd.randint(3, 11)):
                img.putpixel((x, y), mix(img.getpixel((x, y))[:3], rust, 0.5) + (255,))
    return img


def fences(lang):
    ids = []
    for make, cond in FENCES:
        bid = fence_id(make, cond)
        ids.append(bid)
        tex = os.path.join(ASSETS, "textures/block/fence", bid + ".png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        fence_texture(make, cond).save(tex)
        t = f"{MODID}:block/fence/{bid}"
        for part in ("post", "side", "side_alt", "noside", "noside_alt"):
            model = {"parent": f"minecraft:block/template_glass_pane_{part}", "textures": {"pane": t, "edge": t}}
            if make == "chainlink":
                model["render_type"] = "minecraft:cutout"
            write(os.path.join(ASSETS, "models/block/fence", f"{bid}_{part}.json"), model)
        m = lambda part: f"{MODID}:block/fence/{bid}_{part}"
        write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"multipart": [
            {"apply": {"model": m("post")}},
            {"when": {"north": "true"}, "apply": {"model": m("side")}},
            {"when": {"east": "true"}, "apply": {"model": m("side"), "y": 90}},
            {"when": {"south": "true"}, "apply": {"model": m("side_alt")}},
            {"when": {"west": "true"}, "apply": {"model": m("side_alt"), "y": 90}},
            {"when": {"north": "false"}, "apply": {"model": m("noside")}},
            {"when": {"east": "false"}, "apply": {"model": m("noside_alt")}},
            {"when": {"south": "false"}, "apply": {"model": m("noside_alt"), "y": 90}},
            {"when": {"west": "false"}, "apply": {"model": m("noside"), "y": 270}},
        ]})
        write(os.path.join(ASSETS, "models/item", bid + ".json"),
              {"parent": "minecraft:item/generated", "textures": {"layer0": t}})
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = " ".join(w.capitalize() for w in bid.split("_"))
        ids.append(fence_gate(lang, bid, make, t))
    return ids


def fence_gate(lang, bid, make, t):
    """The fence's gate, drawn facing south as vanilla's are: steel posts at each end and two leaves of the
    fence's own panel, which swing back against the posts when open."""
    gid = bid + "_gate"
    post_tex = f"{MODID}:block/fence/gate_post"
    if not os.path.exists(os.path.join(ASSETS, "textures/block/fence/gate_post.png")):
        img = Image.new("RGBA", (16, 16))
        rnd = random.Random("gate_post")
        for y in range(16):
            for x in range(16):
                img.putpixel((x, y), shade((88, 92, 98), (8 if x < 8 else -8) + rnd.randint(-4, 4)) + (255,))
        img.save(os.path.join(ASSETS, "textures/block/fence/gate_post.png"))
    all6 = lambda tex, uv=None: {f: dict({"texture": tex}, **({"uv": uv} if uv else {}))
                                 for f in ("north", "south", "east", "west", "up", "down")}
    posts = [{"from": [0, 0, 7], "to": [2, 16, 9], "faces": all6("#post")},
             {"from": [14, 0, 7], "to": [16, 16, 9], "faces": all6("#post")}]

    def leaf(frm, to, u0, u1):
        f = {"north": {"texture": "#pane", "uv": [u0, 1, u1, 15]}, "south": {"texture": "#pane", "uv": [u0, 1, u1, 15]},
             "east": {"texture": "#pane", "uv": [u0, 1, u1, 15]}, "west": {"texture": "#pane", "uv": [u0, 1, u1, 15]},
             "up": {"texture": "#post"}, "down": {"texture": "#post"}}
        return {"from": frm, "to": to, "faces": f}
    closed = [leaf([2, 1, 7.5], [8, 15, 8.5], 2, 8), leaf([8, 1, 7.5], [14, 15, 8.5], 8, 14)]
    opened = [leaf([0.5, 1, 9], [1.5, 15, 15], 2, 8), leaf([14.5, 1, 9], [15.5, 15, 15], 8, 14)]
    for name, leaves in ((gid, closed), (gid + "_open", opened)):
        model = {"parent": "minecraft:block/block", "textures": {"pane": t, "post": post_tex, "particle": post_tex},
                 "elements": posts + leaves}
        if make == "chainlink":
            model["render_type"] = "minecraft:cutout"
        write(os.path.join(ASSETS, "models/block/fence", name + ".json"), model)
    variants = {}
    for facing, y in (("south", 0), ("west", 90), ("north", 180), ("east", 270)):
        for opened_ in ("false", "true"):
            v = {"model": f"{MODID}:block/fence/{gid}{'_open' if opened_ == 'true' else ''}", "uvlock": True}
            if y:
                v["y"] = y
            variants[f"facing={facing},open={opened_}"] = v
    write(os.path.join(ASSETS, "blockstates", gid + ".json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", gid + ".json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/fence/{gid}"}})
    write(os.path.join(DATA, MODID, "loot_table/blocks", gid + ".json"), {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{gid}"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
    })
    lang[f"block.{MODID}.{gid}"] = " ".join(w.capitalize() for w in gid.split("_"))
    return gid


def posts(lang):
    ids = []
    for bid, name, steel, rusty in (("steel_post", "Steel Post", (96, 102, 110), False),
                                    ("rusty_post", "Rusty Post", (112, 80, 56), True)):
        ids.append(bid)
        rnd = random.Random(bid)
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                c = shade(steel, (10, 2, -8, 0)[x % 4] + rnd.randint(-4, 4))
                if rusty and rnd.random() < 0.3:
                    c = mix(c, (96, 54, 30), 0.6)
                img.putpixel((x, y), c + (255,))
        tex = os.path.join(ASSETS, "textures/block", bid + ".png")
        img.save(tex)
        t = f"{MODID}:block/{bid}"
        write(os.path.join(ASSETS, "models/block", bid + ".json"), {
            "parent": "minecraft:block/block", "textures": {"all": t, "particle": t},
            "elements": [{"from": [6, 0, 6], "to": [10, 16, 10],
                          "faces": {f: {"texture": "#all"} for f in ("down", "up", "north", "south", "west", "east")}}]})
        write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {"": {"model": f"{MODID}:block/{bid}"}}})
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = name
    return ids


def lamp(lang):
    """The street light: one block, three shapes by where it is in its stack (LampPostBlock)."""
    bid = "street_light"
    px = Image.new("RGBA", (16, 16))
    rnd = random.Random("lamp")
    for y in range(16):
        for x in range(16):
            px.putpixel((x, y), shade((52, 56, 64), (10, 2, -8, 0)[x % 4] + rnd.randint(-3, 3)) + (255,))
    tex = os.path.join(ASSETS, "textures/block/lamp_pole.png")
    px.save(tex)
    glow = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            edge = x in (0, 15) or y in (0, 15)
            glow.putpixel((x, y), ((90, 96, 110) if edge else (236, 244, 255)) + (255,))
    glow.save(os.path.join(ASSETS, "textures/block/lamp_glow.png"))
    pole = f"{MODID}:block/lamp_pole"
    lit = f"{MODID}:block/lamp_glow"

    def box(x0, y0, z0, x1, y1, z1, texture="#pole", emit=False, faces=("down", "up", "north", "south", "west", "east")):
        e = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": {f: {"texture": texture} for f in faces}}
        if emit:
            e["light_emission"] = 15
            e["shade"] = False
        return e

    parts = {
        "base": [box(4, 0, 4, 12, 3, 12), box(6, 3, 6, 10, 16, 10)],
        "pole": [box(6, 0, 6, 10, 16, 10)],
        # the head: the pole carries up into a flat cap whose underside is the light
        "head": [box(6, 0, 6, 10, 10, 10), box(2, 10, 2, 14, 13, 14),
                 box(3, 9.9, 3, 13, 10, 13, "#lit", True, ("down",))],
    }
    for part, elements in parts.items():
        write(os.path.join(ASSETS, "models/block", f"{bid}_{part}.json"), {
            "parent": "minecraft:block/block", "textures": {"pole": pole, "lit": lit, "particle": pole},
            "elements": elements})
    write(os.path.join(ASSETS, "blockstates", bid + ".json"),
          {"variants": {f"part={part}": {"model": f"{MODID}:block/{bid}_{part}"} for part in parts}})
    write(os.path.join(ASSETS, "items", bid + ".json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}_head"}})
    write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
    })
    lang[f"block.{MODID}.{bid}"] = "Street Light"
    return [bid]


def element(box, faces, glow=False, uv=True):
    """A model element; each face's texture stretched over it (a face taller than a block needs uv given)."""
    x0, y0, z0, x1, y1, z1 = box
    e = {"from": [x0, y0, z0], "to": [x1, y1, z1],
         "faces": {f: ({"texture": t, "uv": [0, 0, 16, 16]} if uv else {"texture": t}) for f, t in faces.items()}}
    if glow:
        e["light_emission"] = 15
        e["shade"] = False
    return e


def bin_inside(x0, z0, x1, z1, top, fill_top, open_sides=()):
    """The inside of an open-topped box (a bin): one-pixel walls lining it, facing in, and a fill of rubbish
    below the rim. open_sides: walls left out (a dumpster half's shared side)."""
    els = [element((x0 + 1 if "west" not in open_sides else x0, 0, z0 + 1, x1 - 1 if "east" not in open_sides else x1,
                    fill_top, z1 - 1), {"up": "#inside"})]
    walls = {"north": ((x0, fill_top, z0, x1, top, z0 + 1), "south"),
             "south": ((x0, fill_top, z1 - 1, x1, top, z1), "north"),
             # (between those two, not on under them: their top edges fought for one plane)
             "west": ((x0, fill_top, z0 + 1, x0 + 1, top, z1 - 1), "east"),
             "east": ((x1 - 1, fill_top, z0 + 1, x1, top, z1 - 1), "west")}
    for side, (box, inward) in walls.items():
        if side not in open_sides:
            els.append(element(box, {inward: "#wall", "up": "#wall"}))
    return els


def loot_and_lang(lang, bid, name, half=None):
    entry = {"type": "minecraft:item", "name": f"{MODID}:{bid}"}
    pool = {"rolls": 1, "entries": [entry], "conditions": [{"condition": "minecraft:survives_explosion"}]}
    if half:  # a two-high block drops from its lower half only, as a door does
        pool["conditions"].append({"condition": "minecraft:block_state_property", "block": f"{MODID}:{bid}",
                                   "properties": {"half": half}})
    write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {"type": "minecraft:block", "pools": [pool]})
    lang[f"block.{MODID}.{bid}"] = name


def shaped(lang):
    """The clutter with shapes of their own: the pairing dumpster, the tall vending machine, the heap of bags."""
    for kind in ("dumpster_side", "dumpster_lid", "bag", "vending_upper"):
        tex = os.path.join(ASSETS, "textures/block/clutter", kind + ".png")
        os.makedirs(os.path.dirname(tex), exist_ok=True)
        clutter_texture(kind).save(tex)
    c = lambda k: f"{MODID}:block/clutter/{k}"
    # the dumpster: a block and a half high; a half of a double leaves out the side it shares
    side, lid = "#side", "#lid"
    for typ, (x0, x1), drop in (("single", (1, 15), None), ("left", (1, 16), "east"), ("right", (0, 15), "west")):
        body = {"north": side, "south": side, "west": side, "east": side, "down": lid}
        top = {"north": lid, "south": lid, "west": lid, "east": lid, "up": lid, "down": lid}
        if drop:
            body.pop(drop)
            top.pop(drop)
        for opened in (False, True):
            lid_el = element((x0, 20, 1, x1, 22, 15), top)
            if opened:  # the lid swung up on its hinge along the back edge
                lid_el["rotation"] = {"origin": [8, 22, 15], "axis": "x", "angle": 45}
            write(os.path.join(ASSETS, "models/block", f"dumpster_{typ}{'_open' if opened else ''}.json"), {
                "parent": "minecraft:block/block",
                "textures": {"side": c("dumpster_side"), "lid": c("dumpster_lid"), "particle": c("dumpster_side"),
                             "inside": c("bin_rubbish"), "wall": c("bin_wall")},
                "elements": [element((x0, 0, 2, x1, 20, 15), body), lid_el]
                + bin_inside(x0, 2, x1, 15, 20, 16, (drop,) if drop else ())})
    variants = {}
    for facing, rot in FACINGS:
        for typ in ("single", "left", "right"):
            for opened in ("false", "true"):
                v = {"model": f"{MODID}:block/dumpster_{typ}{'_open' if opened == 'true' else ''}"}
                if rot:
                    v["y"] = rot
                variants[f"facing={facing},open={opened},type={typ}"] = v
    write(os.path.join(ASSETS, "blockstates", "dumpster.json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", "dumpster.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/dumpster_single"}})
    loot_and_lang(lang, "dumpster", "Dumpster")
    # the vending machine: two blocks high, its front lit on both halves
    for half, top, front in (("lower", 16, "vending_front"), ("upper", 14, "vending_upper")):
        faces = {"north": "#front", "south": "#side", "west": "#side", "east": "#side", "up": "#side", "down": "#side"}
        write(os.path.join(ASSETS, "models/block", f"vending_machine_{half}.json"), {
            "parent": "minecraft:block/block",
            "textures": {"front": c(front), "side": c("vending_side"), "particle": c("vending_side")},
            "elements": [element((1, 0, 5, 15, top, 16), faces),
                         element((1, 0, 4.94, 15, top, 5), {"north": "#front"}, glow=True)]})
    variants = {}
    for facing, rot in FACINGS:
        for half in ("lower", "upper"):
            v = {"model": f"{MODID}:block/vending_machine_{half}"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing},half={half}"] = v
    write(os.path.join(ASSETS, "blockstates", "vending_machine.json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", "vending_machine.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/vending_machine_lower"}})
    loot_and_lang(lang, "vending_machine", "Vending Machine", half="lower")
    # the bags: lumps of different sizes, each tied at the top, one to four in a heap
    lumps = [(4, 0, 4, 12, 8, 12), (9, 0, 2, 15, 6, 8), (1, 0, 8, 7, 7, 15), (5, 6, 5, 11, 12, 11)]
    variants = {}
    for n in range(1, 5):
        elements = []
        for (x0, y0, z0, x1, y1, z1) in lumps[:n]:
            all6 = {f: "#bag" for f in ("north", "south", "west", "east", "up", "down")}
            elements.append(element((x0, y0, z0, x1, y1, z1), all6, uv=False))
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            elements.append(element((mx - 1, y1, mz - 1, mx + 1, y1 + 2, mz + 1), all6, uv=False))  # the tie
        write(os.path.join(ASSETS, "models/block", f"rubbish_bags_{n}.json"), {
            "parent": "minecraft:block/block", "textures": {"bag": c("bag"), "particle": c("bag")},
            "elements": elements})
        variants[f"bags={n}"] = {"model": f"{MODID}:block/rubbish_bags_{n}"}
    write(os.path.join(ASSETS, "blockstates", "rubbish_bags.json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", "rubbish_bags.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/rubbish_bags_2"}})
    loot_and_lang(lang, "rubbish_bags", "Rubbish Bags")
    # the market stall: a counter below, a canopy above with banners hanging off its front edge and lights under it
    for kind in ("stall_canopy", "stall_banner", "stall_counter", "stall_goods", "stall_light", "cardboard",
                 "cardboard_crumpled"):
        clutter_texture(kind).save(os.path.join(ASSETS, "textures/block/clutter", kind + ".png"))
    s6 = ("north", "south", "west", "east", "up", "down")
    post = lambda x: element((x, 0, 12, x + 1.5, 16, 13.5), {f: "#counter" for f in s6}, uv=False)
    write(os.path.join(ASSETS, "models/block", "market_stall_lower.json"), {
        "parent": "minecraft:block/block",
        "textures": {"counter": c("stall_counter"), "goods": c("stall_goods"), "particle": c("stall_counter")},
        "elements": [element((0, 0, 4, 16, 10, 13), {f: "#counter" for f in s6}),
                     element((1, 10, 5, 15, 11, 12), {"up": "#goods", "north": "#goods"}, glow=True),
                     post(0), post(14.5)]})
    # (the canopy, its joins and colours, the blockstate and the item: scripts/street_kit.py)
    # the garbage can, the right way up: a ribbed body with its band under the lid, a lid that overhangs it, a handle
    for kind in ("can_rim", "can_side", "can_lid", "bin_wall", "bin_rubbish"):
        clutter_texture(kind).save(os.path.join(ASSETS, "textures/block/clutter", kind + ".png"))
    side4 = lambda t, v0, v1: {f: {"texture": t, "uv": [0, v0, 16, v1]} for f in ("north", "south", "west", "east")}
    body = {"from": [3.5, 0, 3.5], "to": [12.5, 12, 12.5],
            "faces": dict(side4("#side", 4, 16), down={"texture": "#lid"})}
    lid = {"from": [3, 12, 3], "to": [13, 14, 13],
           "faces": dict(side4("#rim", 0, 2), up={"texture": "#lid"}, down={"texture": "#rim"})}
    handle = {"from": [6, 14, 7.5], "to": [10, 15, 8.5],
              "faces": dict(side4("#rim", 4, 5), up={"texture": "#rim"})}
    for opened in (False, True):
        parts = [lid, handle]
        if opened:  # lid and handle swung back on a hinge at the back of the rim
            parts = [dict(p, rotation={"origin": [8, 14, 13], "axis": "x", "angle": 45}) for p in parts]
        write(os.path.join(ASSETS, "models/block", f"garbage_can{'_open' if opened else ''}.json"), {
            "parent": "minecraft:block/block",
            "textures": {"side": c("can_side"), "lid": c("can_lid"), "rim": c("can_rim"), "particle": c("can_side"),
                         "inside": c("bin_rubbish"), "wall": c("bin_wall")},
            "elements": [body] + parts + bin_inside(3.5, 3.5, 12.5, 12.5, 12, 9)})
    variants = {}
    for facing, rot in FACINGS:
        for opened in ("false", "true"):
            v = {"model": f"{MODID}:block/garbage_can{'_open' if opened == 'true' else ''}"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing},open={opened}"] = v
    write(os.path.join(ASSETS, "blockstates", "garbage_can.json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", "garbage_can.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/garbage_can"}})
    loot_and_lang(lang, "garbage_can", "Garbage Can")
    # cardboard: boxes of three sizes, neat or crumpled (squashed lower, the wet texture), turned to any of sixteen
    # angles as a skull is: the blockstate turns by quarters, the model by the eighth-turns between (-22.5, -45,
    # +22.5 with the next quarter: an element may turn at most 45 degrees)
    piles = [(4, 4, 12, 12, 8), (9, 1, 15, 7, 6), (1, 8, 8, 15, 7)]
    variants = {}
    turns = {0: 0, 1: -22.5, 2: -45, 3: 22.5}
    for n in range(1, 4):
        for crumpled in (False, True):
            tex = "#wet" if crumpled else "#box"
            elements = []
            for k, (x0, z0, x1, z1, h) in enumerate(piles[:n]):
                h = h - 2 if crumpled else h
                elements.append(element((x0, 0, z0, x1, h, z1), {f: tex for f in s6}, uv=False))
            if n == 3:  # the third box goes on top of the first
                h = 6 if crumpled else 7
                elements[2] = element((5, 8 - (2 if crumpled else 0), 5, 11, 8 + h - (2 if crumpled else 0), 11),
                                      {f: tex for f in s6}, uv=False)
            name = f"cardboard_boxes_{n}{'_crumpled' if crumpled else ''}"
            for step, angle in turns.items():
                turned = [dict(e, rotation={"origin": [8, 8, 8], "axis": "y", "angle": angle}) if angle else e
                          for e in elements]
                write(os.path.join(ASSETS, "models/block", f"{name}_{step}.json"), {
                    "parent": "minecraft:block/block",
                    "textures": {"box": c("cardboard"), "wet": c("cardboard_crumpled"), "particle": c("cardboard")},
                    "elements": turned})
            for r in range(16):
                quarter, step = r // 4, r % 4
                if step == 3:
                    quarter += 1  # +22.5 past the next quarter
                v = {"model": f"{MODID}:block/{name}_{step}"}
                if quarter % 4:
                    v["y"] = 90 * (quarter % 4)
                variants[f"boxes={n},crumpled={'true' if crumpled else 'false'},rotation={r}"] = v
    write(os.path.join(ASSETS, "blockstates", "cardboard_boxes.json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", "cardboard_boxes.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/cardboard_boxes_2_0"}})
    loot_and_lang(lang, "cardboard_boxes", "Cardboard Boxes")
    return ["dumpster", "garbage_can", "vending_machine", "rubbish_bags", "cardboard_boxes"]


def ducts(lang):
    """The wall duct: a square duct standing a little off its wall, joined to the ducts above, below and beside it
    on the same wall (DuctBlock), so runs branch into Ts and crosses; where a run ends it turns back into the wall.
    Drawn for facing=north (the wall to the south) and turned by the blockstate."""
    clutter_texture("duct").save(os.path.join(ASSETS, "textures/block/clutter", "duct.png"))
    c = lambda k: f"{MODID}:block/clutter/{k}"
    s6 = ("north", "south", "west", "east", "up", "down")
    part = lambda name, box: write(os.path.join(ASSETS, "models/block", f"wall_duct_{name}.json"), {
        "parent": "minecraft:block/block", "textures": {"duct": c("duct"), "particle": c("duct")},
        "elements": [element(box, {f: "#duct" for f in s6}, uv=False)]})
    part("core", (5, 5, 9, 11, 11, 15))
    part("up", (5, 11, 9, 11, 16, 15))
    part("down", (5, 0, 9, 11, 5, 15))
    part("left", (11, 5, 9, 16, 11, 15))  # left = clockwise of facing: east, for facing north
    part("right", (0, 5, 9, 5, 11, 15))
    part("elbow", (5.5, 5.5, 15, 10.5, 10.5, 16))  # into the wall
    multipart = []
    for facing, rot in FACINGS:
        def apply(name):
            a = {"model": f"{MODID}:block/wall_duct_{name}"}
            if rot:
                a["y"] = rot
            return a
        multipart.append({"when": {"facing": facing}, "apply": apply("core")})
        for side in ("up", "down", "left", "right"):
            multipart.append({"when": {"facing": facing, side: "true"}, "apply": apply(side)})
        # an end (one neighbour or none) turns into the wall
        ends = [{"facing": facing, "up": "false", "down": "false", "left": "false", "right": "false"}]
        for side in ("up", "down", "left", "right"):
            w = {"facing": facing, "up": "false", "down": "false", "left": "false", "right": "false"}
            w[side] = "true"
            ends.append(w)
        multipart.append({"when": {"OR": ends}, "apply": apply("elbow")})
    write(os.path.join(ASSETS, "blockstates", "wall_duct.json"), {"multipart": multipart})
    write(os.path.join(ASSETS, "models/item", "wall_duct.json"), {
        "parent": "minecraft:block/block", "textures": {"duct": c("duct"), "particle": c("duct")},
        "elements": [element((5, 0, 9, 11, 16, 15), {f: "#duct" for f in s6}, uv=False)]})
    write(os.path.join(ASSETS, "items", "wall_duct.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/wall_duct"}})
    loot_and_lang(lang, "wall_duct", "Wall Duct")
    # the cable bracket: a small arm off the wall, the cable drawn by its block entity's renderer
    clutter_texture("pipe_end").save(os.path.join(ASSETS, "textures/block/clutter", "pipe_end.png"))
    write(os.path.join(ASSETS, "models/block", "cable_bracket.json"), {
        "parent": "minecraft:block/block", "textures": {"m": c("pipe_end"), "particle": c("pipe_end")},
        "elements": [element((6, 7, 12, 10, 10, 16), {f: "#m" for f in s6}, uv=False),
                     element((7, 6, 15, 9, 11, 16), {f: "#m" for f in s6}, uv=False)]})
    variants = {}
    for facing, rot in FACINGS:
        for size in range(3):
            v = {"model": f"{MODID}:block/cable_bracket"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing},size={size}"] = v
    write(os.path.join(ASSETS, "blockstates", "cable_bracket.json"), {"variants": variants})
    write(os.path.join(ASSETS, "items", "cable_bracket.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:block/cable_bracket"}})
    loot_and_lang(lang, "cable_bracket", "Cable Bracket")
    # paving as slabs: a pavement half a block over the road, as CityWorld's own, so a market street is a half step up
    for bid, name, full in (("paving_slab", "Paving Slab", "paving_slabs"),
                            ("market_paving_slab", "Market Paving Slab", "market_paving"),
                            ("asphalt_slab", "Asphalt Slab", "asphalt")):  # a bridge's deck and its ramps
        t = f"{MODID}:block/{full}"
        write(os.path.join(ASSETS, "models/block", bid + ".json"),
              {"parent": "minecraft:block/slab", "textures": {"bottom": t, "top": t, "side": t}})
        write(os.path.join(ASSETS, "models/block", bid + "_top.json"),
              {"parent": "minecraft:block/slab_top", "textures": {"bottom": t, "top": t, "side": t}})
        write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {
            "type=bottom": {"model": f"{MODID}:block/{bid}"}, "type=top": {"model": f"{MODID}:block/{bid}_top"},
            "type=double": {"model": f"{MODID}:block/{full}"}}})
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{
                "type": "minecraft:item", "name": f"{MODID}:{bid}",
                "functions": [{"function": "minecraft:set_count", "add": False, "count": 2, "conditions": [{
                    "condition": "minecraft:block_state_property", "block": f"{MODID}:{bid}",
                    "properties": {"type": "double"}}]}]}],
                "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        lang[f"block.{MODID}.{bid}"] = name
    return ["wall_duct", "cable_bracket", "paving_slab", "market_paving_slab", "asphalt_slab"]


def road_marks(lang):
    """Road pieces with a facing, named as CityWorld's road kit finds them from the surface: the two halves of a
    centre line (a stripe a quarter of a block wide on the edge the facing names, solid or dashed) and a zebra
    crossing cell (stripes along the facing's axis). Asphalt sides, the marking on top."""
    ids = []
    white = (226, 226, 218)
    for bid, name in (("asphalt_half_line", "Asphalt Half Line"),
                      ("asphalt_half_broken_line", "Asphalt Half Dashed Line"),
                      ("asphalt_crosswalk", "Asphalt Crossing")):
        ids.append(bid)
        img = texture(dict(id="asphalt", base=(30, 31, 34), draw="asphalt"))
        for y in range(16):
            for x in range(16):
                if bid == "asphalt_crosswalk":
                    on = (x % 8) in (2, 3, 4, 5)  # stripes running north-south, along the facing
                elif bid == "asphalt_half_line":
                    on = y < 4  # a quarter of the block on the north edge
                else:
                    on = y < 4 and x < 8
                if on:
                    img.putpixel((x, y), shade(white, random.Random(bid + str(x * 16 + y)).randint(-10, 4)) + (255,))
        tex = os.path.join(ASSETS, "textures/block", bid + ".png")
        img.save(tex)
        write(os.path.join(ASSETS, "models/block", bid + ".json"), {
            "parent": "minecraft:block/cube_bottom_top",
            "textures": {"top": f"{MODID}:block/{bid}", "bottom": f"{MODID}:block/asphalt",
                         "side": f"{MODID}:block/asphalt"}})
        variants = {}
        for facing, rot in FACINGS:
            v = {"model": f"{MODID}:block/{bid}"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing}"] = v
        write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": variants})
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        loot_and_lang(lang, bid, name)
    return ids


# Failing tubes: a neon block that blinks two or three times and then holds, on a slow shared beat. Not red (a
# flashing red is the worst of them: PLAN.md), never faster than an on-off of eight ticks. "Steady lights" swaps
# these textures, and the warning lamp's, for still ones: a resource pack inside the jar that the client lays over
# everything while that choice is on (CyberpunkClient).
FAILING = [("pink", 0), ("cyan", 1), ("purple", 0), ("green", 1), ("amber", 0), ("blue", 1), ("white", 0)]


def flicker(lang):
    ids = []
    steady = os.path.join(ROOT, "src/main/resources/resourcepacks/steady_lights")
    write(os.path.join(steady, "pack.mcmeta"), {"pack": {
        "description": "CityWorld: Cyberpunk - steady lights", "min_format": 75, "max_format": 75}})
    still = os.path.join(steady, "assets", MODID, "textures/block")
    os.makedirs(os.path.join(still, "clutter"), exist_ok=True)
    for colour, beat in FAILING:
        base = next(b for b in BLOCKS if b["id"] == f"{colour}_neon")
        bid = f"failing_{colour}_neon"
        ids.append(bid)
        on = texture(base)
        off = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                r, g, b, a = on.getpixel((x, y))
                off.putpixel((x, y), (r * 28 // 100, g * 28 // 100, b * 28 // 100, a))
        strip = Image.new("RGBA", (16, 32))
        strip.paste(on, (0, 0))
        strip.paste(off, (0, 16))
        strip.save(os.path.join(ASSETS, "textures/block", bid + ".png"))
        on.save(os.path.join(still, bid + ".png"))
        # two beats, half a cycle apart, so a street's failing tubes are not all one blink: 160 ticks each
        frames = ([(0, 104), (1, 4), (0, 4), (1, 4), (0, 44)] if beat == 0
                  else [(0, 24), (1, 4), (0, 4), (1, 4), (0, 4), (1, 4), (0, 116)])
        write(os.path.join(ASSETS, "textures/block", bid + ".png.mcmeta"),
              {"animation": {"frames": [{"index": i, "time": t} for i, t in frames]}})
        write(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {"": {"model": f"{MODID}:block/{bid}"}}})
        write(os.path.join(ASSETS, "models/block", bid + ".json"), {
            "parent": "minecraft:block/block",
            "textures": {"all": f"{MODID}:block/{bid}", "particle": f"{MODID}:block/{bid}"},
            "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "light_emission": 15, "shade": False,
                          "faces": {f: {"texture": "#all", "cullface": f}
                                    for f in ("down", "up", "north", "south", "west", "east")}}]})
        write(os.path.join(ASSETS, "items", bid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                                                  "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        lang[f"block.{MODID}.{bid}"] = f"Failing {colour.capitalize()} Neon"
    # the warning lamp held lit
    lens = Image.open(os.path.join(ASSETS, "textures/block/clutter/warning_lens.png"))
    lens.crop((0, 32, 16, 48)).save(os.path.join(still, "clutter", "warning_lens.png"))
    return ids


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f, indent=2)
            f.write("\n")


def main():
    lang = {"itemGroup." + MODID: "CityWorld: Cyberpunk"}
    for b in BLOCKS:
        bid = b["id"]
        tex = os.path.join(ASSETS, "textures/block", bid + ".png")
        if b.get("art") != "hand":
            os.makedirs(os.path.dirname(tex), exist_ok=True)
            texture(b).save(tex)
        write(os.path.join(ASSETS, "blockstates", bid + ".json"),
              {"variants": {"": {"model": f"{MODID}:block/{bid}"}}})
        model = {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MODID}:block/{bid}"}}
        if b["kind"] == "glass":
            model["render_type"] = "minecraft:translucent"
            if b.get("draw") == "seamless":  # no shading into corners either: that drew every block's outline
                model["ambientocclusion"] = False
        if b["kind"] == "truss":
            model["render_type"] = "minecraft:cutout"
        if b["kind"] == "neon":
            # full-bright faces whatever the light around them (model "light_emission", Minecraft 1.21.2+)
            model = {
                "parent": "minecraft:block/block",
                "textures": {"all": f"{MODID}:block/{bid}", "particle": f"{MODID}:block/{bid}"},
                "elements": [{
                    "from": [0, 0, 0], "to": [16, 16, 16], "light_emission": 15, "shade": False,
                    "faces": {f: {"texture": "#all", "cullface": f}
                              for f in ("down", "up", "north", "south", "west", "east")},
                }],
            }
        write(os.path.join(ASSETS, "models/block", bid + ".json"), model)
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = b["name"]
    sign_ids = (signs(lang) + clutter(lang) + shaped(lang) + road_marks(lang) + ducts(lang) + fences(lang) + lamp(lang)
                + posts(lang) + text_signs.text_signs(lang, write, ASSETS, DATA) + fire_escape.fire_escape(lang, write, ASSETS, DATA)
                + wall_kit.wall_kit(lang, write, ASSETS, DATA) + street_kit.street_kit(lang, write, ASSETS, DATA)
                + billboards.billboards(lang, write, ASSETS, DATA) + flicker(lang)
                + furniture.furniture(lang, write, ASSETS, DATA) + paintings.paintings(lang, write, ASSETS, DATA) + hologram.hologram(lang, write, ASSETS, DATA)
                + creatures.creatures(lang, write, ASSETS, DATA) + garden.garden(lang, write, ASSETS, DATA)
                + sky.sky(lang, write, ASSETS, DATA) + graffiti.graffiti(lang, write, ASSETS, DATA)
                + rail_kit.rail_kit(lang, write, ASSETS, DATA)
                + strip_lights.strip_lights(lang, write, ASSETS, DATA) + trains.trains(lang, write, ASSETS, DATA)
                + rooms.rooms(lang, write, ASSETS, DATA) + halls.halls(lang, write, ASSETS, DATA)
                + hover_shells.hover_shells(lang, write, ASSETS, DATA)
                + roadside.roadside(lang, write, ASSETS, DATA))
    # the coloured liquids of a works' vats and silos (scripts/chemicals.py, brought from the City Kit): brighter here, and
    # each lights its tank; which pools they are in is gen_data.py's (this look's own)
    chemicals.write_all(write, ASSETS, DATA, JAVA, MODID, "com.sablednah.cityworldcyberpunk", "ServerOptions", colours=CHEMICALS,
                        light=7, pools=(), main_class="CyberpunkMod", blocks_class="CyberBlocks")
    lang.update(chemicals.lang(MODID))
    old_lang = {}
    try:  # gen_data.py adds the world type's name to the same file: keep what it wrote
        old_lang = json.load(open(os.path.join(ASSETS, "lang/en_us.json")))
    except (OSError, ValueError):
        pass
    for key, value in old_lang.items():
        if key.startswith("generator."):
            lang[key] = value
    write(os.path.join(ASSETS, "lang/en_us.json"), dict(sorted(lang.items())))
    write(os.path.join(DATA, "minecraft/tags/block/mineable/pickaxe.json"),
          {"replace": False, "values": [f"{MODID}:{b['id']}" for b in BLOCKS] + [f"{MODID}:{i}" for i in sign_ids]})

    props = {
        "metal": "p -> p.mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops()",
        "concrete": "p -> p.mapColor(MapColor.STONE).strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops()",
        "glass": "p -> p.mapColor(MapColor.COLOR_BLACK).strength(0.3F).sound(SoundType.GLASS).noOcclusion()"
                 ".isViewBlocking((s, l, pos) -> false).isSuffocating((s, l, pos) -> false)",
        "neon": "p -> p.mapColor(MapColor.COLOR_MAGENTA).strength(0.5F).sound(SoundType.GLASS).lightLevel(s -> %d)",
        "truss": "p -> p.mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion()"
                 ".isViewBlocking((s, l, pos) -> false).requiresCorrectToolForDrops()",
    }
    lines = []
    for b in BLOCKS:
        p = props[b["kind"]] % b["light"] if b["kind"] == "neon" else props[b["kind"]]
        if b["kind"] in ("glass", "truss"):
            lines.append(f'        add("{b["id"]}", TransparentBlock::new, {p});')
        else:
            lines.append(f'        add("{b["id"]}", Block::new, {p});')
    java = f'''package com.sablednah.cityworldcyberpunk;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.UnaryOperator;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * GENERATED by scripts/gen_blocks.py from its BLOCKS table: do not edit, change the table and re-run.
 * Every plain block of the mod, each with its item. What the city is built from; which block goes where is the
 * datapack's business (data/cityworld/tags/block/palette/...), not this class's.
 */
public final class CyberBlocks {{

    /** How many designs a neon sign has (the generator counts the drawn ones in art/signs). */
    public static final int SIGN_DESIGNS = {SIGN_DESIGNS};

    private CyberBlocks() {{
    }}

    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(CyberpunkMod.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(CyberpunkMod.MODID);
    /** In registration order, for the creative tab. */
    public static final List<DeferredBlock<? extends Block>> ALL = new ArrayList<>();
    /** The bracket a slung cable hangs from (its block entity type names it). */
    public static DeferredBlock<com.sablednah.cityworldcyberpunk.block.CableBracketBlock> CABLE_BRACKET;
    /** The bins: their block entity type names them. */
    public static DeferredBlock<com.sablednah.cityworldcyberpunk.block.DumpsterBlock> DUMPSTER;
    public static DeferredBlock<com.sablednah.cityworldcyberpunk.block.BinBlock> GARBAGE_CAN;

    private static void add(String id, Function<BlockBehaviour.Properties, ? extends Block> make,
            UnaryOperator<BlockBehaviour.Properties> properties) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id, make, properties);
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
    }}

    private static void sign(String id) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id, com.sablednah.cityworldcyberpunk.block.NeonSignBlock::new,
                p -> p.mapColor(MapColor.COLOR_MAGENTA).strength(0.5F).sound(SoundType.GLASS).noCollision().noOcclusion()
                        .lightLevel(s -> 12));
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
    }}

    private static void clutter(String id, int light, double x0, double y0, double z0, double x1, double y1, double z1) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id,
                p -> new com.sablednah.cityworldcyberpunk.block.ClutterBlock(p, x0, y0, z0, x1, y1, z1),
                p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion()
                        .lightLevel(s -> light));
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
    }}

    /** Storage pieces (cabinets, lockers): the bin's block entity takes them as its own (CyberpunkMod). */
    public static final List<DeferredBlock<? extends Block>> STORAGE = new ArrayList<>();

    private static void seat(String id, int light, double seat, double x0, double y0, double z0, double x1, double y1, double z1) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id,
                p -> new com.sablednah.cityworldcyberpunk.block.SeatBlock(p, x0, y0, z0, x1, y1, z1, seat),
                p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion());
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
    }}

    private static void sofa(String id, int light, double seat, double x0, double y0, double z0, double x1, double y1, double z1) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id,
                p -> new com.sablednah.cityworldcyberpunk.block.SofaBlock(p, x0, y0, z0, x1, y1, z1, seat),
                p -> p.mapColor(MapColor.WOOL).strength(1.0F, 2.0F).sound(SoundType.WOOL).noOcclusion());
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
    }}

    private static void storage(String id, int light, double x0, double y0, double z0, double x1, double y1, double z1) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id,
                p -> new com.sablednah.cityworldcyberpunk.block.StorageBlock(p, x0, y0, z0, x1, y1, z1),
                p -> p.mapColor(MapColor.METAL).strength(2.0F, 5.0F).sound(SoundType.METAL).noOcclusion());
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
        STORAGE.add(block);
    }}

    private static void fence(String id) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id, com.sablednah.cityworldcyberpunk.block.MetalFenceBlock::new,
                p -> p.mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                        .requiresCorrectToolForDrops());
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
        // its gate
        DeferredBlock<? extends Block> gate = BLOCKS.registerBlock(id + "_gate", com.sablednah.cityworldcyberpunk.block.MetalGateBlock::new,
                p -> p.mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                        .requiresCorrectToolForDrops());
        ITEMS.registerSimpleBlockItem(id + "_gate", gate);
        ALL.add(gate);
    }}

    static {{
        {{
            DeferredBlock<? extends Block> lamp = BLOCKS.registerBlock("street_light",
                    com.sablednah.cityworldcyberpunk.block.LampPostBlock::new,
                    p -> p.mapColor(MapColor.METAL).strength(2.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                            .lightLevel(com.sablednah.cityworldcyberpunk.block.LampPostBlock::light));
            ITEMS.registerSimpleBlockItem("street_light", lamp);
            ALL.add(lamp);
        }}
{chr(10).join('        fence("%s");' % fence_id(make, cond) for make, cond in FENCES)}
        {{
            DUMPSTER = BLOCKS.registerBlock("dumpster", com.sablednah.cityworldcyberpunk.block.DumpsterBlock::new,
                    p -> p.mapColor(MapColor.COLOR_GREEN).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion());
            ITEMS.registerSimpleBlockItem("dumpster", DUMPSTER);
            ALL.add(DUMPSTER);
            GARBAGE_CAN = BLOCKS.registerBlock("garbage_can", com.sablednah.cityworldcyberpunk.block.BinBlock::new,
                    p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion());
            ITEMS.registerSimpleBlockItem("garbage_can", GARBAGE_CAN);
            ALL.add(GARBAGE_CAN);
            var vending = BLOCKS.registerBlock("vending_machine",
                    p -> new com.sablednah.cityworldcyberpunk.block.TallClutterBlock(p, 1, 5, 15, 16),
                    p -> p.mapColor(MapColor.COLOR_BLACK).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                            .lightLevel(s -> 9));
            ITEMS.registerSimpleBlockItem("vending_machine", vending);
            ALL.add(vending);
            var bags = BLOCKS.registerBlock("rubbish_bags", com.sablednah.cityworldcyberpunk.block.BagsBlock::new,
                    p -> p.mapColor(MapColor.COLOR_BLACK).strength(0.3F).sound(SoundType.WOOL).noOcclusion());
            ITEMS.registerSimpleBlockItem("rubbish_bags", bags);
            ALL.add(bags);
            var duct = BLOCKS.registerBlock("wall_duct", com.sablednah.cityworldcyberpunk.block.DuctBlock::new,
                    p -> p.mapColor(MapColor.METAL).strength(2.0F, 4.0F).sound(SoundType.METAL).noOcclusion());
            ITEMS.registerSimpleBlockItem("wall_duct", duct);
            ALL.add(duct);
            CABLE_BRACKET = BLOCKS.registerBlock("cable_bracket", com.sablednah.cityworldcyberpunk.block.CableBracketBlock::new,
                    p -> p.mapColor(MapColor.METAL).strength(1.5F, 4.0F).sound(SoundType.METAL).noOcclusion());
            ITEMS.registerSimpleBlockItem("cable_bracket", CABLE_BRACKET);
            ALL.add(CABLE_BRACKET);
            for (String slab : new String[] {{ "paving_slab", "market_paving_slab", "asphalt_slab" }}) {{
                var block = BLOCKS.registerBlock(slab, net.minecraft.world.level.block.SlabBlock::new,
                        p -> p.mapColor(MapColor.STONE).strength(1.8F, 6.0F).sound(SoundType.STONE)
                                .requiresCorrectToolForDrops());
                ITEMS.registerSimpleBlockItem(slab, block);
                ALL.add(block);
            }}
            var boxes = BLOCKS.registerBlock("cardboard_boxes", com.sablednah.cityworldcyberpunk.block.CardboardBlock::new,
                    p -> p.mapColor(MapColor.WOOD).strength(0.4F).sound(SoundType.WOOL).noOcclusion());
            ITEMS.registerSimpleBlockItem("cardboard_boxes", boxes);
            ALL.add(boxes);
            for (String mark : new String[] {{ "asphalt_half_line", "asphalt_half_broken_line", "asphalt_crosswalk" }}) {{
                var block = BLOCKS.registerBlock(mark, com.sablednah.cityworldcyberpunk.block.RoadMarkBlock::new,
                        p -> p.mapColor(MapColor.COLOR_BLACK).strength(1.8F, 6.0F).sound(SoundType.STONE)
                                .requiresCorrectToolForDrops());
                ITEMS.registerSimpleBlockItem(mark, block);
                ALL.add(block);
            }}
        }}
        for (String post : new String[] {{ "steel_post", "rusty_post" }}) {{
            DeferredBlock<? extends Block> block = BLOCKS.registerBlock(post,
                    com.sablednah.cityworldcyberpunk.block.PostBlock::new,
                    p -> p.mapColor(MapColor.METAL).strength(2.0F, 6.0F).sound(SoundType.METAL).noOcclusion());
            ITEMS.registerSimpleBlockItem(post, block);
            ALL.add(block);
        }}
{chr(10).join(lines)}
{chr(10).join(clutter_line(c) for c in CLUTTER)}
{chr(10).join(f'        sign("{name}_neon_sign");' for name, _ in SIGN_COLOURS)}
{chr(10).join(f'        add("failing_{colour}_neon", Block::new, {props["neon"] % 13});' for colour, _ in FAILING)}
    }}
}}
'''
    write(os.path.join(ROOT, "src/main/java", PKG, "CyberBlocks.java"), java)
    print(f"{len(BLOCKS)} blocks, {len(SIGN_COLOURS)} signs and {len(CLUTTER)} clutter pieces written")
    # last of all: the pictures someone drew, over the placeholders drawn above (scripts/art.py)
    import art
    art.apply()
    # and the table of every item: the creative tab's order, and a recipe for each (scripts/catalogue.py)
    import catalogue
    catalogue.main()
    # what this Minecraft line reads otherwise (scripts/dialect.py); gen_data.py calls it too, whichever runs last
    import dialect
    dialect.port_tree()


if __name__ == "__main__":
    main()
