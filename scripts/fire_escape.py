"""Fire escapes and metal ladders: textures, models, loot, tags, names, and the three structure templates CityWorld
stacks up a wall (CityWorld 7.4's spawn "structure"). Called from gen_blocks.py; the Java is block/FireEscape.java.

A fire escape is three pieces, six wide and two deep (the gaps between buildings are narrow), built as if against a
wall on its south side:
  bottom  the drop ladder, hung clear of the wall from the first landing down to the ground (five high)
  middle  a landing along the wall and a flight of four railed grate stairs rising east along the outer row
  top     the last landing, no stairs
The flight leaves the outer row open over x 2-4 of the landing above it (head room), so the pieces only fit one on
another: CityWorld places them every four blocks for as long as the wall behind goes up. A landing's rails are its
grates' own state (block/GrateBlock.java), the stairs' handrails theirs (block/RailStairBlock.java). pieces() has
the plan. A narrow kind, one deep, is a ladder up the wall with a railed landing beside it at each floor.
"""
import gzip
import math
import os
import random
import struct

from PIL import Image


# Vanilla's ladder and stair shapes, copied (1.21.11's models): a resource pack may replace minecraft:block/ladder or
# minecraft:block/outer_stairs (the Yuushya pack makes the ladder a wooden 3D one, and ours wore its shape with our
# picture cut across it: "ladders get a bit see through", owner 2026-12-05), and a model with one of those as its
# parent takes the pack's shape. Our own elements are ours whatever pack is on.
VANILLA_SHAPES = {"ladder": [{"from": [0, 0, 15.2], "to": [16, 16, 15.2], "shade": False, "faces": {"north": {"uv": [0, 0, 16, 16], "texture": "#texture"}, "south": {"uv": [16, 0, 0, 16], "texture": "#texture"}}}], "stairs": [{"from": [0, 0, 0], "to": [16, 8, 16], "faces": {"down": {"uv": [0, 0, 16, 16], "texture": "#bottom", "cullface": "down"}, "up": {"uv": [0, 0, 16, 16], "texture": "#top"}, "north": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "north"}, "south": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "south"}, "west": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "west"}, "east": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "east"}}}, {"from": [8, 8, 0], "to": [16, 16, 16], "faces": {"up": {"uv": [8, 0, 16, 16], "texture": "#top", "cullface": "up"}, "north": {"uv": [0, 0, 8, 8], "texture": "#side", "cullface": "north"}, "south": {"uv": [8, 0, 16, 8], "texture": "#side", "cullface": "south"}, "west": {"uv": [0, 0, 16, 8], "texture": "#side"}, "east": {"uv": [0, 0, 16, 8], "texture": "#side", "cullface": "east"}}}], "inner_stairs": [{"from": [0, 0, 0], "to": [16, 8, 16], "faces": {"down": {"uv": [0, 0, 16, 16], "texture": "#bottom", "cullface": "down"}, "up": {"uv": [0, 0, 16, 16], "texture": "#top"}, "north": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "north"}, "south": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "south"}, "west": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "west"}, "east": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "east"}}}, {"from": [8, 8, 0], "to": [16, 16, 16], "faces": {"up": {"uv": [8, 0, 16, 16], "texture": "#top", "cullface": "up"}, "north": {"uv": [0, 0, 8, 8], "texture": "#side", "cullface": "north"}, "south": {"uv": [8, 0, 16, 8], "texture": "#side", "cullface": "south"}, "west": {"uv": [0, 0, 16, 8], "texture": "#side"}, "east": {"uv": [0, 0, 16, 8], "texture": "#side", "cullface": "east"}}}, {"from": [0, 8, 8], "to": [8, 16, 16], "faces": {"up": {"uv": [0, 8, 8, 16], "texture": "#top", "cullface": "up"}, "north": {"uv": [8, 0, 16, 8], "texture": "#side"}, "south": {"uv": [0, 0, 8, 8], "texture": "#side", "cullface": "south"}, "west": {"uv": [8, 0, 16, 8], "texture": "#side", "cullface": "west"}}}], "outer_stairs": [{"from": [0, 0, 0], "to": [16, 8, 16], "faces": {"down": {"uv": [0, 0, 16, 16], "texture": "#bottom", "cullface": "down"}, "up": {"uv": [0, 0, 16, 16], "texture": "#top"}, "north": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "north"}, "south": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "south"}, "west": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "west"}, "east": {"uv": [0, 8, 16, 16], "texture": "#side", "cullface": "east"}}}, {"from": [8, 8, 8], "to": [16, 16, 16], "faces": {"up": {"uv": [8, 8, 16, 16], "texture": "#top", "cullface": "up"}, "north": {"uv": [0, 0, 8, 8], "texture": "#side"}, "south": {"uv": [8, 0, 16, 8], "texture": "#side", "cullface": "south"}, "west": {"uv": [8, 0, 16, 8], "texture": "#side"}, "east": {"uv": [0, 0, 8, 8], "texture": "#side", "cullface": "east"}}}]}
STAIRS_DISPLAY = {"gui": {"rotation": [30, 135, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]}, "head": {"rotation": [0, -90, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}, "thirdperson_lefthand": {"rotation": [75, -135, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]}}


def own_shape(shape, textures, **extra):
    """A block model with vanilla's `shape` as its own elements (parent minecraft:block/block: display only)."""
    model = {"parent": "minecraft:block/block", "textures": dict(textures, particle=textures.get("particle", textures.get("side", textures.get("texture"))))}
    if "stairs" in shape:
        model["display"] = STAIRS_DISPLAY
    model.update(extra)
    model["elements"] = VANILLA_SHAPES[shape]
    return model

MODID = "cityworld_cyberpunk"
# each piece's depth: the wide kind is two deep even where a piece (the drop ladder) fills only its outer row,
# because the anchor is the back row's corner
DEPTH = {"bottom": 2, "middle": 2, "top": 2, "narrow_bottom": 1, "narrow_middle": 1, "narrow_top": 1}
IRON = (54, 57, 62)
RUST = (118, 64, 34)


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ladder_texture(rusty):
    rnd = random.Random(f"ladder-{rusty}")
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            rail = x in (2, 3, 12, 13)
            rung = y % 4 == 1 and 3 < x < 12
            if not (rail or rung):
                continue
            c = shade(IRON, (14 if x in (2, 12) else -6 if x in (3, 13) else 6) + rnd.randint(-4, 4))
            if rnd.random() < (0.45 if rusty else 0.06):
                c = mix(c, RUST, 0.7)
            img.putpixel((x, y), c + (255,))
    return img


def grate_texture():
    """A bar grating: the open squares show what is below."""
    rnd = random.Random("grate")
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            frame = x in (0, 15) or y in (0, 15)
            bar = x % 3 == 0 or y % 5 == 0
            if not (frame or bar):
                continue
            c = shade(IRON, (10 if frame else 0) + rnd.randint(-5, 5))
            if rnd.random() < 0.12:
                c = mix(c, RUST, 0.6)
            img.putpixel((x, y), c + (255,))
    return img


def bar(e0, e1, v0, v1, about, picture, climbs="east"):
    """A bar up a stair's slope with UPRIGHT ends, as a list of elements: from e0 to e1 across the slope (z for a stair
    that climbs east, x for one that climbs north), v0 to v1 off the line through the cell's middle at height `about`,
    measured square to the slope.

    A model's boxes can be tipped but not sheared, so a tipped box ends square to its slope: a point sticking out at the
    end of a flight (owner, 2026-12-28: "the end is a triangle not staight endge"). So the bar is laid up in strips a
    pixel thick, each with its own row of the picture; a strip stops where its corners touch the cell's sides, and the
    half pixel left at each end is filled with two upright slices of the same row. The end itself is drawn a tenth of a
    pixel in: a bar over a stair stands in the cell above its own, and with a wall there its end would lie on that
    wall's face.

    The game loads no model with a box past 32 (two cells) or under -16 before it is tipped, and shows the whole block as
    missing: a bar whose upper end is higher than that cannot have upright slices there. It is laid up in strips a
    quarter of a pixel thick instead, whose own ends make an edge as good as upright."""
    c, half, root2 = math.sqrt(0.5), 8 * math.sqrt(2), math.sqrt(2)
    line = lambda v, x: about + root2 * v + x - 8  # how high the slope through v is at x
    high = line(v1, 16) > 32
    out, n = [], max(1, math.ceil((v1 - v0) / (0.25 if high else 1) - 1e-6))

    def box(x0, x1, y0, y1, a0, a1, faces):
        return {"from": [x0, y0, a0], "to": [x1, y1, a1],
                "faces": {f: {"texture": picture, "uv": [round(v, 3) for v in uv]} for f, uv in faces.items()}}
    for k in range(n):
        hi, lo = v1 - (v1 - v0) * k / n, v1 - (v1 - v0) * (k + 1) / n
        row = (v1 - hi + 0.02, v1 - lo - 0.02)  # (its row of the picture, counted down from the bar's upper edge)
        top, foot = k == 0, k == n - 1
        across = [0, 0, 16, e1 - e0]
        side = {"north": [0, row[0], 16, row[1]], "south": [0, row[0], 16, row[1]]}
        whole = box(8 - half + hi, 8 + half + lo, about + lo, about + hi, e0, e1,
                    dict(side, **({"up": across} if top or high else {}), **({"down": across} if foot or high else {}),
                         **({"east": [0, row[0], e1 - e0, row[1]], "west": [0, row[0], e1 - e0, row[1]]} if high else {})))
        whole["rotation"] = {"origin": [8, about, 8], "axis": "z", "angle": 45}
        out.append(whole)
        if high:
            continue
        deep = c * (hi - lo)  # how far in from the cell's side the corner at each end reaches
        s0, s1 = e0 + 0.03 + 0.02 * (k % 2), e1 - 0.03 - 0.02 * (k % 2)  # (a hair narrower, and not all alike: never on one plane)
        for i in (0, 1):
            a, b = deep * i / 2, deep * (i + 1) / 2
            bit = {"north": [4, row[0], 5, row[1]], "south": [4, row[0], 5, row[1]]}
            edge = [4, 0, 5, min(16, e1 - e0)]
            out.append(box(a, b, line(lo, (a + b) / 2 if foot else a), line(hi, 0) - a, s0, s1,
                           dict(bit, **({"down": edge, "east": [4, row[0], 5, row[1]]} if foot else {}))))
            out.append(box(16 - b, 16 - a, line(lo, 16) + a, line(hi, 16 - (a + b) / 2 if top else 16 - a), s0, s1,
                           dict(bit, **({"up": edge, "west": [4, row[0], 5, row[1]]} if top else {}))))
    for x, name in () if high else ((0.1, "west"), (15.9, "east")):
        out.append(box(x, x, line(v0, x), line(v1, x), e0 + 0.03, e1 - 0.03, {name: [4, 0, 4 + e1 - e0, min(2.9, root2 * (v1 - v0))]}))
    return [toward_north(e) for e in out] if climbs == "north" else out


def toward_north(e):
    """An element of a stair climbing east, for one climbing north (a quarter turn to the left about the cell's middle)."""
    (x0, y0, z0), (x1, y1, z1) = e["from"], e["to"]
    names = {"east": "north", "west": "south", "north": "west", "south": "east", "up": "up", "down": "down"}
    out = {"from": [z0, y0, 16 - x1], "to": [z1, y1, 16 - x0],
           "faces": {names[n]: dict(f, uv=[0, 0, f["uv"][3], f["uv"][2]] if n in ("up", "down") else f["uv"]) for n, f in e["faces"].items()}}
    if "rotation" in e:
        ox, oy, oz = e["rotation"]["origin"]
        out["rotation"] = {"origin": [oz, oy, 16 - ox], "axis": "x", "angle": e["rotation"]["angle"]}
    return out


def railing_texture():
    """A rail: a top bar, a bottom bar and a baluster every four."""
    rnd = random.Random("railing")
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            if not (y in (1, 2) or y == 15 or x % 4 == 1):
                continue
            c = shade(IRON, (12 if y == 1 else 0) + rnd.randint(-4, 4))
            if rnd.random() < 0.1:
                c = mix(c, RUST, 0.6)
            img.putpixel((x, y), c + (255,))
    return img


def stairs_variants(model):
    """Vanilla's stairs blockstate table, for our three models."""
    base = {"east": 0, "south": 90, "west": 180, "north": 270}
    out = {}
    for facing, y0 in base.items():
        for half in ("bottom", "top"):
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                kind = "" if shape == "straight" else "_" + shape.split("_")[0]
                left = shape.endswith("left")
                if half == "bottom":
                    y = y0 - 90 if left else y0
                else:
                    y = y0 if left or shape == "straight" else y0 + 90
                    if shape == "straight":
                        y = y0
                v = {"model": model + kind}
                if half == "top":
                    v["x"] = 180
                if y % 360:
                    v["y"] = y % 360
                if v.get("x") or v.get("y"):
                    v["uvlock"] = True
                out[f"facing={facing},half={half},shape={shape}"] = v
    return out


# --- a structure template, written as vanilla's structure block saves one -----------------------------------------
def _s(name):
    b = name.encode()
    return struct.pack(">H", len(b)) + b


def _tag(kind, name, payload):
    return struct.pack(">b", kind) + _s(name) + payload


def _int_list(values):
    return struct.pack(">bi", 3, len(values)) + b"".join(struct.pack(">i", v) for v in values)


def _compound(items):
    return b"".join(items) + b"\x00"


def template(cells, size, data=None):
    """cells: {(x, y, z): "id[prop=value,...]"}. data: {(x, y, z): a block entity's NBT, as a compound's payload}."""
    palette, blocks = [], []
    for pos in sorted(cells):
        state = cells[pos]
        if state not in palette:
            palette.append(state)
        blocks.append((pos, palette.index(state)))
    pal = []
    for state in palette:
        name, props = (state.split("[", 1) + [""])[:2]
        items = [_tag(8, "Name", _s(name))]
        if props:
            kv = [p.split("=") for p in props.rstrip("]").split(",")]
            items.append(_tag(10, "Properties", _compound([_tag(8, k, _s(v)) for k, v in kv])))
        pal.append(_compound(items))
    blk = [_compound([_tag(9, "pos", _int_list(list(pos))), _tag(3, "state", struct.pack(">i", i))]
                     + ([_tag(10, "nbt", data[pos])] if data and pos in data else []))
           for pos, i in blocks]
    body = _compound([
        _tag(3, "DataVersion", struct.pack(">i", 3465)),  # 1.20.1: the oldest line; newer ones upgrade it on load
        _tag(9, "size", _int_list(list(size))),
        _tag(9, "palette", struct.pack(">bi", 10, len(pal)) + b"".join(pal)),
        _tag(9, "blocks", struct.pack(">bi", 10, len(blk)) + b"".join(blk)),
        _tag(9, "entities", struct.pack(">bi", 10, 0)),
    ])
    return struct.pack(">b", 10) + _s("") + body


def pieces():
    m = lambda b: f"{MODID}:{b}"
    ladder = m("metal_ladder") + "[facing=north,waterlogged=false]"

    def grate(rails=""):
        """A landing cell with a rail on each edge named: "nw" is its north and west."""
        return m("fire_escape_grate") + "[" + ",".join(
            f"{side}={'true' if side[0] in rails else 'false'}" for side in ("east", "north", "south", "west")) + "]"
    stair = (m("fire_escape_stairs")
             + "[facing=east,half=bottom,left=true,right=true,shape=straight,waterlogged=false]")
    # Two deep, as if against a wall on the south (+z): the inner row (z 1) is the landing, whole from end to end;
    # the outer row (z 0) carries the flight, rising east from x 1 to x 4, between a turning cell at x 0 and the
    # cell at x 5 where the flight below arrives. So the way up is: off the flight at x 5, back along the landing,
    # round at x 0 and up the next flight. The outer row is open over x 2-4 (head room for the flight below).
    # Rails stand on every edge with a drop beyond it.
    def landing(top):
        cells = {(x, 0, 1): grate("n" if x in (2, 3, 4) else "") for x in range(6)}
        cells[(0, 0, 1)] = grate("w")
        cells[(5, 0, 1)] = grate("e")
        cells[(0, 0, 0)] = grate("nw")
        cells[(5, 0, 0)] = grate("ne")
        if top:
            cells[(1, 0, 0)] = grate("ne")  # the last landing: no flight, a rail round the stairwell
        else:
            for k in range(4):
                cells[(1 + k, k, 0)] = stair
        return cells
    # the drop ladder: it hangs from the first landing clear of the wall, down to the ground, and comes up through
    # the open cell at x 4 beside where a flight would arrive (five high: its top is in the landing's own level)
    bottom = {(4, y, 0): ladder for y in range(5)}
    # one deep, for a gap a single block wide: a ladder all the way up, a landing at each floor beside it
    narrow_bottom = {(5, y, 0): ladder for y in range(4)}
    narrow_middle = {(x, 0, 0): grate("nw" if x == 0 else "n") for x in range(5)}
    for y in range(4):
        narrow_middle[(5, y, 0)] = ladder
    narrow_top = dict(narrow_middle)
    for y in range(1, 4):
        del narrow_top[(5, y, 0)]  # the ladder ends in the top landing's level, open above: nothing over it
    return {"bottom": bottom, "middle": landing(False), "top": landing(True), "narrow_bottom": narrow_bottom,
            "narrow_middle": narrow_middle, "narrow_top": narrow_top}


def fire_escape(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block")
    os.makedirs(tex, exist_ok=True)
    ladder_texture(False).save(os.path.join(tex, "metal_ladder.png"))
    ladder_texture(True).save(os.path.join(tex, "rusty_metal_ladder.png"))
    grate_texture().save(os.path.join(tex, "fire_escape_grate.png"))
    railing_texture().save(os.path.join(tex, "fire_escape_railing.png"))
    t = lambda name: f"{MODID}:block/{name}"
    ids = []

    def loot(bid, name):
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = name
        ids.append(bid)

    for bid, name in (("metal_ladder", "Metal Ladder"), ("rusty_metal_ladder", "Rusty Metal Ladder")):
        write(os.path.join(assets, "models/block", bid + ".json"),
              own_shape("ladder", {"particle": t(bid), "texture": t(bid)}, ambientocclusion=False,
                        render_type="minecraft:cutout"))
        write(os.path.join(assets, "blockstates", bid + ".json"), {"variants": {
            f"facing={f}": ({"model": t(bid), "y": y} if y else {"model": t(bid)})
            for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))}})
        write(os.path.join(assets, "models/item", bid + ".json"),
              {"parent": "minecraft:item/generated", "textures": {"layer0": t(bid)}})
        write(os.path.join(assets, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{bid}"}})
        loot(bid, name)

    g = t("fire_escape_grate")
    side = {"texture": "#g", "uv": [0, 14, 16, 16]}
    write(os.path.join(assets, "models/block", "fire_escape_grate.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
        "textures": {"g": g, "particle": g},
        "elements": [{"from": [0, 0, 0], "to": [16, 2, 16], "faces": {
            "up": {"texture": "#g"}, "down": {"texture": "#g", "cullface": "down"},
            "north": dict(side, cullface="north"), "south": dict(side, cullface="south"),
            "west": dict(side, cullface="west"), "east": dict(side, cullface="east")}}]})
    r = t("fire_escape_railing")
    panel = {"texture": "#r", "uv": [0, 1, 16, 15]}
    write(os.path.join(assets, "models/block", "fire_escape_grate_rail.json"), {
        "render_type": "minecraft:cutout", "textures": {"r": r, "particle": r},
        # (its two ends a hair in: at a corner they would lie on the outer face of the rail round the corner)
        "elements": [{"from": [0, 2, 0], "to": [16, 16, 0.75], "faces": {
            "north": panel, "south": panel, "up": {"texture": "#r", "uv": [0, 1, 16, 2]}}}] + [
            {"from": [x, 2, 0], "to": [x, 16, 0.75], "faces": {end: {"texture": "#r", "uv": [1, 1, 2, 15]}}}
            for x, end in ((0.05, "west"), (15.95, "east"))]})
    write(os.path.join(assets, "blockstates", "fire_escape_grate.json"), {"multipart": [
        {"apply": {"model": t("fire_escape_grate")}}] + [
        {"when": {side: "true"}, "apply": dict({"model": t("fire_escape_grate_rail")}, **({"y": y} if y else {}))}
        for side, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))]})
    write(os.path.join(assets, "items", "fire_escape_grate.json"),
          {"model": {"type": "minecraft:model", "model": t("fire_escape_grate")}})
    loot("fire_escape_grate", "Fire Escape Grate")

    for kind in ("", "_inner", "_outer"):
        write(os.path.join(assets, "models/block", f"fire_escape_stairs{kind}.json"),
              own_shape("stairs" if not kind else kind[1:] + "_stairs", {"bottom": g, "top": g, "side": g},
                        render_type="minecraft:cutout"))
    iron = Image.new("RGBA", (16, 16))
    rnd = random.Random("rail-iron")
    for y in range(16):
        for x in range(16):
            c = shade(IRON, (10 if y % 4 == 0 else 0) + rnd.randint(-4, 4))
            iron.putpixel((x, y), (mix(c, RUST, 0.6) if rnd.random() < 0.08 else c) + (255,))
    iron.save(os.path.join(tex, "fire_escape_iron.png"))
    six = lambda: {f: {"texture": "#i", "uv": [0, 0, 2, 16]} for f in ("north", "south", "east", "west", "up", "down")}
    for side, z in (("left", 0.2), ("right", 15.05)):
        # for a stair climbing east: the treads are at 8 (west half) and 16; the handrail runs 12 above their
        # noses (y = x + 20), a second bar half way, and a baluster stands on each tread. All of it a little in from the
        # cell's side, where a wall in the cell above has its face, and the balusters thinner than the bars they run into
        write(os.path.join(assets, "models/block", f"fire_escape_stairs_rail_{side}.json"), {
            "textures": {"i": t("fire_escape_iron"), "particle": t("fire_escape_iron")},
            "elements": bar(z, z + 0.75, -0.75, 0.75, 28, "#i") + bar(z, z + 0.75, -0.75, 0.75, 22, "#i") + [
                {"from": [3.5, 7.9, z + 0.1], "to": [4.5, 23.8, z + 0.65], "faces": six()},
                {"from": [11.5, 15.9, z + 0.1], "to": [12.5, 31.8, z + 0.65], "faces": six()}]})
    parts = [{"when": dict(kv.split("=") for kv in key.split(",")), "apply": v}
             for key, v in stairs_variants(t("fire_escape_stairs")).items()]
    for facing, y in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
        for side in ("left", "right"):
            parts.append({"when": {"facing": facing, "half": "bottom", "shape": "straight", side: "true"},
                          "apply": dict({"model": t(f"fire_escape_stairs_rail_{side}")}, **({"y": y} if y else {}))})
    write(os.path.join(assets, "blockstates", "fire_escape_stairs.json"), {"multipart": parts})
    write(os.path.join(assets, "items", "fire_escape_stairs.json"),
          {"model": {"type": "minecraft:model", "model": t("fire_escape_stairs")}})
    loot("fire_escape_stairs", "Fire Escape Stairs")

    for part in ("post", "side", "side_alt", "noside", "noside_alt"):
        write(os.path.join(assets, "models/block", f"fire_escape_railing_{part}.json"), {
            "parent": f"minecraft:block/template_glass_pane_{part}", "render_type": "minecraft:cutout",
            "textures": {"pane": r, "edge": r}})
    mm = lambda part: f"{MODID}:block/fire_escape_railing_{part}"
    write(os.path.join(assets, "blockstates", "fire_escape_railing.json"), {"multipart": [
        {"apply": {"model": mm("post")}},
        {"when": {"north": "true"}, "apply": {"model": mm("side")}},
        {"when": {"east": "true"}, "apply": {"model": mm("side"), "y": 90}},
        {"when": {"south": "true"}, "apply": {"model": mm("side_alt")}},
        {"when": {"west": "true"}, "apply": {"model": mm("side_alt"), "y": 90}},
        {"when": {"north": "false"}, "apply": {"model": mm("noside")}},
        {"when": {"east": "false"}, "apply": {"model": mm("noside_alt")}},
        {"when": {"south": "false"}, "apply": {"model": mm("noside_alt"), "y": 90}},
        {"when": {"west": "false"}, "apply": {"model": mm("noside"), "y": 270}},
    ]})
    write(os.path.join(assets, "models/item", "fire_escape_railing.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": r}})
    write(os.path.join(assets, "items", "fire_escape_railing.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/fire_escape_railing"}})
    loot("fire_escape_railing", "Fire Escape Railing")

    write(os.path.join(data, "minecraft/tags/block/climbable.json"),
          {"replace": False, "values": [f"{MODID}:metal_ladder", f"{MODID}:rusty_metal_ladder"]})
    write(os.path.join(data, "minecraft/tags/block/stairs.json"),
          {"replace": False, "values": [f"{MODID}:{i}" for i in ("fire_escape_stairs", "metal_bench", "lit_concrete_stairs", "lit_marble_stairs", "worn_concrete_stairs")]})
    out = os.path.join(data, MODID, "structure/fire_escape")
    os.makedirs(out, exist_ok=True)
    for name, cells in pieces().items():
        with gzip.GzipFile(os.path.join(out, name + ".nbt"), "wb", mtime=0) as f:
            f.write(template(cells, (6, max(4, max(y for _, y, _ in cells) + 1), DEPTH[name])))
    return ids
