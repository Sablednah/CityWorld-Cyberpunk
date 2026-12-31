#!/usr/bin/env python3
"""The roadside: a worn road, the road signs, a charging post, parcel lockers and a cash machine. Called from
gen_blocks.py; the Java is RoadsideBlocks.java (and atm/, block/AtmBlock.java, block/EndSignBlock.java from the City Kit).

Owner, 2026-12-29, of what the City Kit has and this mod should ("yeah go ahead"): the gas pump, letter boxes, ATM and
speed signs reskinned (a charging post, parcel lockers, a neon ATM, lit signs); as they are, the worn asphalt, its
potholes, the stop line, the tunnel and dead end signs.

What is "as it is" is the kit's own picture, kept in art/roadside and brought again by

    python3 scripts/roadside.py --bring <a checkout of CityWorld: City Kit>

A lit sign is that same picture with its colours changed (LIT): the plate goes dark, and what is said on it is a second
face, full bright, a hair (PROUD) before the plate. Everything is drawn facing north: its front toward -z.
"""
import json
import os
import random
import shutil
import sys

from PIL import Image

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ART = os.path.join(ROOT, "art/roadside")
PROUD = 0.04
S6 = ("north", "south", "west", "east", "up", "down")
FACINGS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))
CYAN, MAGENTA, AMBER, RED, ICE = (78, 232, 255), (255, 72, 176), (255, 172, 74), (255, 58, 78), (206, 244, 255)
GREEN = (110, 255, 170)
SPEEDS = list(range(10, 130, 10))

ROAD_ART = ["worn_asphalt", "worn_asphalt_crack", "worn_asphalt_worn", "worn_asphalt_half_broken_line", "worn_asphalt_crosswalk",
            "worn_asphalt_stop_line", "worn_asphalt_manhole", "asphalt_stop_line", "asphalt_worn", "pothole"]

# id, name, the plate's outline (its back's picture), whether it has an `end` face, whether it is lit
SIGNS = ([("stop", "Stop Sign", "octagon", False, True), ("give_way", "Give Way Sign", "triangle_down", False, True),
          ("give_way_us", "Yield Sign", "triangle_down", False, True),
          ("dead_end", "No Through Road Sign", "square", False, False), ("dead_end_us", "Dead End Sign", "diamond", False, False),
          ("tunnel", "Tunnel Warning Sign", "triangle", False, False), ("tunnel_us", "Tunnel Warning Sign (Diamond)", "diamond", False, False),
          ("steep_ascent", "Steep Hill Upwards Sign", "triangle", False, False),
          ("steep_descent", "Steep Hill Downwards Sign", "triangle", False, False),
          ("motorway", "Motorway Sign", "square", False, False), ("motorway_end", "End of Motorway Sign", "square", False, False)]
         + [(f"speedlimit_{n}", f"Lit Speed Limit Sign ({n})", "disc", True, True) for n in SPEEDS]
         + [(f"speedlimit_{n}_us", f"Lit Speed Limit Sign ({n}, Rectangular)", "tall", False, True) for n in SPEEDS])

# the kit's sign colours
_RED, _WHITE, _BLACK, _GREY = (196, 30, 34), (240, 240, 236), (20, 20, 22), (124, 128, 134)
_STRUCK = (130, 130, 130)
PLATE = (17, 19, 27)
# what each colour of a lit sign's picture becomes: (the colour, whether it shines)
LIT = {"disc": {_WHITE: (PLATE, False), _RED: (RED, True), _BLACK: (ICE, True)},
       "end": {_WHITE: (PLATE, False), _GREY: ((66, 72, 88), False), _STRUCK: ((92, 100, 118), False), _BLACK: (CYAN, True)},
       "tall": {_WHITE: (PLATE, False), _BLACK: (AMBER, True)},
       "octagon": {_RED: ((44, 14, 22), False), _WHITE: (RED, True)},
       "triangle_down": {_WHITE: (PLATE, False), _RED: (RED, True)}}

WRITE = ASSETS = None


def clamp(v):
    return max(0, min(255, int(v)))


