"""Furniture, in two tiers, and the machines that go with it (owner's brief: "modern furniture sets. Both run down,
and high class and corporate office. Inc computers, screens, TVs, laptops, server racks and so on").

    worn    a moulded plastic chair, a folding table, a patched sofa, a steel desk with an old tube monitor, a
            dented locker, a television on a crate
    sleek   a swivel chair, a glass table, a leather sofa, a black desk with two flat screens, a white cabinet,
            a screen on the wall, a server rack, a laptop

Called from gen_blocks.py. Every piece is a CLUTTER row there (FURNITURE below is appended to it), so it is an
ordinary block with a front (block/ClutterBlock): gen_blocks registers it and writes its blockstate, item and loot,
and this writes its textures and model. Which room gets which is CityWorld's business: the pieces are listed in the
look's furniture and decoration pools by gen_data.py (FURNITURE_POOLS here), and nothing in this mod places one.

Every model is drawn facing north: its front toward -z. A chair's sitter looks north; a desk's screen faces the
chair at its north side; a cabinet's doors open north. That is CityWorld's own convention for a piece's facing, so
none of them needs a facingOffset in its furniture data map.
"""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"
S6 = ("north", "south", "west", "east", "up", "down")

# id, name, the tier, the box (collision and outline), light
FURNITURE = [
    # kind: "seat" and "sofa" are sat on by using them (seat: how high, in sixteenths); a sofa turns corners;
    # "storage" opens and holds three rows (owner, 2026-11-27)
    dict(id="plastic_chair", name="Plastic Chair", box=(3, 0, 3, 13, 9.5, 13), light=0, own_model=True, kind="seat", seat=9.5),
    dict(id="red_plastic_chair", name="Red Plastic Chair", box=(3, 0, 3, 13, 9.5, 13), light=0, own_model=True, kind="seat", seat=9.5),
    dict(id="folding_table", name="Folding Table", box=(0, 0, 0, 16, 16, 16), light=0, own_model=True),
    dict(id="worn_sofa", name="Worn Sofa", box=(0, 0, 2, 16, 8, 15), light=0, own_model=True, kind="sofa", seat=8),
    dict(id="metal_desk", name="Steel Desk", box=(0, 0, 1, 16, 16, 15), light=0, own_model=True),
    dict(id="metal_locker", name="Dented Locker", box=(1, 0, 4, 15, 16, 16), light=0, own_model=True, kind="storage"),
    dict(id="old_tv", name="Old Television", box=(2.5, 0, 4, 13.5, 9, 13), light=6, own_model=True),
    dict(id="office_chair", name="Office Chair", box=(3.5, 0, 3.5, 12.5, 9, 12.5), light=0, own_model=True, kind="seat", seat=9),
    dict(id="black_office_chair", name="Black Office Chair", box=(3.5, 0, 3.5, 12.5, 9, 12.5), light=0, own_model=True, kind="seat", seat=9),
    dict(id="glass_table", name="Glass Table", box=(0, 0, 0, 16, 16, 16), light=0, own_model=True),
    dict(id="leather_sofa", name="Leather Sofa", box=(0, 0, 2, 16, 8, 15), light=0, own_model=True, kind="sofa", seat=8),
    dict(id="black_leather_sofa", name="Black Leather Sofa", box=(0, 0, 2, 16, 8, 15), light=0, own_model=True, kind="sofa", seat=8),
    dict(id="executive_desk", name="Executive Desk", box=(0, 0, 1, 16, 16, 15), light=0, own_model=True),
    dict(id="sleek_cabinet", name="Composite Cabinet", box=(0, 0, 3, 16, 16, 16), light=0, own_model=True, kind="storage"),
    dict(id="grey_cabinet", name="Grey Composite Cabinet", box=(0, 0, 3, 16, 16, 16), light=0, own_model=True, kind="storage"),
    dict(id="dark_cabinet", name="Dark Composite Cabinet", box=(0, 0, 3, 16, 16, 16), light=0, own_model=True, kind="storage"),
    dict(id="wall_screen", name="Wall Screen", box=(0, 2, 14, 16, 13, 16), light=9, own_model=True),
    dict(id="server_rack", name="Server Rack", box=(1, 0, 2, 15, 24, 16), light=4, own_model=True),
    dict(id="laptop", name="Laptop", box=(3, 0, 5, 13, 1, 12), light=5, own_model=True),
    # computers are their own blocks, stood on a desk (owner, 2026-11-27: built into the desks, "lamps and candles
    # ON the table are inside the computer"; "can then use computer as decor elsewhere")
    dict(id="crt_terminal", name="Terminal", box=(4, 0, 2.5, 12, 7.5, 14), light=5, own_model=True),
    dict(id="desktop_computer", name="Old Computer", box=(2, 0, 1.5, 14, 10, 14), light=5, own_model=True),
    dict(id="workstation", name="Workstation", box=(1, 0, 3, 15, 6.5, 12), light=7, own_model=True),
    dict(id="tv_stack", name="Stack of Televisions", box=(1, 0, 3, 15, 16, 13), light=8, own_model=True),
]

