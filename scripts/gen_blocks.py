#!/usr/bin/env python3
"""Generate every plain block of the mod from ONE table: the 16x16 textures (drawn here, seeded, so a re-run
gives the same pixels), blockstates, block and item models, loot tables, the mineable tag, the lang file and
the Java registry class. Run from the repo root:  python3 scripts/gen_blocks.py

The textures are placeholders drawn by code: readable shapes and the right colours, so the city can be judged
before anyone paints. Replace a PNG by hand and mark the block  "art": "hand"  below, and a re-run leaves it be.
"""
import json
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"
PKG = "com/sablednah/cityworldcyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "src/main/resources/assets", MODID)
DATA = os.path.join(ROOT, "src/main/resources/data")

# kind: metal | concrete | glass | neon.  light: block light level.  The palette roles are what the datapack's
# tags use the block for (see scripts/gen_data.py); nothing here knows about CityWorld.
BLOCKS = [
    # -- towers and corporate
    dict(id="dark_metal_panel", name="Dark Metal Panel", kind="metal", draw="panel", base=(38, 42, 52)),
    dict(id="gunmetal_plating", name="Gunmetal Plating", kind="metal", draw="plating", base=(58, 62, 70)),
    dict(id="ribbed_steel", name="Ribbed Steel", kind="metal", draw="ribbed", base=(72, 78, 86)),
    dict(id="carbon_panel", name="Carbon Panel", kind="metal", draw="carbon", base=(22, 23, 27)),
    dict(id="smoked_glass", name="Smoked Glass", kind="glass", draw="glass", base=(18, 20, 26), alpha=150),
    dict(id="corporate_glass", name="Corporate Glass", kind="glass", draw="glass", base=(14, 28, 46), alpha=165),
    dict(id="amber_glass", name="Amber Glass", kind="glass", draw="glass", base=(92, 54, 14), alpha=150),
    # -- the sprawl
    dict(id="grimy_concrete", name="Grimy Concrete", kind="concrete", draw="grime", base=(96, 96, 92)),
    dict(id="dark_concrete", name="Dark Concrete", kind="concrete", draw="grime", base=(54, 55, 58)),
    dict(id="stained_concrete", name="Stained Concrete", kind="concrete", draw="stained", base=(84, 82, 74)),
    dict(id="grimy_tiles", name="Grimy Tiles", kind="concrete", draw="tiles", base=(104, 110, 108)),
    dict(id="rusted_panel", name="Rusted Panel", kind="metal", draw="rust", base=(104, 62, 38)),
    dict(id="rusted_ribbed_steel", name="Rusted Ribbed Steel", kind="metal", draw="rustribbed", base=(96, 70, 52)),
    dict(id="patched_sheet_metal", name="Patched Sheet Metal", kind="metal", draw="patched", base=(86, 90, 92)),
    dict(id="vent_grille", name="Vent Grille", kind="metal", draw="grille", base=(46, 48, 54)),
    # -- neon: full-bright colour blocks, the tube shows as a lighter core
    dict(id="pink_neon", name="Pink Neon", kind="neon", draw="neon", base=(255, 60, 170), light=15),
    dict(id="cyan_neon", name="Cyan Neon", kind="neon", draw="neon", base=(40, 235, 255), light=15),
    dict(id="purple_neon", name="Purple Neon", kind="neon", draw="neon", base=(170, 70, 255), light=15),
    dict(id="green_neon", name="Green Neon", kind="neon", draw="neon", base=(70, 255, 110), light=15),
    dict(id="amber_neon", name="Amber Neon", kind="neon", draw="neon", base=(255, 170, 40), light=15),
    dict(id="red_neon", name="Red Neon", kind="neon", draw="neon", base=(255, 50, 50), light=15),
    dict(id="blue_neon", name="Blue Neon", kind="neon", draw="neon", base=(60, 110, 255), light=15),
    dict(id="white_neon", name="White Neon", kind="neon", draw="neon", base=(235, 240, 255), light=15),
]


def clamp(v):
    return max(0, min(255, int(v)))


def shade(c, d):
    return tuple(clamp(x + d) for x in c)


def mix(a, b, t):
    return tuple(clamp(a[i] * (1 - t) + b[i] * t) for i in range(3))


