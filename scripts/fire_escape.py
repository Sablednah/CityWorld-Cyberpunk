"""Fire escapes and metal ladders: textures, models, loot, tags, names, and the three structure templates CityWorld
stacks up a wall (CityWorld 7.4's spawn "structure"). Called from gen_blocks.py; the Java is block/FireEscape.java.

A fire escape is three pieces, each six wide, four high and two deep (the gaps between buildings are narrow), built
as if against a wall on its south side:
  bottom  a ladder up the wall from the ground, at the east end (x 5)
  middle  a landing against the wall, the hatch ladder through it at x 5, and a flight of four grate stairs rising
          east along the outer row to the next landing
  top     the last landing, no stairs
The flight leaves the outer row open over x 2-4 of the landing above it (head room), so the pieces only fit one on
another: CityWorld places them every four blocks for as long as the wall behind goes up.
"""
import gzip
import os
import random
import struct

from PIL import Image

MODID = "cityworld_cyberpunk"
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


def template(cells, size):
    """cells: {(x, y, z): "id[prop=value,...]"}."""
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
    blk = [_compound([_tag(9, "pos", _int_list(list(pos))), _tag(3, "state", struct.pack(">i", i))])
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
    grate = m("fire_escape_grate")
    ladder = m("metal_ladder") + "[facing=north,waterlogged=false]"
    rail = m("fire_escape_railing") + "[east=false,north=true,south=true,waterlogged=false,west=false]"
    stair = m("fire_escape_stairs") + "[facing=east,half=bottom,shape=straight,waterlogged=false]"
    # two deep: the outer row (z 0) carries the flight, the inner row (z 1) is the landing against the wall
    bottom = {(5, y, 1): ladder for y in range(4)}
    middle = {(x, 0, 1): grate for x in range(5)}
    middle[(5, 0, 1)] = ladder  # the hatch: down to the landing below, or the ground
    middle[(0, 0, 0)] = grate
    middle[(5, 0, 0)] = grate
    for k in range(4):  # the flight, rising east along the outer row
        middle[(1 + k, k, 0)] = stair
    middle[(0, 1, 0)] = rail  # the west end of the landing
    top = {(x, 0, 1): grate for x in range(5)}
    top[(5, 0, 1)] = ladder
    for x in (0, 1, 5):
        top[(x, 0, 0)] = grate  # 2-4 stay open over the last flight
    top[(0, 1, 0)] = rail
    top[(1, 1, 0)] = rail.replace("east=false", "east=true").replace("west=false", "west=true")
    # one deep, for a gap a single block wide: a ladder all the way up, a landing at each floor beside it
    narrow_bottom = {(5, y, 0): ladder for y in range(4)}
    narrow_middle = {(x, 0, 0): grate for x in range(5)}
    for y in range(4):
        narrow_middle[(5, y, 0)] = ladder
    narrow_top = {(x, 0, 0): grate for x in range(6)}
    return {"bottom": bottom, "middle": middle, "top": top, "narrow_bottom": narrow_bottom,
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
        write(os.path.join(assets, "models/block", bid + ".json"), {
            "parent": "minecraft:block/ladder", "render_type": "minecraft:cutout",
            "textures": {"particle": t(bid), "texture": t(bid)}})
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
    write(os.path.join(assets, "blockstates", "fire_escape_grate.json"),
          {"variants": {"": {"model": t("fire_escape_grate")}}})
    write(os.path.join(assets, "items", "fire_escape_grate.json"),
          {"model": {"type": "minecraft:model", "model": t("fire_escape_grate")}})
    loot("fire_escape_grate", "Fire Escape Grate")

    for kind in ("", "_inner", "_outer"):
        write(os.path.join(assets, "models/block", f"fire_escape_stairs{kind}.json"), {
            "parent": f"minecraft:block/{'stairs' if not kind else kind[1:] + '_stairs'}",
            "render_type": "minecraft:cutout", "textures": {"bottom": g, "top": g, "side": g}})
    write(os.path.join(assets, "blockstates", "fire_escape_stairs.json"),
          {"variants": stairs_variants(t("fire_escape_stairs"))})
    write(os.path.join(assets, "items", "fire_escape_stairs.json"),
          {"model": {"type": "minecraft:model", "model": t("fire_escape_stairs")}})
    loot("fire_escape_stairs", "Fire Escape Stairs")

    r = t("fire_escape_railing")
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
          {"replace": False, "values": [f"{MODID}:fire_escape_stairs"]})
    out = os.path.join(data, MODID, "structure/fire_escape")
    os.makedirs(out, exist_ok=True)
    for name, cells in pieces().items():
        with gzip.GzipFile(os.path.join(out, name + ".nbt"), "wb", mtime=0) as f:
            f.write(template(cells, (6, 4, max(z for _, _, z in cells) + 1)))
    return ids
