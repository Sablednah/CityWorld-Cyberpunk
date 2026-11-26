"""The street kit: market stalls whose canopies join, what hangs from a crane, the warning lamp, and a bridge
deck's kerb and centre-line slabs. Called from gen_blocks.py; the Java is block/StallBlock.java,
block/RoadMarkSlabBlock.java, block/KerbSlabBlock.java and StreetKitBlocks.java (the crane pieces and the lamp
are CLUTTER rows marked own_model in gen_blocks.py, which registers them and writes their blockstates).

Every model is drawn facing north: its front toward -z.
"""
import gzip
import json
import math
import os
import random

from PIL import Image

import fire_escape

MODID = "cityworld_cyberpunk"
S6 = ("north", "south", "west", "east", "up", "down")
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))
DIRS = ("north", "east", "south", "west")

# the stalls' colours: mostly red, the lucky one (owner, 2026-11-25), and blue, green and yellow for variety
STALL_COLOURS = {"red": (170, 34, 46), "blue": (44, 84, 176), "green": (40, 138, 74), "yellow": (216, 172, 44)}
STALL_DARK = (40, 40, 48)


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def canvas(w=16, h=16):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(img, x, y, c, a=255):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), tuple(c[:3]) + (a,))


def fill(img, c, j=5, seed="x", box=None):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box or (0, 0, img.width, img.height)
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(img, x, y, shade(c, rnd.randint(-j, j)))


def el(box, faces, glow=False):
    """A model element. faces: face -> texture, or (texture, uv)."""
    x0, y0, z0, x1, y1, z1 = box
    out = {}
    for f, t in faces.items():
        out[f] = {"texture": t[0], "uv": list(t[1])} if isinstance(t, tuple) else {"texture": t}
    e = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": out}
    if glow:
        e["light_emission"] = 15
        e["shade"] = False
    return e


def all6(box, tex, glow=False):
    return el(box, {f: tex for f in S6}, glow)


# ---------------------------------------------------------------------------------------------------------------
# market stalls


