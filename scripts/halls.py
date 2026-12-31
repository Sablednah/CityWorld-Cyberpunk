"""The kerb and the indoor stairs in this mod's look: dark concrete, a thin lit edge. Called from gen_blocks.py; the Java is
HallBlocks.java (block/KerbBlock.java, block/RailStairBlock.java).

Owner, 2026-12-29, of what the City Kit has and this mod should: indoor stairs and kerbs, "yeah go ahead" to a cyber reskin.
The kerb's shapes and its corners are the City Kit's (`kerb`), the stairs are this mod's fire escape stair with solid treads and
closed risers, as the kit's stairwell stairs are. The lit edges are elements of their own, full bright, that stand a
hair (PROUD) before what they lie on: on one plane the two would flicker.

  sidewalk_step          the kerb. CityWorld finds it from the road by this name, one for a world's streets, and none on a street
                         without markings (the back streets and the yards): so the lit edge runs along the main streets.
  lit_concrete_stairs    a tower's stairwell; lit_marble_stairs a smarter one's; worn_concrete_stairs the sprawl's, with the
                         last of its hazard paint. Each has its landing, <tread without _stairs>_platform, which CityWorld
                         finds by that name.
"""
import copy
import os
import random

from PIL import Image

import fire_escape as fe

MODID = "cityworld_cyberpunk"
PROUD = 0.04
CYAN, MAGENTA = (78, 232, 255), (255, 72, 176)
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))
# stem, its name, the colour of its lit nosing (None: painted, not lit)
STAIRS = [("lit_concrete", "Lit Concrete", CYAN), ("lit_marble", "Lit Marble", MAGENTA), ("worn_concrete", "Worn Concrete", None)]
POOLS = {"worn": {"fittings/stairwell": ["worn_concrete_stairs"]},
         "gloss": {"fittings/stairwell": ["lit_concrete_stairs", "lit_marble_stairs"]}}


def clamp(v):
    return max(0, min(255, int(v)))


