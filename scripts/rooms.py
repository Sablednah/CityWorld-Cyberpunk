"""Bathrooms, kitchens and shops: what a room is fitted out with, in this mod's two tiers. Called from gen_blocks.py; the
Java is RoomBlocks.java (written here) and the block classes brought from CityWorld: City Kit.

Owner, 2026-12-29: "what have we [made] in citykit that should go the other way? (or should with a cyber-reskin lol)", and of
the list, bathrooms, kitchens and shop racks first: "yeah go ahead".

    gloss   black gloss and dark steel, a lit line under a worktop and along a shelf, a mirror with a lit frame (the towers)
    worn    stained enamel, scuffed steel, rust, a cracked mirror, one tired amber lamp (the sprawl)

THE SHAPES ARE THE KIT'S. scripts/room_shapes.py is its scripts/kit_rooms.py with this mod's names in it (car_blocks.py and
chemicals.py are brought the same way, for hover_shells.py and gen_blocks.py): never edit it, bring it again with `python3 scripts/rooms.py --bring <the kit's checkout>`. This file runs it once a tier in a folder of its own,
repaints every picture (PAINT), lights parts of some (LIT) and moves what is wanted (WANTED) into the mod under the tier's name.
A lit part is a rectangle of a PICTURE: every face that shows it, on any shape of the piece (a corner unit, a joined shelf),
gets a full-bright copy of that part a hair in front of it. CityWorld lays the pieces, from the look's pools (POOLS).
"""
import json
import os
import random
import re
import shutil
import sys
import tempfile

from PIL import Image

MODID = "cityworld_cyberpunk"
PACKAGE = "com.sablednah.cityworldcyberpunk"
HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == "__main__" and "--bring" in sys.argv:
    kit = os.path.join(sys.argv[sys.argv.index("--bring") + 1], "scripts")
    # (car_blocks: a car's mesh as blocks, for hover_shells.py; chemicals: the coloured liquids, which gen_blocks.py lays)
    for theirs, ours in (("kit_rooms", "room_shapes"), ("car_blocks", "car_blocks"), ("chemicals", "chemicals")):
        text = open(os.path.join(kit, theirs + ".py"), encoding="utf-8").read()
        for a, b in (("cityworld_citykit", MODID), ("com.sablednah.cityworldcitykit", PACKAGE)):
            assert a in text or theirs != "kit_rooms"
            text = text.replace(a, b)
        head = f'# BROUGHT from CityWorld: City Kit (scripts/{theirs}.py) by scripts/rooms.py --bring: do not edit here.\n'
        assert text.startswith("#!/usr/bin/env python3\n")
        open(os.path.join(HERE, ours + ".py"), "w", encoding="utf-8").write(text.replace("#!/usr/bin/env python3\n", head, 1))
        print("brought", ours, len(text.splitlines()), "lines")
    sys.exit()

import room_shapes as R  # noqa: E402

# the toilet: the kit's too, but it is drawn in its scripts/gen_kit.py, not with the rooms
R.block("toilet", "Toilet", f"p -> new {R.B_}SeatBlock(p, 3.5, 0, 2.5, 12.5, 15, 15, 8),\n                {R.piece('QUARTZ', 'STONE')}",
        dict(facing=R.FACING), pools=["furniture/toilet"])


TOILET = [R.el((5.5, 0, 5, 10.5, 5, 11), "#porcelain"), R.el((4, 5, 2.5, 12, 8, 11.5), "#porcelain", up="#top"),
          R.el((3.5, 5, 11.5, 12.5, 15, 15), "#porcelain"), R.el((4.5, 8, 10.5, 11.5, 15, 11.5), "#porcelain"),
          R.el((7, 15, 12.5, 9, 15.4, 13.5), "#chrome")]


def toilet(k):
    def top(put, rnd):  # the bowl from above: the rim, and the water in it
        R.fill(put, rnd, R.PORCELAIN, 2)
        for y in range(16):
            for x in range(16):
                d = ((x - 7.5) / 2.6) ** 2 + ((y - 6.5) / 3.4) ** 2
                if d <= 1.5:
                    put(x, y, (96, 146, 184) if d <= 1 else R.dark(R.PORCELAIN, -36))

    white, chrome = k.block_texture("porcelain"), k.block_texture("chrome")
    k.model2("toilet", {"porcelain": white, "top": k.picture("toilet_top", top), "chrome": chrome}, TOILET)
    R.states_file(k, "toilet", lambda s: "toilet")


R.WRITERS.append(toilet)

CYAN, MAGENTA, AMBER, ICE = (78, 232, 255), (255, 72, 176), (255, 172, 74), (206, 244, 255)
RED, LIME = (255, 62, 62), (110, 255, 170)

# what each tier has of the kit's pieces; and the small things, made once (gloss) and stood in both tiers
ROOMS = ["shower", "toilet", "basin", "bath", "towel_rack", "bathroom_cabinet", "stall_panel", "stall_door", "hand_dryer",
         "kitchen_unit", "kitchen_sink", "wall_unit", "fridge_freezer", "washer", "dryer", "oven", "oven_hood",
         "checkout", "till", "goods_shelf", "peg_shelf", "tool_peg_shelf", "clothes_rail", "round_clothes_rail", "fridge_cabinet",
         "partition", "meeting_table", "whiteboard", "water_cooler", "photocopier", "filing_cabinet",
         # 2026-12-30: cells, the cold end of a shop, a store's racks, a works
         "cell_bars", "cell_door", "drinks_cooler", "freezer_cabinet", "chest_freezer", "serve_over", "rack_upright", "rack_beam",
         "pallet", "boxed_pallet", "sack_pallet", "drum_pallet", "control_desk", "control_cabinet", "conveyor", "factory_press"]