# CityWorld's pools, by tier: role -> pieces. "#..." keeps CityWorld's own pool in the mix (a tag may name a tag).
FURNITURE_POOLS = {
    "worn": {
        "furniture/chair": ["plastic_chair", "red_plastic_chair"],
        "furniture/table": ["folding_table"],
        "furniture/sofa": ["worn_sofa"],
        "furniture/desk": ["metal_desk"],
        "furniture/cabinet": ["metal_locker"],
        "furniture/wardrobe": ["metal_locker"],
        "furniture/computer": ["crt_terminal", "desktop_computer"],
        # what lies packed in a building to let (CityWorld 8.2: Support/FitVacant throws how many and which way)
        "furniture/moving_box": ["cardboard_boxes"],
        "decor/desk": ["#cityworld:decor/desk", "crt_terminal", "desktop_computer"],
        "decor/floor": ["#cityworld:decor/floor", "crate_stack", "tv_stack"],
        # a television stands on something (it was a floor piece: "tv on the floor")
        "decor/surface": ["#cityworld:decor/surface", "old_tv"],
        "decor/wall": ["#cityworld:decor/wall"],
    },
    "sleek": {
        "furniture/chair": ["office_chair", "black_office_chair"],
        "furniture/table": ["glass_table"],
        "furniture/sofa": ["leather_sofa", "black_leather_sofa"],
        "furniture/desk": ["executive_desk"],
        "furniture/cabinet": ["sleek_cabinet", "grey_cabinet", "dark_cabinet"],
        "furniture/drawer": ["sleek_cabinet", "grey_cabinet", "dark_cabinet"],
        "furniture/wardrobe": ["sleek_cabinet", "grey_cabinet", "dark_cabinet"],
        "furniture/computer": ["workstation", "laptop"],
        "furniture/moving_box": ["cardboard_boxes"],
        "decor/desk": ["#cityworld:decor/desk", "workstation", "laptop"],
        "decor/floor": ["#cityworld:decor/floor", "server_rack"],
        "decor/surface": ["#cityworld:decor/surface", "laptop"],
        "decor/wall": ["#cityworld:decor/wall", "wall_screen"],
    },
}

# ...and what a bathroom, a kitchen and a shop are fitted out with (scripts/rooms.py), each tier in its own look
# and the stairs of its stairwells (scripts/halls.py)
import halls  # noqa: E402
import rooms  # noqa: E402
for _tier, _look in (("worn", "worn"), ("sleek", "gloss")):
    for _pool, _ids in {**rooms.pools(_look), **halls.pools(_look)}.items():
        FURNITURE_POOLS[_tier][_pool] = FURNITURE_POOLS[_tier].get(_pool, []) + _ids


# a composite cabinet's colours: its panel, the line between its panels, its door pulls
CABINET_TONES = {"white": ((224, 226, 228), (176, 180, 186), (120, 126, 134)),
                 "grey": ((128, 132, 138), (96, 100, 106), (200, 204, 210)),
                 "dark": ((40, 42, 48), (22, 23, 27), (150, 156, 164))}


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def texture(kind):
    import art
    if "block/furniture/" + kind in art.DERIVED:
        return art.derived("block/furniture/" + kind, texture(art.DERIVED["block/furniture/" + kind][0].split("/")[-1]))
    return _texture(kind)


