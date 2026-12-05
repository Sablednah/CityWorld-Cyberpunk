"""The wall kit: boxes with vents, a vent plate that joins its neighbours, a satellite dish and aerials, and the
pieces that join an air-conditioner (or a vent box, a fan) to a duct. Called from gen_blocks.py, after clutter(),
whose CLUTTER rows marked own_model register these blocks (gen_blocks writes their blockstates, items and loot; this
writes their textures and models). The vent plate's Java is block/VentPlateBlock.java.

Every model is drawn facing north: its front toward -z, its back against a wall at +z.
"""
import gzip
import math
import os
import random

from PIL import Image

import fire_escape

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STEEL = (122, 126, 130)
DARK = (46, 48, 52)


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def texture(kind):
    rnd = random.Random("wall-" + kind)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    def put(x, y, c):
        img.putpixel((x, y), tuple(c) + (255,))

    def fill(c, j=5):
        for y in range(16):
            for x in range(16):
                put(x, y, shade(c, rnd.randint(-j, j)))

    def frame(c):
        for i in range(16):
            for x, y in ((i, 0), (i, 15), (0, i), (15, i)):
                put(x, y, c)

    def grime(n, c=(96, 70, 44)):
        for _ in range(n):
            x = rnd.randrange(1, 15)
            for y in range(rnd.randint(6, 12), 15):
                put(x, y, mix(img.getpixel((x, y))[:3], c, 0.45))

    if kind == "box_side":
        fill((150, 152, 150))
        frame((104, 106, 104))
        grime(4)
    elif kind == "vent_louvre":  # horizontal slats, each lit on top and dark below
        fill((150, 152, 150))
        for y in range(2, 14):
            for x in range(2, 14):
                put(x, y, (34, 36, 40) if y % 3 == 2 else (178, 180, 178) if y % 3 == 0 else (132, 134, 132))
        frame((104, 106, 104))
        grime(3)
    elif kind == "fan_front":  # a round grille over a fan
        fill((140, 142, 144))
        for y in range(16):
            for x in range(16):
                d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
                if d < 6.6:
                    blade = int((x - 7.5) * (y - 7.5) > 0)
                    ring = abs(d - 3.5) < 0.6 or abs(d - 6) < 0.6
                    put(x, y, (172, 174, 176) if ring else (70, 72, 76) if blade else (24, 26, 30))
                    if d < 1.2:
                        put(x, y, (110, 112, 116))
        frame((96, 98, 100))
    elif kind == "junction_front":  # an electrical cabinet: door seam, latch, a warning label
        fill((120, 128, 116))
        frame((84, 90, 82))
        for y in range(1, 15):
            put(8, y, (70, 74, 68))
        put(10, 8, (30, 30, 30))
        put(10, 9, (30, 30, 30))
        for y in range(3, 6):
            for x in range(3, 7):
                put(x, y, (226, 196, 40) if (x + y) % 2 else (30, 30, 30))
        grime(4)
    elif kind == "vent_plate":  # slats right across, so plates side by side read as one grille
        for y in range(16):
            for x in range(16):
                c = (30, 32, 36) if y % 4 == 3 else (150, 152, 154) if y % 4 == 0 else (112, 114, 116)
                put(x, y, shade(c, rnd.randint(-4, 4)))
        for _ in range(6):
            x, y = rnd.randrange(16), rnd.randrange(16)
            put(x, y, mix(img.getpixel((x, y))[:3], (110, 70, 40), 0.5))
    elif kind == "vent_rim":
        fill((88, 90, 94), 4)
    elif kind == "aerial_metal":
        fill((170, 172, 176), 6)
    elif kind == "dish_face":  # a dished plate: lighter at the rim, the feed's shadow in the middle
        for y in range(16):
            for x in range(16):
                d = max(abs(x - 7.5), abs(y - 7.5))
                put(x, y, shade((214, 216, 218), int(-(7.5 - d) * 5) + rnd.randint(-3, 3)))
        frame((150, 152, 156))
        put(7, 7, (90, 92, 96))
        put(8, 8, (90, 92, 96))
    elif kind == "dish_back":
        fill((128, 130, 134), 5)
        frame((96, 98, 102))
    return img


def el(frm, to, tex, faces="nsewud", rot=None, uv=None):
    names = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
    face = lambda: dict({"texture": "#" + tex}, **({"uv": uv} if uv else {}))
    out = {"from": list(frm), "to": list(to), "faces": {names[f]: face() for f in faces}}
    if rot:
        out["rotation"] = rot
    return out


def model(write, assets, name, textures, elements, cutout=False):
    t = {k: f"{MODID}:block/wall/{v}" for k, v in textures.items()}
    t["particle"] = t[next(iter(textures))]
    out = {"parent": "minecraft:block/block", "textures": t, "elements": elements}
    if cutout:
        out["render_type"] = "minecraft:cutout"
    write(os.path.join(assets, "models/block", name + ".json"), out)