SMALL = ["toaster", "kettle", "blender", "jars", "spice_rack", "knife_rack", "coffee_machine", "desk_phone", "conference_phone"]
GLASS = {"frosted_glass": "privacy_glass", "frosted_glass_pane": "privacy_glass_pane"}
WANTED = {"gloss": ROOMS + SMALL, "worn": ROOMS}
WORD = {"gloss": "Gloss", "worn": "Worn"}
NAMES = {"privacy_glass": "Privacy Glass", "privacy_glass_pane": "Privacy Glass Pane", "gloss_whiteboard": "Holo Board",
         "gloss_partition": "Glass Partition"}
# a model that is seen through here and not in the kit: {its name's beginning: the layer}
LAYER = {"gloss": {"partition_side": "minecraft:translucent", "partition_end": "minecraft:translucent", "partition_reach": "minecraft:translucent", "partition_inventory": "minecraft:translucent"}, "worn": {}}
# how much light a piece gives off (the kit's number where none is said)
LIGHT = {"gloss": {"bathroom_cabinet": 8, "wall_unit": 6, "goods_shelf": 5, "peg_shelf": 4, "tool_peg_shelf": 4, "checkout": 5,
                   "shower": 4, "basin": 2, "whiteboard": 6, "meeting_table": 4, "water_cooler": 4, "photocopier": 2,
                   "chest_freezer": 3, "rack_beam": 2, "drum_pallet": 3},
         "worn": {"bathroom_cabinet": 3, "goods_shelf": 2}}


def clamp(v):
    return max(0, min(255, int(v)))


def lum(c):
    return (c[0] * 3 + c[1] * 5 + c[2] * 2) / 10.0


# ---- painting: PAINT[tier][picture] = paint(img, rnd), after the kit's own has been drawn ------------------------

def tone(base, ref, gain=0.45, tint=0.0):
    """The picture's lights and darks about `ref`, laid on `base`: a white panel becomes a black one, its lines still there."""
    def paint(img, rnd):
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = img.getpixel((x, y))
                d = (lum((r, g, b)) - ref) * gain
                img.putpixel((x, y), tuple(clamp(base[i] + d + ((r, g, b)[i] - lum((r, g, b))) * tint) for i in range(3)) + (a,))
    return paint


def tone_but(but, base, ref, gain):
    """tone(), leaving every cell of the colour `but` alone."""
    toned = tone(base, ref, gain)

    def paint(img, rnd):
        whole = img.copy()
        toned(img, rnd)
        for y in range(img.height):
            for x in range(img.width):
                if whole.getpixel((x, y))[:3] == tuple(but):
                    img.putpixel((x, y), whole.getpixel((x, y)))
    return paint


def then(*steps):
    def paint(img, rnd):
        for step in steps:
            step(img, rnd)
    return paint


def bar(x0, y0, x1, y1, c, a=255):
    def paint(img, rnd):
        for y in range(y0, y1):
            for x in range(x0, x1):
                img.putpixel((x, y), tuple(c) + (a,))
    return paint


def rim(c, inset=0):
    def paint(img, rnd):
        lo, hi = inset, 15 - inset
        for i in range(lo, hi + 1):
            for p in ((i, lo), (i, hi), (lo, i), (hi, i)):
                img.putpixel(p, tuple(c) + (255,))
    return paint


def rust(drips=3, specks=9):
    """Stains: brown runs down from an edge, and specks. Never on a clear pixel."""
    def paint(img, rnd):
        def stain(x, y, by, c=(122, 74, 40)):
            if 0 <= x < 16 and 0 <= y < 16:
                r, g, b, a = img.getpixel((x, y))
                if a:
                    img.putpixel((x, y), (clamp(r + (c[0] - r) * by), clamp(g + (c[1] - g) * by), clamp(b + (c[2] - b) * by), a))
        for _ in range(drips):
            x, y, n = rnd.randrange(16), rnd.randrange(0, 9), rnd.randint(3, 8)
            for i in range(n):
                stain(x, y + i, 0.55 * (1 - i / (n + 1)))
        for _ in range(specks):
            stain(rnd.randrange(16), rnd.randrange(16), rnd.uniform(0.15, 0.4))
    return paint


def cracked(img, rnd):
    for x, y in ((3, 2), (4, 3), (5, 4), (5, 5), (6, 6), (7, 6), (8, 7), (9, 8), (10, 8), (11, 9), (12, 11), (6, 7), (5, 8), (5, 9), (4, 11),
                 (8, 5), (9, 4), (10, 3)):
        img.putpixel((x, y), (54, 60, 66, 255))


def scan(img, rnd):  # privacy glass: smoke with a violet cast, a finer line every second row, all but opaque (at 226 the
    # lit edge of a mirror showed through it from the street)
    for y in range(16):
        for x in range(16):
            j = rnd.randint(-3, 3) - (9 if y % 2 else 0)
            img.putpixel((x, y), (clamp(74 + j), clamp(78 + j), clamp(104 + j), 247))


