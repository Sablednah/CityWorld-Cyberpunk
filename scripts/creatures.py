"""The mod's creatures: the rat's skin, its spawn egg and its (empty) loot. Called from gen_blocks.py; the Java is
CyberEntities.java, entity/RatEntity.java and client/RatModel.java (whose boxes this skin is laid out for)."""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"


# 26.x: what each kiosk's villager sells, level by level (a villager offers two from a level's list as it reaches
# it). On 1.21.x this table is Java (CyberVillagers.onTrades, through NeoForge's VillagerTradesEvent); from 26.1 a
# trade is a file in the game's villager_trade registry, a level's list a tag, and the pick of two a trade_set.
# (kind, item, count, emeralds, most uses, villager xp[, potion])
S, B = "sell", "buy"
M = "minecraft:"
TRADES = {
    "noodle_vendor": [
        [(S, M + "mushroom_stew", 1, 1, 12, 2), (B, M + "wheat", 20, 1, 16, 2), (S, M + "bread", 4, 1, 16, 1)],
        [(S, M + "beetroot_soup", 1, 1, 12, 5), (B, M + "carrot", 22, 1, 16, 10), (S, M + "dried_kelp", 8, 1, 12, 5)],
        [(S, M + "rabbit_stew", 1, 2, 12, 10), (B, M + "egg", 16, 1, 12, 20)],
        [(S, M + "cooked_chicken", 6, 1, 16, 15), (B, M + "brown_mushroom", 10, 1, 12, 30)],
        [(S, M + "golden_carrot", 3, 3, 12, 30), (S, M + "cake", 1, 4, 6, 30)],
    ],
    "tea_seller": [
        [(S, M + "honey_bottle", 1, 1, 12, 2), (B, M + "sugar", 16, 1, 16, 2), (S, M + "sweet_berries", 8, 1, 16, 1)],
        [(S, M + "potion", 1, 2, 8, 5, M + "swiftness"), (B, M + "glass_bottle", 9, 1, 16, 10)],
        [(S, M + "milk_bucket", 1, 2, 8, 10), (S, M + "glow_berries", 6, 1, 12, 10)],
        [(S, M + "potion", 1, 3, 8, 15, M + "night_vision"), (B, M + "honeycomb", 6, 1, 12, 30)],
        [(S, M + "potion", 1, 5, 6, 30, M + "regeneration"), (S, M + "honey_block", 1, 4, 8, 30)],
    ],
    "newsagent": [
        [(B, M + "paper", 24, 1, 16, 2), (S, M + "paper", 6, 1, 16, 1), (S, M + "book", 1, 2, 12, 2)],
        [(S, M + "writable_book", 1, 3, 8, 5), (B, M + "ink_sac", 5, 1, 12, 10), (S, M + "painting", 2, 2, 12, 5)],
        [(S, M + "map", 1, 3, 12, 10), (S, M + "lantern", 1, 2, 12, 10)],
        [(S, M + "clock", 1, 4, 8, 15), (S, M + "compass", 1, 4, 8, 15)],
        [(S, M + "name_tag", 1, 12, 6, 30), (S, "neon_hanging_sign", 2, 3, 8, 30)],
    ],
    "parts_dealer": [
        [(B, M + "copper_ingot", 6, 1, 16, 2), (S, M + "redstone", 4, 1, 16, 1), (B, M + "iron_nugget", 18, 1, 16, 2)],
        [(S, M + "repeater", 2, 2, 12, 5), (S, "cable_spool", 1, 2, 12, 5)],
        [(S, M + "comparator", 1, 3, 12, 10), (S, "crt_terminal", 1, 4, 8, 10), (S, "cyan_neon_sign", 2, 2, 12, 10)],
        [(S, "searchlight", 1, 6, 6, 15), (S, "laptop", 1, 5, 6, 15), (B, M + "quartz", 12, 1, 12, 30)],
        [(S, "holographic_plate", 1, 8, 6, 30), (S, "billboard", 2, 3, 8, 30)],
    ],
}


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
    for name, levels in TRADES.items():
        for level, offers in enumerate(levels, 1):
            ids = []
            for offer in offers:
                kind, item, count, emeralds, most, xp = offer[:6]
                iid = item if ":" in item else f"{MODID}:{item}"
                short = iid.split(":")[1] + ("_" + offer[6].split(":")[1] if len(offer) > 6 else "")
                def stack(i, n):
                    return {"id": i, "count": n} if n != 1 else {"id": i}
                if kind == "sell":      # emeralds for goods; NeoForge's old listing gave these a price multiplier of 1
                    trade = {"wants": stack("minecraft:emerald", emeralds), "gives": stack(iid, count),
                             "max_uses": most, "xp": xp, "reputation_discount": 1.0}
                    tid = f"emerald_{short}"
                else:                   # goods for emeralds
                    trade = {"wants": stack(iid, count), "gives": stack("minecraft:emerald", emeralds),
                             "max_uses": most, "xp": xp, "reputation_discount": 0.05}
                    tid = f"{short}_emerald"
                if len(offer) > 6:
                    trade["given_item_modifiers"] = [{"function": "minecraft:set_potion", "id": offer[6]}]
                write(os.path.join(data, f"{MODID}/villager_trade/{name}/{level}/{tid}.json"), trade)
                ids.append(f"{MODID}:{name}/{level}/{tid}")
            write(os.path.join(data, f"{MODID}/tags/villager_trade/{name}/level_{level}.json"), {"values": ids})
            write(os.path.join(data, f"{MODID}/trade_set/{name}/level_{level}.json"),
                  {"amount": 2.0, "random_sequence": f"{MODID}:trade_set/{name}/level_{level}",
                   "trades": f"#{MODID}:{name}/level_{level}"})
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
    # the hover cars: three designs in five paints, drawn models and skins from art/models (scripts/cars.py)
    paints = ["red", "white", "black", "blue", "yellow"]
    import cars
    cars.lay(assets)
    # The car in the hand: an item to each design, its picture and its name by its paint (entity/HoverCarItem).
    # The picture is a side view sixteen pixels long, drawn here; the item's model file chooses one by the item's
    # entity data, which must be spelt as HoverCarItem and the recipes below spell it.
    car_items = [("hover_car", "commuter", "Commuter Hover Car"), ("hover_car_executive", "executive", "Executive Hover Car"),
                 ("hover_car_outrider", "outrider", "Outrider Hover Car")]
    colour = {"red": (190, 40, 44), "white": (226, 229, 233), "black": (44, 46, 54), "blue": (44, 84, 196), "yellow": (236, 190, 40)}
    dye = {"red": "red_dye", "white": "white_dye", "black": "black_dye", "blue": "blue_dye", "yellow": "yellow_dye"}
    # each design's side view, nose to the left: '#' body, '=' a darker sill, 'g' glass, 'o' a lifter's glow,
    # 'h' a headlight, 't' a tail light
    views = {
        "commuter": ["................",
                     "................",
                     "................",
                     "................",
                     "....gggggg......",
                     "...gg#gg#gg.....",
                     "..############..",
                     ".h############t.",
                     ".##############.",
                     ".==============.",
                     "..oo........oo..",
                     "................"],
        "executive": ["................",
                      "................",
                      "................",
                      "................",
                      "................",
                      ".....gggggg.....",
                      "...ggg#gg#ggg...",
                      "h##############t",
                      "################",
                      "================",
                      ".ooo........ooo.",
                      "................"],
        "outrider": ["................",
                     "................",
                     "................",
                     "................",
                     "......ggggg.....",
                     ".....gg#gg##....",
                     "##...########...",
                     "h##.##########t.",
                     "####.##########.",
                     ".==..=========..",
                     ".oo.........oo..",
                     "................"],
    }
    for item, design, name in car_items:
        cases = []
        for paint in paints:
            r, g, b = colour[paint]
            icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
            for y, row in enumerate(views[design]):
                for x, ch in enumerate(row):
                    if ch == ".":
                        continue
                    shade = 1.0 - 0.07 * max(0, y - 6)  # a little darker toward the ground
                    icon.putpixel((x, y + 2), {
                        "#": (int(r * shade), int(g * shade), int(b * shade), 255),
                        "=": (int(r * 0.45), int(g * 0.45), int(b * 0.45), 255),
                        "g": (120, 200, 226, 255), "o": (80, 230, 255, 255), "h": (255, 250, 220, 255), "t": (255, 40, 40, 255)}[ch])
            icon.save(os.path.join(assets, f"textures/item/{item}_{paint}.png"))
            write(os.path.join(assets, f"models/item/{item}_{paint}.json"),
                  {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/{item}_{paint}"}})
            cases.append({"when": {"id": f"{MODID}:hover_car", "Design": design, "Paint": paint},
                          "model": {"type": "minecraft:model", "model": f"{MODID}:item/{item}_{paint}"}})
            lang[f"item.{MODID}.{item}.{paint}"] = f"{paint.capitalize()} {name}"
            # the car and a dye, in any paint it has: the car in that paint
            write(os.path.join(data, MODID, f"recipe/{item}_painted_{paint}.json"), {
                "type": "minecraft:crafting_shapeless", "category": "misc",
                "ingredients": [f"{MODID}:{item}", f"minecraft:{dye[paint]}"],
                "result": {"id": f"{MODID}:{item}", "count": 1, "components": {
                    "minecraft:entity_data": {"id": f"{MODID}:hover_car", "Design": design, "Paint": paint}}}})
        # one with no paint named is as it is stood: the first paint
        write(os.path.join(assets, f"items/{item}.json"), {"model": {
            "type": "minecraft:select", "property": "minecraft:component", "component": "minecraft:entity_data",
            "cases": cases, "fallback": {"type": "minecraft:model", "model": f"{MODID}:item/{item}_{paints[0]}"}}})
        lang[f"item.{MODID}.{item}"] = name
    for stale in ("textures/item/hover_car.png", "models/item/hover_car.json"):
        if os.path.exists(os.path.join(assets, stale)):
            os.remove(os.path.join(assets, stale))
    write(os.path.join(data, MODID, "loot_table/entities/hover_car.json"), {"type": "minecraft:entity", "pools": []})
    write(os.path.join(data, MODID, "loot_table/entities/holo_figure.json"), {"type": "minecraft:entity", "pools": []})
    # A recipe to each design: glass over a row of what drives it over a copper keel. The commuter is iron about a
    # redstone block; the executive the same in gold; the outrider, the quick one, two redstone blocks about iron.
    for item, rows, key in (
            ("hover_car", ["GGG", "IRI", "CCC"], {"I": "minecraft:iron_block"}),
            ("hover_car_executive", ["GGG", "ORO", "CCC"], {"O": "minecraft:gold_block"}),
            ("hover_car_outrider", ["GGG", "RIR", "CCC"], {"I": "minecraft:iron_block"})):
        write(os.path.join(data, MODID, f"recipe/{item}.json"), {
            "type": "minecraft:crafting_shaped", "category": "misc", "pattern": rows,
            "key": {"G": "minecraft:glass", "R": "minecraft:redstone_block", "C": "minecraft:copper_block", **key},
            "result": {"id": f"{MODID}:{item}", "count": 1}})
    # CityWorld parks them (7.4: a vehicle file whose vehicle is an entity type), in car parks and at the kerb
    write(os.path.join(data, MODID, "cityworld/vehicle/hover_car.json"), {
        "vehicle": f"{MODID}:hover_car", "kind": "car", "paints": list(paints),
        "data": '{Paint:"{paint}",PersistenceRequired:1b}'})
    lang[f"entity.{MODID}.hover_car"] = "Hover Car"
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