def texture(block):
    rnd = random.Random(block["id"])
    base = block["base"]
    alpha = block.get("alpha", 255)
    px = [[base for _ in range(16)] for _ in range(16)]
    draw = block["draw"]

    def noise(amount):
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(px[y][x], rnd.randint(-amount, amount))

    if draw in ("panel", "carbon"):
        noise(4)
        for i in range(16):  # a seam round the edge and one across
            for (x, y) in ((i, 0), (0, i)):
                px[y][x] = shade(base, 14)
            for (x, y) in ((i, 15), (15, i)):
                px[y][x] = shade(base, -16)
            px[8][i] = shade(base, -10)
        for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):  # rivets
            px[y][x] = shade(base, 30)
        if draw == "carbon":
            for y in range(16):
                for x in range(16):
                    if (x + y) % 4 == 0:
                        px[y][x] = shade(px[y][x], 9)
    elif draw == "plating":
        noise(5)
        for y in range(16):
            for x in range(16):
                if x % 8 == 0 or y % 8 == 0:
                    px[y][x] = shade(base, -18)
                elif x % 8 == 1 or y % 8 == 1:
                    px[y][x] = shade(base, 12)
    elif draw in ("ribbed", "rustribbed"):
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, (10, 18, 4, -14)[x % 4])
        noise(4)
        if draw == "rustribbed":
            rust = (120, 62, 30)
            for _ in range(26):
                x, y = rnd.randrange(16), rnd.randrange(16)
                for dy in range(rnd.randint(1, 5)):
                    if y + dy < 16:
                        px[y + dy][x] = mix(px[y + dy][x], rust, 0.7)
    elif draw == "rust":
        noise(14)
        dark = (60, 34, 22)
        for _ in range(18):
            x, y = rnd.randrange(16), rnd.randrange(16)
            for dy in range(rnd.randint(1, 4)):
                for dx in range(rnd.randint(1, 3)):
                    px[(y + dy) % 16][(x + dx) % 16] = mix(px[(y + dy) % 16][(x + dx) % 16], dark, 0.6)
        for i in range(16):
            px[0][i] = shade(px[0][i], -22)
            px[i][0] = shade(px[i][0], -12)
    elif draw == "patched":
        noise(6)
        for (x0, y0, w, h, d) in ((1, 1, 7, 6, 12), (9, 3, 6, 8, -12), (2, 9, 6, 6, -6)):
            for y in range(y0, min(16, y0 + h)):
                for x in range(x0, min(16, x0 + w)):
                    edge = x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1)
                    px[y][x] = shade(base, d - (16 if edge else 0))
    elif draw == "grille":
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, 14 if y % 3 == 0 else (-26 if y % 3 == 1 else -6))
        for i in range(16):
            for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
                px[y][x] = shade(base, 22)
    elif draw in ("grime", "stained"):
        noise(7)
        streak = shade(base, -34) if draw == "grime" else (70, 58, 34)
        for _ in range(7 if draw == "grime" else 11):  # drips down from the top
            x = rnd.randrange(16)
            for y in range(rnd.randint(3, 12)):
                px[y][x] = mix(px[y][x], streak, 0.55 - y * 0.03)
    elif draw == "tiles":
        noise(5)
        for y in range(16):
            for x in range(16):
                if x % 4 == 0 or y % 4 == 0:
                    px[y][x] = shade(base, -40)
        for _ in range(5):
            x, y = rnd.randrange(4) * 4 + 1, rnd.randrange(4) * 4 + 1
            for dy in range(3):
                for dx in range(3):
                    px[y + dy][x + dx] = shade(px[y + dy][x + dx], -22)
    elif draw == "glass":
        for y in range(16):
            for x in range(16):
                px[y][x] = shade(base, 4 if (x + y) % 7 == 0 else 0)
        for i in range(16):
            for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
                px[y][x] = shade(base, -10)
        for i in range(3, 7):  # one glint
            px[i][12 - i + 3] = shade(base, 40)
    elif draw == "neon":
        glow = mix(base, (255, 255, 255), 0.55)
        for y in range(16):
            for x in range(16):
                d = min(x, y, 15 - x, 15 - y)
                px[y][x] = mix(shade(base, -40), base, min(1.0, d / 2.0)) if d < 2 else (glow if 5 <= d else base)
    img = Image.new("RGBA", (16, 16))
    edge_alpha = 255 if draw != "glass" else min(255, alpha + 70)
    for y in range(16):
        for x in range(16):
            a = edge_alpha if (draw == "glass" and (x in (0, 15) or y in (0, 15))) else alpha
            img.putpixel((x, y), px[y][x] + (a,))
    return img


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f, indent=2)
            f.write("\n")