def holo(img, rnd):
    """A white board's drawing as light on dark glass: white is the glass, each ink its neon."""
    for y in range(16):
        for x in range(16):
            r, g, b, _ = img.getpixel((x, y))
            c = (12, 26, 42) if y % 2 else (15, 32, 50)
            if min(r, g, b) < 215:
                c = MAGENTA if r > g + 40 and r > b else AMBER if r > b + 60 else (110, 255, 170) if g > r + 30 and g >= b else CYAN if b > r + 25 else ICE
            img.putpixel((x, y), c + (255,))


def smoke(img, rnd):  # a partition's panel: smoked glass, the light along its top
    for y in range(16):
        for x in range(16):
            j = rnd.randint(-3, 3) + (10 if (x + y) % 11 == 0 else 0)
            img.putpixel((x, y), CYAN + (255,) if y == 0 else (clamp(52 + j), clamp(66 + j), clamp(92 + j), 150))


def recolour(*rules):
    """Cells a rule picks take its colour, the first that does: (which(r, g, b), colour)."""
    def paint(img, rnd):
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = img.getpixel((x, y))
                c = next((c for which, c in rules if a and which(r, g, b)), None)
                if c:
                    img.putpixel((x, y), tuple(c) + (a,))
    return paint


def yellow(r, g, b):
    return min(r, g) > b + 60


def pale(r, g, b):
    return min(r, g, b) > 190


def sparks(img, rnd):  # a ring of small lamps, lit
    for y in range(16):
        for x in range(16):
            r, g, b, _ = img.getpixel((x, y))
            img.putpixel((x, y), (CYAN if lum((r, g, b)) > 100 and g < r + 30 else (r, g, b)) + (255,))


BLACK, STEEL, STAIN, DULL = (42, 45, 55), (74, 79, 92), (168, 168, 150), (112, 117, 118)
PULL = (146, 154, 172)
WHITE = 236  # how light the kit's white surfaces are
gloss_white, worn_white = tone(BLACK, WHITE), then(tone(STAIN, WHITE, 0.8), rust())
gloss_steel, worn_steel = tone(STEEL, 176, 0.7), then(tone(DULL, 176, 0.8), rust(2, 12))

