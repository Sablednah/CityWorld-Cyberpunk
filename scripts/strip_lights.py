"""The fluorescent strip lights: a good one and a failing one. Called from gen_blocks.py; the Java is StripLights.java and
block/StripLightBlock.java. CityWorld is told to lay them by gen_data.py's POOLS (light/strip, light/strip_broken).

Owner, 2026-12-28, of CityWorld: City Kit: "can we have a flouresant strip light - a good one and a flickering broken
one - we can use in office and shops - but mainly as a swap out for the end rods in the subways"; then of this mod: "in
the building pools and subways same as citykit". The fitting is the kit's (its scripts/gen_kit.py, the strip lights),
in a dark tray: change both. A tray the length of its cell with twin tubes, flat against a ceiling, a floor or a wall.
The failing one's flicker is a moving PICTURE (its tube's .png.mcmeta): the block's state and its light never change, so
the server ticks nothing and relights nothing. It comes in two timings, dealt by where it stands (two models in its
blockstate), so a row of them does not blink as one. With "steady lights" on, its tube holds still (the still pictures
in that resource pack).
"""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))
STRIP, STRIP_BROKEN = "strip_light", "flickering_strip_light"
TRAY = (74, 80, 92)
# the frames of a failing tube: 0 dim, 1 bright, 2 dark, 3 between; and how long each of a cycle lasts, in ticks:
# mostly dim, short bright flashes, a dark gap now and then. Two cycles of different lengths.
FLICKER = {
    "": [(0, 23), (1, 2), (0, 4), (1, 1), (2, 7), (0, 17), (3, 2), (1, 3), (0, 2), (2, 3), (1, 1), (0, 31), (2, 11),
         (3, 1), (1, 2), (0, 9)],
    "_b": [(0, 11), (2, 4), (1, 1), (0, 29), (1, 2), (3, 1), (0, 6), (1, 1), (2, 13), (0, 19), (1, 3), (0, 3), (1, 1),
           (0, 37), (2, 2), (3, 2)],
}


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def _tube(put, y0, glass, ends, yellow=None, crack=False):
    """One frame of a tube's picture at row y0: the same down every row (a face shows whichever rows it likes),
    its length along x: `glass` its colour, `ends` the dark of its two caps, `yellow` the stain toward its east
    end, `crack` a break in the glass there."""
    for y in range(16):
        for x in range(16):
            c = glass
            if yellow and x >= 10:
                c = mix(glass, yellow, (x - 9) / 6.0)
            if x in (0, 15):
                c = ends
            elif x in (1, 14):
                c = mix(c, ends, 0.45)
            if crack and (x, y % 4) in ((12, 0), (12, 1), (13, 1), (13, 2), (12, 3)):
                c = (22, 20, 18)
            put(x, y0 + y, c)


# a failing tube's four frames: its glass, and the stain at its end, in each
_FAILING = [((150, 146, 122), (118, 96, 44)), ((255, 250, 226), (236, 200, 110)), ((62, 60, 54), (52, 44, 28)),
            ((206, 200, 170), (176, 146, 74))]