def main():
    lang = {"itemGroup." + MODID: "CityWorld: Cyberpunk"}
    for b in BLOCKS:
        bid = b["id"]
        tex = os.path.join(ASSETS, "textures/block", bid + ".png")
        if b.get("art") != "hand":
            os.makedirs(os.path.dirname(tex), exist_ok=True)
            texture(b).save(tex)
        write(os.path.join(ASSETS, "blockstates", bid + ".json"),
              {"variants": {"": {"model": f"{MODID}:block/{bid}"}}})
        model = {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MODID}:block/{bid}"}}
        if b["kind"] == "glass":
            model["render_type"] = "minecraft:translucent"
        if b["kind"] == "neon":
            # full-bright faces whatever the light around them (model "light_emission", Minecraft 1.21.2+)
            model = {
                "parent": "minecraft:block/block",
                "textures": {"all": f"{MODID}:block/{bid}", "particle": f"{MODID}:block/{bid}"},
                "elements": [{
                    "from": [0, 0, 0], "to": [16, 16, 16], "light_emission": 15, "shade": False,
                    "faces": {f: {"texture": "#all", "cullface": f}
                              for f in ("down", "up", "north", "south", "west", "east")},
                }],
            }
        write(os.path.join(ASSETS, "models/block", bid + ".json"), model)
        write(os.path.join(ASSETS, "items", bid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(DATA, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = b["name"]
    write(os.path.join(ASSETS, "lang/en_us.json"), dict(sorted(lang.items())))
    write(os.path.join(DATA, "minecraft/tags/block/mineable/pickaxe.json"),
          {"replace": False, "values": [f"{MODID}:{b['id']}" for b in BLOCKS]})

    props = {
        "metal": "p -> p.mapColor(MapColor.METAL).strength(3.0F, 6.0F).sound(SoundType.METAL).requiresCorrectToolForDrops()",
        "concrete": "p -> p.mapColor(MapColor.STONE).strength(1.8F, 6.0F).sound(SoundType.STONE).requiresCorrectToolForDrops()",
        "glass": "p -> p.mapColor(MapColor.COLOR_BLACK).strength(0.3F).sound(SoundType.GLASS).noOcclusion()"
                 ".isViewBlocking((s, l, pos) -> false).isSuffocating((s, l, pos) -> false)",
        "neon": "p -> p.mapColor(MapColor.COLOR_MAGENTA).strength(0.5F).sound(SoundType.GLASS).lightLevel(s -> %d)",
    }
    lines = []
    for b in BLOCKS:
        p = props[b["kind"]] % b["light"] if b["kind"] == "neon" else props[b["kind"]]
        if b["kind"] == "glass":
            lines.append(f'        add("{b["id"]}", TransparentBlock::new, {p});')
        else:
            lines.append(f'        add("{b["id"]}", Block::new, {p});')
    java = f'''package com.sablednah.cityworldcyberpunk;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.function.UnaryOperator;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.TransparentBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * GENERATED by scripts/gen_blocks.py from its BLOCKS table: do not edit, change the table and re-run.
 * Every plain block of the mod, each with its item. What the city is built from; which block goes where is the
 * datapack's business (data/cityworld/tags/block/palette/...), not this class's.
 */
public final class CyberBlocks {{

    private CyberBlocks() {{
    }}

    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(CyberpunkMod.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(CyberpunkMod.MODID);
    /** In registration order, for the creative tab. */
    public static final List<DeferredBlock<? extends Block>> ALL = new ArrayList<>();

    private static void add(String id, Function<BlockBehaviour.Properties, ? extends Block> make,
            UnaryOperator<BlockBehaviour.Properties> properties) {{
        DeferredBlock<? extends Block> block = BLOCKS.registerBlock(id, make, properties);
        ITEMS.registerSimpleBlockItem(id, block);
        ALL.add(block);
    }}

    static {{
{chr(10).join(lines)}
    }}
}}
'''
    write(os.path.join(ROOT, "src/main/java", PKG, "CyberBlocks.java"), java)
    print(f"{len(BLOCKS)} blocks written")


if __name__ == "__main__":
    main()