def tex(name):
    return f"{MODID}:block/{name}"


def save(name, img):
    path = os.path.join(ASSETS, "textures/block", name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    return tex(name)


def picture(name, colour, size=16):
    """colour(x, y, rnd) for each cell, three numbers or four (None: clear). Answers its id."""
    rnd = random.Random("roadside-" + name)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for y in range(size):
        for x in range(size):
            c = colour(x, y, rnd)
            if c is not None:
                img.putpixel((x, y), tuple(clamp(v) for v in c[:3]) + (c[3] if len(c) > 3 else 255,))
    return save(name, img)


def off(c, d):
    return tuple(v + d for v in c)


def box(at, texture, **faces):
    """A box with one picture on every side, another where `faces` names one (None: that side is not drawn)."""
    out = {f: {"texture": faces.get(f, texture)} for f in S6 if faces.get(f, texture) is not None}
    return {"from": [round(v, 3) for v in at[:3]], "to": [round(v, 3) for v in at[3:]], "faces": out}


def lit(at, texture="#lit", sides=("north",), uv=(0, 0, 16, 16)):
    e = {"from": [round(v, 3) for v in at[:3]], "to": [round(v, 3) for v in at[3:]], "light_emission": 15, "shade": False,
         "faces": {f: {"texture": texture, "uv": list(uv)} for f in sides}}
    return e


def model(name, textures, elements, layer=None, display=None):
    first = next(iter(textures.values()))
    out = {"parent": "minecraft:block/block", "textures": dict(textures, particle=first), "elements": elements}
    if layer:
        out["render_type"] = layer
    if display:
        out["display"] = display
    WRITE(os.path.join(ASSETS, "models/block", name + ".json"), out)


def turned(bid, keys):
    """The blockstate of a piece with a facing: keys is [(the rest of the state, its model or models)]."""
    variants = {}
    for facing, y in FACINGS:
        for rest, models in keys:
            made = [dict({"model": tex(m)}, **({"y": y} if y else {}), **({"weight": w} if w > 1 else {}))
                    for m, w in (models if isinstance(models, list) else [(models, 1)])]
            variants[f"facing={facing}" + (("," + rest) if rest else "")] = made if len(made) > 1 else made[0]
    WRITE(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": variants})


def plain(bid):
    WRITE(os.path.join(ASSETS, "blockstates", bid + ".json"), {"variants": {"": {"model": tex(bid)}}})


# ---- the worn road ------------------------------------------------------------------------------------------------------

def road():
    """CityWorld finds every part by its name from the surface: worn_asphalt -> worn_asphalt_half_broken_line ... , and
    asphalt -> asphalt_stop_line. A pothole is only drawn: it is a whole block to walk and drive on."""
    for name in ROAD_ART:
        shutil.copyfile(os.path.join(ART, name + ".png"), os.path.join(ASSETS, "textures/block", name + ".png"))
    WRITE(os.path.join(ASSETS, "models/block/worn_asphalt.json"), {"parent": "minecraft:block/cube_all", "textures": {"all": tex("worn_asphalt")}})
    plain("worn_asphalt")
    for bid, surface, faces in (("asphalt_stop_line", "asphalt", False), ("worn_asphalt_stop_line", "worn_asphalt", False),
                                ("worn_asphalt_crack", "worn_asphalt", False), ("worn_asphalt_manhole", "worn_asphalt", False),
                                ("worn_asphalt_half_broken_line", "worn_asphalt", True), ("worn_asphalt_crosswalk", "worn_asphalt", True)):
        WRITE(os.path.join(ASSETS, "models/block", bid + ".json"), {"parent": "minecraft:block/cube_bottom_top",
              "textures": {"top": tex(bid), "bottom": tex(surface), "side": tex(surface)}})
        turned(bid, [("", bid)]) if faces else plain(bid)
    side = lambda f: {"texture": "#side", "cullface": f}
    lip = lambda f: {"texture": "#side", "uv": [0, 0, 16, 2], "cullface": f}
    top, hole = {"texture": "#top", "cullface": "up"}, {"texture": "#hole"}
    for bid, surface in (("asphalt_pothole", "asphalt"), ("worn_asphalt_pothole", "worn_asphalt")):
        WRITE(os.path.join(ASSETS, "models/block", bid + ".json"), {
            "parent": "minecraft:block/block",
            "textures": {"side": tex(surface), "top": tex(surface + "_worn"), "hole": tex("pothole"), "particle": tex(surface)},
            "elements": [
                {"from": [0, 0, 0], "to": [16, 14, 16], "faces": {"down": side("down"), "north": side("north"), "south": side("south"),
                                                                  "west": side("west"), "east": side("east"), "up": hole}},
                {"from": [0, 14, 0], "to": [16, 16, 4], "faces": {"up": top, "north": lip("north"), "west": lip("west"), "east": lip("east"), "south": hole}},
                {"from": [0, 14, 12], "to": [16, 16, 16], "faces": {"up": top, "south": lip("south"), "west": lip("west"), "east": lip("east"), "north": hole}},
                {"from": [0, 14, 4], "to": [4, 16, 12], "faces": {"up": top, "west": lip("west"), "east": hole}},
                {"from": [12, 14, 4], "to": [16, 16, 12], "faces": {"up": top, "east": lip("east"), "west": hole}}]})
        plain(bid)
    for name, parent in (("worn_asphalt_slab", "slab"), ("worn_asphalt_slab_top", "slab_top")):
        full = tex("worn_asphalt")
        WRITE(os.path.join(ASSETS, "models/block", name + ".json"),
              {"parent": "minecraft:block/" + parent, "textures": {"bottom": full, "top": full, "side": full}})
    WRITE(os.path.join(ASSETS, "blockstates/worn_asphalt_slab.json"), {"variants": {
        "type=bottom": {"model": tex("worn_asphalt_slab")}, "type=top": {"model": tex("worn_asphalt_slab_top")},
        "type=double": {"model": tex("worn_asphalt")}}})
    return {"asphalt_pothole": "Potholed Asphalt", "asphalt_stop_line": "Asphalt Stop Line", "worn_asphalt": "Worn Asphalt",
            "worn_asphalt_crack": "Cracked Worn Asphalt", "worn_asphalt_pothole": "Potholed Worn Asphalt",
            "worn_asphalt_half_broken_line": "Worn Asphalt Half Dashed Line", "worn_asphalt_crosswalk": "Worn Asphalt Crossing",
            "worn_asphalt_stop_line": "Worn Asphalt Stop Line", "worn_asphalt_manhole": "Worn Asphalt Manhole",
            "worn_asphalt_slab": "Worn Asphalt Slab"}


# ---- the signs -----------------------------------------------------------------------------------------------------------

def lit_faces(img, how):
    """A sign's picture in the dark plate's colours, and its shining part alone."""
    plate, shine = Image.new("RGBA", img.size, (0, 0, 0, 0)), Image.new("RGBA", img.size, (0, 0, 0, 0))
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if not a:
                continue
            if (r, g, b) not in how:
                raise SystemExit(f"roadside: a lit sign's picture has a colour LIT does not know: {(r, g, b)}")
            c, shines = how[(r, g, b)]
            plate.putpixel((x, y), (tuple(int(v * 0.6) for v in c) if shines else c) + (255,))
            if shines:
                shine.putpixel((x, y), c + (255,))
    return plate, shine


def signs():
    """A plate at the front of its cell, on the top of the post that carries on up into it (the kit's shapes)."""
    pole = tex("lamp_pole")
    model("roadsign_rod", {"pole": pole}, [box((7, 0, 7, 9, 16, 9), "#pole")])
    plain("roadsign_rod")
    for shape in sorted({s for _, _, s, _, _ in SIGNS}):
        shutil.copyfile(os.path.join(ART, f"sign_back_{shape}.png"), os.path.join(ASSETS, "textures/block", f"sign_back_{shape}.png"))
    for bid, _, shape, has_end, shines in SIGNS:
        for end in ([False, True] if has_end else [False]):
            name = bid + ("_end" if end else "")
            img = Image.open(os.path.join(ART, f"sign_{name}.png")).convert("RGBA")
            textures = {"back": tex(f"sign_back_{shape}"), "pole": pole}
            parts = [box((7, 0, 7, 9, 12, 9), "#pole"),
                     {"from": [0, 0, 6.5], "to": [16, 16, 7], "faces": {"north": {"texture": "#face", "uv": [0, 0, 16, 16]},
                                                                       "south": {"texture": "#back", "uv": [0, 0, 16, 16]}}}]
            if shines:
                img, shine = lit_faces(img, LIT["end" if end else shape])
                textures["lit"] = save(f"sign_{name}_lit", shine)
                parts.append(lit((0, 0, 6.5 - PROUD, 16, 16, 6.5 - PROUD)))
            model(name, dict({"face": save(f"sign_{name}", img)}, **textures), parts, layer="minecraft:cutout")
        turned(bid, [("end=false", bid), ("end=true", bid + "_end")] if has_end else [("", bid)])
    return dict({"roadsign_rod": "Road Sign Post"}, **{bid: name for bid, name, _, _, _ in SIGNS})


# ---- the charging post --------------------------------------------------------------------------------------------------

POST = "charging_post"


def charging_post():
    """Two halves, at the BACK of their cell so that two back to back on an island are one cabinet: a dark slab with a
    light down each front edge, a screen, and at its side the plug in its holster on a loop of cable."""
    dark, black = (52, 56, 68), (24, 26, 33)

    def case(x, y, r):
        return off(dark, (-16 if x in (0, 15) else 8 if y == 0 else 0) + r.randint(-2, 2))

    def screen(x, y, r):  # a bolt, and a battery's cells filling under it
        bolt = {(8, 1), (7, 2), (8, 2), (6, 3), (7, 3), (6, 4), (7, 4), (8, 4), (9, 4), (8, 5), (9, 5), (7, 6), (8, 6), (7, 7)}
        if (x, y) in bolt:
            return AMBER
        if 10 <= y <= 13 and 2 <= x <= 13:
            return (GREEN if x < 10 else (24, 66, 54)) if (x - 2) % 3 < 2 else (10, 18, 26)
        return (10, 18, 26)

    t = {"case": picture(POST + "_case", case), "black": picture(POST + "_black", lambda x, y, r: off(black, r.randint(-2, 3))),
         "screen": picture(POST + "_screen", screen), "lit": picture("strip_cyan", lambda x, y, r: CYAN),
         "cable": picture(POST + "_cable", lambda x, y, r: (52, 52, 60) if (x + y) % 4 == 0 else (30, 30, 36))}
    p = PROUD
    edge = lambda x0, x1, y0, y1, side: lit((x0, y0, 9 - p, x1, y1, 9.7), sides=("north", side))
    lower = [box((3, 0, 8, 13, 1.5, 16), "#black"), box((4, 1.5, 9, 12, 16, 16), "#case", up=None),
             edge(4 - p, 4.7, 1.5, 16, "west"), edge(11.3, 12 + p, 1.5, 16, "east"),
             box((12, 7, 10, 13.6, 12, 13.5), "#black"),                                      # the holster
             box((12.3, 9, 8.6, 13.3, 12.4, 10), "#case"), box((12.45, 12.4, 8.9, 13.15, 13.4, 9.6), "#black"),  # the plug
             box((12.5, 3.2, 9, 13.1, 9, 9.6), "#cable"), box((12.5, 2.6, 9, 13.1, 3.2, 13.6), "#cable"),       # down, back
             box((12.5, 3.2, 13, 13.1, 7, 13.6), "#cable")]                                    # and up into the holster
    upper = [box((4, 0, 9, 12, 13, 16), "#case", down=None), edge(4 - p, 4.7, 0, 13, "west"), edge(11.3, 12 + p, 0, 13, "east"),
             box((5.2, 3, 8.6, 10.8, 10, 9), "#black"), lit((5.7, 3.5, 8.6 - p, 10.3, 9.5, 8.6 - p), "#screen"),
             box((3.5, 13, 8.5, 12.5, 14.5, 16), "#black"),
             lit((3.5 - p, 13.4, 8.5 - p, 12.5 + p, 14, 15), sides=("north", "west", "east"))]
    model(POST + "_lower", t, lower)
    model(POST + "_upper", t, upper)
    lifted = json.loads(json.dumps(upper))
    for e in lifted:
        e["from"][1], e["to"][1] = e["from"][1] + 16, e["to"][1] + 16
    small = lambda scale, rotation, shift: {"rotation": rotation, "translation": shift, "scale": [scale] * 3}
    model(POST + "_inventory", t, lower + lifted, display={
        "gui": small(0.4, [30, 225, 0], [0, -3.5, 0]), "ground": small(0.2, [0, 0, 0], [0, 2, 0]),
        "fixed": small(0.3, [0, 0, 0], [0, -4, 0]), "thirdperson_righthand": small(0.25, [75, 45, 0], [0, 2.5, 0]),
        "firstperson_righthand": small(0.3, [0, 45, 0], [0, 0, 0]), "firstperson_lefthand": small(0.3, [0, 225, 0], [0, 0, 0])})
    turned(POST, [("half=lower", POST + "_lower"), ("half=upper", POST + "_upper")])
    return {POST: "Charging Post"}


# CityWorld's three gas stations, fitted out with it: where a pump stands (x, z, the way it faces; its lower half at y 1) and
# the cells cleared round it, as the City Kit's own fit-outs have them (its PUMP_SITES, checked there against CityWorld's).
_ROWS = (6, 7, 11, 12, 19, 20, 24, 25)
STATIONS = {
    "gas_stop": ("gas_stop", [(x, z, f) for z in _ROWS for x, f in ((7, "west"), (8, "east"))],
                 [(x, y, z) for z in _ROWS for x, ys in ((6, (1, 2, 3)), (9, (1, 2, 3)), (7, (3,)), (8, (3,))) for y in ys]),
    "polar_gas": ("polar_gas", [(1, 3, "east"), (1, 12, "east"), (7, 3, "west"), (7, 12, "east")],
                  [(x, 2, z) for x in (1, 7) for z in (2, 4, 11, 13)]),
    "g45station": ("G45station", [(6, 7, "west"), (7, 7, "east"), (6, 8, "west"), (7, 8, "east")],
                   [(5, 1, 7), (8, 1, 7), (5, 1, 8), (8, 1, 8)]),
}


def fit_outs(look):
    """The three files (gen_data.py writes them): in this look's worlds only, over any other mod's pumps (CityWorld 8.2's `looks`)."""
    out = {}
    for name, (schematic, posts, clear) in STATIONS.items():
        blocks = [{"pos": [x, y, z], "block": f"{MODID}:{POST}[facing={facing},half={half}]"}
                  for x, z, facing in posts for y, half in ((1, "lower"), (2, "upper"))]
        out["charging_" + name] = {"schematic": schematic, "looks": [look],
                                   "blocks": blocks + [{"pos": list(cell), "block": "minecraft:air"} for cell in clear]}
    return out


# ---- the parcel lockers, the cash machine ------------------------------------------------------------------------------

def parcel_lockers():
    """As wide and as high as its cell, as deep as the kit's letter boxes: the next one beside or over it carries the bank on.
    Doors of three sizes, each with a lamp (blue: empty; amber: something waits); one in four has the screen."""
    door, gap = (58, 62, 75), (20, 22, 28)
    # (x0, y0, x1, y1) of each door in the picture (y down), and its lamp's colour
    layouts = {"": [((0, 0, 8, 5), CYAN), ((8, 0, 16, 5), AMBER), ((0, 5, 16, 11), CYAN), ((0, 11, 8, 16), AMBER), ((8, 11, 16, 16), CYAN)],
               "_screen": [((0, 0, 8, 5), CYAN), ((8, 0, 16, 5), CYAN), ((0, 5, 5, 11), AMBER), ((11, 5, 16, 11), CYAN),
                           ((0, 11, 16, 16), CYAN)]}
    case = picture("parcel_lockers_case", lambda x, y, r: off(gap, (12 if x in (0, 15) or y in (0, 15) else 4) + r.randint(-2, 2)))
    glow = {CYAN: picture("strip_cyan", lambda x, y, r: CYAN), AMBER: picture("strip_amber", lambda x, y, r: AMBER)}

    def screen(x, y, r):  # a parcel, and lines of its label
        if 2 <= x <= 7 and 4 <= y <= 9:
            return (14, 40, 56) if x == 4 or y == 6 else MAGENTA
        if x >= 9 and y in (4, 6, 8) and x < 14 - (y == 8) * 2:
            return ICE
        return CYAN if y in (0, 15) else (14, 40, 56)

    for kind, doors in layouts.items():
        def front(x, y, r, doors=doors):
            for (x0, y0, x1, y1), _ in doors:
                if x0 <= x < x1 and y0 <= y < y1:
                    if x in (x0, x1 - 1) and x1 - x0 > 0 and (x == x1 - 1) or y == y1 - 1:
                        return gap
                    return off(door, (16 if y == y0 else 6 if x == x0 else 0) + r.randint(-2, 2))
            return gap

        t = {"case": case, "front": picture("parcel_lockers_front" + kind, front), "cyan": glow[CYAN], "amber": glow[AMBER]}
        parts = [box((0, 0, 10, 16, 16, 16), "#case", north="#front")]
        for (x0, y0, x1, y1), lamp in doors:  # (facing north, the picture's left is the block's east)
            x = 16 - (x1 - 2.6)
            parts.append(lit((x, 16 - y0 - 2.2, 10 - PROUD, x + 1.2, 16 - y0 - 1.4, 10 - PROUD), "#cyan" if lamp == CYAN else "#amber"))
        if kind:
            t["screen"] = picture("parcel_lockers_screen", screen)
            parts += [box((5.2, 5.2, 9.6, 10.8, 10.8, 10), "#case"), lit((5.6, 5.6, 9.6 - PROUD, 10.4, 10.4, 9.6 - PROUD), "#screen")]
        model("parcel_lockers" + kind, t, parts)
    turned("parcel_lockers", [("", [("parcel_lockers", 3), ("parcel_lockers_screen", 1)])])
    return {"parcel_lockers": "Parcel Lockers"}


def neon_atm():
    """The kit's cash machine (its box, its shelf of keys) in black, a tube of pink round its screen."""
    black = (32, 34, 43)

    def front(x, y, r):  # a card slot with its lamp, the drawer the notes come out of
        if y == 9 and 10 <= x <= 13:
            return (8, 8, 10)
        if y == 13 and 3 <= x <= 12:
            return (8, 8, 10)
        return off(black, (-12 if x in (0, 15) or y in (0, 15) else 0) + r.randint(-2, 2))

    def screen(x, y, r):  # lines of figures, the balance in green
        if y == 2 and 2 <= x <= 13:
            return ICE
        if y in (5, 7) and (2 <= x <= 7 or 10 <= x <= 13):
            return CYAN
        if y in (10, 11) and 4 <= x <= 13:
            return GREEN
        return (10, 22, 40)

    def keys(x, y, r):
        on = x % 4 in (1, 2) and y % 5 in (1, 2, 3) and 2 <= x <= 14
        return ((78, 232, 255) if (x // 4 + y // 5) % 3 else (255, 172, 74)) if on and y % 5 == 2 else (70, 76, 92) if on else (18, 20, 26)

    t = {"side": picture("neon_atm_side", lambda x, y, r: off(black, (-10 if x in (0, 15) else 0) + r.randint(-2, 2))),
         "front": picture("neon_atm_front", front), "screen": picture("neon_atm_screen", screen), "keys": picture("neon_atm_keys", keys),
         "tube": picture("strip_magenta", lambda x, y, r: MAGENTA), "cyan": picture("strip_cyan", lambda x, y, r: CYAN)}
    z, p = 5, PROUD
    tube = lambda *at: lit(at, "#tube", sides=("north", "up", "down", "west", "east"))
    model("neon_atm", t, [
        box((1, 0, z, 15, 16, 16), "#side", north="#front"), lit((3.6, 8.6, z - p, 12.4, 14.4, z - p), "#screen"),
        tube(3, 14.4, z - 0.5, 13, 15, z), tube(3, 8, z - 0.5, 13, 8.6, z),
        tube(3, 8.6, z - 0.5, 3.6, 14.4, z), tube(12.4, 8.6, z - 0.5, 13, 14.4, z),
        box((3, 5.5, 3, 13, 6.5, z), "#side", up="#keys"), lit((3, 5.8, 3 - p, 13, 6.2, 3 - p), "#cyan")])
    turned("neon_atm", [("", "neon_atm")])
    return {"neon_atm": "Neon Cash Machine"}


def words(lang):
    """What the cash machine's screen and its settings say (the kit's words)."""
    for key, text in {"": "Cash Machine", ".balance": "Balance: %s", ".no_bank": "No bank here.", ".paid": "Paid %s for an emerald.",
                      ".refused": "The bank said no.", ".too_poor": "Not enough money: an emerald costs %s.",
                      ".withdraw": "Buy an emerald for %s"}.items():
        lang[f"screen.{MODID}.atm{key}"] = text
    for key, text in {"atm": "Cash machine",
                      "atm.tooltip": "What a cash machine does. It needs SableCraft Standards, or an economy registered with it, to do anything.",
                      "atmWithdraw": "Withdraw",
                      "atmWithdraw.tooltip": "A cash machine sells an emerald for money from the player's balance. Off: it only shows the balance.",
                      "atmEmeraldPrice": "Emerald price", "atmEmeraldPrice.tooltip": "What one emerald costs at a cash machine."}.items():
        lang[f"{MODID}.configuration.{key}"] = text


def roadside(lang, write, assets, data):
    global WRITE, ASSETS
    WRITE, ASSETS = write, assets
    names = {**road(), **signs(), **charging_post(), **parcel_lockers(), **neon_atm()}
    for bid, name in names.items():
        hand = {POST: POST + "_inventory"}.get(bid, bid)
        write(os.path.join(assets, "items", bid + ".json"), {"model": {"type": "minecraft:model", "model": tex(hand)}})
        entry = {"type": "minecraft:item", "name": f"{MODID}:{bid}"}
        pool = {"rolls": 1, "entries": [entry], "conditions": [{"condition": "minecraft:survives_explosion"}]}
        if bid.endswith("_slab"):
            entry["functions"] = [{"function": "minecraft:set_count", "add": False, "count": 2, "conditions": [{
                "condition": "minecraft:block_state_property", "block": f"{MODID}:{bid}", "properties": {"type": "double"}}]}]
        if bid == POST:  # either half broken takes both: only the lower one drops it
            pool["conditions"].append({"condition": "minecraft:block_state_property", "block": f"{MODID}:{bid}", "properties": {"half": "lower"}})
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {"type": "minecraft:block", "pools": [pool]})
        lang[f"block.{MODID}.{bid}"] = name
    words(lang)
    return list(names)


def bring(kit):
    """The kit's pictures of what is shared, into art/roadside."""
    theirs = os.path.join(kit, "src/main/resources/assets/cityworld_citykit/textures/block")
    os.makedirs(ART, exist_ok=True)
    wanted = list(ROAD_ART) + [f"sign_back_{s}" for s in sorted({s for _, _, s, _, _ in SIGNS})]
    for bid, _, _, has_end, _ in SIGNS:
        wanted += [f"sign_{bid}"] + ([f"sign_{bid}_end"] if has_end else [])
    for name in wanted:
        shutil.copyfile(os.path.join(theirs, name + ".png"), os.path.join(ART, name + ".png"))
    print(f"roadside: {len(wanted)} pictures brought from {kit}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--bring":
        bring(sys.argv[2])
    else:
        sys.exit("usage: roadside.py --bring <a checkout of CityWorld: City Kit>  (gen_blocks.py makes the blocks)")