PAINT = {
    "gloss": {
        **{n: gloss_white for n in ("porcelain", "bath_porcelain", "bath_inside", "bath_side", "shower_tray", "cabinet_white",
                                    "unit_side_white", "machine_white", "shelf_white", "till_case", "checkout_side", "checkout_top",
                                    "stall_board", "dryer_case")},
        "basin_top": then(gloss_white, bar(4, 5, 12, 6, CYAN)),
        "peg_board": tone((44, 47, 57), 214, 0.5),
        **{n: gloss_steel for n in ("chrome", "room_steel", "sink_bowl", "hood_front", "hood_under", "fridge_front_lower", "fridge_front_upper",
                                    "toaster_top", "oven_front", "office_alu", "shower_rose", "chiller_grille", "knife_blade")},
        "shower_glass": tone((92, 110, 150), 200, 0.5),
        "bath_side": then(gloss_white, bar(0, 14, 16, 15, CYAN)),
        "cabinet_mirror": then(tone((132, 150, 176), 205, 0.9), rim(ICE)),
        "worktop": tone((26, 28, 34), 126, 0.35),
        # (its pulls picked out in steel: black on black they were not there)
        "unit_front_white": then(gloss_white, bar(5, 4, 6, 7, PULL), bar(10, 4, 11, 7, PULL), bar(0, 2, 16, 3, CYAN)),
        "wall_unit_front_white": then(gloss_white, bar(5, 9, 6, 12, PULL), bar(10, 9, 11, 12, PULL), bar(0, 15, 16, 16, CYAN)),
        "toilet_top": then(tone(BLACK, WHITE, 0.45, 0.9), bar(6, 4, 10, 9, (44, 150, 186))),
        "washer_front": then(tone(BLACK, WHITE, 0.45, 0.8), bar(3, 2, 6, 3, CYAN)),
        "dryer_front": then(tone(BLACK, WHITE, 0.45, 0.8), bar(3, 2, 6, 3, MAGENTA)),
        "rack_wood": tone((46, 48, 58), 120, 0.5),
        "shelf_edge": lambda img, rnd: [img.putpixel((x, y), CYAN + (255,)) for x in range(16) for y in range(16)],
        "checkout_front": then(tone(BLACK, 226, 0.3), bar(0, 3, 16, 5, MAGENTA)),
        "chiller_head": then(tone((40, 60, 84), 226, 0.8), bar(0, 7, 16, 9, ICE)),
        "chiller_back": tone((176, 214, 240), 240, 0.8),
        "stall_leaf": then(gloss_white, bar(7, 1, 9, 2, CYAN)),
        "towel_0": tone((58, 62, 74), 230, 0.6), "towel_1": tone((40, 132, 150), 120, 0.7), "towel_2": tone((150, 48, 108), 150, 0.7),
        "towel_3": tone((206, 210, 218), 140, 0.4),
        "frosted_glass": scan,
        "partition_fabric": smoke, **{f"whiteboard_{i}": holo for i in range(4)},
        "table_walnut": tone((30, 32, 40), 84, 0.3), "table_edge": bar(0, 0, 16, 16, CYAN), "table_leg": tone(STEEL, 62, 0.6),
        "cooler_white": gloss_white, "cooler_front": tone(BLACK, WHITE, 0.45, 0.8), "cooler_cap": tone(STEEL, 118, 0.5),
        "cooler_water": tone((64, 188, 226), 150, 0.6),
        **{n: tone(BLACK, 214, 0.5) for n in ("copier_body", "copier_front")}, "copier_lid": tone(STEEL, 100, 0.5),
        "filing_side": tone(BLACK, 138, 0.6), "filing_front": then(tone(BLACK, 138, 0.6), bar(6, 2, 10, 3, CYAN), bar(6, 10, 10, 11, CYAN)),
        "coffee_body_1": tone((126, 38, 78), 220, 0.6), "coffee_head_1": tone((126, 38, 78), 220, 0.6, 0.5),
        "speaker_ring": sparks,
        # cells: dark steel, a red eye over the lock
        **{n: tone(STEEL, 128, 0.6) for n in ("cell_bar", "cell_strap", "cell_frame")}, "cell_lock": then(tone(BLACK, 130, 0.5), bar(5, 2, 11, 3, RED)),
        # the cold end of a shop: black cases, the heads lit signs
        "cooler_case": tone((34, 36, 45), 43, 0.6), "cooler_wire": then(recolour((yellow, CYAN)), tone_but(CYAN, STEEL, 128, 0.6)),
        "cooler_head": tone((30, 52, 118), 136, 0.9, 0.5),
        "freezer_head": recolour((pale, (22, 34, 56)), (lambda r, g, b: True, ICE)),
        "freezer_tub": then(gloss_white, bar(0, 4, 16, 6, CYAN)), "freezer_pane": tone((120, 150, 190), 243, 0.6),
        "counter_front": then(gloss_white, bar(0, 12, 16, 13, MAGENTA)),
        # a store: gunmetal racks with a lit line along the beam, composite pallets, black drums banded by what is in them
        "rack_post": tone((58, 62, 74), 82, 0.7), "rack_brace": tone((52, 56, 66), 76, 0.7), "rack_beam": then(tone(BLACK, 133, 0.35), bar(0, 2, 16, 3, CYAN)),
        "rack_mesh": tone(STEEL, 170, 0.5), "rack_steel": tone(STEEL, 165, 0.5),
        "pallet_wood": tone((66, 70, 82), 144, 0.6), "pallet_carton": tone((84, 90, 108), 152, 0.8, 0.2), "pallet_sack": tone((176, 184, 200), 196, 0.7, 0.3),
        **{n: then(tone(BLACK, ref, 0.6), bar(0, 6, 16, 8, c)) for n, ref, c in (("drum_a", 95, CYAN), ("drum_b", 98, MAGENTA), ("drum_c", 78, AMBER), ("drum_d", 156, LIME))},
        "drum_lid": tone(STEEL, 139, 0.6),
        # a works
        "console_body": tone(BLACK, 147, 0.5), "console_front": then(tone(BLACK, 141, 0.5), bar(0, 1, 16, 2, CYAN)), "console_panel": tone((30, 32, 40), 70, 0.6),
        "console_ledge": tone(STEEL, 97, 0.5), "console_meters": recolour((pale, (24, 70, 92)), (lambda r, g, b: r > b + 60, MAGENTA), (lambda r, g, b: max(r, g, b) < 60, (20, 22, 28))),
        "cabinet_grey": tone(BLACK, 154, 0.5), "cabinet_low": tone(BLACK, 140, 0.5, 0.9),
        **{f"cabinet_high_{i}": then(tone(BLACK, 137, 0.5, 1.0), bar(3, 13, 13, 14, CYAN)) for i in range(3)},
        "conveyor_belt": tone((27, 28, 35), 49, 0.8), "conveyor_frame": tone(STEEL, 125, 0.6), "conveyor_roller": tone((112, 118, 134), 174, 0.7),
        "press_case": tone(BLACK, 108, 0.6), "press_plate": tone((52, 56, 68), 105, 0.8), "press_dark": tone((30, 32, 39), 72, 0.6),
    },
    "worn": {
        **{n: worn_white for n in ("porcelain", "bath_porcelain", "bath_inside", "bath_side", "shower_tray", "cabinet_white", "basin_top",
                                   "machine_white", "washer_front", "dryer_front", "till_case", "checkout_side",
                                   "peg_board", "dryer_case", "chiller_back", "chiller_head")},
        **{n: worn_steel for n in ("chrome", "room_steel", "sink_bowl", "hood_front", "hood_under", "fridge_front_lower", "fridge_front_upper",
                                   "toaster_top", "oven_front", "office_alu", "shower_rose", "chiller_grille", "checkout_top", "worktop")},
        "toilet_top": then(tone(STAIN, WHITE, 0.8, 0.5), rust(2, 6)),
        "checkout_front": then(tone(STAIN, 226, 0.5), bar(0, 3, 16, 5, (176, 128, 52)), rust(4, 14)),
        "shower_glass": then(tone((150, 156, 136), 200, 0.6), rust(2, 6)),
        "cabinet_mirror": then(tone((138, 146, 142), 205, 0.7), cracked),
        **{n: then(tone((92, 108, 104), WHITE, 0.7), rust(3, 10)) for n in ("unit_front_white", "wall_unit_front_white", "unit_side_white")},
        "shelf_white": then(tone((108, 104, 92), 220, 0.8), rust(3, 14)),
        "shelf_edge": lambda img, rnd: [img.putpixel((x, y), (AMBER if x % 8 < 3 else (92, 84, 70)) + (255,)) for x in range(16) for y in range(16)],
        "stall_board": then(tone((98, 112, 100), 206, 0.8), rust(3, 10)), "stall_leaf": then(tone((98, 112, 100), 206, 0.8), rust(4, 8)),
        "partition_fabric": then(tone((112, 100, 78), 132, 0.9), rust(3, 12)),
        **{f"whiteboard_{i}": then(tone((186, 184, 166), 246, 0.8, 0.6), rust(2, 8)) for i in range(4)},
        "table_walnut": then(tone((96, 88, 76), 84, 0.9), rust(1, 10)), "table_edge": tone((58, 56, 54), 48, 0.8),
        "cooler_white": worn_white, "cooler_front": then(tone(STAIN, WHITE, 0.8, 0.6), rust(2, 6)), "cooler_cap": tone(DULL, 118, 0.6),
        "cooler_water": tone((112, 128, 92), 150, 0.7),
        **{n: then(tone(STAIN, 214, 0.8), rust(3, 9)) for n in ("copier_body", "copier_front")}, "copier_lid": then(tone(DULL, 100, 0.8), rust(1, 8)),
        "filing_side": then(tone((104, 112, 104), 138, 0.9), rust(4, 14)), "filing_front": then(tone((104, 112, 104), 138, 0.9), rust(3, 10)),
        "towel_0": tone((150, 146, 128), 230, 0.7), "towel_1": tone((84, 96, 108), 120, 0.7), "towel_2": tone((104, 100, 76), 150, 0.7),
        "towel_3": tone((122, 84, 66), 140, 0.7),
        **{n: then(tone((104, 94, 82), 128, 0.9), rust(4, 14)) for n in ("cell_bar", "cell_strap", "cell_frame", "cell_lock")},
        "cooler_case": then(tone((86, 90, 84), 43, 0.9), rust(3, 12)), "cooler_wire": then(tone(DULL, 128, 0.7, 0.5), rust(1, 6)),
        "cooler_head": then(tone((116, 124, 112), 136, 0.6, 0.35), rust(3, 10)), "drink_bottles": tone((132, 126, 110), 166, 0.8, 0.6), "drink_cans": tone((132, 126, 110), 170, 0.8, 0.6),
        "freezer_head": then(tone((170, 172, 158), 224, 0.8, 0.5), rust(3, 10)), "freezer_tub": then(tone(STAIN, 222, 0.8, 0.5), rust(4, 12)),
        "freezer_lining": then(tone((172, 178, 168), 235, 0.9), rust(1, 5)), "frozen_foods": tone((140, 136, 120), 174, 0.8, 0.6),
        "counter_front": then(tone(STAIN, 226, 0.8), rust(4, 12)), "counter_cuts": tone((132, 112, 98), 172, 0.8, 0.6), "counter_leaves": tone((92, 90, 56), 103, 0.8, 0.5),
        "rack_post": then(tone((78, 88, 94), 82, 0.9), rust(4, 14)), "rack_brace": then(tone((78, 88, 94), 76, 0.9), rust(3, 12)),
        "rack_beam": then(tone((146, 92, 48), 133, 0.8), rust(4, 14)), **{n: then(tone(DULL, 168, 0.8), rust(3, 12)) for n in ("rack_mesh", "rack_steel")},
        "pallet_wood": then(tone((110, 96, 78), 144, 0.9), rust(1, 8)), "pallet_carton": then(tone((130, 110, 84), 152, 0.9, 0.3), rust(2, 8)), "pallet_sack": tone((152, 142, 116), 196, 0.8, 0.5),
        **{n: then(tone(c, ref, 0.9), rust(4, 18)) for n, ref, c in (("drum_a", 95, (62, 82, 96)), ("drum_b", 98, (116, 58, 46)), ("drum_c", 78, (74, 74, 70)), ("drum_d", 156, (142, 118, 60)))},
        "drum_lid": then(tone((112, 104, 94), 139, 0.8), rust(2, 14)),
        **{n: then(tone((126, 126, 108), ref, 0.9), rust(3, 11)) for n, ref in (("console_body", 147), ("console_front", 141), ("cabinet_grey", 154))},
        "console_panel": then(tone((74, 72, 66), 70, 0.9), rust(1, 8)), "console_ledge": then(tone((92, 88, 78), 97, 0.8), rust(2, 10)), "console_meters": tone((126, 120, 98), 140, 0.7, 0.6),
        **{f"cabinet_{n}": then(tone((124, 124, 106), 138, 0.8, 0.7), rust(3, 9)) for n in ("low", "high_0", "high_1", "high_2")},
        "conveyor_belt": then(tone((62, 58, 53), 49, 0.9), rust(2, 10)), "conveyor_frame": then(tone(DULL, 125, 0.8), rust(3, 14)), "conveyor_roller": then(tone((120, 116, 108), 174, 0.7), rust(2, 12)),
        "press_case": then(tone((106, 104, 82), 108, 0.9), rust(4, 14)), "press_plate": then(tone((106, 104, 82), 105, 0.9), rust(3, 12)), "press_dark": then(tone((70, 66, 60), 72, 0.9), rust(2, 10)),
        "press_hazard": then(tone((116, 100, 64), 105, 0.7, 0.7), rust(3, 12)),
    },
}
# what of a picture is lit: rectangles (u0, v0, u1, v1) of it
LIT = {
    "gloss": {"basin_top": [(4, 5, 12, 6)], "toilet_top": [(6, 4, 10, 9)], "bath_side": [(0, 14, 16, 15)], "cabinet_mirror": [(0, 0, 16, 1), (0, 15, 16, 16), (0, 1, 1, 15), (15, 1, 16, 15)],
              "unit_front_white": [(0, 2, 16, 3)], "wall_unit_front_white": [(0, 15, 16, 16)], "washer_front": [(3, 2, 6, 3)],
              "dryer_front": [(3, 2, 6, 3)], "shelf_edge": [(0, 0, 16, 16)], "checkout_front": [(0, 3, 16, 5)], "chiller_head": [(0, 7, 16, 9)],
              "stall_leaf": [(7, 1, 9, 2)], "till_screen": [(0, 0, 16, 16)], "till_total": [(0, 0, 16, 16)],
              "partition_fabric": [(0, 0, 16, 1)], **{f"whiteboard_{i}": [(0, 0, 16, 16)] for i in range(4)}, "table_edge": [(0, 0, 16, 16)],
              "cooler_water": [(0, 0, 16, 16)], "copier_panel": [(1, 2, 10, 13)], "filing_front": [(6, 2, 10, 3), (6, 10, 10, 11)],
              "coffee_head_0": [(5, 3, 11, 6)], **{f"phone_pad_{i}": [(1, 11, 9, 15)] for i in range(4)},
              "speaker_ring": [(0, 0, 16, 16)], "speaker_screen": [(0, 0, 16, 16)],
              "cell_lock": [(5, 2, 11, 3)], "freezer_tub": [(0, 4, 16, 6)], "counter_front": [(0, 12, 16, 13)], "rack_beam": [(0, 2, 16, 3)],
              **{f"drum_{i}": [(0, 6, 16, 8)] for i in "abcd"}, "console_front": [(0, 1, 16, 2)], **{f"cabinet_high_{i}": [(3, 13, 13, 14)] for i in range(3)}},
    "worn": {"till_total": [(0, 0, 16, 16)]},
}
# elements a piece has more of here: {model name: [element]} ("#lit" is a plain picture of the tier's light)
MORE = {"gloss": {
    # a strip of light under a wall unit's front edge, on the worktop; one over the shower's way in
    "wall_unit": [R.el((1, 5.7, 10, 15, 6, 11), "#lit", glow=True, up=None)],
    "shower_upper": [R.el((2, 22.7, 0.25, 14, 23, 0.75), "#lit", glow=True, up=None)],
}, "worn": {"bathroom_cabinet": [R.el((6, 14, 12.5, 10, 15, 14.5), "#lit", glow=True, down=None)]}}
LAMP = {"gloss": ICE, "worn": AMBER}

