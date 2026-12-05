"""What the mod puts in the sky (owner, 2026-11-29: "balloons. any ideas what we can replace with that's a bit
cyberpunk?" - he picked the tethered aerostat, the giant holograms and the police spinner with a searchlight).

Structure templates, written here from shapes worked out in code, and the searchlight's block:

    structure/sky/aerostat.nbt          a tethered sensor blimp: stands for CityWorld's hot-air balloon
    structure/sky/aerostat_station.nbt  its winch on the ground (cityworld:airborne's "base")
    structure/sky/holo_koi.nbt, holo_cat.nbt, holo_planet.nbt   giant holograms over an emitter, stood on roofs
    structure/sky/spinner.nbt           a patrol craft, hovered over roofs (a spawn file's "lift")

Which of them CityWorld stands, and where, is scripts/gen_data.py's (an airborne file and spawn files).
A template's front is north (-z): CityWorld turns it.
"""
import gzip
import math
import os
import random

from PIL import Image

import fire_escape

MODID = "cityworld_cyberpunk"
m = lambda b: f"{MODID}:{b}"


def _save(data, name, cells, told=None):
    xs, ys, zs = [p[0] for p in cells], [p[1] for p in cells], [p[2] for p in cells]
    assert min(xs) >= 0 and min(ys) >= 0 and min(zs) >= 0, name
    size = (max(xs) + 1, max(ys) + 1, max(zs) + 1)
    assert size[0] <= 24 and size[2] <= 24, (name, size)
    out = os.path.join(data, MODID, "structures/sky")
    os.makedirs(out, exist_ok=True)
    with gzip.GzipFile(os.path.join(out, name + ".nbt"), "wb", mtime=0) as f:
        f.write(fire_escape.template(cells, size, told))
    return size


def _shift(cells, told=None):
    """Moves a shape drawn about any origin so its least corner is (0, 0, 0)."""
    x0, y0, z0 = (min(p[i] for p in cells) for i in range(3))
    move = lambda p: (p[0] - x0, p[1] - y0, p[2] - z0)
    return {move(p): b for p, b in cells.items()}, ({move(p): d for p, d in told.items()} if told else None)


# ---- the aerostat ---------------------------------------------------------------------------------------------
def aerostat():
    """A fat white blimp nineteen long on a cable: a sensor pod under its middle, fins at its tail, a red light."""
    cells = {}
    L, R = 19, 3.6
    for x in range(L):
        t = (x + 0.5 - L / 2) / (L / 2)
        r = R * math.sqrt(max(0.0, 1 - abs(t) ** (2.0 if t < 0 else 1.7)))  # a blunt nose (-x), a longer taper aft
        for y in range(-4, 5):
            for z in range(-4, 5):
                if r > 0.4 and (y / (r * 0.9)) ** 2 + (z / r) ** 2 <= 1:
                    belt = y == 0
                    cells[(x, y, z)] = m("chrome_plating") if belt else m("white_composite_panel")
    for x in range(L - 5, L):  # the fins: up, down and to both sides of the tail
        reach = 1 + (x - (L - 5)) // 2
        for k in range(1, reach + 2):
            for pos in ((x, k + 1, 0), (x, -k - 1, 0), (x, 0, k + 1), (x, 0, -k - 1)):
                cells.setdefault(pos, m("obsidian_panel"))
    mid = L // 2
    for dx in (-1, 0, 1):  # the pod, slung under the middle: dark, glazed, a warning light under it
        for dz in (-1, 0, 1):
            cells[(mid + dx, -5, dz)] = m("obsidian_panel") if (dx, dz) != (0, 0) else m("gunmetal_plating")
            cells[(mid + dx, -4, dz)] = m("gunmetal_plating")
    for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        cells[(mid + dx, -5, dz)] = m("smoked_glass")
    cells[(mid, -6, 0)] = m("gunmetal_plating")  # the cable's shackle: the middle of the floor, where the tether meets
    cells[(1, 0, 0)] = m("red_neon")  # a nose light
    cells[(mid, 4, 0)] = m("warning_light")
    return _shift(cells)[0]