def picture(assets, name, colour):
    """colour(x, y, rnd) for each cell of the picture. Answers its id."""
    rnd = random.Random("halls-" + name)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), tuple(clamp(v) for v in colour(x, y, rnd)) + (255,))
    path = os.path.join(assets, "textures/block", name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    return f"{MODID}:block/{name}"


def grey(c, d):
    return tuple(v + d for v in c)


def lit(box, faces):
    """A full-bright piece of a strip; only the faces named (its ends would lie on the sides of what it is let into)."""
    return {"from": [round(v, 3) for v in box[:3]], "to": [round(v, 3) for v in box[3:]], "light_emission": 15, "shade": False,
            "faces": {f: {"texture": "#lit", "uv": [0, 0, 16, 16]} for f in faces}}


# ---- the kerb ---------------------------------------------------------------------------------------------------------

KERB = (70, 72, 79)
D, H = 5, 8  # how deep the lip is, and how high
# the lips of each shape, facing north (the pavement to the north), as block/KerbBlock has them
LIPS = {"": [(0, 0, 0, 16, H, D)],
        "_inner_left": [(0, 0, 0, 16, H, D), (0, 0, D, D, H, 16)],
        "_inner_right": [(0, 0, 0, 16, H, D), (16 - D, 0, D, 16, H, 16)],
        "_outer_left": [(0, 0, 0, D, H, D)],
        "_outer_right": [(16 - D, 0, 0, 16, H, D)]}


def kerb_strips(shape, y=0):
    """The lit edge: along the top of the lip on the road's side, 0.8 deep and as much down its face."""
    a, b, lo, hi = D - 0.8, D + PROUD, y + H - 0.8, y + H + PROUD
    left = {"": [((0, lo, a, 16, hi, b), ("south", "up"))],
            "_inner": [((a, lo, a, 16, hi, b), ("south", "up")), ((a, lo, b, b, hi, 16), ("east", "up"))],
            "_outer": [((0, lo, a, b, hi, b), ("south", "east", "up")), ((a, lo, 0, b, hi, a), ("east", "up"))]}
    turned = shape.endswith("_right")
    out = []
    for (x0, y0, z0, x1, y1, z1), faces in left[shape.replace("_left", "").replace("_right", "")]:
        if turned:  # the same, the other way round
            x0, x1, faces = 16 - x1, 16 - x0, tuple("west" if f == "east" else f for f in faces)
        out.append(lit((x0, y0, z0, x1, y1, z1), faces))
    return out


def lip(box, side, top):
    faces = {f: {"texture": side} for f in ("north", "south", "west", "east")}
    return {"from": list(box[:3]), "to": list(box[3:]), "faces": dict(faces, up={"texture": top}, down={"texture": top})}


def kerb(write, assets):
    face = picture(assets, "clutter/kerb", lambda x, y, r: grey(KERB, (-26 if x % 8 == 0 else 10 if y == 8 else 0) + r.randint(-4, 4)))
    top = picture(assets, "clutter/kerb_top", lambda x, y, r: grey(KERB, (-22 if x % 8 == 0 else 6) + r.randint(-4, 4)))
    glow = picture(assets, "strip_cyan", lambda x, y, r: CYAN)
    for shape, lips in LIPS.items():
        write(os.path.join(assets, "models/block", f"sidewalk_step{shape}.json"), {
            "parent": "minecraft:block/block", "textures": {"kerb": face, "top": top, "lit": glow, "particle": face},
            "elements": [lip(b, "#kerb", "#top") for b in lips] + kerb_strips(shape)})
    variants = {}
    for facing, y in FACINGS:
        for shape in LIPS:
            variants[f"facing={facing},shape={shape[1:] or 'straight'}"] = dict(
                {"model": f"{MODID}:block/sidewalk_step{shape}"}, **({"y": y} if y else {}))
    write(os.path.join(assets, "blockstates/sidewalk_step.json"), {"variants": variants})


# ---- the stairs -------------------------------------------------------------------------------------------------------

def stone(stem):
    """(what, x, y, rnd) -> colour, for each picture of a finish. A tread's picture is laid with the climb from left to right."""
    def concrete(what, x, y, r):
        base = {"tread": (72, 75, 84), "landing": (72, 75, 84), "riser": (56, 58, 66)}.get(what, (60, 62, 70))
        joint = what == "landing" and (x == 0 or y == 0)
        return grey(base, (-14 if joint else 0) + r.randint(-3, 3) + (-9 if r.random() < 0.05 else 0))

    veins = {(x, (x * 5 // 7 + 3) % 16) for x in range(16)} | {(x, (18 - x // 2) % 16) for x in range(3, 13)}

    def marble(what, x, y, r):
        base = {"riser": (24, 24, 29)}.get(what, (31, 31, 37))
        return grey(base, (30 if (x, y) in veins and what != "riser" else 0) + r.randint(-2, 2))

    def worn(what, x, y, r):
        base = {"riser": (92, 89, 80), "side": (98, 95, 86)}.get(what, (112, 109, 99))
        if what == "tread" and x % 8 < 2:  # the nosing's hazard paint, most of it walked off
            return grey((196, 152, 40) if (x + y) % 6 < 3 else (44, 43, 42), r.randint(-10, 10)) if r.random() < 0.72 else grey(base, -8)
        stain = r.random()
        return (104, 72, 48) if stain < 0.03 else grey(base, (-20 if stain < 0.12 else 0) + r.randint(-5, 5))

    look = {"lit_concrete": concrete, "lit_marble": marble, "worn_concrete": worn}[stem]
    rail = {"lit_concrete": (52, 55, 64), "lit_marble": (118, 122, 134), "worn_concrete": (96, 84, 70)}[stem]
    return lambda what, x, y, r: grey(rail, (12 if x % 2 == 0 else -4) + r.randint(-4, 4)) if what == "handrail" else look(what, x, y, r)


def nosings(kind):
    """The lit edge of each step of a stair that climbs east: 0.8 of its tread and as much of its riser."""
    p, w = PROUD, 0.8
    step = lambda x, y, z0, z1, *f: lit((x - p, y - w, z0, x + w, y + p, z1), ("west", "up") + f)   # along z
    side = lambda z, y, x0, x1, *f: lit((x0, y - w, z - p, x1, y + p, z + w), ("north", "up") + f)  # along x (a corner's)
    if kind == "":
        return [step(0, 8, 0, 16), step(8, 16, 0, 16)]
    if kind == "_inner":  # only the upper step has an edge: round two sides of the well
        return [step(8, 16, 0, 8 - p), side(8, 16, 0, 8 + w)]
    return [step(0, 8, -p, 16, "north"), side(0, 8, w, 16), step(8, 16, 8 - p, 16, "north"), side(8, 16, 8 + w, 16)]


def stairs(write, assets):
    for stem, _, colour in STAIRS:
        bid, draw = stem + "_stairs", stone(stem)
        t = {what: picture(assets, f"{stem}_{what}", lambda x, y, r, what=what: draw(what, x, y, r))
             for what in ("tread", "riser", "side", "landing", "handrail")}
        textures = {"top": t["tread"], "side": t["side"], "bottom": t["side"], "riser": t["riser"], "particle": t["side"]}
        if colour:
            textures["lit"] = picture(assets, "strip_cyan" if colour == CYAN else "strip_magenta", lambda x, y, r: colour)
        for kind in ("", "_inner", "_outer"):
            m = copy.deepcopy(fe.own_shape("stairs" if not kind else kind[1:] + "_stairs", textures))
            for i, element in enumerate(m["elements"]):  # the front of each step is a riser
                for name, face in element["faces"].items():
                    if (name == "west" and i == 0) or (i and name in ("west", "north") and "cullface" not in face):
                        face["texture"] = "#riser"
            if colour:
                m["elements"] = m["elements"] + nosings(kind)
            write(os.path.join(assets, "models/block", bid + kind + ".json"), m)
        for side in ("left", "right"):  # the handrails: the fire escape's two, in this finish's rail
            write(os.path.join(assets, "models/block", f"{bid}_rail_{side}.json"),
                  {"parent": f"{MODID}:block/fire_escape_stairs_rail_{side}", "textures": {"i": t["handrail"], "particle": t["handrail"]}})
        # the fire escape's states, but the pictures turn with the stair (no uvlock): a nosing has to stay a nosing
        parts = [{"when": dict(kv.split("=") for kv in key.split(",")), "apply": {k: v for k, v in variant.items() if k != "uvlock"}}
                 for key, variant in fe.stairs_variants(f"{MODID}:block/{bid}").items()]
        for facing, y in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
            for side in ("left", "right"):
                parts.append({"when": {"facing": facing, "half": "bottom", "shape": "straight", side: "true"},
                              "apply": dict({"model": f"{MODID}:block/{bid}_rail_{side}"}, **({"y": y} if y else {}))})
        write(os.path.join(assets, "blockstates", bid + ".json"), {"multipart": parts})
        flat = stem + "_platform"
        write(os.path.join(assets, "models/block", flat + ".json"), {"parent": "minecraft:block/cube_bottom_top",
              "textures": {"top": t["landing"], "bottom": t["side"], "side": t["side"]}})
        write(os.path.join(assets, "blockstates", flat + ".json"), {"variants": {"": {"model": f"{MODID}:block/{flat}"}}})


def pools(tier):
    return POOLS[tier]


def halls(lang, write, assets, data):
    """Everything of these blocks; their ids, the kerb's among them. (Before street_kit.py's bridge kerb, which has the same edge.)"""
    kerb(write, assets)
    stairs(write, assets)
    names = {"sidewalk_step": "Kerb"}
    for stem, name, _ in STAIRS:
        names[stem + "_stairs"], names[stem + "_platform"] = name + " Stairs", name + " Landing"
    for bid, name in names.items():
        write(os.path.join(assets, "items", bid + ".json"), {"model": {"type": "minecraft:model", "model": f"{MODID}:block/{bid}"}})
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
                                                  "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
        lang[f"block.{MODID}.{bid}"] = name
    return list(names)
