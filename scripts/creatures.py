"""The mod's creatures: the rat's skin, its spawn egg and its (empty) loot. Called from gen_blocks.py; the Java is
CyberEntities.java, entity/RatEntity.java and client/RatModel.java (whose boxes this skin is laid out for)."""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"


def creatures(lang, write, assets, data):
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
    # the hover car's skins, laid out for client/HoverCarModel's boxes (a box's faces: top at (u+d, v), bottom
    # beside it, then west, north, east, south in a row below)
    paints = {"red": (190, 40, 44), "white": (224, 226, 230), "black": (34, 34, 40), "blue": (40, 80, 180),
              "yellow": (224, 180, 40)}
    for name, paint in paints.items():
        rnd = random.Random("hover-" + name)
        car = Image.new("RGBA", (256, 128), (0, 0, 0, 0))

        def area(x0, y0, x1, y1, c, j=5):
            for y in range(y0, y1):
                for x in range(x0, x1):
                    d = rnd.randint(-j, j)
                    car.putpixel((x, y), (max(0, min(255, c[0] + d)), max(0, min(255, c[1] + d)), max(0, min(255, c[2] + d)), 255))

        area(0, 0, 164, 59, paint)                 # the body
        area(82, 0, 112, 52, (26, 26, 30))         # its underside
        for x0, x1 in ((0, 52), (82, 134)):        # a dark line down each side
            area(x0, 55, x1, 56, (20, 20, 24), 2)
        for x0 in (53, 76):                        # headlights
            area(x0, 54, x0 + 5, 57, (255, 250, 220), 2)
        for x0 in (135, 158):                      # tail lights
            area(x0, 54, x0 + 5, 57, (255, 40, 40), 2)
        area(0, 60, 100, 94, (24, 34, 52), 3)      # the cabin: dark glass
        area(26, 60, 50, 86, paint)                # its roof
        for y in range(88, 92):                    # a glint along the glass
            for x in range(4, 96, 9):
                car.putpixel((x, y), (120, 160, 200, 255))
        area(110, 60, 190, 77, paint)              # the nose
        area(0, 96, 36, 111, (30, 30, 36), 3)      # a lift pad
        area(18, 96, 24, 108, (80, 230, 255), 2)   # its glow, underneath
        car.save(os.path.join(assets, f"textures/entity/hover_car_{name}.png"))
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
    lang[f"item.{MODID}.rat_spawn_egg"] = "Rat Spawn Egg"
    return []