def boxes(write, assets):
    """Models for the clutter rows marked own_model."""
    model(write, assets, "vent_box", {"front": "vent_louvre", "side": "box_side"},
          [el((3, 3, 10), (13, 11, 16), "side", "sewud"), el((3, 3, 10), (13, 11, 16), "front", "n"),
           # a little hood over the louvres
           el((2.5, 11, 9), (13.5, 12, 16), "side")])
    model(write, assets, "exhaust_fan", {"front": "fan_front", "side": "box_side"},
          [el((1, 1, 9), (15, 15, 16), "side", "sewud"), el((1, 1, 9), (15, 15, 16), "front", "n")])
    model(write, assets, "junction_box", {"front": "junction_front", "side": "box_side"},
          [el((4, 2, 12), (12, 14, 16), "side", "sewud"), el((4, 2, 12), (12, 14, 16), "front", "n"),
           # its conduit, down into the wall
           el((7, 0, 13), (9, 2, 15), "side")])
    # the dish: a square plate leaning back on a stub of mast, a feed arm out from its middle to the "pokey bit"
    tilt = {"origin": [8, 9, 8], "axis": "x", "angle": 22.5}
    model(write, assets, "satellite_dish", {"face": "dish_face", "back": "dish_back", "metal": "aerial_metal"},
          [el((4, 0, 6), (12, 1, 14), "back"),  # the base plate
           el((7, 1, 9), (9, 10, 11), "metal"),  # the mast, up into the back of the plate
           el((6.5, 7.5, 9), (9.5, 10.5, 10.5), "back", rot=tilt),  # the mount that holds the plate to it
           el((2, 3, 8), (14, 15, 9), "face", "n", tilt),
           el((2, 3, 8), (14, 15, 9), "back", "sewud", tilt),
           el((7.5, 8.5, 2), (8.5, 9.5, 8), "metal", rot=tilt),  # the feed arm
           el((7, 8, 1), (9, 10, 3), "back", rot=tilt)])  # the feed horn
    # a whip aerial: a base and three rods of different heights, one with a loading coil
    model(write, assets, "whip_aerial", {"metal": "aerial_metal", "base": "dish_back"},
          [el((5, 0, 9), (11, 2, 15), "base"),
           el((6, 2, 11.5), (7, 16, 12.5), "metal"),
           el((8, 2, 11.5), (9, 11, 12.5), "metal"),
           el((10, 2, 11.5), (10.75, 14, 12.25), "metal"),
           el((7.5, 6, 11), (9.5, 8, 13), "base")], cutout=True)
    # a Yagi: mast, a boom pointing out from the wall, and elements across it, longest at the back
    yagi = [el((7.5, 0, 12), (8.5, 12, 13), "metal"), el((7.5, 11, 1), (8.5, 12, 15), "metal")]
    for z, half in ((14, 6.5), (11, 5.5), (8, 4.5), (5, 4), (2, 3.5)):
        yagi.append(el((8 - half, 12, z), (8 + half, 12.6, z + 0.6), "metal"))
    yagi.append(el((6, 0, 11), (10, 1, 15), "base"))
    model(write, assets, "yagi_aerial", {"metal": "aerial_metal", "base": "dish_back"}, yagi, cutout=True)