def strip_lights(lang, write, assets, data):
    def picture(name, paint, size=(16, 16), folder=None):
        img = Image.new("RGBA", size)
        rnd = random.Random(name)
        paint(lambda x, y, c: img.putpixel((x, y), tuple(c) + (255,)), rnd)
        path = os.path.join(folder or os.path.join(assets, "textures/block/light"), name + ".png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path)
        return f"{MODID}:block/light/{name}"

    def tray(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, shade(TRAY, (-20 if x in (0, 15) or y in (0, 15) else 0) + rnd.randint(-3, 3)))

    def failing(put, rnd):
        for i, (glass, stain) in enumerate(_FAILING):
            _tube(put, i * 16, glass, (48, 44, 38), yellow=stain, crack=True)
    tex = {"tray": picture("strip_tray", tray),
           "tube": picture("strip_tube", lambda put, rnd: _tube(put, 0, (244, 252, 255), (150, 156, 168))),
           "dead": picture("strip_tube_dead", lambda put, rnd: _tube(put, 0, (112, 114, 116), (40, 38, 36), yellow=(58, 54, 46)))}
    # (the steady-lights pack, laid over the mod's while that choice is on: the failing tube's dim frame, still)
    still = os.path.join(assets, "../../resourcepacks/steady_lights/assets", MODID, "textures/block/light")
    glass, stain = _FAILING[0]
    for timing, frames in FLICKER.items():
        name = "flickering_strip_tube" + timing
        tex["failing" + timing] = picture(name, failing, size=(16, 16 * len(_FAILING)))
        write(os.path.join(assets, "textures/block/light", name + ".png.mcmeta"),
              {"animation": {"frames": [{"index": index, "time": time} for index, time in frames]}})
        picture(name, lambda put, rnd: _tube(put, 0, glass, (48, 44, 38), yellow=stain, crack=True), folder=still)

    # The fitting drawn ON A FLOOR with its tubes along x (east-west), its east end the failing tube's stained one;
    # the blockstate lays it by face and facing. On a floor or a ceiling the tube runs along the facing's axis, its
    # east end toward the facing; on a wall it lies level, the wall behind it (the side the facing points from).
    def box(b, texture):
        x0, y0, z0, x1, y1, z1 = b
        uv = {"up": [x0, z0, x1, z1], "down": [x0, z0, x1, z1], "north": [x0, 16 - y1, x1, 16 - y0],
              "south": [x0, 16 - y1, x1, 16 - y0], "east": [z0, 16 - y1, z1, 16 - y0], "west": [z0, 16 - y1, z1, 16 - y0]}
        return {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": {f: {"texture": texture, "uv": u} for f, u in uv.items()}}

    def tube(z0, key, glows):
        b = (0.75, 1, z0, 15.25, 2.5, z0 + 1.5)
        # (every long face shows the picture's columns where they are along the tube: the north face, which the
        # game lays mirrored, is given its picture the other way round)
        along, back = [b[0], 0, b[3], 1.5], [b[3], 0, b[0], 1.5]
        e = {"from": list(b[:3]), "to": list(b[3:]),
             "faces": {"up": {"texture": key, "uv": along}, "down": {"texture": key, "uv": along},
                       "south": {"texture": key, "uv": along}, "north": {"texture": key, "uv": back}}}
        if glows:
            e["light_emission"] = 15
            e["shade"] = False
        return e

    def model(name, textures, elements):
        write(os.path.join(assets, "models/block", name + ".json"), {
            "parent": "minecraft:block/block", "textures": dict(textures, particle=textures["tray"]), "elements": elements})
    fitting = [box((0, 0, 5, 16, 0.75, 11), "#tray"),
               box((0, 0.75, 5.5, 0.75, 2.5, 10.5), "#tray"), box((15.25, 0.75, 5.5, 16, 2.5, 10.5), "#tray"),
               box((0.75, 0.75, 7.5, 15.25, 1.5, 8.5), "#tray")]
    model(STRIP, {"tray": tex["tray"], "tube": tex["tube"]}, fitting + [tube(5.75, "#tube", True), tube(8.75, "#tube", True)])
    for timing in FLICKER:
        model(STRIP_BROKEN + timing, {"tray": tex["tray"], "tube": tex["failing" + timing], "dead": tex["dead"]},
              fitting + [tube(5.75, "#tube", True), tube(8.75, "#dead", False)])
    head = {"east": 0, "south": 90, "west": 180, "north": 270}  # the turn that lays the model's east end that way
    for bid, title, models in ((STRIP, "Strip Light", [STRIP]),
                               (STRIP_BROKEN, "Flickering Strip Light", [STRIP_BROKEN + timing for timing in FLICKER])):
        variants = {}
        for face, x in (("floor", 0), ("ceiling", 180), ("wall", 90)):
            for facing, rot in FACINGS:
                # (a floor fitting turned a quarter over about x stands against the wall to the south, so out of it to
                # the north: a wall's own turn is the facing's, as a button's)
                y = rot if face == "wall" else head[facing]
                turn = dict(**({"x": x} if x else {}), **({"y": y} if y else {}))
                each = [dict({"model": f"{MODID}:block/{m}"}, **turn) for m in models]
                variants[f"face={face},facing={facing}"] = each[0] if len(each) == 1 else each
        write(os.path.join(assets, "blockstates", bid + ".json"), {"variants": variants})
        write(os.path.join(assets, "items", bid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                                                  "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        lang[f"block.{MODID}.{bid}"] = title
    return [STRIP, STRIP_BROKEN]