def _texture(kind):
    rnd = random.Random("furniture-" + kind)
    if kind == "keyboard":  # 64 to the block: a key is a sixteenth of one ("keyboard's buttons are chunky")
        img = Image.new("RGBA", (64, 64), (38, 38, 42, 255))
        for ky in range(1, 64, 4):
            for kx in range(1, 64, 4):
                c = shade((104, 106, 112), rnd.randint(-8, 8))
                for dy in range(3):
                    for dx in range(3):
                        img.putpixel((kx + dx, ky + dy), shade(c, -14 if dy == 2 else 0) + (255,))
        return img
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    def put(x, y, c, a=255):
        if 0 <= x < 16 and 0 <= y < 16:
            img.putpixel((x, y), tuple(c[:3]) + (a,))

    def fill(c, j=5, a=255):
        for y in range(16):
            for x in range(16):
                put(x, y, shade(c, rnd.randint(-j, j)), a)

    def frame(c, box=(0, 0, 16, 16)):
        x0, y0, x1, y1 = box
        for x in range(x0, x1):
            put(x, y0, c)
            put(x, y1 - 1, c)
        for y in range(y0, y1):
            put(x0, y, c)
            put(x1 - 1, y, c)

    def specks(n, c, t=0.5):
        for _ in range(n):
            x, y = rnd.randrange(16), rnd.randrange(16)
            put(x, y, mix(img.getpixel((x, y))[:3], c, t))

    if kind == "plastic":  # a moulded chair: one flat colour, scuffed pale where it has been dragged
        fill((208, 104, 36), 4)
        specks(22, (240, 200, 160), 0.4)
        specks(8, (60, 40, 30), 0.5)
    elif kind == "steel_worn":
        fill((112, 116, 120), 6)
        specks(26, (122, 70, 38), 0.55)
        for x in range(16):
            put(x, 0, (150, 154, 158))
    elif kind == "laminate":  # a table top that has had a hundred cups stood on it
        fill((176, 166, 140), 4)
        frame((96, 92, 84))
        for cx, cy in ((4, 5), (11, 10), (9, 3)):
            for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0), (1, -1), (-1, 1)):
                put(cx + dx, cy + dy, (132, 110, 80))
    elif kind == "fabric_worn":
        fill((84, 96, 70), 7)
        for y in range(0, 16, 4):
            for x in range(16):
                put(x, y, shade(img.getpixel((x, y))[:3], -14))
        for px, py, c in ((3, 6, (130, 96, 60)), (10, 10, (70, 70, 96))):  # patches, stitched
            for dx in range(4):
                for dy in range(3):
                    put(px + dx, py + dy, shade(c, rnd.randint(-6, 6)))
            frame((40, 40, 36), (px - 0, py - 0, px + 4, py + 3))
    elif kind == "locker_front":  # two doors, louvres at the top of each, a handle, a dent
        fill((74, 98, 116), 5)
        frame((40, 54, 66))
        for y in range(16):
            put(8, y, (40, 54, 66))
        for door in (2, 10):
            for y in (2, 4, 6):
                for x in range(door, door + 4):
                    put(x, y, (28, 36, 44))
            put(door + (4 if door == 2 else -1), 9, (190, 194, 198))
            put(door + (4 if door == 2 else -1), 10, (190, 194, 198))
        for x, y in ((3, 12), (4, 12), (4, 13), (5, 13)):
            put(x, y, (52, 72, 88))
        specks(14, (120, 70, 40), 0.5)
    elif kind == "locker_side":
        fill((74, 98, 116), 5)
        frame((40, 54, 66))
        specks(16, (120, 70, 40), 0.5)
    elif kind == "beige":  # a machine's plastic case, yellowed
        fill((192, 182, 150), 4)
        frame((142, 132, 104))
        for y in (12, 13):
            for x in range(3, 13, 2):
                put(x, y, (120, 112, 90))
    elif kind == "crt_screen":  # green text on black, behind a thick bezel
        fill((192, 182, 150), 3)
        for y in range(2, 14):
            for x in range(2, 14):
                put(x, y, (6, 18, 10))
        for y in range(3, 13, 2):
            n = rnd.randint(3, 9)
            for x in range(3, 3 + n):
                if rnd.random() < 0.8:
                    put(x, y, (70, 255, 120))
        put(3 + 4, 11, (200, 255, 210))
    elif kind == "tv_static":
        fill((60, 56, 50), 3)
        for y in range(2, 14):
            for x in range(2, 14):
                g = rnd.choice((40, 90, 140, 200, 235))
                put(x, y, (g, g, min(255, g + 12)))
        for x in range(2, 14):  # a rolling band
            put(x, 6, (245, 245, 255))
    elif kind == "keyboard":
        fill((44, 44, 48), 3)
        for y in range(1, 15, 2):
            for x in range(1, 15, 2):
                put(x, y, (96, 98, 104))
    elif kind == "black_gloss":
        fill((18, 18, 22), 2)
        # one streak of reflection, faint (owner, 2026-12-01, of the executive desk: "can we darken the grey
        # stripe": at 44, 46, 56 it read as a painted line across the top)
        for i in range(16):
            put(i, max(0, 15 - i - 1), (27, 28, 34))
        frame((8, 8, 10))
    elif kind == "chrome":
        for y in range(16):
            for x in range(16):
                v = 150 + int(70 * abs(((x + y) % 8) - 4) / 4) + rnd.randint(-4, 4)
                put(x, y, (v, v, min(255, v + 8)))
    elif kind == "glass_top":  # smoked glass: mostly see-through, an edge and a glint
        fill((40, 52, 60), 3, 110)
        frame((150, 170, 180))
        for i in range(3, 9):
            put(i, 12 - i, (220, 235, 245), 170)
    elif kind == "leather":
        fill((34, 28, 26), 3)
        for y in (5, 11):
            for x in range(16):
                put(x, y, (14, 12, 12))
        for x in (5, 11):
            for y in range(16):
                put(x, y, (22, 18, 18))
        for x, y in ((2, 2), (8, 8), (13, 3), (3, 13), (13, 13)):  # buttons
            put(x, y, (120, 100, 80))
    elif kind == "white":
        fill((224, 226, 228), 2)
        frame((176, 180, 186))
    elif kind in CABINET_TONES or (kind.startswith("front_") and kind[6:] in CABINET_TONES):
        # a composite cabinet's panel in one of its colours; "front_<colour>": two flush doors, a pull on each
        front = kind.startswith("front_")
        base, line, pull = CABINET_TONES[kind[6:] if front else kind]
        fill(base, 2)
        frame(line)
        if front:
            for y in range(16):
                put(8, y, line)
            for y in range(5, 11):
                put(6, y, pull)
                put(10, y, pull)
    elif kind == "inside":  # the dark of an open cupboard
        fill((26, 27, 31), 2)
        frame((14, 14, 17))
    elif kind == "screen_ui":  # a desktop: windows, a graph, a bar
        for y in range(16):
            for x in range(16):
                put(x, y, mix((6, 16, 40), (10, 40, 80), y / 15))
        for (x0, y0, x1, y1), c in (((1, 1, 8, 7), (20, 190, 230)), ((9, 2, 15, 9), (230, 60, 170)),
                                    ((2, 9, 9, 14), (90, 230, 140))):
            frame(c, (x0, y0, x1, y1))
            for x in range(x0 + 1, x1 - 1):
                put(x, y0 + 1, c)
        for i, h in enumerate((2, 4, 3, 5)):
            for dy in range(h):
                put(3 + i, 12 - dy, (90, 230, 140))
        for x in range(16):
            put(x, 15, (30, 60, 110))
    elif kind == "screen_tv":  # an advertisement: a sunset over a skyline, a slogan's bar
        for y in range(16):
            for x in range(16):
                put(x, y, mix((250, 90, 150), (60, 20, 110), y / 15))
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                if dx * dx + dy * dy <= 9:
                    put(8 + dx, 6 + dy, (255, 220, 120))
        for x, h in ((0, 5), (2, 7), (4, 4), (6, 6), (9, 5), (11, 8), (13, 5), (15, 6)):
            for dy in range(h):
                put(x, 15 - dy, (16, 10, 30))
                put(x + 1, 15 - dy, (16, 10, 30))
        for x in range(2, 9):
            put(x, 1, (255, 255, 255))
    elif kind == "rack_front":  # units, each a row of slots and two lamps
        fill((22, 24, 28), 2)
        frame((60, 64, 70))
        for y in range(1, 15, 2):
            for x in range(2, 11):
                put(x, y, (48, 52, 58))
            put(12, y, rnd.choice(((60, 255, 110), (60, 255, 110), (255, 180, 40))))
            if rnd.random() < 0.7:
                put(13, y, (60, 200, 255))
    elif kind == "rack_side":
        fill((30, 32, 36), 3)
        frame((60, 64, 70))
        for y in range(3, 13, 2):
            for x in range(4, 12):
                put(x, y, (14, 14, 16))
    elif kind == "crate_dark":
        fill((70, 62, 50), 6)
        frame((40, 34, 28))
        for i in range(16):
            put(i, i, (48, 42, 34))
    return img


