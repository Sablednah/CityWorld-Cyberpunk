"""The mod's creatures: the rat's skin, its spawn egg and its (empty) loot. Called from gen_blocks.py; the Java is
CyberEntities.java, entity/RatEntity.java and client/RatModel.java (whose boxes this skin is laid out for)."""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"


def villagers(lang, write, assets, data):
    """The kiosks' four professions (CyberVillagers.java): their names, the tag that lets a villager take the job,
    and an outfit each: a cap and an apron in the kiosk's colour, laid over the villager as a profession's is
    (64 x 64, the villager model's own layout; the same again for a zombie villager)."""
    trades = {"noodle_vendor": ("Noodle Vendor", (196, 44, 40), "noodle"), "tea_seller": ("Tea Seller", (58, 150, 96), "tea"),
              "newsagent": ("Newsagent", (70, 104, 168), "news"), "parts_dealer": ("Parts Dealer", (224, 150, 36), "parts")}
    for name, (title, colour, kind) in trades.items():
        lang[f"entity.{MODID}.villager.{name}"] = title
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        dark = tuple(int(c * 0.7) for c in colour)
        pale = tuple(min(255, int(c * 1.25)) for c in colour)

        def box(x0, y0, x1, y1, c):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    img.putpixel((x, y), c + (255,))
        box(8, 0, 16, 8, colour)                      # the cap: the top of the head
        for x0 in (0, 8, 16, 24):                     # ...and a band round it
            box(x0, 8, x0 + 8, 10, colour)
        box(8, 10, 16, 11, dark)                      # its peak, over the brow
        box(22, 26, 30, 38, pale)                     # the apron: the body's front
        box(22, 26, 30, 27, dark)
        box(24, 32, 28, 35, dark)                     # a pocket
        box(6, 44, 14, 62, pale)                      # ...and the coat's front under it
        box(6, 44, 14, 45, dark)
        box(8, 52, 12, 56, dark)
        for folder in ("villager", "zombie_villager"):
            out = os.path.join(assets, f"textures/entity/{folder}/profession")
            os.makedirs(out, exist_ok=True)
            img.save(os.path.join(out, name + ".png"))
    write(os.path.join(data, "minecraft/tags/point_of_interest_type/acquirable_job_site.json"),
          {"replace": False, "values": [f"{MODID}:kiosk_{kind}" for _t, _c, kind in trades.values()]})