# a face's axes: which way its picture's u and v run in the cell (axis, whether it runs toward the high end)
AXES = {"north": ((0, False), (1, False)), "south": ((0, True), (1, False)), "west": ((2, True), (1, False)),
        "east": ((2, False), (1, False)), "up": ((0, True), (2, True)), "down": ((0, True), (2, False))}
OUT = {"north": (2, -1), "south": (2, 1), "west": (0, -1), "east": (0, 1), "up": (1, 1), "down": (1, -1)}
PROUD = 0.04  # a lit part stands this far before its face: on one plane the two would flicker


def lit_parts(elements, rects_of):
    """A full-bright copy of every lit part of a picture, before each face that shows it (rects_of(key) -> rectangles)."""
    out = []
    for e in elements:
        if e.get("light_emission"):
            continue
        for face, spec in e["faces"].items():
            uv = list(spec.get("uv") or R.face_uv(face, e["from"], e["to"]))
            for rect in rects_of(spec["texture"].lstrip("#")):
                lo, hi, part, seen = list(e["from"]), list(e["to"]), [0, 0, 0, 0], True
                for i, (axis, up) in enumerate(AXES[face]):
                    a, b = uv[i], uv[i + 2]
                    if a == b:
                        seen = False
                        break
                    # where along the face (0 to 1, the way the picture runs) the lit part begins and ends
                    t0, t1 = sorted(((rect[i] - a) / (b - a), (rect[i + 2] - a) / (b - a)))
                    t0, t1 = max(0.0, t0), min(1.0, t1)
                    if t1 - t0 < 1e-4:
                        seen = False
                        break
                    size = e["to"][axis] - e["from"][axis]
                    lo[axis], hi[axis] = ((e["from"][axis] + t0 * size, e["from"][axis] + t1 * size) if up
                                          else (e["to"][axis] - t1 * size, e["to"][axis] - t0 * size))
                    part[i], part[i + 2] = a + t0 * (b - a), a + t1 * (b - a)
                if not seen:
                    continue
                axis, way = OUT[face]
                at = (e["to"] if way > 0 else e["from"])[axis] + way * PROUD
                if not -16 <= at <= 32:  # (the game drops a model that reaches further: the face steps back instead, as the bath's item)
                    at = max(-16, min(32, at))
                    (e["to"] if way > 0 else e["from"])[axis] = at - way * PROUD
                lo[axis] = hi[axis] = at
                piece = {"from": [round(v, 4) for v in lo], "to": [round(v, 4) for v in hi],
                         "faces": {face: {"texture": spec["texture"], "uv": [round(v, 4) for v in part]}}, "light_emission": 15, "shade": False}
                if "rotation" in e:
                    piece["rotation"] = e["rotation"]
                out.append(piece)
    return out


