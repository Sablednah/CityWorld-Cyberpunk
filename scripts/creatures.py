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
    lang[f"entity.{MODID}.rat"] = "Rat"
    lang[f"item.{MODID}.rat_spawn_egg"] = "Rat Spawn Egg"
    return []