def vent_plate(lang, write, assets, data):
    """A flat grille an eighth thick on a wall, joining the plates beside, above and below it (same facing): a
    rim only on the edges that do not join. LEFT is clockwise of the facing (east, for north)."""
    t = lambda name: f"{MODID}:block/{name}"
    model(write, assets, "vent_plate", {"plate": "vent_plate"}, [el((0, 0, 14), (16, 16, 16), "plate")])
    rims = {"up": ((0, 15, 13.5), (16, 16, 14)), "down": ((0, 0, 13.5), (16, 1, 14)),
            "left": ((15, 0, 13.5), (16, 16, 14)), "right": ((0, 0, 13.5), (1, 16, 14))}
    for side, (frm, to) in rims.items():
        model(write, assets, f"vent_plate_rim_{side}", {"rim": "vent_rim"}, [el(frm, to, "rim")])
    parts = []
    for facing, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        rot = {"y": y} if y else {}
        parts.append({"when": {"facing": facing}, "apply": dict({"model": t("vent_plate")}, **rot)})
        for side in rims:
            parts.append({"when": {"facing": facing, side: "false"},
                          "apply": dict({"model": t(f"vent_plate_rim_{side}")}, **rot)})
    write(os.path.join(assets, "blockstates", "vent_plate.json"), {"multipart": parts})
    write(os.path.join(assets, "items", "vent_plate.json"),
          {"model": {"type": "minecraft:model", "model": t("vent_plate")}})
    write(os.path.join(data, MODID, "loot_table/blocks", "vent_plate.json"), {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:vent_plate"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    lang[f"block.{MODID}.vent_plate"] = "Vent Plate"


def joined_pieces():
    """Structure pieces (one deep, against a wall on their south side) joining a box to a duct. The duct states
    are set again from their neighbours as the piece is placed, so only the facing matters here."""
    m = lambda b, extra="": f"{MODID}:{b}[facing=north{extra}]"
    duct = m("wall_duct", ",down=false,left=false,right=false,up=false")
    ac, vent, fan = m("air_conditioner"), m("vent_box"), m("exhaust_fan")
    up = lambda x, y0, y1: {(x, y, 0): duct for y in range(y0, y1)}
    return {
        # an air-conditioner, its duct beside it and up the wall
        "ac_riser": {(0, 0, 0): ac, **up(1, 0, 4)},
        "ac_riser_tall": {(0, 0, 0): ac, **up(1, 0, 7)},
        # a duct out of its far side and away along the wall, then up
        "ac_run": {(2, 0, 0): ac, (1, 0, 0): duct, **up(0, 0, 5)},
        # two units sharing one riser between them
        "ac_pair": {(0, 0, 0): ac, (2, 0, 0): ac, **up(1, 0, 5)},
        # a vent box and a fan, each on its duct
        "vent_riser": {(0, 0, 0): vent, **up(1, 0, 4)},
        "fan_run": {(0, 0, 0): fan, (1, 0, 0): duct, (2, 0, 0): duct, **up(3, 0, 4)},
    }


def wall_kit(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block/wall")
    os.makedirs(tex, exist_ok=True)
    for kind in ("box_side", "vent_louvre", "fan_front", "junction_front", "vent_plate", "vent_rim", "aerial_metal",
                 "dish_face", "dish_back"):
        texture(kind).save(os.path.join(tex, kind + ".png"))
    # the fan turns (owner, 2026-12-01: "can we have the blades animate"): four frames of its three blades behind
    # the same grille, a twelfth of a turn apart, so the fourth runs into the first
    still = Image.open(os.path.join(tex, "fan_front.png")).convert("RGBA")
    strip = Image.new("RGBA", (16, 64))
    for f in range(4):
        frame = still.copy()
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                # (the blades fill the mouth, pale on black, under the rim alone: with the grille's inner ring over
                # them they were a few grey pixels and did not read as a fan, or as moving)
                if 1.5 <= d < 5.4:
                    blade = math.sin(3 * (math.atan2(y - 7.5, x - 7.5) - f * math.pi / 6)) > -0.1
                    frame.putpixel((x, y), (132, 136, 142, 255) if blade else (18, 20, 24, 255))
        strip.paste(frame, (0, f * 16))
    strip.save(os.path.join(tex, "fan_front.png"))
    write(os.path.join(tex, "fan_front.png.mcmeta"), {"animation": {"frametime": 2}})
    boxes(write, assets)
    # ...and one fan in four is a slatted extractor, the side of Threadwork's recycler (owner: "a variant that's
    # the same as the side of zarp's recycler block"; that mod is his own, MIT, and the picture is copied from it)
    recycler = os.path.join(ROOT, "..", "Threadwork/src/main/resources/assets/threadwork/textures/block/recycler_side.png")
    if os.path.exists(recycler):
        Image.open(recycler).convert("RGBA").save(os.path.join(tex, "fan_extractor.png"))
    if os.path.exists(os.path.join(tex, "fan_extractor.png")):
        model(write, assets, "exhaust_fan_extractor", {"front": "fan_extractor", "side": "box_side"},
              [el((1, 1, 9), (15, 15, 16), "side", "sewud"), el((1, 1, 9), (15, 15, 16), "front", "n")])
        turn = {"north": 0, "east": 90, "south": 180, "west": 270}
        write(os.path.join(assets, "blockstates/exhaust_fan.json"), {"variants": {
            f"facing={face}": [dict({"model": f"{MODID}:block/exhaust_fan", "weight": 3}, **({"y": y} if y else {})),
                               dict({"model": f"{MODID}:block/exhaust_fan_extractor", "weight": 1}, **({"y": y} if y else {}))]
            for face, y in turn.items()}})
    vent_plate(lang, write, assets, data)
    # what a duct joins besides another duct
    write(os.path.join(data, MODID, "tags/block/duct_joins.json"), {"replace": False, "values": [
        f"{MODID}:{b}" for b in ("air_conditioner", "vent_box", "exhaust_fan", "vent_plate")]})
    out = os.path.join(data, MODID, "structures/wall")
    os.makedirs(out, exist_ok=True)
    for name, cells in joined_pieces().items():
        size = tuple(max(c[i] for c in cells) + 1 for i in range(3))
        with gzip.GzipFile(os.path.join(out, name + ".nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, size))
    return ["vent_plate"]