# the quilted leather's seam runs down the middle of its picture: the point of it every cushion's face is centred on
QUILT = (7.5, 8)


def middle_of(f, b, about):
    """The part of a picture the face `f` of a box shows at the picture's own scale, about the point `about` of it. (The
    whole of it was squeezed on to each face: the front of a seat two pixels high was sixteen rows crushed into two.
    The owner, 2026-12-29, of the City Kit's sofa: "squished textures - and alignment off?")"""
    dx, dy, dz = (b[i + 3] - b[i] for i in range(3))
    size = (dx, dz) if f in ("up", "down") else (dx, dy) if f in ("north", "south") else (dz, dy)
    lo = [min(max(a - n / 2, 0), 16 - n) for a, n in zip(about, size)]
    return [lo[0], lo[1], lo[0] + size[0], lo[1] + size[1]]


def box(b, tex, glow=False, faces=S6, uv=None, about=None, **named):
    """An element with one texture on every face (or on `faces`), and others by face name: north="#screen".
    `about`: each face shows the picture about that point of it, at its own scale (a cushion's seams then sit in its
    middle, whatever its size: cut to the face, a seat thirteen deep had its cross off to one side)."""
    out = {f: dict({"texture": named.get(f, tex)}, **({"uv": middle_of(f, b, about)} if about else {})) for f in faces}
    for f, t in named.items():
        out[f] = {"texture": t}
    if uv:
        for f, r in uv.items():
            out[f]["uv"] = list(r)
    e = {"from": list(b[:3]), "to": list(b[3:]), "faces": out}
    if glow:
        e["light_emission"] = 15
        e["shade"] = False
    return e