def stall_textures(tex):
    for colour, rgb in STALL_COLOURS.items():
        rnd = random.Random("canopy-" + colour)
        img = canvas()
        for y in range(16):
            for x in range(16):  # stripes four wide, front to back: two pairs a block, so a row of stalls is seamless
                put(img, x, y, shade(rgb if (x // 4) % 2 else STALL_DARK, rnd.randint(-6, 6)))
        img.save(os.path.join(tex, f"stall_canopy_{colour}.png"))
        img = canvas()
        fill(img, mix(rgb, (20, 14, 16), 0.62), 4, "banner-" + colour)
        for y in range(4, 12):  # a character on the cloth
            for x in range(5, 11):
                if x == 7 or y in (6, 9) or (x == 9 and y > 8):
                    put(img, x, y, (228, 210, 170))
        img.save(os.path.join(tex, f"stall_banner_{colour}.png"))


def stalls(lang, write, assets, data):
    """The market stall: a counter below, and above it a canopy that joins the canopies beside it (StallBlock's
    north/east/south/west), so a row of stalls is one roof with no overlap, and stalls round a corner make an L.
    An open side gets the canopy's overhang, and the front its banners."""
    tex = os.path.join(assets, "textures/block/clutter")
    os.makedirs(tex, exist_ok=True)
    stall_textures(tex)
    c = lambda k: f"{MODID}:block/clutter/{k}"
    models = os.path.join(assets, "models/block/stall")
    out = 3  # how far an open side's canopy overhangs, in pixels
    y0, y1 = 26, 27.5  # the canopy, above the upper block's own cell: 2.6 blocks over the floor
    # (a model may reach a block past its cell; a customer walks under the banners, whose feet are at 2.1)
    base = {"parent": "minecraft:block/block", "render_type": "minecraft:cutout"}
    write(os.path.join(models, "frame.json"), dict(base, textures={"counter": c("stall_counter"),
                                                                   "light": c("stall_light"), "particle": "#canopy"},
          elements=[all6((0, 0, 12, 1.5, 26, 13.5), "#counter"), all6((14.5, 0, 12, 16, 26, 13.5), "#counter"),
                    el((0, y0, 0, 16, y1, 16), {"up": ("#canopy", (0, 0, 16, 16)), "down": ("#canopy", (0, 0, 16, 16))}),
                    el((1, y0 - 0.1, 1, 15, y0, 15), {"down": "#light"}, glow=True)]))
    # the overhang of an open side: front, right (east when facing north), back, left; the stripes carry on
    edge = lambda u0, u1: ("#canopy", (u0, 0, u1, 1.5))
    strips = {
        "front": el((0, y0, -out, 16, y1, 0), {"up": ("#canopy", (0, 16 - out, 16, 16)), "down": ("#canopy", (0, 16 - out, 16, 16)),
                                               "north": edge(0, 16), "west": edge(0, out), "east": edge(16 - out, 16)}),
        "back": el((0, y0, 16, 16, y1, 16 + out), {"up": ("#canopy", (0, 0, 16, out)), "down": ("#canopy", (0, 0, 16, out)),
                                                   "south": edge(0, 16), "west": edge(0, out), "east": edge(16 - out, 16)}),
        "right": el((16, y0, 0, 16 + out, y1, 16), {"up": ("#canopy", (0, 0, out, 16)), "down": ("#canopy", (0, 0, out, 16)),
                                                    "east": edge(0, 16), "north": edge(0, out), "south": edge(0, out)}),
        "left": el((-out, y0, 0, 0, y1, 16), {"up": ("#canopy", (16 - out, 0, 16, 16)), "down": ("#canopy", (16 - out, 0, 16, 16)),
                                              "west": edge(0, 16), "north": edge(16 - out, 16), "south": edge(16 - out, 16)}),
    }
    corner = lambda x, z, u: el((x, y0, z, x + out, y1, z + out),
                                {"up": ("#canopy", (u, 0, u + out, out)), "down": ("#canopy", (u, 0, u + out, out)),
                                 **{f: ("#canopy", (u, 0, u + out, 1.5)) for f in DIRS}})
    corners = {"front_right": corner(16, -out, 0), "back_right": corner(16, 16, 0),
               "back_left": corner(-out, 16, 16 - out), "front_left": corner(-out, -out, 16 - out)}
    for name, e in {**strips, **corners}.items():
        write(os.path.join(models, name + ".json"), dict(base, textures={"particle": "#canopy"}, elements=[e]))
    write(os.path.join(models, "banners.json"), dict(base, textures={"particle": "#banner"}, elements=[
        el((x, 18, -out + 0.4, x + 4, 26, -out + 0.4), {"north": ("#banner", (0, 0, 16, 16)), "south": ("#banner", (0, 0, 16, 16))})
        for x in (1, 6, 11)]))
    parts = ["frame", "banners"] + list(strips) + list(corners)
    for colour in STALL_COLOURS:
        for part in parts:
            write(os.path.join(models, f"{colour}_{part}.json"), {
                "parent": f"{MODID}:block/stall/{part}",
                "textures": {"canopy": c(f"stall_canopy_{colour}"), "banner": c(f"stall_banner_{colour}")}})
    # the blockstate: a multipart, by half, colour, facing and which sides are open
    sides = ("front", "right", "back", "left")  # local, clockwise from the front
    multipart = []
    for i, (facing, rot) in enumerate(FACINGS):
        def apply(model, rot=rot):
            a = {"model": f"{MODID}:block/{model}"}
            if rot:
                a["y"] = rot
            return a
        multipart.append({"when": {"half": "lower", "facing": facing}, "apply": apply("market_stall_lower")})
        for colour in STALL_COLOURS:
            when = lambda **more: {"when": dict({"half": "upper", "facing": facing, "color": colour}, **more)}
            multipart.append(dict(when(), apply=apply(f"stall/{colour}_frame")))
            for j, side in enumerate(sides):
                world = DIRS[(i + j) % 4]  # the world's side that this local side is, for this facing
                multipart.append(dict(when(**{world: "false"}), apply=apply(f"stall/{colour}_{side}")))
                nxt = DIRS[(i + j + 1) % 4]
                multipart.append(dict(when(**{world: "false", nxt: "false"}),
                                      apply=apply(f"stall/{colour}_{side}_{sides[(j + 1) % 4]}"
                                                  if f"{side}_{sides[(j + 1) % 4]}" in corners
                                                  else f"stall/{colour}_{sides[(j + 1) % 4]}_{side}")))
            multipart.append(dict(when(**{DIRS[i]: "false"}), apply=apply(f"stall/{colour}_banners")))
    write(os.path.join(assets, "blockstates", "market_stall.json"), {"multipart": multipart})
    # the item in the hand: counter and canopy together, in its colour
    for colour in STALL_COLOURS:
        iid = "market_stall" if colour == "red" else f"market_stall_{colour}"
        tx = {"counter": c("stall_counter"), "goods": c("stall_goods"), "canopy": c(f"stall_canopy_{colour}"),
              "particle": c(f"stall_canopy_{colour}")}
        write(os.path.join(assets, "models/item", iid + ".json"), {
            "parent": "minecraft:block/block", "textures": tx,
            "display": {"gui": {"rotation": [30, 225, 0], "translation": [0, -2.5, 0], "scale": [0.42, 0.42, 0.42]}},
            "elements": [all6((0, 0, 4, 16, 10, 13), "#counter"), el((1, 10, 5, 15, 11, 12), {"up": "#goods", "north": "#goods"}),
                         all6((0, 0, 12, 1.5, 32, 13.5), "#counter"), all6((14.5, 0, 12, 16, 32, 13.5), "#counter"),
                         el((-3, 31, -3, 19, 32, 19), {f: ("#canopy", (0, 0, 16, 16)) for f in S6})]})
        write(os.path.join(assets, "items", iid + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{iid}"}})
        if colour != "red":
            lang[f"item.{MODID}.{iid}"] = f"{colour.capitalize()} Market Stall"
    lang[f"block.{MODID}.market_stall"] = "Market Stall"
    # it drops its own colour, from the lower half
    write(os.path.join(data, MODID, "loot_table/blocks", "market_stall.json"), {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item",
                     "name": f"{MODID}:market_stall" + ("" if colour == "red" else "_" + colour),
                     "conditions": [{"condition": "minecraft:block_state_property", "block": f"{MODID}:market_stall",
                                     "properties": {"half": "lower", "color": colour}}]}
                    for colour in STALL_COLOURS]}]})
    # stalls with a corner in them: three along the street and one or two back from an end, the arm's counter
    # facing out along the street (CityWorld 7.4 stands a template at a market spot; its canopies join as it lands)
    out_dir = os.path.join(data, MODID, "structure/stall")
    os.makedirs(out_dir, exist_ok=True)
    for colour in STALL_COLOURS:
        def both(cells, x, z, facing):
            for y, half in ((0, "lower"), (1, "upper")):
                cells[(x, y, z)] = (f"{MODID}:market_stall[color={colour},facing={facing},half={half},"
                                    "north=false,east=false,south=false,west=false]")
        for arm in (1, 2):
            for side, ax, facing in (("left", 0, "west"), ("right", 2, "east")):
                cells = {}
                for x in range(3):  # the front row, along the street: template row 0 is the front (north)
                    both(cells, x, 0, "north")
                for k in range(1, arm + 1):  # the arm, back from one end
                    both(cells, ax, k, facing)
                # behind the counter, the stallholder's own: a stove and stock (and no room for a stray stall, which
                # CityWorld stood in the crook of one, facing the back of its counter)
                near, far = (1, 2) if ax == 0 else (1, 0)
                cells[(near, 0, 1)] = "minecraft:smoker[facing=north,lit=false]"
                cells[(far, 0, 1)] = f"{MODID}:crate_stack[facing=north]"
                if arm == 2:
                    cells[(near, 0, 2)] = f"{MODID}:cardboard_boxes[boxes=2,crumpled=false,rotation=3]"
                    cells[(far, 0, 2)] = "minecraft:barrel[facing=up,open=false]"
                with gzip.GzipFile(os.path.join(out_dir, f"{colour}_l_{side}_{arm}.nbt"), "wb", mtime=0) as f:
                    f.write(fire_escape.template(cells, (3, 2, arm + 1)))


# ---------------------------------------------------------------------------------------------------------------
# what hangs from a crane, and the warning lamp


def crane_textures(tex, write):
    img = canvas()  # hazard yellow, black chevrons
    fill(img, (222, 178, 30), 5, "hazard")
    for y in range(16):
        for x in range(16):
            if (x + y) % 8 < 3:
                put(img, x, y, shade((26, 26, 28), random.Random(f"hz{x},{y}").randint(-4, 4)))
    img.save(os.path.join(tex, "crane_hazard.png"))
    img = canvas()
    fill(img, (58, 62, 68), 6, "cranesteel")
    for i in range(16):
        put(img, i, 0, (92, 96, 102))
        put(img, i, 15, (34, 36, 40))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
        put(img, x, y, (120, 124, 130))
    img.save(os.path.join(tex, "crane_steel.png"))
    img = canvas()  # a wound steel cable
    for y in range(16):
        for x in range(16):
            put(img, x, y, (96, 100, 106) if (x + y) % 4 == 0 else (50, 52, 58) if (x + y) % 4 == 2 else (70, 74, 80))
    img.save(os.path.join(tex, "crane_cable.png"))
    img = canvas()  # the magnet's face: rings
    fill(img, (40, 42, 46), 4, "magnet")
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            if 5 <= d < 6.5 or 2 <= d < 3:
                put(img, x, y, (150, 90, 40))
    img.save(os.path.join(tex, "crane_magnet_face.png"))
    img = canvas()  # the magnet's body: red, a warning band
    fill(img, (150, 36, 30), 6, "magnetbody")
    for x in range(16):
        for y in (6, 7, 8):
            put(img, x, y, (222, 178, 30) if (x // 2) % 2 else (26, 26, 28))
    img.save(os.path.join(tex, "crane_magnet_side.png"))
    # the warning lamp's lens: a slow blink, drawn as frames (off, rising, on, falling)
    frames = [(70, 10, 10), (150, 20, 16), (255, 60, 40), (150, 20, 16)]
    img = canvas(16, 16 * len(frames))
    for i, rgb in enumerate(frames):
        fill(img, rgb, 3, f"lens{i}", (0, i * 16, 16, i * 16 + 16))
        for y in range(16):
            for x in range(16):
                if x % 4 == 0:  # the lens's ribs
                    put(img, x, i * 16 + y, shade(rgb, -22))
                if i == 2 and 5 <= x <= 10 and 5 <= y <= 10:
                    put(img, x, i * 16 + y, (255, 170, 140))
    img.save(os.path.join(tex, "warning_lens.png"))
    write(os.path.join(tex, "warning_lens.png.mcmeta"), {"animation": {"frames": [
        {"index": 0, "time": 26}, {"index": 1, "time": 3}, {"index": 2, "time": 12}, {"index": 3, "time": 3}]}})


def crane_pieces(write, assets):
    tex = os.path.join(assets, "textures/block/clutter")
    crane_textures(tex, write)
    c = lambda k: f"{MODID}:block/clutter/{k}"
    block = lambda bid, textures, elements, **more: write(os.path.join(assets, "models/block", bid + ".json"), dict(
        {"parent": "minecraft:block/block", "textures": textures, "elements": elements}, **more))
    steel = {"steel": c("crane_steel"), "hazard": c("crane_hazard"), "cable": c("crane_cable"),
             "particle": c("crane_steel")}
    line = lambda y0: all6((7, y0, 7, 9, 16, 9), "#cable")
    # the cable a hook hangs by
    block("crane_cable", steel, [all6((7, 0, 7, 9, 16, 9), "#cable")])
    # a hook: its block (the sheave's housing, in hazard stripes), the shank and the hook's curl
    block("crane_hook", steel, [
        line(13), all6((5, 7, 6, 11, 13, 10), "#hazard"), all6((6, 6, 7, 10, 7, 9), "#steel"),
        all6((7, 3, 7, 9, 6, 9), "#steel"), all6((7, 1, 7, 12, 3, 9), "#steel"), all6((10, 3, 7, 12, 6, 9), "#steel")])
    # a lifting magnet: a disc on three chains from a ring
    block("crane_magnet", dict(steel, face=c("crane_magnet_face"), side=c("crane_magnet_side")), [
        line(12), all6((6, 11, 6, 10, 12, 10), "#steel"),
        all6((3, 8, 7.5, 4, 12, 8.5), "#cable"), all6((12, 8, 7.5, 13, 12, 8.5), "#cable"),
        all6((7.5, 8, 3, 8.5, 12, 4), "#cable"), all6((7.5, 8, 12, 8.5, 12, 13), "#cable"),
        all6((3, 11.5, 7.5, 13, 12, 8.5), "#cable"), all6((7.5, 11.5, 3, 8.5, 12, 13), "#cable"),
        el((1, 2, 1, 15, 8, 15), {"north": "#side", "south": "#side", "west": "#side", "east": "#side",
                                  "up": "#steel", "down": "#face"})])
    # a grab: a hub and four tines that curl in at the bottom
    tines = []
    for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        def box(a0, a1, y0, y1):  # a0..a1 out along the tine's axis from the centre, two wide across it
            lo, hi = 8 + min(a0, a1), 8 + max(a0, a1)
            if ax:
                x0, x1 = (lo, hi) if ax > 0 else (16 - hi, 16 - lo)
                return (x0, y0, 7, x1, y1, 9)
            z0, z1 = (lo, hi) if az > 0 else (16 - hi, 16 - lo)
            return (7, y0, z0, 9, y1, z1)
        tines += [all6(box(3, 7, 9, 11), "#hazard"), all6(box(5, 7, 3, 9), "#steel"), all6(box(2, 5, 1, 3), "#steel")]
    block("crane_grab", steel, [line(13), all6((5, 9, 5, 11, 13, 11), "#steel")] + tines)
    # the warning lamp: a red lens on a base, blinking slowly (the lens's texture is animated), a cage round it
    block("warning_light", {"base": c("crane_steel"), "lens": c("warning_lens"), "particle": c("crane_steel")}, [
        all6((5, 0, 5, 11, 3, 11), "#base"),
        el((6, 3, 6, 10, 9, 10), {f: ("#lens", (0, 0, 16, 16)) for f in ("north", "south", "west", "east", "up")}, glow=True),
        all6((5.5, 9, 5.5, 10.5, 10, 10.5), "#base")])


# ---------------------------------------------------------------------------------------------------------------
# a bridge deck's own pieces: CityWorld finds them from the deck slab's id by name (asphalt_slab -> ..._kerb, ...)


def bridge_pieces(lang, write, assets, data):
    t = lambda k: f"{MODID}:block/{k}"
    line = "asphalt_slab_half_broken_line"  # a slab with half a dashed centre line on the side its facing names
    tx = {"bottom": t("asphalt"), "top": t("asphalt_half_broken_line"), "side": t("asphalt")}
    write(os.path.join(assets, "models/block", line + ".json"), {"parent": "minecraft:block/slab", "textures": tx})
    write(os.path.join(assets, "models/block", line + "_top.json"), {"parent": "minecraft:block/slab_top", "textures": tx})
    variants = {}
    for facing, rot in FACINGS:
        for typ, model in (("bottom", line), ("top", line + "_top"), ("double", "asphalt_half_broken_line")):
            v = {"model": f"{MODID}:block/{model}"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing},type={typ}"] = v
    write(os.path.join(assets, "blockstates", line + ".json"), {"variants": variants})
    write(os.path.join(assets, "items", line + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{line}"}})
    kerb = "asphalt_slab_kerb"  # a slab with the kerb's lip on the side its facing names
    c = lambda k: f"{MODID}:block/clutter/{k}"
    write(os.path.join(assets, "models/block", kerb + ".json"), {
        "parent": "minecraft:block/block",
        "textures": {"asphalt": t("asphalt"), "kerb": c("kerb"), "top": c("kerb_top"), "particle": t("asphalt")},
        "elements": [el((0, 0, 0, 16, 8, 16), {"north": ("#asphalt", (0, 8, 16, 16)), "south": ("#asphalt", (0, 8, 16, 16)),
                                               "west": ("#asphalt", (0, 8, 16, 16)), "east": ("#asphalt", (0, 8, 16, 16)),
                                               "up": "#asphalt", "down": "#asphalt"}),
                     el((0, 8, 0, 16, 16, 5), {"north": "#kerb", "south": "#kerb", "west": "#kerb", "east": "#kerb",
                                               "up": "#top"})]})
    variants = {}
    for facing, rot in FACINGS:
        v = {"model": f"{MODID}:block/{kerb}"}
        if rot:
            v["y"] = rot
        variants[f"facing={facing}"] = v
    write(os.path.join(assets, "blockstates", kerb + ".json"), {"variants": variants})
    write(os.path.join(assets, "items", kerb + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{kerb}"}})
    for bid, name in ((line, "Asphalt Slab Half Dashed Line"), (kerb, "Asphalt Slab Kerb")):
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                                                  "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        lang[f"block.{MODID}.{bid}"] = name
    return [line, kerb]


# ---------------------------------------------------------------------------------------------------------------
# kiosks: a booth two blocks high with a counter, a canopy and a lit name board; booths side by side share a wall

KIOSKS = {  # kind -> (board text, board colour, wall colour)
    "noodle": ("EATS", (255, 170, 40), (132, 38, 34)),
    "news": ("NEWS", (40, 235, 255), (44, 58, 78)),
    "parts": ("TECH", (70, 255, 110), (52, 60, 52)),
    "tea": ("TEA", (255, 60, 170), (70, 44, 78)),
}
GLYPHS = {  # three wide, five high: enough letters for the boards
    "A": "010101111101101", "D": "110101101101110", "E": "111100110100111", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100",
    "R": "110101110101101", "S": "011100010001110", "T": "111010010010010", "W": "101101101111101",
    "C": "011100100100011", "U": "101101101101111", "K": "101101110101101", "I": "111010010010111",
    "B": "110101110101110", "G": "011100101101011", "H": "101101111101101", "Y": "101101010010010",
    " ": "000000000000000",
}


def board(text, colour, ground=(14, 14, 20), w=16, h=16, y=5):
    img = canvas(w, h)
    fill(img, ground, 2, "board" + text)
    x = (w - (len(text) * 4 - 1)) // 2
    for ch in text:
        for i, bit in enumerate(GLYPHS.get(ch, GLYPHS[" "])):
            if bit == "1":
                put(img, x + i % 3, y + i // 3, colour)
        x += 4
    for i in range(w):
        put(img, i, 0, shade(colour, -110))
        put(img, i, h - 1, shade(colour, -110))
    return img


def kiosk_textures(tex):
    for kind, (text, colour, wall) in KIOSKS.items():
        # two boards' worth of name: a board is 14 wide, so a long word is drawn small and centred
        board(text if len(text) <= 4 else text[:4], colour).save(os.path.join(tex, f"kiosk_board_{kind}.png"))
        img = canvas()
        fill(img, wall, 6, "kioskwall" + kind)
        rnd = random.Random("kw" + kind)
        for x in range(0, 16, 4):  # panel seams
            for y in range(16):
                put(img, x, y, shade(wall, -22))
        for _ in range(10):  # scuffs
            put(img, rnd.randrange(16), rnd.randrange(8, 16), shade(wall, -34))
        for i in range(16):
            put(img, i, 15, shade(wall, -40))
        img.save(os.path.join(tex, f"kiosk_wall_{kind}.png"))
    img = canvas()  # inside: shelves of stock, lit
    fill(img, (46, 34, 26), 4, "kioskin")
    rnd = random.Random("stock")
    for y in (2, 7, 12):
        for x in range(16):
            put(img, x, y + 3, (88, 66, 44))
        for x in range(1, 15, 2):
            c = rnd.choice(((230, 80, 60), (90, 200, 120), (255, 200, 60), (240, 240, 230), (80, 160, 240)))
            put(img, x, y + 1, c)
            put(img, x, y + 2, shade(c, -30))
    img.save(os.path.join(tex, "kiosk_inside.png"))
    img = canvas()  # the counter's top: steel, a mat
    fill(img, (120, 124, 130), 5, "kioskcounter")
    for x in range(3, 13):
        for y in range(5, 11):
            put(img, x, y, (60, 30, 34))
    img.save(os.path.join(tex, "kiosk_counter.png"))
    img = canvas()  # a stool's seat
    fill(img, (150, 40, 44), 5, "stool")
    for i in range(16):
        for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
            put(img, x, y, (96, 26, 30))
    img.save(os.path.join(tex, "stool_seat.png"))


def kiosks(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block/clutter")
    kiosk_textures(tex)
    c = lambda k: f"{MODID}:block/clutter/{k}"
    models = os.path.join(assets, "models/block/kiosk")
    base = {"parent": "minecraft:block/block", "render_type": "minecraft:cutout"}
    wall = lambda box: all6(box, "#wall")
    # the lower half: the front under the counter, the counter itself standing out, the back
    write(os.path.join(models, "lower.json"), dict(base, textures={"counter": c("kiosk_counter"), "steel": c("crane_steel"),
                                                                    "particle": "#wall"},
          elements=[wall((0, 0, 4, 16, 12, 6)), wall((0, 0, 15, 16, 16, 16)),
                    el((0, 12, 1, 16, 13, 7), {"up": "#counter", "down": "#steel", "north": "#steel", "west": "#steel",
                                               "east": "#steel", "south": "#steel"}),
                    all6((0, 0, 6, 16, 1, 15), "#steel")]))
    # the upper half: the back with its shelves, the roof, the canopy out over the customers, the board on top
    write(os.path.join(models, "upper.json"), dict(base, textures={"inside": c("kiosk_inside"), "steel": c("crane_steel"),
                                                                    "light": c("stall_light"), "particle": "#wall"},
          elements=[el((0, 0, 15, 16, 12, 16), {"south": "#wall", "west": "#wall", "east": "#wall"}),
                    el((0, 0, 14.9, 16, 12, 15), {"north": "#inside"}, glow=True),
                    all6((0, 12, 4, 16, 14, 16), "#steel"),
                    el((0, 12.5, -5, 16, 13.5, 4), {"up": ("#canopy", (0, 0, 16, 9)), "down": ("#canopy", (0, 0, 16, 9)),
                                                    "north": ("#canopy", (0, 0, 16, 1)), "west": ("#canopy", (0, 0, 9, 1)),
                                                    "east": ("#canopy", (0, 0, 9, 1))}),
                    el((1, 11.9, 5, 15, 12, 14), {"down": "#light"}, glow=True),
                    el((1, 14, 5, 15, 22, 6.5), {"north": ("#board", (0, 3, 16, 11)), "south": ("#board", (0, 3, 16, 11)),
                                                 "up": "#steel", "west": "#steel", "east": "#steel"}, glow=True)]))
    # a side wall, where no booth joins: left is the west side for a booth facing north
    for side, x in (("left", 0), ("right", 15)):
        write(os.path.join(models, f"lower_{side}.json"), dict(base, textures={"particle": "#wall"},
                                                                elements=[wall((x, 0, 6, x + 1, 16, 15))]))
        write(os.path.join(models, f"upper_{side}.json"), dict(base, textures={"particle": "#wall"}, elements=[
            wall((x, 8, 6, x + 1, 12, 15)), wall((x, 0, 12, x + 1, 8, 15))]))
    parts = ("lower", "upper", "lower_left", "lower_right", "upper_left", "upper_right")
    for kind in KIOSKS:
        colour = {"noodle": "red", "news": "blue", "parts": "green", "tea": "yellow"}[kind]
        for part in parts:
            write(os.path.join(models, f"{kind}_{part}.json"), {
                "parent": f"{MODID}:block/kiosk/{part}",
                "textures": {"wall": c(f"kiosk_wall_{kind}"), "board": c(f"kiosk_board_{kind}"),
                             "canopy": c(f"stall_canopy_{colour}")}})
    multipart = []
    for facing, rot in FACINGS:
        for kind in KIOSKS:
            for half in ("lower", "upper"):
                def one(model, **more):
                    a = {"model": f"{MODID}:block/kiosk/{kind}_{model}"}
                    if rot:
                        a["y"] = rot
                    return {"when": dict({"facing": facing, "kind": kind, "half": half}, **more), "apply": a}
                multipart.append(one(half))
                multipart.append(one(half + "_left", left="false"))
                multipart.append(one(half + "_right", right="false"))
    write(os.path.join(assets, "blockstates", "kiosk.json"), {"multipart": multipart})
    for kind in KIOSKS:
        iid = "kiosk" if kind == "noodle" else f"kiosk_{kind}"
        write(os.path.join(assets, "models/item", iid + ".json"), {
            "parent": f"{MODID}:block/kiosk/{kind}_upper",
            "display": {"gui": {"rotation": [30, 225, 0], "translation": [0, -1, 0], "scale": [0.5, 0.5, 0.5]}}})
        write(os.path.join(assets, "items", iid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{iid}"}})
        if kind != "noodle":
            lang[f"item.{MODID}.{iid}"] = {"news": "News Kiosk", "parts": "Parts Kiosk", "tea": "Tea Kiosk"}[kind]
    lang[f"block.{MODID}.kiosk"] = "Noodle Kiosk"
    write(os.path.join(data, MODID, "loot_table/blocks", "kiosk.json"), {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{MODID}:kiosk" + ("" if kind == "noodle" else "_" + kind),
                     "conditions": [{"condition": "minecraft:block_state_property", "block": f"{MODID}:kiosk",
                                     "properties": {"half": "lower", "kind": kind}}]} for kind in KIOSKS]}]})
    # the stool at its counter (a CLUTTER row in gen_blocks.py registers it)
    write(os.path.join(assets, "models/block", "kiosk_stool.json"), {
        "parent": "minecraft:block/block",
        "textures": {"seat": c("stool_seat"), "steel": c("crane_steel"), "particle": c("stool_seat")},
        "elements": [all6((5, 0, 5, 11, 1, 11), "#steel"), all6((7, 1, 7, 9, 8, 9), "#steel"),
                     el((4, 8, 4, 12, 10, 12), {"up": "#seat", "down": "#steel", "north": "#seat", "south": "#seat",
                                                "west": "#seat", "east": "#seat"})]})
    # templates: a booth or a pair, their stools in front (the template's front row), for a market or a pavement
    out_dir = os.path.join(data, MODID, "structure/kiosk")
    os.makedirs(out_dir, exist_ok=True)
    stool = f"{MODID}:kiosk_stool[facing=north]"
    for kind in KIOSKS:
        for name, wide, stools in (("single", 1, (0,)), ("pair", 2, (0, 1)), ("bare", 1, ())):
            cells = {}
            for x in range(wide):
                for y, half in ((0, "lower"), (1, "upper")):
                    cells[(x, y, 1 if stools else 0)] = (f"{MODID}:kiosk[facing=north,half={half},kind={kind},"
                                                         f"left={'true' if x > 0 else 'false'},"
                                                         f"right={'true' if x < wide - 1 else 'false'}]")
            for x in stools:
                cells[(x, 0, 0)] = stool
            with gzip.GzipFile(os.path.join(out_dir, f"{kind}_{name}.nbt"), "wb", mtime=0) as f:
                f.write(fire_escape.template(cells, (wide, 2, 2 if stools else 1)))
    return ["kiosk"]


# ---------------------------------------------------------------------------------------------------------------
# the food truck: three blocks long and two high, a cab, a body with a serving hatch, and a rear; in three liveries

TRUCKS = {  # livery -> (panel colour, board text, board colour)
    "blue": ((44, 78, 132), "TACO", (255, 170, 40)),
    "red": ((140, 40, 36), "SOBA", (255, 230, 120)),
    "white": ((176, 178, 172), "BUNS", (255, 60, 170)),
}


def truck_textures(tex):
    for livery, (rgb, text, glow) in TRUCKS.items():
        rnd = random.Random("truck" + livery)
        img = canvas()  # a battered panel: a waist stripe, scratches, rust coming through low down
        fill(img, rgb, 5, "truckpanel" + livery)
        for x in range(16):
            put(img, x, 9, shade(rgb, 40))
            put(img, x, 10, shade(rgb, -30))
        for _ in range(7):
            x, y = rnd.randrange(16), rnd.randrange(16)
            for k in range(rnd.randint(1, 3)):
                put(img, x + k, y, shade(rgb, -36))
        for _ in range(9):
            put(img, rnd.randrange(16), rnd.randrange(11, 16), (116, 64, 34))
        img.save(os.path.join(tex, f"truck_panel_{livery}.png"))
        board(text[:4], glow).save(os.path.join(tex, f"truck_board_{livery}.png"))
    img = canvas()  # glass: dark, a slant of light
    fill(img, (22, 30, 40), 3, "truckglass")
    for i in range(16):
        put(img, i, 15 - i, (60, 80, 100))
        put(img, min(15, i + 1), 15 - i, (40, 54, 70))
    for i in range(16):
        for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
            put(img, x, y, (30, 32, 36))
    img.save(os.path.join(tex, "truck_glass.png"))
    img = canvas()  # the hatch: the kitchen inside, lit, a menu board on its back wall
    fill(img, (70, 52, 36), 4, "truckhatch")
    for x in range(2, 14):
        for y in range(2, 7):
            put(img, x, y, (20, 22, 26))
    rnd = random.Random("menu")
    for y in (3, 5):
        for x in range(3, 13):
            if rnd.random() < 0.6:
                put(img, x, y, (240, 220, 160))
    for x in range(16):
        put(img, x, 12, (150, 150, 150))
        put(img, x, 13, (110, 110, 112))
    for x in (4, 9, 12):
        put(img, x, 11, (230, 80, 60))
        put(img, x, 10, (240, 240, 230))
    img.save(os.path.join(tex, "truck_hatch.png"))
    img = canvas()  # a wheel: tyre, hub
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d <= 8:
                put(img, x, y, (18, 18, 20) if d > 4 else (120, 122, 126) if d > 1.5 else (60, 62, 66))
    img.save(os.path.join(tex, "truck_wheel.png"))
    img = canvas()
    fill(img, (240, 226, 150), 3, "trucklamp")
    img.save(os.path.join(tex, "truck_lamp.png"))
    img = canvas()
    fill(img, (200, 30, 30), 3, "trucktail")
    img.save(os.path.join(tex, "truck_tail.png"))


def trucks(lang, write, assets, data):
    tex = os.path.join(assets, "textures/block/clutter")
    truck_textures(tex)
    c = lambda k: f"{MODID}:block/clutter/{k}"
    models = os.path.join(assets, "models/block/truck")
    base = {"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
            "textures": {"steel": c("crane_steel"), "glass": c("truck_glass"), "hatch": c("truck_hatch"),
                         "wheel": c("truck_wheel"), "lamp": c("truck_lamp"), "tail": c("truck_tail"),
                         "light": c("stall_light"), "particle": "#panel"}}
    z0, z1 = 1, 21  # the truck's sides: its serving side a pixel in from the cell's front, its far side five past the back
    panel = lambda box, **faces: el(box, dict({f: "#panel" for f in S6}, **faces))

    def wheels(x):
        w = {"north": ("#wheel", (0, 0, 16, 16)), "south": ("#wheel", (0, 0, 16, 16)), "up": "#steel", "down": "#steel",
             "west": "#steel", "east": "#steel"}
        return [el((x, 0, z0 - 1, x + 8, 8, z0 + 2), w), el((x, 0, z1 - 2, x + 8, 8, z1 + 1), w)]

    parts = {
        # the cab: bonnet and bumper, its lamps, a wheel each side; above, the windscreen and side windows
        "cab_lower": [panel((2, 4, z0, 16, 16, z1)), all6((0, 4, z0, 2, 7, z1), "#steel"),
                      el((1.9, 9, z0 + 2, 2, 12, z0 + 6), {"west": "#lamp"}, glow=True),
                      el((1.9, 9, z1 - 6, 2, 12, z1 - 2), {"west": "#lamp"}, glow=True)] + wheels(5),
        "cab_upper": [panel((6, 0, z0, 16, 2, z1)),
                      el((6, 2, z0, 16, 9, z1), {"west": "#glass", "north": "#glass", "south": "#glass", "east": "#panel"}),
                      panel((5, 9, z0, 16, 10, z1))],
        # the body: the counter folded down under the hatch; above, the hatch, its awning and the name board
        "body_lower": [panel((0, 4, z0, 16, 16, z1)), all6((1, 14, z0 - 4, 15, 15, z0), "#steel")],
        "body_upper": [panel((0, 0, z0, 16, 13, z1)),
                       el((2, 1, z0 - 0.05, 14, 10, z0), {"north": ("#hatch", (0, 2, 16, 14))}, glow=True),
                       el((0, 10, z0 - 7, 16, 11, z0), {"up": ("#canopy", (0, 0, 16, 7)), "down": ("#canopy", (0, 0, 16, 7)),
                                                        "north": ("#canopy", (0, 0, 16, 1)), "west": ("#canopy", (0, 0, 7, 1)),
                                                        "east": ("#canopy", (0, 0, 7, 1))}),
                       el((1, 13, 9, 15, 19, 10.5), {"north": ("#board", (0, 3, 16, 11)), "south": ("#board", (0, 3, 16, 11)),
                                                     "up": "#steel", "west": "#steel", "east": "#steel"}, glow=True)],
        # the rear: a wheel each side, the bumper and tail lamps; above, the back of the box and a vent on its roof
        "rear_lower": [panel((0, 4, z0, 14, 16, z1)), all6((14, 4, z0, 16, 7, z1), "#steel"),
                       el((14, 9, z0 + 1, 14.1, 12, z0 + 4), {"east": "#tail"}, glow=True),
                       el((14, 9, z1 - 4, 14.1, 12, z1 - 1), {"east": "#tail"}, glow=True)] + wheels(3),
        "rear_upper": [panel((0, 0, z0, 14, 13, z1)), all6((4, 13, 6, 10, 15, 12), "#steel")],
    }
    for name, elements in parts.items():
        write(os.path.join(models, name + ".json"), dict(base, elements=elements))
    for livery in TRUCKS:
        colour = {"blue": "yellow", "red": "red", "white": "blue"}[livery]
        for name in parts:
            write(os.path.join(models, f"{livery}_{name}.json"), {
                "parent": f"{MODID}:block/truck/{name}",
                "textures": {"panel": c(f"truck_panel_{livery}"), "board": c(f"truck_board_{livery}"),
                             "canopy": c(f"stall_canopy_{colour}")}})
    variants = {}
    for facing, rot in FACINGS:
        for livery in TRUCKS:
            for part in ("cab", "body", "rear"):
                for half in ("lower", "upper"):
                    v = {"model": f"{MODID}:block/truck/{livery}_{part}_{half}"}
                    if rot:
                        v["y"] = rot
                    variants[f"facing={facing},half={half},livery={livery},part={part}"] = v
    write(os.path.join(assets, "blockstates", "food_truck.json"), {"variants": variants})
    for livery in TRUCKS:
        iid = "food_truck" if livery == "blue" else f"food_truck_{livery}"
        write(os.path.join(assets, "models/item", iid + ".json"), {
            "parent": f"{MODID}:block/truck/{livery}_body_upper",
            "display": {"gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]}}})
        write(os.path.join(assets, "items", iid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{iid}"}})
        if livery != "blue":
            lang[f"item.{MODID}.{iid}"] = f"{livery.capitalize()} Food Truck"
    lang[f"block.{MODID}.food_truck"] = "Food Truck"
    write(os.path.join(data, MODID, "loot_table/blocks", "food_truck.json"), {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{MODID}:food_truck" + ("" if livery == "blue" else "_" + livery),
                     "conditions": [{"condition": "minecraft:block_state_property", "block": f"{MODID}:food_truck",
                                     "properties": {"half": "lower", "part": "body", "livery": livery}}]}
                    for livery in TRUCKS]}]})
    out_dir = os.path.join(data, MODID, "structure/truck")
    os.makedirs(out_dir, exist_ok=True)
    for livery in TRUCKS:
        cells = {}
        for x, part in enumerate(("cab", "body", "rear")):
            for y, half in ((0, "lower"), (1, "upper")):
                cells[(x, y, 0)] = f"{MODID}:food_truck[facing=north,half={half},livery={livery},part={part}]"
        with gzip.GzipFile(os.path.join(out_dir, livery + ".nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, (3, 2, 1)))
    return ["food_truck"]


def festoon(lang, write, assets, data):
    """A string of lights: the cable bracket again under another name, so the renderer hangs bulbs on its wire."""
    bid = "festoon_bracket"
    variants = {}
    for facing, rot in FACINGS:
        for size in range(3):
            v = {"model": f"{MODID}:block/cable_bracket"}
            if rot:
                v["y"] = rot
            variants[f"facing={facing},size={size}"] = v
    write(os.path.join(assets, "blockstates", bid + ".json"), {"variants": variants})
    write(os.path.join(assets, "items", bid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/cable_bracket"}})
    write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
        "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                                              "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    lang[f"block.{MODID}.{bid}"] = "Festoon Light Bracket"
    return [bid]


def street_kit(lang, write, assets, data):
    stalls(lang, write, assets, data)
    crane_pieces(write, assets)
    return (["market_stall"] + bridge_pieces(lang, write, assets, data) + kiosks(lang, write, assets, data)
            + trucks(lang, write, assets, data) + festoon(lang, write, assets, data))