def station():
    """The aerostat's ground station: a pad, a winch in its middle (the cable rises from it), a dish and a lamp."""
    cells = {}
    for x in range(5):
        for z in range(5):
            cells[(x, 0, z)] = m("dark_concrete")
    cells[(2, 1, 2)] = m("gunmetal_plating")  # the winch drum
    cells[(2, 2, 2)] = m("crane_cable")
    cells[(0, 1, 0)] = m("vent_grille")  # the plant cabinet
    cells[(0, 2, 0)] = m("satellite_dish") + "[facing=south]"
    cells[(4, 1, 4)] = m("ribbed_steel")
    cells[(4, 2, 4)] = m("warning_light")
    cells[(4, 1, 0)] = m("gunmetal_plating")
    cells[(0, 1, 4)] = m("gunmetal_plating")
    return cells


# ---- giant holograms ------------------------------------------------------------------------------------------
def _holo(shape):
    """A shape {(x, y, z): shown block} as a template: a lit emitter, a gap, and the shape as hologram cells."""
    shows = lambda name: fire_escape._compound([fire_escape._tag(10, "shown", fire_escape._compound(
        [fire_escape._tag(8, "Name", fire_escape._s(name))]))])
    xs, zs = [p[0] for p in shape], [p[2] for p in shape]
    cx, cz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2
    y0 = min(p[1] for p in shape)
    cells, told = {(cx, y0 - 5, cz): m("cyan_neon")}, {}  # the emitter, on the roof, four clear cells under the figure
    for pos, block in shape.items():
        cells[pos] = m("hologram")
        told[pos] = shows(block)
    return _shift(cells, told)


