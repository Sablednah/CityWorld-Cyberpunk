"""Holograms: the one hologram block's stand-in model (its item's picture and its break particles; in the world the
block entity's renderer draws the block it shows), the holographic plate, its recipe and the crafting rule's file.
Called from gen_blocks.py; the Java is HoloBlocks.java and block/Hologram*.java."""
import os

from PIL import Image

MODID = "cityworld_cyberpunk"


def hologram(lang, write, assets, data):
    # the light laid over a hologram's faces: a thin bright line four times a block and almost nothing between, so
    # the block's own colours show ("too blue ... thinner, more sparse scan lines", owner 2026-11-27)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y in range(32):
        for x in range(32):
            img.putpixel((x, y), (205, 242, 255, 150) if y % 8 == 0 else (120, 210, 255, 20))
    os.makedirs(os.path.join(assets, "textures/block"), exist_ok=True)
    img.save(os.path.join(assets, "textures/block/hologram.png"))
    plate = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(3, 13):
        for x in range(2, 14):
            edge = x in (2, 13) or y in (3, 12)
            c = (236, 232, 226) if edge else (40, 120, 190) if (x + y) % 4 else (150, 235, 255)
            plate.putpixel((x, y), c + (255,))
    for x, y in ((4, 5), (11, 5), (4, 10), (11, 10)):
        plate.putpixel((x, y), (220, 40, 40, 255))
    os.makedirs(os.path.join(assets, "textures/item"), exist_ok=True)
    plate.save(os.path.join(assets, "textures/item/holographic_plate.png"))
    t = f"{MODID}:block/hologram"
    write(os.path.join(assets, "models/block/hologram.json"),
          {"parent": "minecraft:block/cube_all", "render_type": "minecraft:translucent", "textures": {"all": t}})
    write(os.path.join(assets, "blockstates/hologram.json"), {"variants": {"": {"model": t}}})
    write(os.path.join(assets, "items/hologram.json"), {"model": {"type": "minecraft:model", "model": t}})
    write(os.path.join(assets, "models/item/holographic_plate.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/holographic_plate"}})
    write(os.path.join(assets, "items/holographic_plate.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/holographic_plate"}})
    # broken, it drops itself still showing its block
    write(os.path.join(data, MODID, "loot_table/blocks/hologram.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{
            "type": "minecraft:item", "name": f"{MODID}:hologram",
            "functions": [{"function": "minecraft:copy_components", "source": "block_entity",
                           "include": [f"{MODID}:shown"]}]}]}]})
    write(os.path.join(data, MODID, "recipe/holographic_plate.json"), {
        "type": "minecraft:crafting_shapeless", "category": "misc",
        "ingredients": ["minecraft:quartz", "minecraft:redstone"],
        "result": {"id": f"{MODID}:holographic_plate", "count": 1}})
    write(os.path.join(data, MODID, "recipe/hologram.json"), {"type": f"{MODID}:hologram", "category": "misc"})
    # the cable spool: a player's way to hang a cable between two brackets (block/CableSpoolItem)
    spool = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(2, 14):
        for x in range(3, 13):
            flange = y in (2, 3, 12, 13)
            if flange or 5 <= x <= 10:
                c = (150, 110, 70) if flange else ((30, 30, 34) if y % 2 else (52, 52, 58))
                spool.putpixel((x, y), c + (255,))
    for y in range(9, 15):
        spool.putpixel((12 + (y > 12), y), (30, 30, 34, 255))
    spool.save(os.path.join(assets, "textures/item/cable_spool.png"))
    write(os.path.join(assets, "models/item/cable_spool.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/cable_spool"}})
    write(os.path.join(assets, "items/cable_spool.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/cable_spool"}})
    write(os.path.join(data, MODID, "recipe/cable_spool.json"), {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["CCC", "CSC", "CCC"],
        "key": {"C": "minecraft:copper_ingot", "S": "minecraft:stick"},
        "result": {"id": f"{MODID}:cable_spool", "count": 8}})
    lang[f"item.{MODID}.cable_spool"] = "Cable Spool"
    lang[f"item.{MODID}.cable_spool.started"] = "Cable started: now the bracket at its other end"
    lang[f"item.{MODID}.cable_spool.hung"] = "Cable hung"
    lang[f"item.{MODID}.cable_spool.cut"] = "This bracket's cables are cut"
    lang[f"item.{MODID}.cable_spool.too_far"] = "Too far: a spool runs 32 blocks"
    lang[f"item.{MODID}.cable_spool.lost"] = "The first bracket is gone, or is another kind"
    # a statue's plinth (block/StatuePlinthBlock): the figure is an entity its block entity stands on it
    b = lambda k: f"{MODID}:block/{k}"
    def box(x0, y0, z0, x1, y1, z1, tex, glow=False):
        e = {"from": [x0, y0, z0], "to": [x1, y1, z1],
             "faces": {f: {"texture": tex} for f in ("north", "south", "west", "east", "up", "down")}}
        if glow:
            e["light_emission"] = 15
            e["shade"] = False
        return e
    write(os.path.join(assets, "models/block/statue_plinth.json"), {
        "parent": "minecraft:block/block",
        "textures": {"stone": b("obsidian_panel"), "metal": b("chrome_plating"), "light": b("cyan_neon"),
                     "particle": b("obsidian_panel")},
        "elements": [box(0, 0, 0, 16, 3, 16, "#stone"), box(2, 3, 2, 14, 13, 14, "#stone"),
                     box(1.5, 6, 1.5, 14.5, 7, 14.5, "#light", True), box(0, 13, 0, 16, 16, 16, "#stone"),
                     box(5, 8, 1.9, 11, 11, 2, "#metal")]})
    write(os.path.join(assets, "blockstates/statue_plinth.json"), {"variants": {"": {"model": b("statue_plinth")}}})
    write(os.path.join(assets, "items/statue_plinth.json"), {"model": {"type": "minecraft:model", "model": b("statue_plinth")}})
    write(os.path.join(data, MODID, "loot_table/blocks/statue_plinth.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:statue_plinth"}],
                                              "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    lang[f"block.{MODID}.statue_plinth"] = "Statue Plinth"
    # Wet roots (block/WetRootsBlock): a steel tray with a mat of roots across its top, cut through so the water
    # it holds shows between them.
    import random as _random
    rnd = _random.Random("wet-roots")
    mat = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for strand in range(11):  # pale roots wandering across, each a walk one way or the other
        x, y, down = rnd.randrange(16), rnd.randrange(16), rnd.random() < 0.5
        tone = rnd.choice(((214, 208, 170), (190, 196, 150), (168, 180, 128), (226, 222, 196)))
        for _ in range(rnd.randint(9, 16)):
            mat.putpixel((x % 16, y % 16), tone + (255,))
            if down:
                y += 1
                x += rnd.choice((-1, 0, 0, 1))
            else:
                x += 1
                y += rnd.choice((-1, 0, 0, 1))
    for _ in range(10):  # a few shoots of green
        mat.putpixel((rnd.randrange(16), rnd.randrange(16)), (96, 168, 84, 255))
    for i in range(16):  # the tray's lip all round
        for xy in ((i, 0), (i, 15), (0, i), (15, i)):
            mat.putpixel(xy, (70, 76, 84, 255))
    mat.save(os.path.join(assets, "textures/block/wet_roots_mat.png"))
    write(os.path.join(assets, "models/block/wet_roots.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
        "textures": {"tray": b("gunmetal_plating"), "mat": b("wet_roots_mat"), "particle": b("wet_roots_mat")},
        "elements": [
            {"from": [0, 0, 0], "to": [16, 2, 16], "faces": {f: {"texture": "#tray"} for f in ("north", "south", "west", "east", "up", "down")}},
            {"from": [0, 2, 0], "to": [16, 16, 1], "faces": {"north": {"texture": "#tray"}, "south": {"texture": "#tray"}}},
            {"from": [0, 2, 15], "to": [16, 16, 16], "faces": {"north": {"texture": "#tray"}, "south": {"texture": "#tray"}}},
            {"from": [0, 2, 1], "to": [1, 16, 15], "faces": {"west": {"texture": "#tray"}, "east": {"texture": "#tray"}}},
            {"from": [15, 2, 1], "to": [16, 16, 15], "faces": {"west": {"texture": "#tray"}, "east": {"texture": "#tray"}}},
            {"from": [0, 15.9, 0], "to": [16, 16, 16], "faces": {"up": {"texture": "#mat"}, "down": {"texture": "#mat"}}},
            {"from": [0, 12, 0], "to": [16, 12.1, 16], "faces": {"up": {"texture": "#mat", "rotation": 90}}},
        ]})
    write(os.path.join(assets, "blockstates/wet_roots.json"), {"variants": {"": {"model": b("wet_roots")}}})
    write(os.path.join(assets, "items/wet_roots.json"), {"model": {"type": "minecraft:model", "model": b("wet_roots")}})
    write(os.path.join(data, MODID, "loot_table/blocks/wet_roots.json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:wet_roots"}],
                                              "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    write(os.path.join(data, MODID, "recipe/wet_roots.json"), {
        "type": "minecraft:crafting_shaped", "category": "building", "pattern": ["RRR", "IBI"],
        "key": {"R": "minecraft:hanging_roots", "I": "minecraft:iron_ingot", "B": "minecraft:bucket"},
        "result": {"id": f"{MODID}:wet_roots", "count": 6}})
    lang[f"block.{MODID}.wet_roots"] = "Wet Roots"
    # Seamless glass as a pane: vanilla's pane models with the block's own edgeless texture
    glass = b("seamless_glass")
    for part in ("post", "side", "side_alt", "noside", "noside_alt"):
        write(os.path.join(assets, "models/block", f"seamless_glass_pane_{part}.json"),
              {"parent": f"minecraft:block/template_glass_pane_{part}", "render_type": "minecraft:translucent",
               "ambientocclusion": False,
               "textures": {"pane": glass, "edge": glass}})
    pm = lambda part: b(f"seamless_glass_pane_{part}")
    write(os.path.join(assets, "blockstates/seamless_glass_pane.json"), {"multipart": [
        {"apply": {"model": pm("post")}},
        {"when": {"north": "true"}, "apply": {"model": pm("side")}},
        {"when": {"east": "true"}, "apply": {"model": pm("side"), "y": 90}},
        {"when": {"south": "true"}, "apply": {"model": pm("side_alt")}},
        {"when": {"west": "true"}, "apply": {"model": pm("side_alt"), "y": 90}},
        {"when": {"north": "false"}, "apply": {"model": pm("noside")}},
        {"when": {"east": "false"}, "apply": {"model": pm("noside_alt")}},
        {"when": {"south": "false"}, "apply": {"model": pm("noside_alt"), "y": 90}},
        {"when": {"west": "false"}, "apply": {"model": pm("noside"), "y": 270}}]})
    write(os.path.join(assets, "models/item/seamless_glass_pane.json"),
          {"parent": "minecraft:item/generated", "render_type": "minecraft:translucent", "textures": {"layer0": glass}})
    write(os.path.join(assets, "items/seamless_glass_pane.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/seamless_glass_pane"}})
    drops = lambda name: {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": f"{MODID}:{name}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]}
    write(os.path.join(data, MODID, "loot_table/blocks/seamless_glass_pane.json"), drops("seamless_glass_pane"))
    write(os.path.join(data, MODID, "recipe/seamless_glass.json"), {
        "type": "minecraft:crafting_shaped", "category": "building", "pattern": ["GG", "GG"],
        "key": {"G": "minecraft:glass"}, "result": {"id": f"{MODID}:seamless_glass", "count": 4}})
    write(os.path.join(data, MODID, "recipe/seamless_glass_pane.json"), {
        "type": "minecraft:crafting_shaped", "category": "building", "pattern": ["GGG", "GGG"],
        "key": {"G": f"{MODID}:seamless_glass"}, "result": {"id": f"{MODID}:seamless_glass_pane", "count": 16}})
    lang[f"block.{MODID}.seamless_glass_pane"] = "Seamless Glass Pane"
    # A metal park bench (block/BenchBlock, a stair block): slats on a frame, a slatted back. Its three models are
    # laid out as vanilla's stairs, stairs_inner and stairs_outer are (the high side to the east), so the game's
    # own stairs blockstate table turns them.
    slat = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            tone = (58, 78, 70) if y % 4 != 3 else (30, 40, 38)
            slat.putpixel((x, y), tuple(min(255, v + (8 if (x * 7 + y * 3) % 11 == 0 else 0)) for v in tone) + (255,))
    slat.save(os.path.join(assets, "textures/block/bench_slats.png"))
    import fire_escape as _fe
    part = lambda x0, y0, z0, x1, y1, z1, tex="#slats": {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": {
        f: {"texture": tex} for f in ("north", "south", "west", "east", "up", "down")}}
    feet = lambda spots: [part(x, 0, z, x + 1, 7, z + 1, "#frame") for x, z in spots]
    shapes = {
        "": feet([(1, 1), (10, 1), (1, 14), (10, 14)]) + [part(0.5, 7, 0, 11, 8, 16), part(11, 8, 0, 12, 16, 16),
                                                             part(11, 0, 1, 12, 8, 2, "#frame"), part(11, 0, 14, 12, 8, 15, "#frame")],
        "_inner": feet([(1, 1), (10, 1), (1, 9)]) + [part(0.5, 7, 0, 11, 8, 11), part(11, 8, 0, 12, 16, 12),
                                                      part(0, 8, 11, 12, 16, 12), part(11, 0, 11, 12, 8, 12, "#frame")],
        "_outer": feet([(1, 1), (14, 1), (1, 14)]) + [part(0.5, 7, 0.5, 15.5, 8, 11), part(0.5, 7, 11, 11, 8, 15.5),
                                                       part(11, 8, 11, 16, 16, 12), part(11, 8, 12, 12, 16, 16),
                                                       part(11, 0, 11, 12, 8, 12, "#frame")],
    }
    for kind, elements in shapes.items():
        write(os.path.join(assets, "models/block", f"metal_bench{kind}.json"), {
            "parent": "minecraft:block/block", "textures": {"slats": b("bench_slats"), "frame": b("gunmetal_plating"),
                                                              "particle": b("bench_slats")}, "elements": elements})
    write(os.path.join(assets, "blockstates/metal_bench.json"), {"variants": _fe.stairs_variants(b("metal_bench"))})
    write(os.path.join(assets, "items/metal_bench.json"), {"model": {"type": "minecraft:model", "model": b("metal_bench")}})
    write(os.path.join(data, MODID, "loot_table/blocks/metal_bench.json"), drops("metal_bench"))
    write(os.path.join(data, MODID, "recipe/metal_bench.json"), {
        "type": "minecraft:crafting_shaped", "category": "building", "pattern": ["BBB", "I I"],
        "key": {"B": "minecraft:iron_bars", "I": "minecraft:iron_ingot"}, "result": {"id": f"{MODID}:metal_bench", "count": 4}})
    lang[f"block.{MODID}.metal_bench"] = "Metal Bench"
    lang[f"{MODID}.configuration.playerStatues"] = "Player statues"
    lang[f"{MODID}.configuration.playerStatues.tooltip"] = ("A statue plinth carries a giant figure of someone who has "
                                                            "played in this world, in their skin. Off: plinths stand empty.")
    lang[f"{MODID}.configuration.holographicStatues"] = "Holographic statues"
    lang[f"{MODID}.configuration.holographicStatues.tooltip"] = "The share of statues that are figures of blue light rather than solid."
    lang[f"entity.{MODID}.holo_figure"] = "Holographic Figure"
    lang[f"{MODID}.configuration.statuePlayers"] = "Statue players"
    lang[f"{MODID}.configuration.statuePlayers.tooltip"] = ("Players with statues here besides those who have played "
                                                             "in this world, by Minecraft name.")
    lang[f"{MODID}.configuration.statueSize"] = "Statue size"
    lang[f"{MODID}.configuration.statueSize.tooltip"] = "How many times life size a statue stands."
    # A holographic tree, for a plaza or a wide pavement: a projector (a lit block) and, above it, a tree of light.
    # A structure template whose hologram cells carry the block each shows; CityWorld stands it through a spawn
    # file (7.4), where every cell of it finds open air.
    import gzip
    import fire_escape
    shows = lambda name: fire_escape._compound([fire_escape._tag(10, "shown", fire_escape._compound(
        [fire_escape._tag(8, "Name", fire_escape._s(name))]))])
    holo = f"{MODID}:hologram"
    for name, trunk, leaves, tall in (("tree", "minecraft:oak_log", "minecraft:oak_leaves", 4),
                                      ("blossom", "minecraft:cherry_log", "minecraft:cherry_leaves", 3),
                                      ("palm", "minecraft:jungle_log", "minecraft:jungle_leaves", 6)):
        cells, told = {(2, 0, 2): f"{MODID}:cyan_neon"}, {}
        def light(x, y, z, block):
            cells[(x, y, z)] = holo
            told[(x, y, z)] = shows(block)
        for y in range(1, tall + 1):
            light(2, y, 2, trunk)
        top = tall + 1
        if name == "palm":  # a tuft: four fronds drooping from the top
            light(2, top, 2, leaves)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                light(2 + dx, top, 2 + dz, leaves)
                light(2 + 2 * dx, top - 1, 2 + 2 * dz, leaves)
        else:  # a round crown: two wide layers without their corners, a small one, a cap
            for dy, r in ((0, 2), (1, 2), (2, 1)):
                for dx in range(-r, r + 1):
                    for dz in range(-r, r + 1):
                        if abs(dx) == r and abs(dz) == r and r == 2:
                            continue
                        if (dx, dz) != (0, 0) or dy > 0:
                            light(2 + dx, top - 1 + dy, 2 + dz, leaves)
            light(2, top + 2, 2, leaves)
        size = (5, max(p[1] for p in cells) + 1, 5)
        os.makedirs(os.path.join(data, MODID, "structure/holo"), exist_ok=True)
        with gzip.GzipFile(os.path.join(data, MODID, "structure/holo", name + ".nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, size, told))
    # A statue of someone who has played here, as a monument: a round stone plinth in the middle of a paved lot with
    # the emitter set in its top, where the figure stands (block/StatuePlinthBlockEntity). A schematic of the
    # Roundabout and Park families, as CityWorld's own statues are, so it is the featured thing in the middle of a
    # lot and not a prop on the corner of a wall (owner, 2026-11-27: "both of them need to be used like a statue or
    # monument - like the current player schematics", "a stone plinth with the emitter bit in the middle").
    cells = {}
    for x in range(16):
        for z in range(16):
            cells[(x, 0, z)] = "minecraft:smooth_stone"
            far = (x - 7) ** 2 + (z - 7) ** 2
            if far <= 5.3 ** 2:
                cells[(x, 1, z)] = "minecraft:stone_bricks"
            if far <= 4.3 ** 2:
                cells[(x, 2, z)] = "minecraft:stone_bricks"
            if far <= 3.3 ** 2:
                cells[(x, 3, z)] = "minecraft:polished_andesite"
            if 5.3 ** 2 < far <= 6.3 ** 2 and (x + z) % 2 == 0:
                cells[(x, 1, z)] = f"{MODID}:cyan_neon"  # a broken ring of light round its foot
    # ...and the top course round the emitter in seamless glass, as the owner cut it (2026-11-27: "i put glass
    # around base - can you copy that so the emitter can be seen")
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if 0 < abs(dx) + abs(dz) <= 2:
                cells[(7 + dx, 3, 7 + dz)] = f"{MODID}:seamless_glass"
    cells[(7, 3, 7)] = f"{MODID}:statue_plinth"
    for family, odds in (("roundabout", 0.12), ("park", 0.04)):
        folder = os.path.join(data, MODID, "cityworld/schematics", family)
        os.makedirs(folder, exist_ok=True)
        with gzip.GzipFile(os.path.join(folder, "player_statue.nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, (16, 4, 16)))
        with open(os.path.join(folder, "player_statue.nbt.yml"), "w") as f:
            f.write("# a statue of one of the world's players, on a plinth (scripts/hologram.py)\n"
                    f"GroundLevelY: 0\nOddsOfAppearance: {odds}\nDecayable: false\nTitle: \"Player Statue\"\nLook: cyberpunk\n")
    lang[f"block.{MODID}.hologram"] = "Hologram"
    lang[f"block.{MODID}.hologram.of"] = "Holographic %s"
    lang[f"item.{MODID}.holographic_plate"] = "Holographic Plate"
    return ["hologram", "statue_plinth"]
