"""The rail kit: maglev track for the lines above ground and a monorail beam for the subway, each with a booster.

They are ordinary rails to the game (RailBlocks.java registers vanilla's RailBlock and PoweredRailBlock under
our ids, and both are in #minecraft:rails), so a minecart, a train mod's train and CityWorld's own track drawing
treat them as rail. Only the look is ours: a guideway in place of two steel rails on sleepers.

One list of boxes a track makes both its models and its textures. A box is drawn on the sheet as it is seen from
above (its top face reads the same square of the sheet it stands on), and its sides take the colour of one of its
own pixels, so a sheet an artist redraws keeps fitting the model. Three shapes come from the list: flat (north to
south), a corner (south to east: each box bent through the corner) and a slope (the flat boxes lifted and turned
45 degrees, as the game's own sloped rail is).

Called from gen_blocks.py; CityWorld is told which track to lay by gen_data.py's POOLS.
"""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"

# x0, x1 (across the track), y0, y1 (height), colour, jitter, glow
WHITE, STEEL, DARK, BED = (214, 220, 228), (120, 128, 140), (58, 62, 72), (38, 40, 48)
CYAN, AMBER, DIM = (70, 230, 255), (255, 176, 40), (84, 80, 76)
ORANGE, RED = (255, 122, 30), (255, 60, 50)


def maglev(strip):
    return [
        (1, 15, 0, 1, BED, 4, False),       # the bed
        (1, 3, 1, 2, STEEL, 6, False),      # the two reaction rails
        (13, 15, 1, 2, STEEL, 6, False),
        (5, 11, 1, 3, WHITE, 5, False),     # the guideway beam
        (7, 9, 3, 3.2, strip, 0, strip is not DIM),   # and the light down its middle
    ]


def monorail(strip):
    """The beam a metro sits astride. Owner, 2026-12-28: "the cyberpunk monorail - would look cool with a rail raised in
    midel of model - would fit in the slot of the monorail". The slot is trains.py metro()'s, in this block's pixels:
    3..13 across between the two skirts, and up to 7 (the underframe); so the head is a pixel clear of each skirt,
    and nearly a pixel under the train. It stands on a pad the width of its block (owner, 2026-12-30: "I like the grey
    pad bit either side of 'flat' but it needs raised middle"), half a pixel under the skirts."""
    return [
        (0, 4, 0, 1, BED, 4, False),        # the pad, to the left of the beam, under it and to its right
        (4, 12, 0, 1, BED, 4, False),
        (12, 16, 0, 1, BED, 4, False),
        (6, 10, 1, 4, DARK, 5, False),      # the web
        (4, 12, 4, 6, STEEL, 6, False),     # the head: the train runs on it and holds it between its skirts
        (7, 9, 6, 6.2, strip, 0, strip is not DIM),   # the power strip
    ]


# id, name, the boxes, whether it is a booster (straight shapes only, and a second look when powered)
TRACKS = [
    ("maglev_rail", "Maglev Track", maglev(CYAN), None),
    ("maglev_booster", "Maglev Booster Track", maglev(DIM), maglev(AMBER)),
    ("monorail", "Monorail Track", monorail(ORANGE), None),
    ("monorail_booster", "Monorail Booster Track", monorail(DIM), monorail(RED)),
]


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def flat_boxes(boxes):
    """Along the track from the north edge to the south."""
    return [((x0, y0, 0), (x1, y1, 16), c, j, glow) for x0, x1, y0, y1, c, j, glow in boxes]


def corner_boxes(boxes):
    """From the south edge round to the east: each box as a leg to the south and a leg to the east."""
    out = []
    for x0, x1, y0, y1, c, j, glow in boxes:
        out.append(((x0, y0, x0), (x1, y1, 16), c, j, glow))
        if x1 < 16:
            out.append(((x1, y0, x0), (16, y1, x1), c, j, glow))
    return out


