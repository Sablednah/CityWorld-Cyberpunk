"""Holograms: the one hologram block's stand-in model (its item's picture and its break particles; in the world the
block entity's renderer draws the block it shows), the holographic plate, its recipe and the crafting rule's file.
Called from gen_blocks.py; the Java is HoloBlocks.java and block/Hologram*.java."""
import os

from PIL import Image

MODID = "cityworld_cyberpunk"


def hologram(lang, write, assets, data):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            # level lines a quarter of a block apart, and nothing at the edges: laid on every face of a statue of
            # these by where the face is, the lines run through it unbroken and no block is outlined
            img.putpixel((x, y), (190, 240, 255, 200) if y % 4 == 0 else (90, 200, 255, 70))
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
    lang[f"block.{MODID}.hologram"] = "Hologram"
    lang[f"block.{MODID}.hologram.of"] = "Holographic %s"
    lang[f"item.{MODID}.holographic_plate"] = "Holographic Plate"
    return ["hologram"]
