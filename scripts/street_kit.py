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
import halls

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


def proud(box, west=0.0, down=0.0, north=0.0, east=0.0, south=0.0, tex="#wall"):
    """A box that stands a hair (0.05 of a pixel) out of its own planes on the sides named, its picture as it was: where
    two parts of a block end on one plane, one has to be plainly in front, or the place flickers."""
    x0, y0, z0, x1, y1, z1 = box
    uv = {"north": (16 - x1, 16 - y1, 16 - x0, 16 - y0), "south": (x0, 16 - y1, x1, 16 - y0),
          "west": (z0, 16 - y1, z1, 16 - y0), "east": (16 - z1, 16 - y1, 16 - z0, 16 - y0),
          "up": (x0, z0, x1, z1), "down": (x0, 16 - z1, x1, 16 - z0)}
    return el((x0 - west, y0 - down, z0 - north, x1 + east, y1, z1 + south), {f: (tex, uv[f]) for f in S6})


def miniature(assets, placed, scale, shift, textures):
    """An item's model made from several block models put together and shrunk (a model's elements may not stand
    past 32, so a thing of several blocks cannot be shown whole at full size): each face keeps the piece of
    texture it had."""
    default = {"north": lambda a, b: (16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]),
               "south": lambda a, b: (a[0], 16 - b[1], b[0], 16 - a[1]),
               "west": lambda a, b: (a[2], 16 - b[1], b[2], 16 - a[1]),
               "east": lambda a, b: (16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]),
               "up": lambda a, b: (a[0], a[2], b[0], b[2]), "down": lambda a, b: (a[0], 16 - b[2], b[0], 16 - a[2])}
    out = []
    for name, dx, dy, dz in placed:
        model = json.load(open(os.path.join(assets, "models/block", name + ".json")))
        for e in model.get("elements", []):
            a, b = e["from"], e["to"]
            faces = {}
            for f, face in e["faces"].items():
                uv = face.get("uv") or [max(0, min(16, v)) for v in default[f](a, b)]
                faces[f] = {"texture": face["texture"], "uv": list(uv)}
            one = {"from": [(a[0] + dx) * scale + shift[0], (a[1] + dy) * scale + shift[1], (a[2] + dz) * scale + shift[2]],
                   "to": [(b[0] + dx) * scale + shift[0], (b[1] + dy) * scale + shift[1], (b[2] + dz) * scale + shift[2]],
                   "faces": faces}
            if e.get("shade") is False:
                one["shade"] = False
                one["light_emission"] = e.get("light_emission", 15)
            out.append(one)
    return {"parent": "minecraft:block/block", "textures": textures, "elements": out}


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
          elements=[el((0, y0, 0, 16, y1, 16), {"up": ("#canopy", (0, 0, 16, 16)), "down": ("#canopy", (0, 0, 16, 16))}),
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
    # Inside the elbow of an L two overhangs cross: the strip behind one arm and the strip behind the other share a
    # square three pixels each way, at one height, and flickered (owner, 2026-11-26: "little bit of z-fighting on
    # the canopies"). A strip that hangs out to the world's east or west is a hair lower than one that hangs out
    # north or south, so wherever two cross one is plainly on top.
    dip = 0.06
    for name, e in strips.items():
        low = dict(e, **{"from": [e["from"][0], e["from"][1] - dip, e["from"][2]],
                         "to": [e["to"][0], e["to"][1] - dip, e["to"][2]]})
        write(os.path.join(models, name + "_low.json"), dict(base, textures={"particle": "#canopy"}, elements=[low]))
    write(os.path.join(models, "banners.json"), dict(base, textures={"particle": "#banner"}, elements=[
        el((x, 18, -out + 0.4, x + 4, 26, -out + 0.4), {"north": ("#banner", (0, 0, 16, 16)), "south": ("#banner", (0, 0, 16, 16))})
        for x in (1, 6, 11)]))
    parts = ["frame", "banners"] + list(strips) + [n + "_low" for n in strips] + list(corners)
    for colour in STALL_COLOURS:
        for part in parts:
            write(os.path.join(models, f"{colour}_{part}.json"), {
                "parent": f"{MODID}:block/stall/{part}",
                "textures": {"canopy": c(f"stall_canopy_{colour}"), "banner": c(f"stall_banner_{colour}")}})
    # The counter, in pieces, so it can turn a corner either way (owner, 2026-11-26): a middle, an end each side, and
    # a connector running back or forward to a stall that stands behind or in front facing sideways. An end is
    # left off where the counter must stop flush with that stall's face (nothing joined on that side), and its post
    # with it. The goods on top are one panel: every piece shows its own place in one tiling texture, with a cap
    # over the join to the next stall, so a row or an L reads as one board and not as rectangles touching.
    img = canvas()
    fill(img, (40, 30, 24), 4, "goodstile")
    cols = [(230, 80, 60), (90, 200, 120), (255, 200, 60), (240, 240, 230)]
    for gy in range(4):
        for gx in range(4):
            col = cols[(gx + gy * 3) % 4]
            for dx in (1, 2):
                for dy in (1, 2):
                    put(img, gx * 4 + dx, gy * 4 + dy, col)
    img.save(os.path.join(tex, "stall_goods_tile.png"))
    lower = {"parent": "minecraft:block/block",
             "textures": {"counter": c("stall_counter"), "goods": c("stall_goods_tile"), "particle": c("stall_counter")}}

    def counter(x0, z0, x1, z1):
        side = lambda a, b: ("#counter", (a, 0, b, 10))
        return el((x0, 0, z0, x1, 10, z1), {"north": side(16 - x1, 16 - x0), "south": side(x0, x1), "west": side(z0, z1),
                                            "east": side(16 - z1, 16 - z0), "up": ("#counter", (x0, z0, x1, z1)),
                                            "down": ("#counter", (x0, z0, x1, z1))})

    def goods(x0, z0, x1, z1):
        edge = lambda a, b: ("#goods", (a, 0, b, 1))
        return el((x0, 10, z0, x1, 11, z1), {"up": ("#goods", (x0, z0, x1, z1)), "north": edge(x0, x1), "south": edge(x0, x1),
                                             "west": edge(z0, z1), "east": edge(z0, z1)}, glow=True)

    piece = lambda name, elements: write(os.path.join(models, name + ".json"), dict(lower, elements=elements))

    def post(x0, x1, u0, u1, top):
        """A post from x0 to x1, wearing the picture's columns u0 to u1; over a block high, in a block and the rest (a
        picture has sixteen rows: a longer face reads on into whatever picture lies beside it)."""
        out = []
        for y0, y1 in ((0, min(top, 16)), (16, top)):
            if y1 <= y0:
                continue
            side = lambda a, b: ("#counter", (a, 16 - (y1 - y0), b, 16))
            faces = {"north": side(16 - u1, 16 - u0), "south": side(u0, u1), "west": side(12, 13.5), "east": side(2.5, 4)}
            if y1 == top:
                faces["up"] = ("#counter", (u0, 12, u1, 13.5))
            if y0 == 0:
                faces["down"] = ("#counter", (u0, 2.5, u1, 4))
            out.append(el((x0, y0, 12, x1, y1, 13.5), faces))
        return out

    piece("mid", [counter(4, 4, 12, 13), goods(4, 5, 12, 12)])
    piece("end_left", [counter(0, 4, 4, 13), goods(1, 5, 4, 12)])
    piece("end_right", [counter(12, 4, 16, 13), goods(12, 5, 15, 12)])
    piece("cap_left", [goods(0, 5, 1, 12)])
    piece("cap_right", [goods(15, 5, 16, 12)])
    piece("conn_left", [counter(4, 13, 13, 16), goods(5, 12, 12, 16)])
    piece("conn_right", [counter(3, 13, 12, 16), goods(4, 12, 11, 16)])
    piece("conn_front_left", [counter(4, 0, 13, 4), goods(5, 0, 12, 5)])
    piece("conn_front_right", [counter(3, 0, 12, 4), goods(4, 0, 11, 5)])
    for half, top in (("lower", 16), ("upper", 26)):
        # (a hair out past the counter's end, which stops on the same plane)
        piece(f"post_left_{half}", post(-0.05, 1.5, 0, 1.5, top))
        piece(f"post_right_{half}", post(14.5, 16.05, 14.5, 16, top))
    # the blockstate: a multipart, by half, colour, facing and which sides are open
    sides = ("front", "right", "back", "left")  # local, clockwise from the front
    multipart = []
    for i, (facing, rot) in enumerate(FACINGS):
        def apply(model, rot=rot):
            a = {"model": f"{MODID}:block/{model}"}
            if rot:
                a["y"] = rot
            return a
        def part(model, half, *cases):
            """One multipart entry: the model, for this facing and half, in any of the cases (each a dict)."""
            when = [dict({"half": half, "facing": facing}, **case) for case in (cases or ({},))]
            return {"when": when[0] if len(when) == 1 else {"OR": when}, "apply": apply(model)}

        multipart.append(part("stall/mid", "lower"))
        for side, world in (("left", DIRS[(i + 3) % 4]), ("right", DIRS[(i + 1) % 4])):
            other = "right" if side == "left" else "left"
            # the end stays unless the counter turns that way with nothing joined there: joined, or no turn that way
            kept = ({world: "true"}, {"corner": f"none|{other}", "front": f"none|{other}"})
            multipart.append(part(f"stall/end_{side}", "lower", *kept))
            multipart.append(part(f"stall/post_{side}_lower", "lower", *kept))
            multipart.append(part(f"stall/post_{side}_upper", "upper", *kept))
            multipart.append(part(f"stall/cap_{side}", "lower", {world: "true"}))
            multipart.append(part(f"stall/conn_{side}", "lower", {"corner": side}))
            multipart.append(part(f"stall/conn_front_{side}", "lower", {"front": side}))
        for colour in STALL_COLOURS:
            when = lambda **more: {"when": dict({"half": "upper", "facing": facing, "color": colour}, **more)}
            multipart.append(dict(when(), apply=apply(f"stall/{colour}_frame")))
            for j, side in enumerate(sides):
                world = DIRS[(i + j) % 4]  # the world's side that this local side is, for this facing
                low = "_low" if world in ("east", "west") else ""
                multipart.append(dict(when(**{world: "false"}), apply=apply(f"stall/{colour}_{side}{low}")))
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
        # (the two bars across lie under the ring's top and each other's, and on the chains: on one plane they flicker)
        all6((3, 8, 7.5, 4, 11.2, 8.5), "#cable"), all6((12, 8, 7.5, 13, 11.2, 8.5), "#cable"),
        all6((7.5, 8, 3, 8.5, 11.2, 4), "#cable"), all6((7.5, 8, 12, 8.5, 11.2, 13), "#cable"),
        all6((3, 11.25, 7.5, 13, 11.75, 8.5), "#cable"), all6((7.5, 11.2, 3, 8.5, 11.7, 13), "#cable"),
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
        "textures": {"asphalt": t("asphalt"), "kerb": c("kerb"), "top": c("kerb_top"), "lit": t("strip_cyan"), "particle": t("asphalt")},
        "elements": [el((0, 0, 0, 16, 8, 16), {"north": ("#asphalt", (0, 8, 16, 16)), "south": ("#asphalt", (0, 8, 16, 16)),
                                               "west": ("#asphalt", (0, 8, 16, 16)), "east": ("#asphalt", (0, 8, 16, 16)),
                                               "up": "#asphalt", "down": "#asphalt"}),
                     el((0, 8, 0, 16, 16, 5), {"north": "#kerb", "south": "#kerb", "west": "#kerb", "east": "#kerb",
                                               "up": "#top"})] + halls.kerb_strips("", 8)})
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
    steel6 = lambda box: all6(box, "#steel")
    top = lambda box: el(box, {"up": ("#counter", (0, 0, 16, 16)), "down": "#steel", "north": "#steel", "west": "#steel",
                               "east": "#steel", "south": "#steel"})
    ktex = {"counter": c("kiosk_counter"), "steel": c("crane_steel"), "inside": c("kiosk_inside"),
            "light": c("stall_light"), "particle": "#wall"}
    part = lambda name, elements: write(os.path.join(models, name + ".json"), dict(base, textures=ktex, elements=elements))
    # the lower half: the front under the counter and the counter standing out; cl and cr are the same where the
    # bar turns a corner on that side (the front stops flush with the side counter's face)
    part("lower", [wall((0, 0, 4, 16, 12, 6)), top((0, 12, 1, 16, 13, 7)), steel6((0, 0, 6, 16, 1, 14.95))])
    part("lower_cl", [wall((4, 0, 4, 16, 12, 6)), top((1, 12, 1, 16, 13, 7)), steel6((0, 0, 6, 16, 1, 14.95))])
    part("lower_cr", [wall((0, 0, 4, 12, 12, 6)), top((0, 12, 1, 15, 13, 7)), steel6((0, 0, 6, 16, 1, 14.95))])
    part("lower_back", [wall((0, 0, 15, 16, 16, 16))])
    # (the floor inside runs the booth's whole width, for one that is open to the next: a wall at its end is proud of it)
    HAIR = 0.05
    part("lower_left", [proud((0, 0, 6, 1, 16, 15), west=HAIR, down=HAIR, north=HAIR)])
    part("lower_right", [proud((15, 0, 6, 16, 16, 15), east=HAIR, down=HAIR, north=HAIR)])
    # a counter down a side, from the front counter to the back edge, where the next booth's front carries on
    part("lower_counter_left", [proud((4, 0, 6, 6, 12, 16), west=-HAIR, down=HAIR, north=HAIR), top((1, 12, 7, 7, 13, 16))])
    part("lower_counter_right", [proud((10, 0, 6, 12, 12, 16), east=-HAIR, down=HAIR, north=HAIR), top((9, 12, 7, 15, 13, 16))])
    # the upper half: the roof, the canopy out over the customers, the light and the board; its back with the shelves
    canopy = lambda box: el(box, {f: ("#canopy", (0, 0, 16, 9) if f in ("up", "down") else (0, 0, 16, 1)) for f in S6})
    # A canopy that hangs out to the world's east or west is a hair lower than one that hangs out north or south
    # (the stalls' rule): where two booths' canopies cross at an inside corner, one is plainly on top.
    DIP = 0.06

    def upper(x0, x1, dip=0):
        """The roof from x0 to x1 (it stops four in from a side that has a counter, as it does from the front), the
        front canopy, the light and the board."""
        return [steel6((x0, 12, 4, x1, 14, 16)), canopy((0, 12.5 - dip, -5, 16, 13.5 - dip, 4)),
                el((x0 + 1, 11.9, 5, x1 - 1, 12, 14), {"down": "#light"}, glow=True),
                el((1, 14, 5, 15, 22, 6.5), {"north": ("#board", (0, 3, 16, 11)), "south": ("#board", (0, 3, 16, 11)),
                                             "up": "#steel", "west": "#steel", "east": "#steel"}, glow=True)]

    part("upper", upper(0, 16))
    part("upper_cl", upper(4, 16))
    part("upper_cr", upper(0, 12))
    part("upper_low", upper(0, 16, DIP))
    part("upper_cl_low", upper(4, 16, DIP))
    part("upper_cr_low", upper(0, 12, DIP))
    part("upper_back", [el((0, 0, 15, 16, 12, 16), {"south": "#wall", "west": "#wall", "east": "#wall"}),
                        el((0, 0, 14.9, 16, 12, 15), {"north": "#inside"}, glow=True)])
    part("upper_left", [wall((0, 8, 6, 1, 12, 15)), wall((0, 0, 12, 1, 8, 15))])
    part("upper_right", [wall((15, 8, 6, 16, 12, 15)), wall((15, 0, 12, 16, 8, 15))])

    def side_canopy(boxes):
        """The canopy carried round the corner over a side counter: as deep as the front one (five out, four in),
        its stripes turned to run out from that side, and none of it under the front canopy."""
        out = []
        for box in boxes:
            e = canopy(box)
            for f in ("up", "down"):
                e["faces"][f] = {"texture": "#canopy", "uv": [0, 0, 16, 9], "rotation": 90}
            out.append(e)
        return out

    part("upper_canopy_left", side_canopy([(-5, 12.5, -5, 0, 13.5, 16), (0, 12.5, 4, 4, 13.5, 16)]))
    part("upper_canopy_right", side_canopy([(16, 12.5, -5, 21, 13.5, 16), (12, 12.5, 4, 16, 13.5, 16)]))
    part("upper_canopy_left_low", side_canopy([(-5, 12.5 - DIP, -5, 0, 13.5 - DIP, 16), (0, 12.5 - DIP, 4, 4, 13.5 - DIP, 16)]))
    part("upper_canopy_right_low", side_canopy([(16, 12.5 - DIP, -5, 21, 13.5 - DIP, 16), (12, 12.5 - DIP, 4, 16, 13.5 - DIP, 16)]))
    parts = ("lower", "lower_cl", "lower_cr", "lower_back", "lower_left", "lower_right", "lower_counter_left",
             "lower_counter_right", "upper", "upper_cl", "upper_cr", "upper_back", "upper_left", "upper_right",
             "upper_canopy_left", "upper_canopy_right", "upper_low", "upper_cl_low", "upper_cr_low",
             "upper_canopy_left_low", "upper_canopy_right_low")
    for kind in KIOSKS:
        colour = {"noodle": "red", "news": "blue", "parts": "green", "tea": "yellow"}[kind]
        for name in parts:
            write(os.path.join(models, f"{kind}_{name}.json"), {
                "parent": f"{MODID}:block/kiosk/{name}",
                "textures": {"wall": c(f"kiosk_wall_{kind}"), "board": c(f"kiosk_board_{kind}"),
                             "canopy": c(f"stall_canopy_{colour}")}})
    multipart = []
    for facing, rot in FACINGS:
        for kind in KIOSKS:
            def one(model, **when):
                a = {"model": f"{MODID}:block/kiosk/{kind}_{model}"}
                if rot:
                    a["y"] = rot
                return {"when": dict({"facing": facing, "kind": kind}, **when), "apply": a}
            # which of this booth's canopies hang out east or west in the world: its front one, or its side ones
            front = "_low" if facing in ("east", "west") else ""
            side_low = "" if front else "_low"
            multipart += [
                one("lower_cl", half="lower", left="counter"),
                one("lower_cr", half="lower", left="wall|open", right="counter"),
                one("lower", half="lower", left="wall|open", right="wall|open"),
                one("upper_cl" + front, half="upper", left="counter"),
                one("upper_cr" + front, half="upper", left="wall|open", right="counter"),
                one("upper" + front, half="upper", left="wall|open", right="wall|open")]
            for half in ("lower", "upper"):
                # (a side is a counter only where a booth stands behind, and then only one side: KioskBlock.joined)
                multipart += [one(half + "_back", half=half, back="false", left="wall|open", right="wall|open"),
                              one(half + "_left", half=half, left="wall"), one(half + "_right", half=half, right="wall")]
            for side, other in (("left", {}), ("right", {"left": "wall|open"})):
                multipart += [one("lower_counter_" + side, half="lower", **{side: "counter"}, **other),
                              one("upper_canopy_" + side + side_low, half="upper", **{side: "counter"}, **other)]
    write(os.path.join(assets, "blockstates", "kiosk.json"), {"multipart": multipart})
    for kind in KIOSKS:
        iid = "kiosk" if kind == "noodle" else f"kiosk_{kind}"
        colour = {"noodle": "red", "news": "blue", "parts": "green", "tea": "yellow"}[kind]
        write(os.path.join(assets, "models/item", iid + ".json"), miniature(
            assets, [(f"kiosk/{n}", 0, 16 if n.startswith("upper") else 0, 0) for n in (
                "lower", "lower_back", "lower_left", "lower_right", "upper", "upper_back", "upper_left", "upper_right")],
            0.5, (4, 0, 5), dict(ktex, wall=c(f"kiosk_wall_{kind}"), board=c(f"kiosk_board_{kind}"),
                                 canopy=c(f"stall_canopy_{colour}"), particle=c(f"kiosk_wall_{kind}"))))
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
    booth = lambda kind, half, facing="north": f"{MODID}:kiosk[facing={facing},half={half},kind={kind}]"

    def save(name, cells):
        size = tuple(max(p[i] for p in cells) + 1 for i in range(3))
        with gzip.GzipFile(os.path.join(out_dir, name + ".nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, size))

    def row(kinds, stools=True):
        cells = {}
        for x, kind in enumerate(kinds):
            for y, half in ((0, "lower"), (1, "upper")):
                cells[(x, y, 1 if stools else 0)] = booth(kind, half)
            if stools:
                cells[(x, 0, 0)] = stool
        return cells

    def corner(kind, other):
        """A bar round a corner: one booth facing the street, the next across its end facing along it."""
        cells = {}
        for y, half in ((0, "lower"), (1, "upper")):
            cells[(0, y, 1)] = booth(kind, half)
            cells[(1, y, 1)] = booth(other, half, "east")
        cells[(0, 0, 0)] = cells[(1, 0, 0)] = stool
        cells[(2, 0, 1)] = f"{MODID}:kiosk_stool[facing=east]"
        return cells

    for kind in KIOSKS:
        save(f"{kind}_single", row([kind]))
        save(f"{kind}_bare", row([kind], stools=False))
        save(f"{kind}_pair", row([kind, kind]))
        save(f"{kind}_triple", row([kind, kind, kind]))
        save(f"{kind}_corner", corner(kind, kind))
    # the two that serve food stand together: tea beside eats, and round a corner from it
    save("food_pair", row(["noodle", "tea"]))
    save("food_triple", row(["tea", "noodle", "noodle"]))
    save("food_corner", corner("noodle", "tea"))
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
    for livery, (rgb, text, glow) in TRUCKS.items():
        rnd = random.Random("truckupper" + livery)
        img = canvas()  # the box above the waist: plainer, streaked with dirt from the roof
        fill(img, rgb, 4, "truckupper" + livery)
        for _ in range(5):
            x = rnd.randrange(16)
            for y in range(rnd.randint(3, 9)):
                put(img, x, y, shade(rgb, -22))
        for _ in range(5):
            x, y = rnd.randrange(16), rnd.randrange(16)
            for k in range(rnd.randint(1, 3)):
                put(img, x + k, y, shade(rgb, -30))
        for x in range(16):
            put(img, x, 0, shade(rgb, 26))
        img.save(os.path.join(tex, f"truck_upper_{livery}.png"))
    img = canvas()  # a rear door leaf: a frame, a handle, a window high up
    fill(img, (88, 92, 98), 5, "truckdoor")
    for i in range(16):
        for (x, y) in ((i, 0), (i, 15), (0, i), (15, i)):
            put(img, x, y, (52, 54, 58))
    for x in range(4, 12):
        for y in range(2, 6):
            put(img, x, y, (24, 32, 42))
    for y in range(8, 11):
        put(img, 13, y, (190, 192, 196))
    img.save(os.path.join(tex, "truck_door.png"))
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


def tiles(box, faces):
    """A box that may be longer than a block on an axis, or lie outside its cell: cut at every block line into
    elements a texture fits, each with only the faces on the box's own outside and their place in the texture."""
    x0, y0, z0, x1, y1, z1 = box

    def cuts(a, b):
        pts, c = [a], math.floor(a / 16) * 16 + 16
        while c < b:
            pts.append(c)
            c += 16
        pts.append(b)
        return list(zip(pts, pts[1:]))

    out = []
    for xa, xb in cuts(x0, x1):
        for ya, yb in cuts(y0, y1):
            for za, zb in cuts(z0, z1):
                bx, by, bz = (math.floor(v / 16) * 16 for v in (xa, ya, za))
                lx0, lx1, ly0, ly1, lz0, lz1 = xa - bx, xb - bx, ya - by, yb - by, za - bz, zb - bz
                f = {}
                if "north" in faces and za == z0:
                    f["north"] = (faces["north"], (16 - lx1, 16 - ly1, 16 - lx0, 16 - ly0))
                if "south" in faces and zb == z1:
                    f["south"] = (faces["south"], (lx0, 16 - ly1, lx1, 16 - ly0))
                if "west" in faces and xa == x0:
                    f["west"] = (faces["west"], (lz0, 16 - ly1, lz1, 16 - ly0))
                if "east" in faces and xb == x1:
                    f["east"] = (faces["east"], (16 - lz1, 16 - ly1, 16 - lz0, 16 - ly0))
                if "up" in faces and yb == y1:
                    f["up"] = (faces["up"], (lx0, lz0, lx1, lz1))
                if "down" in faces and ya == y0:
                    f["down"] = (faces["down"], (lx0, 16 - lz1, lx1, 16 - lz0))
                if f:
                    out.append(el((xa, ya, za, xb, yb, zb), f))
    return out


def trucks(lang, write, assets, data):
    """Four blocks long, two wide and two and a half high (owner, 2026-11-26: "slightly bigger"). The truck stands
    in eight cells, four long and two deep, two high; the four cells along its serving side carry the models (each
    reaches across into the cell behind and up past the cell above), and the row behind is there to be solid."""
    tex = os.path.join(assets, "textures/block/clutter")
    truck_textures(tex)
    c = lambda k: f"{MODID}:block/clutter/{k}"
    models = os.path.join(assets, "models/block/truck")
    base = {"parent": "minecraft:block/block", "render_type": "minecraft:cutout",
            "textures": {"steel": c("crane_steel"), "glass": c("truck_glass"), "hatch": c("truck_hatch"),
                         "wheel": c("truck_wheel"), "lamp": c("truck_lamp"), "tail": c("truck_tail"),
                         "door": c("truck_door"), "light": c("stall_light"), "particle": "#panel"}}
    z0, z1 = 1, 31  # its serving side a pixel in from the front cell's edge, its far side a pixel in from the back cell's
    top = 24  # the box's roof, in the upper cell: two and a half blocks over the road
    full = lambda u0=0, v0=0, u1=16, v1=16: (u0, v0, u1, v1)

    def wheels(x):
        w = {"north": ("#wheel", full()), "south": ("#wheel", full()), "up": "#steel", "down": "#steel",
             "west": "#steel", "east": "#steel"}
        return [el((x, 0, z0 - 1, x + 10, 10, z0 + 3), w), el((x, 0, z1 - 3, x + 10, 10, z1 + 1), w)]

    def awning(xa, xb):
        return el((xa, 16, z0 - 8, xb, 17, z0), {"up": ("#canopy", (xa, 0, xb, 8)), "down": ("#canopy", (xa, 0, xb, 8)),
                                                 "north": ("#canopy", (xa, 0, xb, 1)), "west": ("#canopy", (0, 0, 8, 1)),
                                                 "east": ("#canopy", (0, 0, 8, 1))})

    side = {"north": "#panel", "south": "#panel", "down": "#steel"}
    upper = {"north": "#upper", "south": "#upper", "up": "#upper"}
    parts = {
        # the cab: flat-fronted, a bumper and two lamps, a wheel each side; above, the windscreen and side windows
        "cab_lower": tiles((1, 5, z0, 16, 16, z1), dict(side, west="#panel"))
        # (the bumpers go round the sides, a tenth of a pixel out: on the panels' own plane they flickered)
        + tiles((0, 4.9, z0 - 0.1, 1.5, 8, z1 + 0.1), {f: "#steel" for f in ("north", "south", "west", "up", "down")})
        + [el((0.9, 10, z0 + 2, 1, 13, z0 + 7), {"west": ("#lamp", full())}, glow=True),
           el((0.9, 10, z1 - 7, 1, 13, z1 - 2), {"west": ("#lamp", full())}, glow=True)] + wheels(4),
        "cab_upper": tiles((1, 0, z0, 16, 20, z1), dict(upper, west="#upper", east="#upper"))
        + [el((0.95, 6, z0 + 2, 1, 17, z1 - 2), {"west": ("#glass", full())}),
           el((4, 7, z0 - 0.05, 14, 17, z0), {"north": ("#glass", full())}),
           el((4, 7, z1, 14, 17, z1 + 0.05), {"south": ("#glass", full())})],
        # the two middle parts: a serving hatch each, its counter folded down under it and an awning over it;
        # the name board stands on the roof across the join
        "galley_lower": tiles((0, 5, z0, 16, 16, z1), side) + [all6((2, 14.5, z0 - 5, 16, 15.5, z0), "#steel")],
        "galley_upper": tiles((0, 0, z0, 16, top, z1), upper)
        + [el((3, 2, z0 - 0.05, 15, 15, z0), {"north": ("#hatch", (0, 2, 16, 14))}, glow=True), awning(1, 16),
           # its name on a board along each edge of the roof, facing out (owner, 2026-11-26: one in the middle
           # could not be read from the street)
           el((8, top, z0, 24, top + 6, z0 + 1.5), {"north": ("#board", (0, 4, 16, 10)), "south": "#steel",
                                                   "up": "#steel", "west": "#steel", "east": "#steel"}, glow=True),
           el((8, top, z1 - 1.5, 24, top + 6, z1), {"south": ("#board", (0, 4, 16, 10)), "north": "#steel",
                                                   "up": "#steel", "west": "#steel", "east": "#steel"}, glow=True)],
        "body_lower": tiles((0, 5, z0, 16, 16, z1), side) + [all6((0, 14.5, z0 - 5, 14, 15.5, z0), "#steel")],
        "body_upper": tiles((0, 0, z0, 16, top, z1), upper)
        + [el((1, 2, z0 - 0.05, 13, 15, z0), {"north": ("#hatch", (0, 2, 16, 14))}, glow=True), awning(0, 15)],
        # the rear: a wheel each side, the bumper and tail lamps; above, the doors and what stands on the roof
        "rear_lower": tiles((0, 5, z0, 15, 16, z1), dict(side, east="#panel"))
        + tiles((14.5, 4.9, z0 - 0.1, 16, 8, z1 + 0.1), {f: "#steel" for f in ("north", "south", "east", "up", "down")})
        + [el((15, 10, z0 + 1, 15.1, 13, z0 + 5), {"east": ("#tail", full())}, glow=True),
           el((15, 10, z1 - 5, 15.1, 13, z1 - 1), {"east": ("#tail", full())}, glow=True)] + wheels(2),
        "rear_upper": tiles((0, 0, z0, 15, top, z1), dict(upper, east="#upper"))
        + [el((15, 1, z0 + 3, 15.05, 22, 16), {"east": ("#door", full())}),
           el((15, 1, 16, 15.05, 22, z1 - 3), {"east": ("#door", (16, 0, 0, 16))}),
           all6((4, top, 6, 11, top + 3, 13), "#steel"), all6((2, top, 19, 12, top + 4, 28), "#steel")],
    }
    for name, elements in parts.items():
        write(os.path.join(models, name + ".json"), dict(base, elements=elements))
    write(os.path.join(models, "empty.json"), {"textures": {"particle": c("crane_steel")}})
    for livery in TRUCKS:
        colour = {"blue": "yellow", "red": "red", "white": "blue"}[livery]
        for name in parts:
            write(os.path.join(models, f"{livery}_{name}.json"), {
                "parent": f"{MODID}:block/truck/{name}",
                "textures": {"panel": c(f"truck_panel_{livery}"), "upper": c(f"truck_upper_{livery}"),
                             "board": c(f"truck_board_{livery}"), "canopy": c(f"stall_canopy_{colour}")}})
    variants = {}
    for facing, rot in FACINGS:
        for livery in TRUCKS:
            for part in ("cab", "galley", "body", "rear"):
                for half in ("lower", "upper"):
                    v = {"model": f"{MODID}:block/truck/{livery}_{part}_{half}"}
                    if rot:
                        v["y"] = rot
                    variants[f"back=false,facing={facing},half={half},livery={livery},part={part}"] = v
                    variants[f"back=true,facing={facing},half={half},livery={livery},part={part}"] = {
                        "model": f"{MODID}:block/truck/empty"}
    write(os.path.join(assets, "blockstates", "food_truck.json"), {"variants": variants})
    for livery in TRUCKS:
        iid = "food_truck" if livery == "blue" else f"food_truck_{livery}"
        colour = {"blue": "yellow", "red": "red", "white": "blue"}[livery]
        write(os.path.join(assets, "models/item", iid + ".json"), miniature(
            assets, [(f"truck/{part}_{half}", 16 * i, 16 if half == "upper" else 0, 0)
                     for i, part in enumerate(("cab", "galley", "body", "rear")) for half in ("lower", "upper")],
            0.25, (0, 2, 4), dict(base["textures"], panel=c(f"truck_panel_{livery}"), upper=c(f"truck_upper_{livery}"),
                                  board=c(f"truck_board_{livery}"), canopy=c(f"stall_canopy_{colour}"),
                                  particle=c(f"truck_panel_{livery}"))))
        write(os.path.join(assets, "items", iid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{iid}"}})
        if livery != "blue":
            lang[f"item.{MODID}.{iid}"] = f"{livery.capitalize()} Food Truck"
    lang[f"block.{MODID}.food_truck"] = "Food Truck"
    write(os.path.join(data, MODID, "loot_table/blocks", "food_truck.json"), {"type": "minecraft:block", "pools": [{
        "rolls": 1, "conditions": [{"condition": "minecraft:survives_explosion"}],
        "entries": [{"type": "minecraft:item", "name": f"{MODID}:food_truck" + ("" if livery == "blue" else "_" + livery),
                     "conditions": [{"condition": "minecraft:block_state_property", "block": f"{MODID}:food_truck",
                                     "properties": {"half": "lower", "part": "galley", "back": "false",
                                                    "livery": livery}}]}
                    for livery in TRUCKS]}]})
    out_dir = os.path.join(data, MODID, "structure/truck")
    os.makedirs(out_dir, exist_ok=True)
    for livery in TRUCKS:
        cells = {}
        for x, part in enumerate(("cab", "galley", "body", "rear")):
            for y, half in ((0, "lower"), (1, "upper")):
                for z, back in ((0, "false"), (1, "true")):  # the template's front row is the serving side
                    cells[(x, y, z)] = (f"{MODID}:food_truck[back={back},facing=north,half={half},livery={livery},"
                                        f"part={part}]")
        with gzip.GzipFile(os.path.join(out_dir, livery + ".nbt"), "wb", mtime=0) as f:
            f.write(fire_escape.template(cells, (4, 2, 2)))
    return ["food_truck"]


def festoon(lang, write, assets, data):
    """A string of lights, and a line of banners: the cable bracket again under other names, so the renderer hangs
    bulbs or cloth on its wire."""
    return (bracket(lang, write, assets, data, "festoon_bracket", "Festoon Light Bracket")
            + bracket(lang, write, assets, data, "banner_bracket", "Banner Line Bracket"))


def bracket(lang, write, assets, data, bid, name):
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
    lang[f"block.{MODID}.{bid}"] = name
    return [bid]


def street_kit(lang, write, assets, data):
    stalls(lang, write, assets, data)
    crane_pieces(write, assets)
    return (["market_stall"] + bridge_pieces(lang, write, assets, data) + kiosks(lang, write, assets, data)
            + trucks(lang, write, assets, data) + festoon(lang, write, assets, data))