def sheet(path, placed, seed, chevrons=None):
    """The track from above: every box's top, the later over the earlier."""
    img = Image.new("RGBA", (16, 16), BED + (255,))
    rnd = random.Random(seed)
    for (x0, _, z0), (x1, _, z1), c, j, _ in placed:
        for z in range(int(z0), int(z1)):
            for x in range(int(x0), int(x1)):
                img.putpixel((x, z), shade(c, rnd.randint(-j, j)) + (255,))
    if chevrons:  # a booster's arrows along the beam, pointing both ways as the game's own powered rail does
        for z in range(16):
            for x in (5, 6, 9, 10):
                if (z + (x if x < 8 else 15 - x)) % 4 == 0:
                    img.putpixel((x, z), chevrons + (255,))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def model(texture, placed, slope=0):
    elements = []
    for (x0, y0, z0), (x1, y1, z1), _, _, glow in placed:
        top = [x0, z0, x1, z1]
        side = [x0, z0, x0 + 1, z0 + 1]  # one of the box's own pixels: a flat colour
        e = {"from": [x0, y0 + (8 if slope else 0), z0], "to": [x1, y1 + (8 if slope else 0), z1],
             "faces": {"up": {"uv": top, "texture": "#rail"}, "down": {"uv": top, "texture": "#rail"},
                       **{f: {"uv": side, "texture": "#rail"} for f in ("north", "south", "east", "west")}}}
        if slope:
            e["rotation"] = {"origin": [8, 9, 8], "axis": "x", "angle": slope, "rescale": True}
        if glow:
            e["light_emission"] = 15
            e["shade"] = False
        elements.append(e)
    out = {"ambientocclusion": False, "textures": {"rail": texture, "particle": texture}, "elements": elements}
    if not slope:
        out["parent"] = "minecraft:block/block"  # for the item in a hand and a slot
    return out


def rail_kit(lang, write, assets, data):
    ids = []
    for bid, name, boxes, powered in TRACKS:
        ids.append(bid)
        tex = os.path.join(assets, "textures/block/rail")
        looks = [("", boxes)] + ([("_on", powered)] if powered else [])
        for suffix, look in looks:
            sheet(os.path.join(tex, f"{bid}{suffix}.png"), flat_boxes(look), bid + suffix,
                  chevrons=(look[-1][4] if powered else None))
            t = f"{MODID}:block/rail/{bid}{suffix}"
            write(os.path.join(assets, "models/block", f"{bid}{suffix}.json"), model(t, flat_boxes(look)))
            write(os.path.join(assets, "models/block", f"{bid}{suffix}_raised_ne.json"), model(t, flat_boxes(look), 45))
            write(os.path.join(assets, "models/block", f"{bid}{suffix}_raised_sw.json"), model(t, flat_boxes(look), -45))
        if not powered:
            sheet(os.path.join(tex, f"{bid}_corner.png"), corner_boxes(boxes), bid + "_corner")
            write(os.path.join(assets, "models/block", f"{bid}_corner.json"),
                  model(f"{MODID}:block/rail/{bid}_corner", corner_boxes(boxes)))

        # the game's own table of shapes (blockstates/rail.json and powered_rail.json), on our models
        def straight(prefix, suffix):
            m = f"{MODID}:block/{bid}{suffix}"
            return {
                prefix + "shape=north_south": {"model": m},
                prefix + "shape=east_west": {"model": m, "y": 90},
                prefix + "shape=ascending_north": {"model": m + "_raised_ne"},
                prefix + "shape=ascending_east": {"model": m + "_raised_ne", "y": 90},
                prefix + "shape=ascending_south": {"model": m + "_raised_sw"},
                prefix + "shape=ascending_west": {"model": m + "_raised_sw", "y": 90},
            }
        if powered:
            variants = {**straight("powered=false,", ""), **straight("powered=true,", "_on")}
        else:
            c = f"{MODID}:block/{bid}_corner"
            variants = {**straight("", ""),
                        "shape=south_east": {"model": c}, "shape=south_west": {"model": c, "y": 90},
                        "shape=north_west": {"model": c, "y": 180}, "shape=north_east": {"model": c, "y": 270}}
        write(os.path.join(assets, "blockstates", bid + ".json"), {"variants": variants})
        write(os.path.join(assets, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                                                  "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        lang[f"block.{MODID}.{bid}"] = name
    # rails to the game: what a minecart runs on, what a rail joins to, and what CityWorld's own drawing takes for track
    values = [f"{MODID}:{i}" for i in ids]
    write(os.path.join(data, "minecraft/tags/block/rails.json"), {"replace": False, "values": values})
    write(os.path.join(data, "minecraft/tags/item/rails.json"), {"replace": False, "values": values})
    return ids