def screen(b, tex, uv=(0, 0, 16, 16)):
    """A lit picture on the north face of a thin plate: full-bright, whatever the room's light."""
    return {"from": list(b[:3]), "to": list(b[3:]), "light_emission": 15, "shade": False,
            "faces": {"north": {"texture": tex, "uv": list(uv)}}}


def legs(tex, y1, inset=1, w=1.0):
    a, b = inset, 16 - inset - w
    return [box((x, 0, z, x + w, y1, z + w), tex) for x in (a, b) for z in (a, b)]


def models():
    m = {}
    for bid, plastic in (("plastic_chair", "plastic"), ("red_plastic_chair", "plastic_red")):
        m[bid] = ([plastic, "steel_worn"], None,
                  [box((x, 0, z, x + 1, 8, z + 1), "#steel_worn") for x in (3, 12) for z in (3, 12)]
                  + [box((3, 8, 3, 13, 9.5, 13), "#" + plastic), box((3, 9.5, 12, 13, 18, 13), "#" + plastic)])
    m["folding_table"] = (["laminate", "steel_worn"], None,
                          # (a brace between each pair of legs and a stretcher joining the two: the one bar
                          # it had ran down the middle and met nothing)
                          legs("#steel_worn", 14.5) + [box((1, 6, 2, 2, 7, 14), "#steel_worn"),
                                                       box((14, 6, 2, 15, 7, 14), "#steel_worn"),
                                                       box((2, 6, 7.5, 14, 7, 8.5), "#steel_worn"),
                                                       box((0, 14.5, 0, 16, 16, 16), "#laminate")])
    for bid, cloth, under, feet, high in (("worn_sofa", "fabric_worn", "crate_dark", None, 15),
                                           ("leather_sofa", "leather", "chrome", [(1, 3), (14, 3), (1, 13), (14, 13)], 14),
                                           ("black_leather_sofa", "leather_black", "chrome",
                                            [(1, 3), (14, 3), (1, 13), (14, 13)], 14)):
        # leather is quilted: its seam in the middle of each cushion
        quilt = QUILT if cloth.startswith("leather") else None
        cushion = lambda b, t: box(b, t, about=quilt)
        # straight, and turning a corner (block/SofaBlock): "left" is the side the front turns to clockwise (east,
        # for this model's north-facing front): an inner corner has a second back along that side, an outer corner
        # no back but a post at the far one
        for shape in ("", "_inner_left", "_inner_right", "_outer_left", "_outer_right"):
            base = ([box((x, 0, z, x + 1, 2, z + 1), "#" + under) for x, z in feet] if feet
                    else [box((0, 0, 2, 16, 2, 15), "#" + under)])
            parts = base + [cushion((0, 2, 2, 16, 6, 15), "#" + cloth)]
            east = shape.endswith("left")
            if shape.startswith("_inner"):
                parts += [cushion((0, 6, 12, 16, high, 15), "#" + cloth),
                          cushion((13, 6, 2, 16, high, 12), "#" + cloth) if east else cushion((0, 6, 2, 3, high, 12), "#" + cloth),
                          cushion((0.5, 6, 2, 13, 8, 12), "#" + cloth) if east else cushion((3, 6, 2, 15.5, 8, 12), "#" + cloth)]
            elif shape.startswith("_outer"):
                parts += [cushion((0, 6, 12, 3, high, 15), "#" + cloth) if east else cushion((13, 6, 12, 16, high, 15), "#" + cloth),
                          # (its back edge a hair in from the post's: on one plane they flicker)
                          cushion((0.5, 6, 2, 15.5, 8, 14.95), "#" + cloth)]
            else:
                parts += [cushion((0.5, 6, 2, 15.5, 8, 12), "#" + cloth), cushion((0, 6, 12, 16, high, 15), "#" + cloth)]
            m[bid + shape] = ([cloth, under], None, parts)
    # a desk's top is the top of its cell, so what stands on it (in the cell above) stands ON it
    m["metal_desk"] = (["steel_worn"], None,
                       [box((0, 14.5, 1, 16, 16, 15), "#steel_worn"), box((0, 0, 2, 1.5, 14.5, 14), "#steel_worn"),
                        box((14.5, 0, 2, 16, 14.5, 14), "#steel_worn"), box((1.5, 5, 13, 14.5, 14.5, 14), "#steel_worn"),
                        box((10, 6, 2, 14.5, 14.5, 13), "#steel_worn")])
    m["crt_terminal"] = (["beige", "crt_screen", "keyboard"], None,
                         [box((4, 0, 7, 12, 7.5, 14), "#beige"), box((6, 0, 6, 10, 1, 7), "#beige"),
                          screen((4.5, 0.5, 6.9, 11.5, 7, 7), "#crt_screen", (1, 1, 15, 15)),
                          box((4, 0, 2.5, 12, 0.7, 5.5), "#beige", up="#keyboard")])
    m["desktop_computer"] = (["beige", "crt_screen", "keyboard"], None,
                             [box((2, 0, 6, 14, 3, 14), "#beige"), box((4, 3, 7, 12, 10, 13.5), "#beige"),
                              screen((4.5, 3.5, 6.9, 11.5, 9.5, 7), "#crt_screen", (1, 1, 15, 15)),
                              box((3, 0, 1.5, 13, 0.7, 4.5), "#beige", up="#keyboard")])
    m["metal_locker"] = (["locker_front", "locker_side"], None,
                         [box((1, 0, 4, 15, 16, 16), "#locker_side", north="#locker_front")])
    # open: the carcass, a shelf, the dark inside, and its two doors swung out to the sides
    m["metal_locker_open"] = (["locker_side", "locker_front", "inside"], None,
                              [box((1, 0, 15, 15, 16, 16), "#locker_side", north="#inside"),
                               box((1, 0, 4, 2, 16, 15), "#locker_side", east="#inside"),
                               box((14, 0, 4, 15, 16, 15), "#locker_side", west="#inside"),
                               box((1, 15, 4, 15, 16, 15), "#locker_side", down="#inside"),
                               box((1, 0, 4, 15, 1, 15), "#locker_side", up="#inside"),
                               box((2, 8, 5, 14, 8.5, 15), "#locker_side"), box((7.5, 1, 5, 8.5, 15, 15), "#locker_side"),
                               box((1, 0, -3, 1.5, 16, 4), "#locker_front", uv={"east": (2, 0, 8, 16), "west": (2, 0, 8, 16)}),
                               box((14.5, 0, -3, 15, 16, 4), "#locker_front", uv={"east": (8, 0, 14, 16), "west": (8, 0, 14, 16)})])
    m["old_tv"] = (["crate_dark", "beige", "tv_static", "steel_worn"], None,
                   [box((2.5, 0, 4, 13.5, 9, 13), "#beige"),
                    screen((3.5, 1, 3.9, 11.5, 8, 4), "#tv_static", (2, 2, 14, 14)),
                    box((12, 2, 3.8, 13, 7, 4), "#steel_worn", faces=("north",)),
                    box((6, 9, 8, 6.4, 16, 8.4), "#steel_worn"), box((9.6, 9, 8, 10, 15, 8.4), "#steel_worn")])
    m["tv_stack"] = (["beige", "tv_static", "screen_tv", "crt_screen", "steel_worn"], None,
                     [box((1, 0, 3, 15, 9, 13), "#beige"),
                      screen((2, 1, 2.9, 12, 8, 3), "#tv_static", (2, 2, 14, 14)),
                      box((13, 2, 2.8, 14, 7, 3), "#steel_worn", faces=("north",)),
                      box((1.5, 9, 4, 8, 16, 12), "#beige"),
                      screen((2, 9.5, 3.9, 7.5, 15.5, 4), "#screen_tv", (0, 0, 16, 16)),
                      box((8.5, 9, 4.5, 14.5, 15, 12), "#beige"),
                      screen((9, 9.5, 4.4, 14, 14.5, 4.5), "#crt_screen", (1, 1, 15, 15))])
    for bid, hide in (("office_chair", "leather"), ("black_office_chair", "leather_black")):
        m[bid] = ([hide, "chrome", "black_gloss"], None,
                  [box((3, 0, 7.5, 13, 1, 8.5), "#black_gloss"), box((7.5, 0, 3, 8.5, 1, 13), "#black_gloss"),
                   box((7.25, 1, 7.25, 8.75, 7, 8.75), "#chrome"), box((3.5, 7, 3.5, 12.5, 9, 12.5), "#" + hide, about=QUILT),
                   box((4, 9.5, 11.5, 12, 19, 13), "#" + hide, about=QUILT), box((7.5, 9, 12.2, 8.5, 10, 13.2), "#chrome"),
                   box((2.5, 9, 5, 3.5, 12, 11), "#black_gloss"), box((12.5, 9, 5, 13.5, 12, 11), "#black_gloss")])
    m["glass_table"] = (["glass_top", "chrome"], "minecraft:translucent",
                        legs("#chrome", 15) + [box((1, 14, 1.2, 15, 15, 1.8), "#chrome"),
                                               box((1, 14, 14.2, 15, 15, 14.8), "#chrome"),
                                               box((0, 15, 0, 16, 16, 16), "#glass_top")])
    m["executive_desk"] = (["black_gloss", "chrome"], None,
                           [box((0, 14.5, 1, 16, 16, 15), "#black_gloss"), box((0, 0, 2, 1, 14.5, 14), "#black_gloss"),
                            box((15, 0, 2, 16, 14.5, 14), "#black_gloss"), box((1, 4, 13, 15, 14.5, 13.5), "#black_gloss"),
                            box((1, 13.5, 2, 15, 14.5, 2.5), "#chrome")])
    m["workstation"] = (["black_gloss", "chrome", "screen_ui", "keyboard"], None,
                        [box((7, 0, 10.5, 9, 1.5, 12), "#chrome"),
                         box((1, 1, 10.7, 7.8, 6.5, 11.2), "#black_gloss"),
                         box((8.2, 1, 10.7, 15, 6.5, 11.2), "#black_gloss"),
                         screen((1.3, 1.3, 10.6, 7.5, 6.2, 10.7), "#screen_ui", (0, 0, 9, 8)),
                         screen((8.5, 1.3, 10.6, 14.7, 6.2, 10.7), "#screen_ui", (7, 8, 16, 16)),
                         box((5, 0, 3, 11, 0.4, 5.5), "#black_gloss", up="#keyboard")])
    for bid, tone in (("sleek_cabinet", "white"), ("grey_cabinet", "grey"), ("dark_cabinet", "dark")):
        skin, front = "#" + tone, "#front_" + tone
        m[bid] = ([tone, "front_" + tone, "chrome"], None,
                  [box((0, 1, 3, 16, 16, 16), skin, north=front), box((1, 0, 4, 15, 1, 15), "#chrome")])
        m[bid + "_open"] = ([tone, "front_" + tone, "chrome", "inside"], None,
                            [box((1, 0, 4, 15, 1, 15), "#chrome"),
                             box((0, 1, 15, 16, 16, 16), skin, north="#inside"),
                             box((0, 1, 3, 1, 16, 15), skin, east="#inside"),
                             box((15, 1, 3, 16, 16, 15), skin, west="#inside"),
                             box((0, 15, 3, 16, 16, 15), skin, down="#inside"),
                             box((0, 1, 3, 16, 2, 15), skin, up="#inside"),
                             box((1, 6, 4, 15, 6.5, 15), skin), box((1, 10.5, 4, 15, 11, 15), skin),
                             box((0, 1, -4.5, 0.5, 16, 3), front, uv={"east": (0, 0, 8, 16), "west": (0, 0, 8, 16)}),
                             box((15.5, 1, -4.5, 16, 16, 3), front, uv={"east": (8, 0, 16, 16), "west": (8, 0, 16, 16)})])
    m["wall_screen"] = (["black_gloss", "screen_tv"], None,
                        [box((0, 2, 14.8, 16, 13, 16), "#black_gloss"),
                         screen((0.5, 2.5, 14.7, 15.5, 12.5, 14.8), "#screen_tv", (0, 2, 16, 14))])
    m["server_rack"] = (["rack_front", "rack_side"], None,
                        [box((1, 0, 2, 15, 16, 16), "#rack_side", faces=("south", "west", "east", "down")),
                         box((1, 16, 2, 15, 26, 16), "#rack_side", faces=("south", "west", "east", "up"),
                             uv={"south": (1, 0, 15, 10), "west": (2, 0, 16, 10), "east": (0, 0, 14, 10)}),
                         screen((1, 0, 2, 15, 16, 2), "#rack_front", (1, 0, 15, 16)),
                         screen((1, 16, 2, 15, 26, 2), "#rack_front", (1, 0, 15, 10))])
    m["laptop"] = (["black_gloss", "keyboard", "screen_ui"], None,
                   [box((3, 0, 5, 13, 0.8, 12), "#black_gloss"),
                    box((3.5, 0.8, 7, 12.5, 0.85, 11), "#keyboard", faces=("up",), uv={"up": (0, 0, 9, 4)}),
                    box((3, 0.8, 11.5, 13, 8, 12.2), "#black_gloss"),
                    screen((3.5, 1.3, 11.4, 12.5, 7.5, 11.5), "#screen_ui")])
    return m


def furniture(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block/furniture")
    os.makedirs(tex, exist_ok=True)
    drawn = set()
    for bid, (kinds, layer, elements) in models().items():
        for kind in kinds:
            if kind not in drawn:
                drawn.add(kind)
                texture(kind).save(os.path.join(tex, kind + ".png"))
        model = {"parent": "minecraft:block/block",
                 "textures": dict({k: f"{MODID}:block/furniture/{k}" for k in kinds},
                                  particle=f"{MODID}:block/furniture/{kinds[0]}"),
                 "elements": elements}
        if layer:
            model["render_type"] = layer
        write(os.path.join(assets, "models/block", bid + ".json"), model)
    return []  # the ids are CLUTTER rows: gen_blocks registers them