def koi():
    """A carp twenty long, swimming west: orange with white patches, a fan of a tail, a fin on its back."""
    rnd = random.Random("koi")
    shape = {}
    patch = {}
    def colour(x, y, z):
        key = (x // 3, (y + 9) // 2, (z + 9) // 2)
        if key not in patch:
            patch[key] = rnd.random()
        return "minecraft:white_concrete" if patch[key] < 0.34 else (
            "minecraft:black_concrete" if patch[key] > 0.94 else "minecraft:orange_concrete")
    for x in range(0, 16):
        t = (x + 0.5 - 7.5) / 8.0
        r = 3.3 * math.sqrt(max(0.0, 1 - abs(t) ** (2.0 if t < 0 else 1.5)))
        for y in range(-4, 5):
            for z in range(-3, 4):
                if r > 0.5 and (y / r) ** 2 + (z / (r * 0.62)) ** 2 <= 1:
                    shape[(x, y, z)] = colour(x, y, z)
    for x in range(15, 21):  # the tail: thin, fanning up and down
        spread = 1 + (x - 15)
        for y in range(-spread, spread + 1):
            if abs(y) >= spread - 2 or x < 18:
                shape[(x, y, 0)] = "minecraft:white_concrete" if (x + y) % 3 == 0 else "minecraft:orange_concrete"
    for x in range(5, 11):  # the fin on its back
        top = max(y for (xx, y, z) in shape if xx == x and z == 0)
        for k in range(1, 3 if 6 <= x <= 9 else 2):
            shape[(x, top + k, 0)] = "minecraft:orange_concrete"
    for x, side in ((4, 1), (4, -1), (5, 1), (5, -1)):  # the fins at its sides
        edge = max(z for (xx, y, z) in shape if xx == x and y == -1)
        shape[(x, -2, side * (edge + 1))] = "minecraft:white_concrete"
        shape[(x + 1, -3, side * (edge + 2))] = "minecraft:white_concrete"
    for side in (1, -1):  # an eye each side of the head
        edge = max(z for (xx, y, z) in shape if xx == 2 and y == 1)
        shape[(2, 1, side * edge)] = "minecraft:black_concrete"
    return _holo(shape)


def cat():
    """A beckoning cat seventeen high, facing north: white, a red collar and a gold bell, one paw up."""
    shape = {}
    W, R, K, G = "minecraft:white_concrete", "minecraft:red_concrete", "minecraft:black_concrete", "minecraft:gold_block"
    for x in range(-5, 6):
        for z in range(-4, 5):
            for y in range(0, 10):  # the body: an egg sat on the ground
                if (x / 4.4) ** 2 + ((y - 4.2) / 5.2) ** 2 + (z / 3.6) ** 2 <= 1:
                    shape[(x, y, z)] = W
            for y in range(9, 17):  # the head
                if (x / 3.7) ** 2 + ((y - 12.4) / 3.5) ** 2 + (z / 3.3) ** 2 <= 1:
                    shape[(x, y, z)] = W
    for sx in (-1, 1):  # ears, red inside
        for k in range(3):
            for dx in range(k, 3):
                shape[(sx * (1 + dx), 15 + k, 0)] = R if (k == 0 and dx == 1) else W
    for x in range(-4, 5):  # the collar, and the bell at the front
        for z in range(-4, 5):
            if (x, 9, z) in shape and ((x, 9, z - 1) not in shape or (x - 1, 9, z) not in shape or (x + 1, 9, z) not in shape
                                         or (x, 9, z + 1) not in shape):
                shape[(x, 9, z)] = R
    front = min(z for (x, y, z) in shape if x == 0 and y == 8)
    shape[(0, 8, front - 1)] = G
    for sx in (-1, 1):  # eyes and nose
        fz = min(z for (x, y, z) in shape if x == sx * 2 and y == 13)
        shape[(sx * 2, 13, fz)] = K
    shape[(0, 12, min(z for (x, y, z) in shape if x == 0 and y == 12))] = R
    for y in range(7, 16):  # the raised paw, out to one side
        for dx in (5, 6):
            shape[(dx, y, -1)] = W
    shape[(5, 16, -1)] = shape[(6, 16, -1)] = W
    shape[(5, 15, -2)] = shape[(6, 15, -2)] = R  # its pad
    for dx in (-5, -4):  # the other paw, at its chest
        for y in (5, 6):
            shape[(dx, y, -3)] = W
    return _holo(shape)


def planet():
    """A ringed planet: a banded globe seven across in a tilted ring thirteen across (a wider one found no roof)."""
    shape = {}
    for x in range(-4, 5):
        for y in range(-4, 5):
            for z in range(-4, 5):
                if x * x + y * y + z * z <= 3.6 ** 2:
                    band = (y + 4) % 4
                    shape[(x, y, z)] = ("minecraft:light_blue_concrete", "minecraft:cyan_concrete",
                                        "minecraft:light_blue_concrete", "minecraft:white_concrete")[band]
    tilt = math.radians(22)
    for a in range(720):  # the ring: an annulus tipped about the east-west line
        ang = a * math.tau / 720
        for r in (5.0, 5.6, 6.2):
            x, z = r * math.cos(ang), r * math.sin(ang)
            pos = (round(x), round(z * math.sin(tilt)), round(z * math.cos(tilt)))
            if pos not in shape or shape[pos].endswith("yellow_concrete") or shape[pos].endswith("orange_concrete"):
                shape[pos] = "minecraft:yellow_concrete" if r != 5.6 else "minecraft:orange_concrete"
    return _holo(shape)


# ---- the patrol craft -----------------------------------------------------------------------------------------
def spinner():
    """A police spinner eleven long: a dark hull, a glazed cabin, a bar of red and blue, lift lamps, a searchlight."""
    cells = {}
    hull, pale, glass = m("obsidian_panel"), m("white_composite_panel"), m("smoked_glass")
    for z in range(11):  # its length runs north-south, nose north
        half = 1 if z in (0, 10) else 2
        for x in range(-half, half + 1):
            cells[(x, 1, z)] = hull
            if 1 <= z <= 9:
                cells[(x, 2, z)] = pale if abs(x) == half else hull
    for z in range(2, 7):  # the cabin
        for x in (-1, 0, 1):
            cells[(x, 2, z)] = glass if z in (2, 3) or abs(x) == 1 else hull
            cells[(x, 3, z)] = glass if z == 2 else (hull if z > 2 else glass)
    for x in (-1, 0, 1):
        cells[(x, 3, 2)] = glass
        cells[(x, 3, 3)] = hull
    cells[(-1, 4, 4)] = m("red_neon")  # the light bar
    cells[(0, 4, 4)] = pale
    cells[(1, 4, 4)] = m("blue_neon")
    for x, z in ((-2, 2), (2, 2), (-2, 8), (2, 8)):  # lift lamps under its four corners
        cells[(x, 0, z)] = m("cyan_neon")
    for x in (-3, 3):  # stub wings aft
        for z in (7, 8):
            cells[(x, 1, z)] = hull
    cells[(0, 2, 10)] = m("red_neon")  # tail light
    cells[(0, 0, 5)] = m("searchlight")
    return _shift(cells)[0]


def spinner_twin():
    """A second patrol craft, thirteen long (owner, 2026-11-30: "a second design to randomly pick from ... the split
    front wheels"): two booms run forward of the cabin to a wheel pod each, open air between them; the same dark hull
    and pale panels as the first, so the two are one fleet."""
    cells = {}
    hull, pale, glass, metal = m("obsidian_panel"), m("white_composite_panel"), m("smoked_glass"), m("gunmetal_plating")
    for side in (-1, 1):
        for z in (0, 1, 2):  # a wheel pod at the tip of each boom, its wheel's housing under it
            for x in (2, 3):
                cells[(side * x, 1, z)] = hull if z != 1 else pale
        cells[(side * 2, 0, 1)] = metal
        cells[(side * 3, 0, 1)] = metal
        cells[(side * 3, 0, 0)] = m("cyan_neon")  # a lift lamp under each pod's nose
        for z in (3, 4):  # the boom
            cells[(side * 2, 1, z)] = pale
    for z in range(4, 10):  # the body
        for x in range(-2, 3):
            cells[(x, 1, z)] = pale if abs(x) == 2 else hull
    for x in (-1, 0, 1):  # the cabin: a raked screen, a glazed front, a solid back
        cells[(x, 2, 4)] = glass
        for z in range(5, 9):
            cells[(x, 2, z)] = glass if z == 5 or abs(x) == 1 else hull
        cells[(x, 3, 6)] = glass
        cells[(x, 3, 7)] = hull
        cells[(x, 3, 8)] = hull
    cells[(-1, 4, 7)] = m("red_neon")  # the light bar
    cells[(0, 4, 7)] = pale
    cells[(1, 4, 7)] = m("blue_neon")
    for z in (10, 11):  # the tail, narrower, and a fin on it
        for x in (-1, 0, 1):
            cells[(x, 1, z)] = hull
    cells[(0, 1, 12)] = m("red_neon")
    for y in (2, 3):
        cells[(0, y, 11)] = pale if y == 3 else hull
    cells[(0, 2, 10)] = hull
    for side in (-1, 1):  # a thruster each side aft, a lift lamp under it
        cells[(side * 2, 1, 10)] = metal
        cells[(side * 2, 0, 10)] = m("cyan_neon")
    cells[(0, 0, 6)] = m("searchlight")
    return _shift(cells)[0]


def sky(lang, write, assets, data):
    # the searchlight: a housing under the block above, a lens in its foot
    tex = os.path.join(assets, "textures/block")
    lens = Image.new("RGBA", (16, 16), (40, 44, 52, 255))
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d < 5.5:
                lens.putpixel((x, y), (255, 255, 255, 255) if d < 3 else (206, 232, 255, 255))
            elif d < 6.5:
                lens.putpixel((x, y), (90, 98, 110, 255))
    lens.save(os.path.join(tex, "searchlight_lens.png"))
    b = lambda n: f"{MODID}:block/{n}"
    side = {"texture": "#body"}
    write(os.path.join(assets, "models/block/searchlight.json"), {
        "parent": "minecraft:block/block",
        "textures": {"body": b("gunmetal_plating"), "lens": b("searchlight_lens"), "particle": b("gunmetal_plating")},
        "elements": [
            {"from": [6, 14, 6], "to": [10, 16, 10], "faces": {f: side for f in ("north", "south", "west", "east", "down")}},
            {"from": [4, 8, 4], "to": [12, 14, 12],
             "faces": {**{f: side for f in ("north", "south", "west", "east", "up")},
                       "down": {"texture": "#lens", "uv": [0, 0, 16, 16]}}, "light_emission": 15},
        ]})
    write(os.path.join(assets, "blockstates/searchlight.json"), {"variants": {"": {"model": b("searchlight")}}})
    write(os.path.join(assets, "items/searchlight.json"), {"model": {"type": "minecraft:model", "model": b("searchlight")}})
    write(os.path.join(data, MODID, "loot_table/blocks/searchlight.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": m("searchlight")}],
                                              "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    write(os.path.join(data, MODID, "recipe/searchlight.json"), {
        "type": "minecraft:crafting_shaped", "category": "redstone", "pattern": ["III", "IGI", " S "],
        "key": {"I": "minecraft:iron_ingot", "G": "minecraft:glowstone", "S": f"{MODID}:seamless_glass"},
        "result": {"id": m("searchlight"), "count": 1}})
    lang[f"block.{MODID}.searchlight"] = "Searchlight"
    sizes = {"aerostat": _save(data, "aerostat", aerostat()), "aerostat_station": _save(data, "aerostat_station", station()),
             "spinner": _save(data, "spinner", spinner()), "spinner_twin": _save(data, "spinner_twin", spinner_twin())}
    for name, make in (("holo_koi", koi), ("holo_cat", cat), ("holo_planet", planet)):
        cells, told = make()
        sizes[name] = _save(data, name, cells, told)
    print("sky:", sizes)
    return ["searchlight"]