class Bench:
    """What the kit's generator is to its shapes (picture, model2, write, mix, block_texture), for one tier, in a folder of its own."""

    def __init__(self, tier, folder):
        self.tier, self.ASSETS, self.drawn = tier, folder, set()

    @staticmethod
    def mix(a, b, t):
        return tuple(int(x + (y - x) * t) for x, y in zip(a, b))

    def write(self, path, obj):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump(obj, open(path, "w", encoding="utf-8"))

    def picture(self, name, draw, size=(16, 16), folder=None):
        path = os.path.join(self.ASSETS, "textures/block", name + ".png")
        if name not in self.drawn:
            img = Image.new("RGBA", size, (0, 0, 0, 0))

            def put(x, y, c, a=255):
                if 0 <= x < size[0] and 0 <= y < size[1]:
                    img.putpixel((int(x), int(y)), tuple(clamp(v) for v in c[:3]) + (a,))

            draw(put, random.Random("kit-" + name))
            paint = PAINT[self.tier].get(name)
            if paint:
                paint(img, random.Random(self.tier + "-" + name))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img.save(path)
            self.drawn.add(name)
        return f"{MODID}:block/{name}"

    def block_texture(self, kind):
        plain = {"porcelain": R.PORCELAIN, "chrome": (188, 192, 200), "black_gloss": (24, 25, 30), "desk_top": (120, 90, 60)}[kind]
        return self.picture(kind, R.flat(plain, 3))

    def model2(self, name, textures, elements, layer=None, display=None):
        name_of = {k: v.split("/")[-1] for k, v in textures.items()}
        elements = json.loads(json.dumps(elements))
        more = json.loads(json.dumps(MORE[self.tier].get(name, [])))
        if more:
            textures = dict(textures, lit=self.picture("lamp", R.flat(LAMP[self.tier], 0)))
        elements += lit_parts(elements, lambda key: LIT[self.tier].get(name_of.get(key), ())) + more
        for e in elements:  # (a face past its picture's edge would show the atlas's next picture: gen_kit.pictures_inside)
            for face, spec in e["faces"].items():
                uv = list(spec.get("uv") or R.face_uv(face, e["from"], e["to"]))
                if min(uv) < 0 or max(uv) > 16:
                    for a, b in ((0, 2), (1, 3)):
                        lo, hi = min(uv[a], uv[b]), max(uv[a], uv[b])
                        assert hi - lo <= 16.0001, (name, face, uv)
                        by = 0 if lo >= 0 and hi <= 16 else 16 if hi <= 0 else -16 if lo >= 16 else -lo if lo < 0 else 16 - hi
                        uv[a], uv[b] = uv[a] + by, uv[b] + by
                    spec["uv"] = [round(v, 4) for v in uv]
        m = {"parent": "minecraft:block/block", "textures": dict(textures, particle=next(iter(textures.values()))), "elements": elements}
        layer = next((v for k, v in LAYER[self.tier].items() if name.startswith(k)), layer)
        if layer:
            m["render_type"] = layer
        if display:
            m["display"] = display
        self.write(os.path.join(self.ASSETS, "models/block", name + ".json"), m)


