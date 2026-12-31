"""Blocks for the gardens and the farms (owner's notes of 2026-11-28): a glass door for the glasshouses ("doors
can't be walked through - can we have new double-door glass"), raked sand and stepping stones for the zen gardens
("irregular rounded - but not round - stepping stones and more defined raked sand blocks (tagged to count as sand
in recipes)"). CityWorld places them through palette parts (farm/greenhouse_door, park/zen_ground, park/zen_rake,
park/zen_step: scripts/gen_data.py); the Java is GardenBlocks and block/RakedSandBlock, block/SteppingStoneBlock.
"""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"


def _drops(name, lower_only=False):
    entry = {"type": "minecraft:item", "name": f"{MODID}:{name}"}
    if lower_only:  # a door is two blocks and one item
        entry["conditions"] = [{"condition": "minecraft:block_state_property", "block": f"{MODID}:{name}",
                                "properties": {"half": "lower"}}]
    return {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [entry],
                                                  "conditions": [{"condition": "minecraft:survives_explosion"}]}]}


def _door_textures(tex):
    frame, bar, glass, glint = (58, 64, 74, 255), (96, 104, 116, 255), (150, 206, 226, 70), (220, 240, 250, 120)
    for half in ("top", "bottom"):
        img = Image.new("RGBA", (16, 16), glass)
        for i in range(16):
            for xy in ((0, i), (15, i)):
                img.putpixel(xy, frame)
            img.putpixel((i, 0 if half == "top" else 15), frame)
        for i in range(1, 15):  # the rail where the two leaves of glass meet the frame's middle
            img.putpixel((i, 15 if half == "top" else 0), bar)
        for k in range(5):  # a glint across the glass
            x, y = 3 + k, (4 + k) if half == "top" else (3 + k)
            img.putpixel((x, y), glint)
            img.putpixel((x + 5, y + 4), glint)
        if half == "bottom":  # the handle, by the edge the door opens from
            for y in (2, 3, 4, 5):
                img.putpixel((12, y), bar)
                img.putpixel((13, y), frame)
        img.save(os.path.join(tex, f"glass_door_{half}.png"))
    item = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(1, 15):
        for x in range(4, 12):
            edge = x in (4, 11) or y in (1, 14) or y == 8
            item.putpixel((x, y), frame if edge else (150, 206, 226, 150))
    item.putpixel((9, 10), bar)
    return item


def _door(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block")
    item = _door_textures(tex)
    os.makedirs(os.path.join(assets, "textures/item"), exist_ok=True)
    item.save(os.path.join(assets, "textures/item/glass_door.png"))
    b = lambda n: f"{MODID}:block/{n}"
    for half in ("bottom", "top"):
        for kind in ("left", "left_open", "right", "right_open"):
            write(os.path.join(assets, "models/block", f"glass_door_{half}_{kind}.json"),
                  {"parent": f"minecraft:block/door_{half}_{kind}", "render_type": "minecraft:translucent",
                   "textures": {"bottom": b("glass_door_bottom"), "top": b("glass_door_top")}})
    # the game's own table for a door: closed it stands across its facing, open it swings a quarter turn to its hinge
    turn = {"east": 0, "south": 90, "west": 180, "north": 270}
    variants = {}
    for facing, y in turn.items():
        for half, name in (("lower", "bottom"), ("upper", "top")):
            for hinge in ("left", "right"):
                for is_open in (False, True):
                    rot = y if not is_open else (y + (90 if hinge == "left" else 270)) % 360
                    model = {"model": b(f"glass_door_{name}_{hinge}{'_open' if is_open else ''}")}
                    if rot:
                        model["y"] = rot
                    variants[f"facing={facing},half={half},hinge={hinge},open={str(is_open).lower()}"] = model
    write(os.path.join(assets, "blockstates/glass_door.json"), {"variants": variants})
    write(os.path.join(assets, "models/item/glass_door.json"),
          {"parent": "minecraft:item/generated", "render_type": "minecraft:translucent", "textures": {"layer0": f"{MODID}:item/glass_door"}})
    write(os.path.join(assets, "items/glass_door.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/glass_door"}})
    write(os.path.join(data, MODID, "loot_table/blocks/glass_door.json"), _drops("glass_door", lower_only=True))
    write(os.path.join(data, MODID, "recipe/glass_door.json"), {
        "type": "minecraft:crafting_shaped", "category": "redstone", "pattern": ["GG", "GG", "II"],
        "key": {"G": f"{MODID}:seamless_glass", "I": "minecraft:iron_ingot"},
        "result": {"id": f"{MODID}:glass_door", "count": 3}})
    for kind in ("block", "item"):
        write(os.path.join(data, f"minecraft/tags/{kind}/doors.json"), {"replace": False, "values": [f"{MODID}:glass_door"]})
    lang[f"block.{MODID}.glass_door"] = "Glass Door"