def creatures(lang, write, assets, data):
    villagers(lang, write, assets, data)
    rnd = random.Random("rat")
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    fur, pink = (92, 82, 74), (214, 150, 150)
    for y in range(32):
        for x in range(64):
            d = rnd.randint(-8, 8)
            img.putpixel((x, y), (fur[0] + d, fur[1] + d, fur[2] + d, 255))
    def block(x0, y0, x1, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1):
                d = rnd.randint(-6, 6)
                img.putpixel((x, y), (c[0] + d, c[1] + d, c[2] + d, 255))
    block(22, 0, 40, 9, pink)       # the tail
    block(12, 11, 18, 17, pink)     # the ears
    block(18, 11, 23, 14, pink)     # the nose
    for x in (3, 5):                # the eyes, on the head's front
        img.putpixel((x, 14), (10, 10, 10, 255))
    os.makedirs(os.path.join(assets, "textures/entity"), exist_ok=True)
    img.save(os.path.join(assets, "textures/entity/rat.png"))
    egg = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            if (x - 7.5) ** 2 / 30 + (y - 8.5) ** 2 / 45 <= 1:
                spot = (x * 7 + y * 13) % 11 < 2
                egg.putpixel((x, y), (pink if spot else fur) + (255,))
    egg.save(os.path.join(assets, "textures/item/rat_spawn_egg.png"))
    write(os.path.join(assets, "models/item/rat_spawn_egg.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/rat_spawn_egg"}})
    write(os.path.join(assets, "items/rat_spawn_egg.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/rat_spawn_egg"}})
    write(os.path.join(data, MODID, "loot_table/entities/rat.json"), {"type": "minecraft:entity", "pools": []})
    # the rat's voice (owner, 2026-11-27: "lill squeeks and big ones when hit/killed"): the game's own bat, pitched
    # up and quiet for a squeak, full and lower when it is hurt; sound events of the mod's own, so a resource pack
    # can give the rat a voice without touching the bat's
    write(os.path.join(assets, "sounds.json"), {
        "entity.rat.squeak": {"subtitle": f"subtitles.{MODID}.rat.squeak", "sounds": [
            {"name": "minecraft:entity.bat.ambient", "type": "event", "pitch": 1.75, "volume": 0.3}]},
        "entity.rat.hurt": {"subtitle": f"subtitles.{MODID}.rat.hurt", "sounds": [
            {"name": "minecraft:entity.bat.hurt", "type": "event", "pitch": 1.35, "volume": 1.0}]},
        "entity.rat.death": {"subtitle": f"subtitles.{MODID}.rat.death", "sounds": [
            {"name": "minecraft:entity.bat.death", "type": "event", "pitch": 1.25, "volume": 1.0}]},
    })
    lang[f"subtitles.{MODID}.rat.squeak"] = "Rat squeaks"
    lang[f"subtitles.{MODID}.rat.hurt"] = "Rat squeals"
    lang[f"subtitles.{MODID}.rat.death"] = "Rat dies"
    # the hover car's skins, laid out for client/HoverCarModel's boxes (a box's faces: top at (u+d, v), bottom
    # beside it, then west, north, east, south in a row below)
    paints = {"red": (190, 40, 44), "white": (224, 226, 230), "black": (34, 34, 40), "blue": (40, 80, 180),
              "yellow": (224, 180, 40)}
    def laid(img, u, v, w, h, d, c, rnd, j=4, top=None, bottom=None, front=None, back=None):
        """Paint a box's six faces where a model's addBox(w, h, d) at texOffs(u, v) reads them."""
        def area(x0, y0, x1, y1, col):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    k = rnd.randint(-j, j)
                    img.putpixel((x, y), tuple(max(0, min(255, col[i] + k)) for i in range(3)) + (col[3] if len(col) > 3 else 255,))
        area(u + d, v, u + d + w, v + d, top or c)
        area(u + d + w, v, u + d + 2 * w, v + d, bottom or c)
        area(u, v + d, u + d, v + d + h, c)
        area(u + d, v + d, u + d + w, v + d + h, front or c)
        area(u + d + w, v + d, u + 2 * d + w, v + d + h, c)
        area(u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h, back or c)
        return area

    dark, trim, seat = (26, 26, 30), (16, 16, 20), (44, 36, 34)
    for name, paint in paints.items():
        rnd = random.Random("hover-" + name)
        car = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        # (offsets and sizes as client/HoverCarModel.createBodyLayer names them)
        laid(car, 0, 0, 36, 2, 68, paint, rnd, top=(34, 34, 38), bottom=dark)        # the pan: the cabin's floor on top
        area = laid(car, 0, 72, 36, 7, 22, paint, rnd)                                # the nose
        for x0 in (22 + 3, 22 + 27):                                                  # headlights on its front
            area(x0, 72 + 22 + 2, x0 + 6, 72 + 22 + 5, (255, 250, 220))
        area(22 + 12, 72 + 22 + 3, 22 + 24, 72 + 22 + 5, trim)                        # a grille between them
        area = laid(car, 120, 72, 36, 9, 12, paint, rnd)                              # the tail
        back = 120 + 2 * 12 + 36
        area(back + 2, 72 + 12 + 2, back + 34, 72 + 12 + 4, (255, 40, 40))            # one light bar across its back
        laid(car, 0, 104, 34, 2, 34, paint, rnd, bottom=(40, 40, 46))                 # the roof: a headlining under it
        area = laid(car, 140, 104, 2, 9, 34, paint, rnd, top=trim)                    # a door (both)
        for x0 in (140, 140 + 34 + 2):                                                # a dark line along it, either face
            area(x0, 104 + 34 + 6, x0 + 34, 104 + 34 + 7, trim)
        area = laid(car, 0, 142, 32, 9, 2, dark, rnd, top=trim)                       # the dash and the rear bulkhead
        area(2 + 32 + 2 + 4, 142 + 2 + 2, 2 + 32 + 2 + 28, 142 + 2 + 4, (80, 230, 255))  # instruments, on its cabin face
        laid(car, 72, 142, 2, 13, 2, trim, rnd)                                       # a pillar
        laid(car, 84, 142, 12, 2, 12, seat, rnd)                                      # a seat's cushion
        laid(car, 0, 156, 12, 11, 2, seat, rnd)                                       # and its back
        laid(car, 32, 156, 4, 2, 1, (70, 70, 78), rnd)                                # the yoke
        laid(car, 48, 158, 6, 3, 12, (30, 30, 36), rnd, bottom=(80, 230, 255))        # a lift pad, glowing underneath
        car.save(os.path.join(assets, f"textures/entity/hover_car_{name}.png"))
    # the glass (client/HoverCarModel.createGlassLayer): a cool tint you can see through from either side, a glint
    rnd = random.Random("hover-glass")
    glass = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    laid(glass, 0, 0, 30, 13, 1, (150, 205, 230, 70), rnd, 3)
    laid(glass, 0, 16, 1, 13, 30, (150, 205, 230, 70), rnd, 3)
    for x0, y0, n in ((1 + 3, 1 + 2, 9), (0 + 4, 16 + 30 + 2, 9), (1 + 30 + 1 + 6, 1 + 3, 7)):
        for k in range(n):
            glass.putpixel((x0 + k, y0 + k), (235, 248, 255, 130))
    glass.save(os.path.join(assets, "textures/entity/hover_car_glass.png"))
    icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(8, 12):
        for x in range(1, 15):
            icon.putpixel((x, y), (190, 40, 44, 255))
    for y in range(5, 8):
        for x in range(5, 12):
            icon.putpixel((x, y), (24, 34, 52, 255))
    for x in (3, 4, 11, 12):
        icon.putpixel((x, 13), (80, 230, 255, 255))
    icon.putpixel((1, 9), (255, 250, 220, 255))
    icon.putpixel((14, 9), (255, 40, 40, 255))
    icon.save(os.path.join(assets, "textures/item/hover_car.png"))
    write(os.path.join(assets, "models/item/hover_car.json"),
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/hover_car"}})
    write(os.path.join(assets, "items/hover_car.json"),
          {"model": {"type": "minecraft:model", "model": f"{MODID}:item/hover_car"}})
    write(os.path.join(data, MODID, "loot_table/entities/hover_car.json"), {"type": "minecraft:entity", "pools": []})
    write(os.path.join(data, MODID, "loot_table/entities/holo_figure.json"), {"type": "minecraft:entity", "pools": []})
    write(os.path.join(data, MODID, "recipe/hover_car.json"), {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["GGG", "IRI", "CCC"],
        "key": {"G": "minecraft:glass", "I": "minecraft:iron_block", "R": "minecraft:redstone_block",
                "C": "minecraft:copper_block"},
        "result": {"id": f"{MODID}:hover_car", "count": 1}})
    # CityWorld parks them (7.4: a vehicle file whose vehicle is an entity type), in car parks and at the kerb
    write(os.path.join(data, MODID, "cityworld/vehicle/hover_car.json"), {
        "vehicle": f"{MODID}:hover_car", "kind": "car", "paints": list(paints),
        "data": '{Paint:"{paint}",PersistenceRequired:1b}'})
    lang[f"entity.{MODID}.hover_car"] = "Hover Car"
    lang[f"item.{MODID}.hover_car"] = "Hover Car"
    lang[f"entity.{MODID}.rat"] = "Rat"
    lang[f"entity.{MODID}.seat"] = "Seat"
    lang[f"item.{MODID}.rat_spawn_egg"] = "Rat Spawn Egg"
    return rat_things(lang, write, assets, data)


def rat_things(lang, write, assets, data):
    """A pet rat's things (owner, 2026-11-29): the cage, a block at a time, and the bed and tube that go in a cell.
    A cage block draws bars on each face that has no cage block beyond it (block/RatCageBlock's six properties), a
    tray where none is below, and the bed and the tube it holds."""
    tex = os.path.join(assets, "textures/block")
    bars = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for i in range(16):
        # the wires, five pixels apart, and a rail top and bottom (owner, 2026-12-01: "thinner bars / thicker
        # gaps, if only so you can see the cute rats inside": they were three apart with a rail across the middle)
        for x in (0, 5, 10, 15):
            bars.putpixel((x, i), (150, 156, 166, 255))
        for y in (0, 15):
            bars.putpixel((i, y), (112, 118, 128, 255))
    bars.save(os.path.join(tex, "rat_cage_bars.png"))
    rnd = random.Random("rat-cage")
    tray = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            edge = x in (0, 15) or y in (0, 15)
            c = (70, 110, 150) if edge else rnd.choice(((214, 196, 150), (204, 186, 140), (222, 206, 164)))  # shavings
            tray.putpixel((x, y), c + (255,))
    tray.save(os.path.join(tex, "rat_cage_tray.png"))
    bed = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            rim = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
            n = rnd.randint(-6, 6)
            c = (150 + n, 60 + n, 80 + n) if rim else (226 + n, 214 + n, 200 + n)
            bed.putpixel((x, y), c + (255,))
    bed.save(os.path.join(tex, "rat_bed.png"))
    tube = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            band = x % 8 in (0, 1)
            tube.putpixel((x, y), (255, 190, 40, 230) if band else (90, 220, 240, 120))
    tube.save(os.path.join(tex, "rat_tube.png"))
    b = lambda n: f"{MODID}:block/{n}"
    both = lambda t: {"texture": t, "uv": [0, 0, 16, 16]}
    # one face of bars, on the north side: the blockstate turns it for the others
    write(os.path.join(assets, "models/block/rat_cage_side.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout", "ambientocclusion": False,
        "textures": {"bars": b("rat_cage_bars"), "particle": b("rat_cage_bars")},
        "elements": [{"from": [0, 0, 0.2], "to": [16, 16, 0.2], "shade": False,
                      "faces": {"north": both("#bars"), "south": both("#bars")}}]})
    write(os.path.join(assets, "models/block/rat_cage_top.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout", "ambientocclusion": False,
        "textures": {"bars": b("rat_cage_bars"), "particle": b("rat_cage_bars")},
        "elements": [{"from": [0, 15.8, 0], "to": [16, 15.8, 16], "shade": False,
                      "faces": {"up": both("#bars"), "down": both("#bars")}}]})
    write(os.path.join(assets, "models/block/rat_cage_tray.json"), {
        "parent": "minecraft:block/block",
        "textures": {"tray": b("rat_cage_tray"), "side": b("gunmetal_plating"), "particle": b("rat_cage_tray")},
        "elements": [{"from": [0, 0, 0], "to": [16, 1, 16],
                      "faces": {"up": both("#tray"), "down": {"texture": "#side"},
                                **{f: {"texture": "#side", "uv": [0, 15, 16, 16]} for f in ("north", "south", "west", "east")}}}]})
    write(os.path.join(assets, "models/block/rat_cage_bed.json"), {
        "parent": "minecraft:block/block",
        "textures": {"bed": b("rat_bed"), "particle": b("rat_bed")},
        "elements": [
            {"from": [3, 1, 3], "to": [13, 2.5, 13], "faces": {f: {"texture": "#bed", "uv": [2, 2, 14, 14]} for f in
                                                              ("up", "north", "south", "west", "east")}},
            *[{"from": box[:3], "to": box[3:], "faces": {f: {"texture": "#bed", "uv": [0, 0, 16, 2]} for f in
                                                           ("up", "north", "south", "west", "east")}}
              for box in ((3, 2.5, 3, 13, 4, 4.5), (3, 2.5, 11.5, 13, 4, 13), (3, 2.5, 4.5, 4.5, 4, 11.5),
                          (11.5, 2.5, 4.5, 13, 4, 11.5))]]})
    write(os.path.join(assets, "models/block/rat_cage_tube.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:translucent",
        "textures": {"tube": b("rat_tube"), "particle": b("rat_tube")},
        "elements": [
            # a tube along one wall, from end to end of the cell, and a stub down from it to the floor
            {"from": [1.5, 9, 1.5], "to": [14.5, 13.5, 6], "faces": {f: {"texture": "#tube"} for f in
                                                                    ("up", "down", "north", "south", "west", "east")}},
            {"from": [10, 1, 1.5], "to": [14.5, 9, 6], "faces": {f: {"texture": "#tube"} for f in
                                                                ("north", "south", "west", "east")}}]})
    side = b("rat_cage_side")
    write(os.path.join(assets, "blockstates/rat_cage.json"), {"multipart": [
        {"when": {"north": "false"}, "apply": {"model": side}},
        {"when": {"east": "false"}, "apply": {"model": side, "y": 90}},
        {"when": {"south": "false"}, "apply": {"model": side, "y": 180}},
        {"when": {"west": "false"}, "apply": {"model": side, "y": 270}},
        {"when": {"up": "false"}, "apply": {"model": b("rat_cage_top")}},
        {"when": {"down": "false"}, "apply": {"model": b("rat_cage_tray")}},
        {"when": {"bed": "true"}, "apply": {"model": b("rat_cage_bed")}},
        {"when": {"tube": "true"}, "apply": {"model": b("rat_cage_tube")}}]})
    # in the hand: one cell, all six faces
    write(os.path.join(assets, "models/item/rat_cage.json"), {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
        "textures": {"bars": b("rat_cage_bars"), "tray": b("rat_cage_tray"), "particle": b("rat_cage_bars")},
        "elements": [{"from": [0, 0, 0], "to": [16, 16, 16],
                      "faces": {**{f: both("#bars") for f in ("north", "south", "west", "east", "up")},
                                "down": both("#tray")}},
                     {"from": [0.2, 0.2, 0.2], "to": [15.8, 1, 15.8], "faces": {"up": both("#tray")}}]})
    write(os.path.join(assets, "items/rat_cage.json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:item/rat_cage"}})
    for name, picture in (("rat_bed", bed), ("rat_tube", tube)):
        os.makedirs(os.path.join(assets, "textures/item"), exist_ok=True)
        icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        if name == "rat_bed":
            for y in range(5, 13):
                for x in range(2, 14):
                    icon.putpixel((x, y), picture.getpixel((x, y + 1)))
        else:
            for y in range(6, 11):
                for x in range(1, 15):
                    icon.putpixel((x, y), picture.getpixel((x, y))[:3] + (255,))
            for y in range(10, 15):
                for x in range(10, 15):
                    icon.putpixel((x, y), picture.getpixel((x, y))[:3] + (255,))
        icon.save(os.path.join(assets, f"textures/item/{name}.png"))
        write(os.path.join(assets, f"models/item/{name}.json"),
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/{name}"}})
        write(os.path.join(assets, f"items/{name}.json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{name}"}})
    # a broken cell gives back the cage and whatever was in it
    holds = lambda prop, item: {"type": "minecraft:item", "name": f"{MODID}:{item}", "conditions": [
        {"condition": "minecraft:block_state_property", "block": f"{MODID}:rat_cage", "properties": {prop: "true"}}]}
    write(os.path.join(data, MODID, "loot_table/blocks/rat_cage.json"), {"type": "minecraft:block", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:rat_cage"}]},
        {"rolls": 1, "entries": [holds("bed", "rat_bed")]}, {"rolls": 1, "entries": [holds("tube", "rat_tube")]}]})
    write(os.path.join(data, MODID, "recipe/rat_cage.json"), {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["BBB", "B B", "III"],
        "key": {"B": "minecraft:iron_bars", "I": "minecraft:iron_nugget"}, "result": {"id": f"{MODID}:rat_cage", "count": 4}})
    write(os.path.join(data, MODID, "recipe/rat_bed.json"), {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["WSW"],
        "key": {"W": {"tag": "minecraft:wool"} if False else "#minecraft:wool", "S": "minecraft:string"},
        "result": {"id": f"{MODID}:rat_bed", "count": 1}})
    write(os.path.join(data, MODID, "recipe/rat_tube.json"), {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["GGG", "   ", "GGG"],
        "key": {"G": "minecraft:glass_pane"}, "result": {"id": f"{MODID}:rat_tube", "count": 2}})
    # what a rat is tamed with: grains and fruit
    write(os.path.join(data, MODID, "tags/item/rat_food.json"), {"replace": False, "values": [
        "minecraft:wheat", "minecraft:wheat_seeds", "minecraft:beetroot_seeds", "minecraft:melon_seeds",
        "minecraft:pumpkin_seeds", "minecraft:bread", "minecraft:apple", "minecraft:melon_slice",
        "minecraft:sweet_berries", "minecraft:glow_berries", "minecraft:carrot", "minecraft:beetroot",
        {"id": "#c:seeds", "required": False}, {"id": "#c:foods/fruit", "required": False},
        {"id": "#c:foods/berry", "required": False}, {"id": "#c:crops/grain", "required": False}]})
    lang[f"block.{MODID}.rat_cage"] = "Rat Cage"
    lang[f"item.{MODID}.rat_bed"] = "Rat Bed"
    lang[f"item.{MODID}.rat_tube"] = "Rat Tube"
    return ["rat_cage"]