ROWS = {row["id"]: row for row in R.ROWS}


def new_id(tier, bid):
    return GLASS.get(bid) or f"{tier}_{bid}"


def pieces():
    """Every block here: (tier, the kit's id, this mod's id)."""
    return [(tier, bid, new_id(tier, bid)) for tier, ids in WANTED.items() for bid in ids + (list(GLASS) if tier == "gloss" else [])]


def pools(tier):
    """CityWorld's pools and what of a tier joins each (furniture.FURNITURE_POOLS has the rest of the tier)."""
    out = {}
    for pool, ids in R.POOLS.items():
        for bid in ids:
            if bid in WANTED[tier] or bid in GLASS or bid in SMALL:
                out.setdefault(pool, []).append(new_id("gloss" if bid in SMALL else tier, bid))
    return out


def furniture_map():
    """What CityWorld's furniture map is told of each piece (data/cityworld/data_maps/block/furniture.json)."""
    return {f"{MODID}:{new}": dict({"facingOffset": 0}, **R.FURNITURE.get(bid, {})) for _, bid, new in pieces()
            if bid not in GLASS}


def rooms(lang, write, assets, data):
    for path in ("models/block/rooms", "textures/block/rooms"):  # (all of it is written again)
        shutil.rmtree(os.path.join(assets, path), ignore_errors=True)
    for tier in WANTED:
        with tempfile.TemporaryDirectory() as folder:
            bench = Bench(tier, folder)
            for writer in R.WRITERS:
                writer(bench)
            here = f"{MODID}:block/rooms/{tier}/"
            moved = lambda text: re.sub(rf"{MODID}:block/([a-z0-9_]+)\"", lambda m: f'{here}{m.group(1)}"', text)
            todo, done, pictures = [], set(), set()

            def take(path, to):
                text = moved(open(os.path.join(folder, path), encoding="utf-8").read())
                write(os.path.join(assets, to), json.loads(text))
                todo.extend(re.findall(re.escape(here) + r"([a-z0-9_]+)", text))

            for t, bid, new in pieces():
                if t != tier:
                    continue
                take(f"blockstates/{bid}.json", f"blockstates/{new}.json")
                item = R.ITEM_MODELS.get(bid, bid)
                todo.append(item)
                write(os.path.join(assets, "items", new + ".json"), {"model": {"type": "minecraft:model", "model": here + item}})
                pool = {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{new}"}],
                        "conditions": [{"condition": "minecraft:survives_explosion"}]}
                row = ROWS[bid]
                when = row.get("loot_when")
                if when:
                    pool["conditions"].append({"condition": "minecraft:block_state_property", "block": f"{MODID}:{new}", "properties": when})
                write(os.path.join(data, MODID, "loot_table/blocks", new + ".json"), {"type": "minecraft:block", "pools": [pool]})
                lang[f"block.{MODID}.{new}"] = NAMES.get(new, f"{WORD[tier]} {row['name']}")
            while todo:
                name = todo.pop()
                if name in done:
                    continue
                done.add(name)
                if os.path.exists(os.path.join(folder, f"models/block/{name}.json")):
                    take(f"models/block/{name}.json", f"models/block/rooms/{tier}/{name}.json")
                if name in bench.drawn:
                    pictures.add(name)
                elif not os.path.exists(os.path.join(folder, f"models/block/{name}.json")):
                    raise SystemExit(f"rooms.py: {tier}: nothing called {name}")
            os.makedirs(os.path.join(assets, f"textures/block/rooms/{tier}"), exist_ok=True)
            for name in pictures:
                shutil.copy(os.path.join(folder, f"textures/block/{name}.png"), os.path.join(assets, f"textures/block/rooms/{tier}/{name}.png"))
    lang.update({f"{MODID}.configuration.rooms": "Rooms",
                 f"{MODID}.configuration.rooms.tooltip": "Bathrooms, kitchens and shops: the pieces a room is fitted out with.",
                 f"{MODID}.configuration.ovenFuelShare": "Oven fuel",
                 f"{MODID}.configuration.ovenFuelShare.tooltip": "How long a piece of fuel lasts in an oven, as a share of its time in a furnace. A smoker's is a half.",
                 f"{MODID}.configuration.styleByHand": "Change a look by hand",
                 f"{MODID}.configuration.styleByHand.tooltip": "Using a shelf, a rail of clothes or a towel rail with an empty hand changes its look."})
    write(os.path.join(data, "cityworld/data_maps/block/furniture.json"), {"replace": False, "values": furniture_map()})
    # the shapes' other tags: glass, doors, and which desk's top a partition carries on (two of the kit's three desks came from here)
    for path, ids in R.TAGS.items():
        news = [new for i in ids for _, bid, new in pieces() if bid == i] + [i for i in ids if i in ("metal_desk", "executive_desk")]
        write(os.path.join(data, path + ".json"), {"replace": False, "values": [f"{MODID}:{i}" for i in news]})
    java()
    return [new for _, bid, new in pieces()]