def _sand(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block")
    rnd = random.Random("raked-sand")
    base = (226, 214, 170)
    import math
    # Thirty-two pixels to the block, so a groove can curve: four grooves across it, each a shadow three pixels
    # deep with a paler lip under it, wandering two and a half pixels either way as it crosses (one wave a block,
    # so blocks meet). (They were ruled lines in hard contrast. Owner, 2026-11-29: "can we have curves in the
    # texture - the current lines are too straight and stark".)
    N = 32
    top, side = Image.new("RGBA", (N, N)), Image.new("RGBA", (16, 16))
    profile = {0: -7, 1: -15, 2: -9, 3: 7, 4: 3}
    for y in range(N):
        for x in range(N):
            wave = round(2.5 * math.sin((x + 0.5) * math.tau / N))
            tone = profile.get((y - wave) % 8, 0)
            n = rnd.randint(-3, 3)
            top.putpixel((x, y), tuple(max(0, min(255, c + tone + n)) for c in base) + (255,))
    for y in range(16):
        for x in range(16):
            notch = -12 if (y == 0 and x % 4 == 1) else 0
            side.putpixel((x, y), tuple(max(0, min(255, c + notch + rnd.randint(-6, 6) - y // 3)) for c in base) + (255,))
    top.save(os.path.join(tex, "raked_sand_top.png"))
    side.save(os.path.join(tex, "raked_sand_side.png"))
    b = lambda n: f"{MODID}:block/{n}"
    # the grooves run along the block's axis: the texture's lines run across x, so an axis of z is a quarter turn
    write(os.path.join(assets, "models/block/raked_sand.json"), {
        "parent": "minecraft:block/cube_bottom_top",
        "textures": {"top": b("raked_sand_top"), "side": b("raked_sand_side"), "bottom": "minecraft:block/sand"}})
    write(os.path.join(assets, "blockstates/raked_sand.json"), {"variants": {
        "axis=x": {"model": b("raked_sand")}, "axis=z": {"model": b("raked_sand"), "y": 90}}})
    write(os.path.join(assets, "items/raked_sand.json"), {"model": {"type": "minecraft:model", "model": b("raked_sand")}})
    write(os.path.join(data, MODID, "loot_table/blocks/raked_sand.json"), _drops("raked_sand"))
    write(os.path.join(data, MODID, "recipe/raked_sand.json"), {
        "type": "minecraft:crafting_shaped", "category": "building", "pattern": ["SSS"],
        "key": {"S": "minecraft:sand"}, "result": {"id": f"{MODID}:raked_sand", "count": 3}})
    # sand to the game: glass from a furnace, and whatever else asks for sand by its tag
    for path in ("minecraft/tags/block/sand.json", "minecraft/tags/item/sand.json", "minecraft/tags/item/smelts_to_glass.json",
                 "c/tags/block/sands.json", "c/tags/item/sands.json", "minecraft/tags/block/mineable/shovel.json"):
        write(os.path.join(data, path), {"replace": False, "values": [f"{MODID}:raked_sand"]})
    lang[f"block.{MODID}.raked_sand"] = "Raked Sand"


# A stone's outline as rows of the block's sixteen: (z from, z to, x from, x to). Rounded, and none of them round.
STONES = {
    "a": [(2, 4, 5, 11), (4, 6, 3, 13), (6, 10, 2, 14), (10, 12, 3, 12), (12, 14, 5, 10)],
    "b": [(1, 3, 6, 12), (3, 6, 3, 14), (6, 9, 2, 13), (9, 12, 2, 11), (12, 14, 4, 9)],
    "c": [(2, 5, 3, 9), (5, 8, 2, 13), (8, 11, 4, 14), (11, 13, 7, 13)],
}


def _stones(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block")
    rnd = random.Random("stepping-stone")
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            n = rnd.randint(-9, 9)
            speck = -22 if rnd.random() < 0.06 else 0
            img.putpixel((x, y), (118 + n + speck, 122 + n + speck, 124 + n + speck, 255))
    img.save(os.path.join(tex, "stepping_stone.png"))
    t = f"{MODID}:block/stepping_stone"
    for name, rows in STONES.items():
        elements = []
        for z0, z1, x0, x1 in rows:
            faces = {"up": {"texture": "#stone", "uv": [x0, z0, x1, z1]}, "down": {"texture": "#stone", "uv": [x0, z0, x1, z1]}}
            for f in ("north", "south"):
                faces[f] = {"texture": "#stone", "uv": [x0, 14, x1, 16]}
            for f in ("west", "east"):
                faces[f] = {"texture": "#stone", "uv": [z0, 14, z1, 16]}
            elements.append({"from": [x0, 0, z0], "to": [x1, 2, z1], "faces": faces})
        write(os.path.join(assets, "models/block", f"stepping_stone_{name}.json"),
              {"parent": "minecraft:block/block", "textures": {"stone": t, "particle": t}, "elements": elements})
    # no state to a stone: the game picks one of these by where the block stands, so no two in a row lie alike
    write(os.path.join(assets, "blockstates/stepping_stone.json"), {"variants": {"": [
        {"model": f"{MODID}:block/stepping_stone_{name}", **({"y": y} if y else {})}
        for name in STONES for y in (0, 90, 180, 270)]}})
    write(os.path.join(assets, "models/item/stepping_stone.json"),
          {"parent": f"{MODID}:block/stepping_stone_a",
           "display": {"gui": {"rotation": [60, 0, 0], "translation": [0, 3, 0], "scale": [0.9, 0.9, 0.9]},
                       "ground": {"translation": [0, 3, 0], "scale": [0.5, 0.5, 0.5]},
                       "fixed": {"rotation": [90, 0, 0], "translation": [0, 0, -7], "scale": [0.9, 0.9, 0.9]}}})
    write(os.path.join(assets, "items/stepping_stone.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/stepping_stone"}})
    write(os.path.join(data, MODID, "loot_table/blocks/stepping_stone.json"), _drops("stepping_stone"))
    write(os.path.join(data, MODID, "recipe/stepping_stone.json"), {
        "type": "minecraft:stonecutting", "ingredient": "minecraft:stone",
        "result": {"id": f"{MODID}:stepping_stone", "count": 4}})
    lang[f"block.{MODID}.stepping_stone"] = "Stepping Stone"


def garden(lang, write, assets, data):
    _door(lang, write, assets, data)
    _sand(lang, write, assets, data)
    _stones(lang, write, assets, data)
    return ["glass_door", "stepping_stone"]  # the pickaxe's; raked sand is the shovel's