def java():
    lines = []
    for tier, bid, new in pieces():
        text = ROWS[bid]["java"].replace(f'("{bid}"', f'("{new}"', 1)
        light = LIGHT[tier].get(bid)
        if light:
            text, n = re.subn(r"(SoundType\.[A-Z_]+, )0\)", rf"\g<1>{light})", text)
            assert n == 1, (bid, text)
        lines.append("        " + text.replace("KitBlocks::", "RoomBlocks::"))
    body = "\n".join(lines)
    open(os.path.join(HERE, "../src/main/java", PACKAGE.replace(".", "/"), "RoomBlocks.java"), "w", encoding="utf-8").write(f'''package {PACKAGE};

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.UnaryOperator;

import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;

/**
 * What a bathroom, a kitchen and a shop are fitted out with, in two tiers. GENERATED by scripts/rooms.py: change that. The shapes
 * and the block classes are CityWorld: City Kit's; CityWorld lays the pieces, from the look's pools.
 */
public final class RoomBlocks {{

    private RoomBlocks() {{
    }}

    /** Every one of them: which of them hold things is asked by the block entities (CyberBlockEntities). */
    public static final List<DeferredBlock<? extends Block>> ALL = new ArrayList<>();

    private static <B extends Block> void add(String id, Function<BlockBehaviour.Properties, B> make, UnaryOperator<BlockBehaviour.Properties> properties) {{
        ALL.add(StreetKitBlocks.add(id, make, properties));
    }}

    /** A toilet cubicle's door: the game's door, of a kind a hand opens. Its item stands both halves. */
    private static void stallDoor(String id, MapColor colour) {{
        DeferredBlock<DoorBlock> block = CyberBlocks.BLOCKS.registerBlock(id, p -> new DoorBlock(BlockSetType.BIRCH, p),
                p -> p.mapColor(colour).strength(1.5F).noOcclusion().pushReaction(PushReaction.DESTROY));
        CyberBlocks.ITEMS.registerItem(id, p -> new DoubleHighBlockItem(block.get(), p.useBlockDescriptionPrefix()));
        ALL.add(block);
    }}

    /** A cell's door of bars: the game's iron door in all but its look, so only a signal opens it. Its item stands both halves. */
    private static void cellDoor(String id) {{
        DeferredBlock<DoorBlock> block = CyberBlocks.BLOCKS.registerBlock(id, p -> new DoorBlock(BlockSetType.IRON, p),
                p -> p.mapColor(MapColor.METAL).strength(5.0F).requiresCorrectToolForDrops().noOcclusion().pushReaction(PushReaction.DESTROY));
        CyberBlocks.ITEMS.registerItem(id, p -> new DoubleHighBlockItem(block.get(), p.useBlockDescriptionPrefix()));
        ALL.add(block);
    }}

    /** Ironwork that is not a whole block. It wants a pickaxe. */
    private static BlockBehaviour.Properties iron(BlockBehaviour.Properties p) {{
        return p.mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion().requiresCorrectToolForDrops();
    }}

    private static BlockBehaviour.Properties piece(BlockBehaviour.Properties p, MapColor colour, SoundType sound, int light) {{
        return p.mapColor(colour).strength(1.5F, 4.0F).sound(sound).noOcclusion().lightLevel(s -> light);
    }}

    static {{
{body}
    }}

    /** Loads the class, so its blocks are registered. */
    public static void init() {{
    }}
}}
''')
