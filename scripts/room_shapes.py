# BROUGHT from CityWorld: City Kit (scripts/kit_rooms.py) by scripts/rooms.py --bring: do not edit here.
"""Kitchens, bathrooms, shops and offices (2026-12-28): the pieces a room is fitted out with. Part of
scripts/gen_kit.py, which runs it: this file has the tables (the blocks, their Java statements, the pools they
join, what CityWorld's furniture map is told of each) and the functions that draw their pictures and write their
models and blockstates. Nothing here is run by itself.

Owner, 2026-12-28: "we need to flesh out kitchens and bathrooms next. a 2 block tall shower, sink and bath to use
in bathrooms ... Towel racks, bathroom cabinet to go over sink. Kitchns can get sinks, units lower and upper,
fridge/freezers (with inventories), washers, dryers, ovens (great if they work like a smaoker) - with optional
oven hoods - and a bit of clutter of on units"; of shops, "a cleaer checkout with the cash register(s) ot it - and
rows of shelves with goods ... rows of clothing on rails - goods on peg shelves"; of offices, "cubicals 'farms' ...
meeting rooms with long desk and chairs".

HOW A PIECE IS DRAWN. Every model faces north: its front (a cupboard's doors, a shower's way in, the side a
customer stands at) toward -z, and a piece that goes against a wall has its back at +z. That is the kit's rule
and CityWorld's own meaning of a piece's facing, so every entry in the furniture map is facingOffset 0. A picture
is drawn in the cell's own space: a face with no uv of its own shows the part of its picture that lies where the
face lies (the game's rule), so a door's picture is the door as whoever stands before it sees it.

No name, no mark, no maker's colours on anything: a tin is a band of colour, a box a blob on a ground.
"""
import itertools
import os

MODID = "cityworld_cyberpunk"
B_ = "com.sablednah.cityworldcyberpunk.block."
ROT = {"north": 0, "east": 90, "south": 180, "west": 270}
FACING = list(ROT)
SHAPES = ["straight", "inner_left", "inner_right", "outer_left", "outer_right"]
HALVES = ["lower", "upper"]
STYLES = ["0", "1", "2", "3"]
BOOL = ["false", "true"]

# ---- the tables, filled by block() below ------------------------------------------------------------------------
ROWS = []         # gen_kit's BLOCKS rows (make "own": each carries its Java statement)
ITEM_MODELS = {}  # what a block is in the hand, where that is not the model of its own name
POOLS = {}        # CityWorld's pools (data/cityworld/tags/block/<pool>.json) and what joins each
FURNITURE = {}    # CityWorld's furniture map: what is said of a piece beside facingOffset 0
STATES = {}       # a block's properties and their values, for check(): its blockstate file must cover them all
WRITERS = []      # the functions that write a family's pictures, models and blockstates
TAGS = {}         # other tags: {"<namespace>/tags/block/<path>": [ids]}, joined to the file if one is there already

LANG = {
    f"{MODID}.configuration.rooms": "Rooms",
    f"{MODID}.configuration.rooms.tooltip": "Kitchens, bathrooms, shops and offices: the pieces a room is fitted out with.",
    f"{MODID}.configuration.ovenFuelShare": "Oven fuel",
    f"{MODID}.configuration.ovenFuelShare.tooltip": "How long a piece of fuel lasts in an oven, as a share of its time in a furnace. A smoker's is a half.",
    f"{MODID}.configuration.styleByHand": "Change a look by hand",
    f"{MODID}.configuration.styleByHand.tooltip": "Using a shelf, a rail of clothes, a towel rail, a whiteboard or a desk's phone, mug or folders with an empty hand changes its look; a coffee machine's, with a sneak.",
    f"container.{MODID}.coffee_machine": "Coffee Machine",
}


def block(bid, name, java, states, pools=(), furniture=None, tool=None, loot_when=None, item=None):
    """One block: its id and name, its Java statement after add("<id>", (the maker and the properties), its
    properties ({name: [values]}), the pools it joins, what more the furniture map says of it."""
    row = dict(id=bid, name=name, make="own", java=f'add("{bid}", {java});')
    if tool:
        row["tool"] = tool
    if loot_when:
        row["loot_when"] = loot_when
    ROWS.append(row)
    STATES[bid] = states
    for pool in pools:
        POOLS.setdefault(pool, []).append(bid)
    if furniture:
        FURNITURE[bid] = furniture
    if item:
        ITEM_MODELS[bid] = item


def box_(b):
    return ", ".join(str(n) for n in b)


def piece(colour, sound, light=0):
    return f"p -> piece(p, MapColor.{colour}, SoundType.{sound}, {light})"


def clutter(b, colour="METAL", sound="METAL", light=0, cls="ClutterBlock", more=""):
    """The Java of a piece with one box (given facing north) of one of the classes that take a box."""
    return f"p -> new {B_}{cls}(p, {box_(b)}{more}),\n                {piece(colour, sound, light)}"


# two cells one over the other, the upper a half=upper of the same block: how CityWorld stands a tall piece
TALL = [{"props": {"half": "lower"}}, {"up": 1, "props": {"half": "upper"}}]
# a piece of one block whose model stands up into the cell above: that cell is held with a light block of level 0
# (CityWorld's own way, PALETTES.md: "holds a cell that a one-block model is drawn into")
HELD_ABOVE = [{}, {"up": 1, "block": "minecraft:light", "props": {"level": "0"}}]


# ---- drawing ----------------------------------------------------------------------------------------------------
# gen_kit hands itself over as `k` (its picture(), model2(), write(), shade(), mix(), block_texture()).

def el(b, tex=None, glow=False, rot=None, **faces):
    """An element: the box b = (x0, y0, z0, x1, y1, z1) with `tex` on every face, and by face name another
    picture ("#key"), a picture and its uv (("#key", (u0, v0, u1, v1))), or None for no face there. A face with
    no uv shows its picture where the face lies in the cell. `glow`: full-bright. `rot`: (axis, degrees, origin)."""
    out = {}
    for f in ("north", "south", "west", "east", "up", "down"):
        spec = faces.get(f, tex)
        if spec is None:
            continue
        out[f] = {"texture": spec} if isinstance(spec, str) else {"texture": spec[0], "uv": list(spec[1])}
    e = {"from": list(b[:3]), "to": list(b[3:]), "faces": out}
    if glow:
        e["light_emission"] = 15
        e["shade"] = False
    if rot:
        e["rotation"] = {"axis": rot[0], "angle": rot[1], "origin": list(rot[2])}
    return e


def whole(tex):
    """The whole of a picture on a face, whatever the face's size."""
    return (tex, (0, 0, 16, 16))


def fill(put, rnd, c, j=3, box=(0, 0, 16, 16)):
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            put(x, y, tuple(v + rnd.randint(-j, j) for v in c))


def rect(put, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(x, y, c)


def frame(put, x0, y0, x1, y1, c):
    for x in range(x0, x1):
        put(x, y0, c)
        put(x, y1 - 1, c)
    for y in range(y0, y1):
        put(x0, y, c)
        put(x1 - 1, y, c)


def dark(c, d):
    return tuple(max(0, min(255, v + d)) for v in c)


WHITE = (238, 238, 232)
PORCELAIN = (240, 240, 236)
STEEL = (172, 176, 182)
BLACK = (30, 31, 35)
GLASS = (188, 222, 232)


def flat(c, j=3, edge=0):
    """A plain surface: a little noise, and with `edge` its outermost pixels so much darker."""
    def draw(put, rnd):
        for y in range(16):
            for x in range(16):
                rim = edge if x in (0, 15) or y in (0, 15) else 0
                put(x, y, dark(c, rnd.randint(-j, j) - rim))
    return draw


def states_file(k, bid, model_of):
    """A blockstate file of variants, one for every state the block has (STATES): model_of(state) is the model's
    name; the facing turns it."""
    props = STATES[bid]
    variants = {}
    for combo in itertools.product(*props.values()):
        state = dict(zip(props, combo))
        names = model_of(state)  # (a list of names: the game deals one by where the block stands)
        looks = [{"model": f"{MODID}:block/{name}"} for name in ([names] if isinstance(names, str) else names)]
        if ROT.get(state.get("facing"), 0):
            for v in looks:
                v["y"] = ROT[state["facing"]]
        variants[",".join(f"{n}={state[n]}" for n in props)] = looks[0] if isinstance(names, str) else looks
    k.write(os.path.join(k.ASSETS, "blockstates", bid + ".json"), {"variants": variants})


def parts_file(k, bid, parts):
    """A blockstate file of parts: (when, model[, y]) each; a when of None is always. A list of names: the game deals one."""
    out = []
    for when, name, *turn in parts:
        looks = [dict({"model": f"{MODID}:block/{one}"}, **({"y": turn[0]} if turn and turn[0] else {}))
                 for one in ([name] if isinstance(name, str) else name)]
        out.append(dict({"when": when} if when else {}, apply=looks[0] if isinstance(name, str) else looks))
    k.write(os.path.join(k.ASSETS, "blockstates", bid + ".json"), {"multipart": out})


def over(b, tex=None, **faces):
    """A box that runs on past the top of its cell, as two: what is in the cell, and what stands over it. No picture
    is as long as the whole box; each part shows the picture as a cell of its own would (gen_kit.pictures_inside)."""
    x0, y0, z0, x1, y1, z1 = b
    return [el((x0, y0, z0, x1, 16, z1), tex, **dict(faces, up=None)), el((x0, 16, z0, x1, y1, z1), tex, **dict(faces, down=None))]


def face_uv(face, lo, hi):
    """The part of its picture a face shows when it names none (the game's FaceBakery.defaultFaceUV)."""
    return {"down": (lo[0], 16 - hi[2], hi[0], 16 - lo[2]), "up": (lo[0], lo[2], hi[0], hi[2]),
            "north": (16 - hi[0], 16 - hi[1], 16 - lo[0], 16 - lo[1]), "south": (lo[0], 16 - hi[1], hi[0], 16 - lo[1]),
            "west": (lo[2], 16 - hi[1], hi[2], 16 - lo[1]), "east": (16 - hi[2], 16 - hi[1], 16 - lo[2], 16 - lo[1])}[face]


def shrunk(elements, by):
    """The same boxes smaller, about the middle of the cell's floor, each face keeping the part of its picture it had."""
    out = []
    for e in elements:
        faces = {f: dict(v, uv=list(v.get("uv") or face_uv(f, e["from"], e["to"]))) for f, v in e["faces"].items()}
        place = lambda p: [8 + (p[0] - 8) * by, p[1] * by, 8 + (p[2] - 8) * by]
        m = dict(e, faces=faces, **{"from": place(e["from"]), "to": place(e["to"])})
        if "rotation" in e:
            m["rotation"] = dict(e["rotation"], origin=place(e["rotation"]["origin"]))
        out.append(m)
    return out


def tall_item(k, name, tex, lower, upper, layer=None, by=1.0):
    """A two-high piece in the hand: both halves as one model, shown small enough to be seen whole. `by`: drawn that
    much smaller, for a piece whose top is over 32 (the game loads no model that reaches higher)."""
    import json
    lifted = json.loads(json.dumps(upper))
    for element in lifted:
        for f, v in element["faces"].items():  # (its pictures as they are in its own cell, before it is lifted out of it)
            v.setdefault("uv", list(face_uv(f, element["from"], element["to"])))
        element["from"][1] += 16
        element["to"][1] += 16
        if "rotation" in element:
            element["rotation"]["origin"][1] += 16
    if by != 1.0:
        lower, lifted = shrunk(lower, by), shrunk(lifted, by)
    small = lambda scale, rotation, shift: {"rotation": rotation, "translation": shift, "scale": [scale] * 3}
    k.model2(name + "_inventory", tex, lower + lifted, layer=layer, display={
        "gui": small(0.37, [30, 225, 0], [0, -3.25, 0]), "ground": small(0.2, [0, 0, 0], [0, 2, 0]),
        "fixed": small(0.3, [0, 0, 0], [0, -4, 0]), "thirdperson_righthand": small(0.25, [75, 45, 0], [0, 2.5, 0]),
        "firstperson_righthand": small(0.3, [0, 45, 0], [0, 0, 0]), "firstperson_lefthand": small(0.3, [0, 225, 0], [0, 0, 0])})


# ==== 1. the bathroom ============================================================================================
# A shower that is walked into, a basin on a pedestal, a bath two blocks long, a towel rail, a mirrored cabinet for the
# wall over the basin. The kit's toilet is porcelain and chrome; so are these.
#
# HOW TALL ANYBODY IS (owner, 2026-12-28, at a shower whose rose was level with his eyes: "i forgot how tall steve is!!
# - might need a 2.5 or 3 block tall shower!!"): a player is 1.8 blocks, 28.8 pixels, eyes at 1.62, 25.9. The shower is
# TWO cells and is drawn two and a half blocks tall: its upper half's model stands eight pixels into the cell over it
# (a room is three blocks high), its rose's underside 36 pixels over the floor, its tap 18 to 21, at the chest.

block("shower", "Shower", f"{B_}ShowerBlock::new, {piece('NONE', 'GLASS')}",
      dict(facing=FACING, half=HALVES), pools=["furniture/shower"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="shower_inventory")
block("basin", "Basin", clutter((2.5, 0, 5, 13.5, 14, 16), "QUARTZ", "STONE"),
      dict(facing=FACING), pools=["furniture/basin"])
# (the bath is laid as a bed is: CityWorld's "parts": 2, type=bottom then type=head one cell along the facing)
block("bath", "Bath", f"{B_}BathBlock::new, {piece('QUARTZ', 'STONE')}",
      dict(facing=FACING, type=["bottom", "head"]), pools=["furniture/bath"], furniture={"parts": 2},
      loot_when={"type": "bottom"}, item="bath_inventory")
block("towel_rack", "Towel Rail", clutter((1.5, 3, 13, 14.5, 13, 16), "METAL", "METAL", cls="VariantBlock"),
      dict(facing=FACING, style=STYLES), pools=["furniture/towel_rack"], furniture={"vary": ["style"]},
      item="towel_rack_1")
block("bathroom_cabinet", "Bathroom Cabinet",
      clutter((2, 2, 11, 14, 14, 16), "QUARTZ", "WOOD", cls="CupboardBlock", more=", 1, 0"),
      dict(facing=FACING), pools=["furniture/bathroom_cabinet"])

TOWELS = [((240, 240, 236), (196, 200, 204)), ((84, 132, 190), (236, 238, 240)), ((134, 168, 130), (232, 234, 222)),
          ((214, 112, 96), (244, 236, 226))]


# The windows of a bathroom (owner, 2026-12-29, a shower forty floors up behind clear panes: "it might be high up - but
# probably need a bit of privacy for these bathrooms ... Might need a frosted glass - and glass pane"): CityWorld takes
# them from the two pools in place of the glass it had there. No line between one and the next.
_FROST = "p.mapColor(MapColor.SNOW).strength(0.3F).sound(SoundType.GLASS).noOcclusion()"
block("frosted_glass", "Frosted Glass", "TransparentBlock::new, p -> " + _FROST
      + "\n                .isValidSpawn((s, l, at, t) -> false).isRedstoneConductor((s, l, at) -> false)"
      + ".isSuffocating((s, l, at) -> false).isViewBlocking((s, l, at) -> false)", {}, pools=["fittings/frosted_glass"])
block("frosted_glass_pane", "Frosted Glass Pane", "IronBarsBlock::new, p -> " + _FROST, dict(north=BOOL, east=BOOL, south=BOOL, west=BOOL, waterlogged=BOOL),
      pools=["fittings/frosted_glass_pane"], item="frosted_glass_pane_item")
TAGS["c/tags/block/glass_blocks"] = ["frosted_glass"]
TAGS["c/tags/block/glass_panes"] = ["frosted_glass_pane"]


def frosted(k):
    def frost(put, rnd):  # milk white, all but opaque; a grain in it, no edge
        for y in range(16):
            for x in range(16):
                put(x, y, dark((226, 236, 240), rnd.randint(-5, 5)), 222 + rnd.randint(-8, 8))

    glass = k.picture("frosted_glass", frost)
    k.write(os.path.join(k.ASSETS, "models/block/frosted_glass.json"),
            {"parent": "minecraft:block/cube_all", "render_type": "minecraft:translucent", "textures": {"all": glass}})
    k.write(os.path.join(k.ASSETS, "blockstates/frosted_glass.json"), {"variants": {"": {"model": f"{MODID}:block/frosted_glass"}}})
    for part in ("post", "side", "side_alt", "noside", "noside_alt"):
        k.write(os.path.join(k.ASSETS, f"models/block/frosted_glass_pane_{part}.json"),
                {"parent": f"minecraft:block/template_glass_pane_{part}", "render_type": "minecraft:translucent",
                 "textures": {"pane": glass, "edge": glass}})
    k.write(os.path.join(k.ASSETS, "models/block/frosted_glass_pane_item.json"),
            {"parent": "minecraft:item/generated", "render_type": "minecraft:translucent", "textures": {"layer0": glass}})
    # (the game's own pane: its arms' models are turned so that a face's picture runs on over the joint)
    parts_file(k, "frosted_glass_pane", [(None, "frosted_glass_pane_post"), ({"north": "true"}, "frosted_glass_pane_side"),
               ({"east": "true"}, "frosted_glass_pane_side", 90), ({"south": "true"}, "frosted_glass_pane_side_alt"),
               ({"west": "true"}, "frosted_glass_pane_side_alt", 90), ({"north": "false"}, "frosted_glass_pane_noside"),
               ({"east": "false"}, "frosted_glass_pane_noside_alt"), ({"south": "false"}, "frosted_glass_pane_noside_alt", 90),
               ({"west": "false"}, "frosted_glass_pane_noside", 270)])


def bathroom(k):
    P = k.picture
    frosted(k)
    porcelain, chrome = k.block_texture("porcelain"), k.block_texture("chrome")

    def glass(put, rnd):  # a screen's glass: all but clear, a few streaks of light across it
        for y in range(16):
            for x in range(16):
                streak = (x + y) % 9 in (0, 1) and 2 < y < 14
                put(x, y, (236, 246, 250) if streak else GLASS, 120 if streak else 62)

    def tray(put, rnd):  # the tray from above: a rim, a fall to the drain in its middle
        for y in range(16):
            for x in range(16):
                d = max(abs(x - 7.5), abs(y - 7.5))
                put(x, y, dark(PORCELAIN, -int(14 - d * 1.6) if d < 7 else 0))
        rect(put, 7, 7, 9, 9, (150, 154, 160))
        put(7, 7, (96, 98, 104))
        put(8, 8, (96, 98, 104))

    def rose(put, rnd):  # the head from below: a plate of holes
        for y in range(16):
            for x in range(16):
                put(x, y, (66, 68, 74) if x % 2 == 0 and y % 2 == 0 else (188, 192, 198))

    def basin_top(put, rnd):  # the bowl from above: the rim, the hollow shaded toward its drain
        fill(put, rnd, PORCELAIN, 2)
        for y in range(6, 14):
            for x in range(4, 12):
                d = max(abs(x - 7.5), abs(y - 9.5) * 1.1)
                put(x, y, dark(PORCELAIN, -34 + int(d * 5)))
        rect(put, 7, 9, 9, 11, (120, 124, 130))

    def bath_inside(put, rnd):  # a bath's floor, shaded toward its sides
        for y in range(16):
            for x in range(16):
                put(x, y, dark(PORCELAIN, -10 - (10 if x in (3, 4, 11, 12) else 0) + rnd.randint(-1, 1)))

    def bath_side(put, rnd):  # the panel down a bath's side: white, a shadow under the rim, a plinth
        fill(put, rnd, PORCELAIN, 2)
        for x in range(16):
            put(x, 7, dark(PORCELAIN, -16))   # (row 7 is y 9: just under the rim)
            put(x, 8, dark(PORCELAIN, -30))
            put(x, 15, dark(PORCELAIN, -60))

    def towel(base, band):
        def draw(put, rnd):
            for y in range(16):
                for x in range(16):
                    c = band if y in (10, 11) else base
                    put(x, y, dark(c, (-10 if (x + y) % 2 else 0) + rnd.randint(-3, 3)))
        return draw

    def mirror(put, rnd):  # two mirrored doors: sky-pale glass, a streak of light, a seam down the middle
        for y in range(16):
            for x in range(16):
                c = k.mix((206, 222, 230), (168, 190, 204), y / 15.0)
                if (x - y) % 11 in (0, 1):
                    c = dark(c, 22)
                put(x, y, c)
        for y in range(2, 14):
            put(7, y, (120, 128, 136))
            put(8, y, (232, 236, 238))

    tex = {"porcelain": porcelain, "chrome": chrome, "glass": P("shower_glass", glass), "tray": P("shower_tray", tray),
           "rose": P("shower_rose", rose)}
    posts = [(0, 0), (15, 0), (0, 15), (15, 15)]
    lower = ([el((0, 0, 0, 16, 1, 16), "#porcelain", up="#tray")]
             + [el((x, 1, z, x + 1, 16, z + 1), "#chrome", up=None, down=None) for x, z in posts]
             + [el((x, 1, 1, x + 0.5, 16, 15), None, west="#glass", east="#glass") for x in (0.25, 15.25)])
    upper = ([e for x, z in posts for e in over((x, 0, z, x + 1, 23, z + 1), "#chrome", down=None)]
             + [e for x in (0.25, 15.25) for e in over((x, 0, 1, x + 0.5, 23, 15), None, west="#glass", east="#glass")]
             # a rail along the top of each screen and across the way in
             + [el((0, 23, 0, 1, 24, 16), "#chrome"), el((15, 23, 0, 16, 24, 16), "#chrome"),
                el((1, 23, 0, 15, 24, 1), "#chrome", west=None, east=None)]
             # the mixer on the wall behind and its tap; the riser from it, the arm, the rose over whoever stands there
             + [el((6.5, 2, 14.25, 9.5, 5, 16), "#chrome"), el((7.5, 3, 13.25, 8.5, 4, 14.25), "#chrome")]
             + over((7.5, 5, 15, 8.5, 22, 15.75), "#chrome", down=None)
             + [el((7.5, 21, 8.5, 8.5, 22, 15), "#chrome", south=None),
                el((5.5, 20, 6, 10.5, 21, 11), "#chrome", down=whole("#rose"))])
    k.model2("shower_lower", tex, lower, layer="minecraft:translucent")
    k.model2("shower_upper", tex, upper, layer="minecraft:translucent")
    tall_item(k, "shower", tex, lower, upper, layer="minecraft:translucent", by=0.75)
    states_file(k, "shower", lambda s: "shower_" + s["half"])

    # the basin: a pedestal, the bowl (its top a picture), a tap at the back
    k.model2("basin", {"porcelain": porcelain, "top": P("basin_top", basin_top), "chrome": chrome},
             [el((6.5, 0, 9.5, 9.5, 9, 13.5), "#porcelain"), el((5.5, 9, 8, 10.5, 10, 15), "#porcelain"),
              el((2.5, 10, 5, 13.5, 14, 16), "#porcelain", up="#top"),
              el((7.5, 14, 14, 8.5, 16, 15), "#chrome"), el((7.5, 15.25, 11.5, 8.5, 16, 14), "#chrome"),
              el((5.5, 14, 14.25, 6.25, 14.75, 15), "#chrome"), el((9.75, 14, 14.25, 10.5, 14.75, 15), "#chrome")])
    states_file(k, "basin", lambda s: "basin")

    # the bath, drawn with its head to the north: the bottom half has the taps on its south end, the head half
    # the tub's north end. A floor, two long walls, an end wall; the rim's top at 9.
    tex = {"porcelain": P("bath_porcelain", flat(PORCELAIN, 2)), "inside": P("bath_inside", bath_inside),
           "side": P("bath_side", bath_side), "chrome": chrome}
    tub = [el((1, 0, 0, 15, 3, 16), "#side", up="#inside", down="#porcelain", north=None, south=None),
           el((1, 3, 0, 2.5, 9, 16), "#porcelain", west="#side", north=None, south=None),
           el((13.5, 3, 0, 15, 9, 16), "#porcelain", east="#side", north=None, south=None)]
    # (an end wall's sides are the tub's own: two pictures on one plane would flicker)
    bottom = tub + [el((1, 0, 14.5, 15, 9, 16), "#porcelain", south="#side", west=None, east=None, down=None),
                    el((5.5, 9, 14.75, 6.5, 11, 15.75), "#chrome"), el((9.5, 9, 14.75, 10.5, 11, 15.75), "#chrome"),
                    el((7.5, 9, 13, 8.5, 10.5, 15.75), "#chrome")]
    head = tub + [el((1, 0, 0, 15, 9, 1.5), "#porcelain", north="#side", west=None, east=None, down=None)]
    k.model2("bath_bottom", tex, bottom)
    k.model2("bath_head", tex, head)
    # in the hand: both halves, the head half set a cell to the north, small
    import json
    far = json.loads(json.dumps(head))
    for element in far:
        element["from"][2] -= 16
        element["to"][2] -= 16
    small = lambda scale, rotation, shift: {"rotation": rotation, "translation": shift, "scale": [scale] * 3}
    k.model2("bath_inventory", tex, bottom + far, display={
        "gui": small(0.42, [30, 135, 0], [2.5, 0.5, 0]), "ground": small(0.2, [0, 0, 0], [0, 2, 0]),
        "fixed": small(0.3, [0, 90, 0], [0, 0, 0]), "thirdperson_righthand": small(0.25, [75, 45, 0], [0, 2.5, 0]),
        "firstperson_righthand": small(0.3, [0, 45, 0], [0, 2, 0]), "firstperson_lefthand": small(0.3, [0, 225, 0], [0, 2, 0])})
    states_file(k, "bath", lambda s: "bath_" + s["type"])

    # the towel rail: a bar on two brackets off the wall behind, a towel folded over it
    for i, (base, band) in enumerate(TOWELS):
        k.model2(f"towel_rack_{i}", {"chrome": chrome, "towel": P(f"towel_{i}", towel(base, band))},
                 [el((1.5, 11.5, 13.75, 14.5, 12.25, 14.5), "#chrome"),
                  el((1.5, 11.5, 14.5, 2.25, 12.25, 16), "#chrome"), el((13.75, 11.5, 14.5, 14.5, 12.25, 16), "#chrome"),
                  el((3, 3, 13.25, 13, 12.5, 13.75), "#towel"), el((3, 12.25, 13.25, 13, 12.75, 15), "#towel"),
                  el((3, 6, 14.5, 13, 12.5, 15), "#towel")])
    states_file(k, "towel_rack", lambda s: "towel_rack_" + s["style"])

    # the cabinet: a shallow white box on the wall behind, its front two mirrored doors
    k.model2("bathroom_cabinet", {"case": P("cabinet_white", flat(WHITE, 2, 14)), "mirror": P("cabinet_mirror", mirror)},
             [el((2, 2, 11.5, 14, 14, 16), "#case"),
              el((2.25, 2.25, 11, 13.75, 13.75, 11.5), "#case", north=("#mirror", (0, 0, 16, 16)))])
    states_file(k, "bathroom_cabinet", lambda s: "bathroom_cabinet")


WRITERS.append(bathroom)


# ==== 2. the kitchen =============================================================================================
# A run under one worktop: units, a sink unit, a washer, a dryer, an oven that cooks; over it wall units and an
# oven hood; at its end a fridge-freezer two blocks high; and on it a toaster, a kettle, a blender, jars. On the
# wall a spice rack and a rack of knives.
#
# The run's numbers, facing north: the doors' plane is z 2, the worktop's front edge z 1, the plinth's z 3; the
# worktop is y 14.5 to 16, its top a whole block's top, so what is stood on a unit stands on it. Every piece of a
# run keeps to them, so a run reads as one worktop on one line of fronts.
# The units, the sink units and the wall units come in three finishes whose ids differ only by a first word, so
# CityWorld can find a unit's sink and its wall unit by name: "" (white), "oak_", "dark_".
FINISHES = [("", "White", (238, 238, 232), (150, 156, 164)), ("oak_", "Oak", (176, 138, 88), (70, 62, 54)),
            ("dark_", "Dark", (62, 64, 72), (196, 200, 206))]
UNIT = f"p -> new {B_}KitchenUnitBlock(p, %d),\n                " + "%s"
for _prefix, _word, _, _ in FINISHES:
    _name = "" if not _prefix else _word + " "
    block(_prefix + "kitchen_unit", _name + "Kitchen Unit", UNIT % (0, piece("QUARTZ" if not _prefix else "WOOD", "WOOD")),
          dict(facing=FACING, shape=SHAPES), pools=["furniture/counter"], furniture={"reconnect": True},
          tool="axe")
for _prefix, _word, _, _ in FINISHES:
    _name = "" if not _prefix else _word + " "
    block(_prefix + "kitchen_sink", _name + "Kitchen Sink", UNIT % (0, piece("QUARTZ" if not _prefix else "WOOD", "WOOD")),
          dict(facing=FACING, shape=SHAPES), pools=["furniture/sink"], furniture={"reconnect": True}, tool="axe")
for _prefix, _word, _, _ in FINISHES:
    _name = "" if not _prefix else _word + " "
    block(_prefix + "wall_unit", _name + "Wall Unit",
          clutter((0, 6, 9, 16, 16, 16), "QUARTZ" if not _prefix else "WOOD", "WOOD", cls="CupboardBlock", more=", 1, 0"),
          dict(facing=FACING), pools=["furniture/wall_unit"], tool="axe")
block("fridge_freezer", "Fridge-Freezer", f"p -> new {B_}FridgeBlock(p, 0, 2, 16, 16),\n                {piece('METAL', 'METAL')}",
      dict(facing=FACING, half=HALVES), pools=["furniture/fridge"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="fridge_freezer_inventory")
block("washer", "Washing Machine", UNIT % (1, piece("QUARTZ", "METAL")),
      dict(facing=FACING, shape=SHAPES), pools=["furniture/washer"], furniture={"reconnect": True})
block("dryer", "Tumble Dryer", UNIT % (1, piece("QUARTZ", "METAL")),
      dict(facing=FACING, shape=SHAPES), pools=["furniture/dryer"], furniture={"reconnect": True})
OVEN_LIGHT = 9  # an oven that is cooking glows through its door: less than a furnace's 13
block("oven", "Oven",
      f"{B_}OvenBlock::new,\n                {piece('METAL', 'METAL')}.lightLevel(s -> s.getValue("
      f"net.minecraft.world.level.block.state.properties.BlockStateProperties.LIT) ? {OVEN_LIGHT} : 0)",
      dict(facing=FACING, lit=BOOL), pools=["furniture/stove"])
block("oven_hood", "Oven Hood", clutter((0, 5, 4, 16, 16, 16)), dict(facing=FACING), pools=["furniture/oven_hood"])
block("toaster", "Toaster", clutter((4, 0, 5.5, 11.5, 6.75, 10.5)), dict(facing=FACING), pools=["furniture/toaster"])
block("kettle", "Kettle", clutter((4.5, 0, 5, 12, 8.25, 11)), dict(facing=FACING), pools=["furniture/kettle"])
block("blender", "Blender", clutter((5.5, 0, 5.5, 11, 11.5, 10.5)), dict(facing=FACING), pools=["furniture/blender"])
block("jars", "Kitchen Jars", clutter((2, 0, 4.5, 14, 9, 11.5), "TERRACOTTA_WHITE", "GLASS", cls="VariantBlock"),
      dict(facing=FACING, style=STYLES), pools=["furniture/jar"], furniture={"vary": ["style"]}, item="jars_0")
block("spice_rack", "Spice Rack", clutter((2, 3, 13.5, 14, 13.5, 16), "WOOD", "WOOD"), dict(facing=FACING),
      pools=["furniture/spice_rack"], tool="axe")
block("knife_rack", "Knife Rack", clutter((2, 4, 14.5, 14, 14, 16)), dict(facing=FACING), pools=["furniture/knife_rack"])

WORKTOP = (124, 126, 132)


def mirror_x(elements):
    """The same boxes in a mirror, east for west: the right-hand corner from the left-hand one."""
    out = []
    for e in elements:
        faces = dict(e["faces"])
        faces["west"], faces["east"] = e["faces"].get("east"), e["faces"].get("west")
        m = dict(e, faces={f: v for f, v in faces.items() if v is not None})
        m["from"] = [16 - e["to"][0], e["from"][1], e["from"][2]]
        m["to"] = [16 - e["from"][0], e["to"][1], e["to"][2]]
        out.append(m)
    return out


def cell(tex, i):
    """One of the sixteen 4 by 4 pictures of a sheet, on a face of any size."""
    cx, cy = (i % 4) * 4, (i // 4) * 4
    return (tex, (cx, cy, cx + 4, cy + 4))


def cells(tex, i, top=None):
    """A small box's six faces from one cell of a sheet (and its top from another)."""
    out = {f: cell(tex, i) for f in ("north", "south", "west", "east", "up", "down")}
    if top is not None:
        out["up"] = cell(tex, top)
    return out


def sheet(colours, draw):
    """A picture of sixteen small pictures, 4 by 4 pixels each: draw(put, x0, y0, colour, rnd) paints one."""
    def paint(put, rnd):
        for i, c in enumerate(colours):
            draw(put, (i % 4) * 4, (i // 4) * 4, c, rnd)
    return paint


def swatch(put, x0, y0, c, rnd):  # a plain colour, lit along its top and left, shaded along its foot
    for y in range(4):
        for x in range(4):
            put(x0 + x, y0 + y, dark(c, 14 if y == 0 else -16 if y == 3 else 6 if x == 0 else 0))


SWATCHES = [(196, 60, 52), (232, 180, 60), (74, 150, 92), (70, 118, 190), (238, 236, 228), (40, 42, 48), (178, 140, 96),
            (150, 80, 150), (226, 120, 60), (120, 196, 200), (174, 178, 186), (110, 78, 52), (232, 130, 160),
            (150, 170, 80), (94, 98, 110), (246, 222, 150)]
RED, YELLOW, GREEN, BLUE, CREAM, CHARCOAL, CORK, PURPLE, ORANGE, AQUA, METAL, BROWN, PINK, OLIVE, SLATE, STRAW = range(16)


def kitchen(k):
    P = k.picture
    chrome, black = k.block_texture("chrome"), k.block_texture("black_gloss")

    def worktop(put, rnd):  # a speckled stone, the same to every edge so a run is one top
        fill(put, rnd, WORKTOP, 4)
        for _ in range(26):
            put(rnd.randrange(16), rnd.randrange(16), dark(WORKTOP, rnd.choice((30, 44, -34))))

    def steel(put, rnd):  # brushed: fine streaks along it
        for y in range(16):
            line = rnd.randint(-6, 6)
            for x in range(16):
                put(x, y, dark(STEEL, line + rnd.randint(-2, 2)))

    def doors(base, pull, grain):
        """A unit's front as whoever stands before it sees it: two doors under the worktop's shadow."""
        def draw(put, rnd):
            for y in range(16):
                for x in range(16):
                    g = (rnd.randint(-9, 5) if (x * 7 + y // 5) % 3 == 0 else 0) if grain else 0
                    put(x, y, dark(base, g + rnd.randint(-2, 2)))
            for x in range(16):
                put(x, 1, dark(base, -40))   # under the worktop
                put(x, 2, dark(base, -14))
            for y in range(2, 14):           # each door's edge, and the gap between the two
                put(0, y, dark(base, -22))
                put(15, y, dark(base, -22))
                put(7, y, dark(base, -30))
                put(8, y, dark(base, -30))
            for x in range(16):
                put(x, 13, dark(base, -26))
            for x in (5, 10):                # a pull on each door, by the gap, high up
                for y in (4, 5, 6):
                    put(x, y, pull)
        return draw

    def wall_doors(base, pull, grain):
        """A wall unit's front: two doors from its top (the cell's top) down to y 6, the pulls low down."""
        def draw(put, rnd):
            doors(base, pull, grain)(put, rnd)
            fill(put, rnd, base, 2, (0, 0, 16, 4))
            for x in range(16):
                put(x, 0, dark(base, -22))
                put(x, 9, dark(base, -30))
            for y in range(0, 10):
                for x in (0, 7, 8, 15):
                    put(x, y, dark(base, -26))
            for x in (5, 10):
                for y in (4, 5, 6):
                    put(x, y, dark(base, 0))
                for y in (6, 7, 8):
                    put(x, y, pull)
        return draw

    def sink_floor(put, rnd):  # the bowl: steel, darker toward its waste
        for y in range(16):
            for x in range(16):
                d = max(abs(x - 7.5), abs(y - 8.5))
                put(x, y, dark(STEEL, -30 + int(d * 4) + rnd.randint(-2, 2)))
        rect(put, 7, 8, 9, 10, (70, 72, 78))

    def machine(door):
        """A washer's or a dryer's front: a strip of controls, the door under it."""
        def draw(put, rnd):
            fill(put, rnd, WHITE, 2)
            for x in range(16):
                put(x, 1, dark(WHITE, -40))
                put(x, 4, dark(WHITE, -26))
                put(x, 15, (120, 122, 128))
            rect(put, 2, 2, 6, 4, (44, 50, 60))       # a little display
            put(3, 3, (120, 220, 160))
            for x in (9, 11):                         # two buttons and a dial
                put(x, 3, (150, 154, 162))
            rect(put, 13, 2, 15, 4, (90, 94, 104))
            for y in range(5, 15):
                for x in range(2, 14):
                    d = ((x - 7.5) ** 2 + (y - 9.5) ** 2) ** 0.5
                    if door == "washer":
                        if d < 3.2:                   # the glass, a curl of light in it
                            put(x, y, (58, 78, 104) if (x + y) % 5 else (120, 150, 180))
                        elif d < 4.6:
                            put(x, y, (176, 180, 188))
                    else:
                        if d < 2.3:
                            put(x, y, (52, 56, 66))
                        elif d < 4.6:
                            put(x, y, dark(WHITE, -18 if d > 3.9 else -6))
            if door == "dryer":
                for x in range(4, 12, 2):             # the vent under the door
                    put(x, 14, (120, 122, 130))
        return draw

    def oven_front(put, rnd):
        steel(put, rnd)
        for x in range(16):
            put(x, 1, dark(STEEL, -50))
            put(x, 4, dark(STEEL, -40))
            put(x, 15, (70, 72, 78))
        for x in (2, 5, 10, 13):                      # four knobs
            put(x, 2, BLACK)
            put(x, 3, BLACK)
        rect(put, 7, 2, 9, 4, (40, 60, 50))           # the clock
        frame(put, 1, 5, 15, 15, dark(STEEL, -34))
        rect(put, 3, 8, 13, 13, (22, 24, 28))         # the door's glass, a shelf seen through it
        for x in range(3, 13):
            put(x, 10, (44, 46, 52))

    def oven_glow(put, rnd):  # the same glass with the oven lit
        for y in range(16):
            for x in range(16):
                put(x, y, k.mix((255, 196, 90), (214, 92, 30), abs(y - 9) / 7.0))
        for x in range(16):
            put(x, 6, (120, 60, 24))
            put(x, 11, (120, 60, 24))

    def hob(put, rnd):  # black glass, four rings
        fill(put, rnd, (22, 23, 27), 2)
        for cx, cy, r in ((4.5, 5, 2.6), (11.5, 5, 2), (4.5, 12, 2), (11.5, 12, 2.6)):
            for y in range(16):
                for x in range(16):
                    d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                    if abs(d - r) < 0.55:
                        put(x, y, (96, 98, 106))
        for x in range(5, 11):
            put(x, 1, (60, 62, 70))               # the touch controls, toward the cook

    def fridge(half):
        def draw(put, rnd):
            steel(put, rnd)
            if half == "lower":
                for x in range(16):
                    put(x, 4, dark(STEEL, -60))       # the gap between the fridge door and the freezer's
                    put(x, 5, dark(STEEL, 16))
                    put(x, 15, (60, 62, 68))
            else:
                for x in range(16):
                    put(x, 2, dark(STEEL, -40))       # (rows 0 and 1 are above its top)
                rect(put, 3, 5, 7, 8, (36, 44, 56))   # a small display in the door
                put(4, 6, (120, 200, 230))
            for y in range(16):
                put(0, y, dark(STEEL, -30))
                put(15, y, dark(STEEL, -30))
        return draw

    def hood_front(put, rnd):
        steel(put, rnd)
        for x in range(16):
            put(x, 8, dark(STEEL, 20))   # (row 8 is y 8: the canopy's top edge)
            put(x, 10, dark(STEEL, -40))
        for x in (11, 12, 13):
            put(x, 9, (40, 42, 50))
        put(3, 9, (120, 220, 140))

    def hood_under(put, rnd):  # the filter's mesh, a lamp at each side
        for y in range(16):
            for x in range(16):
                put(x, y, (120, 124, 132) if (x + y) % 2 else (84, 88, 96))
        for x0 in (1, 12):
            rect(put, x0, 6, x0 + 3, 9, (255, 244, 200))

    def toaster_top(put, rnd):
        steel(put, rnd)
        rect(put, 5, 6, 11, 8, (40, 36, 34))
        rect(put, 5, 9, 11, 10, (40, 36, 34))

    def toast(put, rnd):
        fill(put, rnd, (206, 160, 96), 6)
        frame(put, 0, 0, 16, 16, (146, 96, 50))

    def jug(put, rnd):  # a blender's jug: clear above, what is in it below, marks up one side
        for y in range(16):
            for x in range(16):
                put(x, y, (214, 230, 236) if y < 7 else dark((226, 112, 138), rnd.randint(-6, 6)))
        for y in (2, 4, 8, 10, 12):
            put(13, y, (120, 140, 150))
        for x in range(16):
            put(x, 7, (244, 170, 186))

    def jar(put, x0, y0, c, rnd):  # a glass jar: a lit edge, air at its top, what it holds
        for y in range(4):
            for x in range(4):
                glass = (214, 230, 236)
                put(x0 + x, y0 + y, glass if y == 0 else k.mix(c, glass, 0.55 if x == 0 else 0.1))

    def blade(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (214, 218, 224) if x % 4 else (170, 174, 182))

    def wood(c):
        def draw(put, rnd):
            for y in range(16):
                line = rnd.randint(-8, 6)
                for x in range(16):
                    put(x, y, dark(c, line + rnd.randint(-2, 2)))
        return draw

    top, plinth = P("worktop", worktop), P("unit_plinth", flat((44, 46, 52), 2))
    steel_ = P("room_steel", steel)
    sink_ = P("sink_bowl", sink_floor)
    swatches = P("room_swatches", sheet(SWATCHES, swatch))
    jars_ = P("room_jars", sheet(SWATCHES, jar))

    def run(front, side, shape=""):
        """The boxes of a lower unit: plinth, carcass, worktop, in one of its shapes ("" straight,
        "_inner_left", "_outer_left"; the right hands are these in a mirror)."""
        door = (front, (0, 1.5, 16, 14))  # (the whole front on a face of any width, where a corner makes it narrower)
        if shape == "_inner_left":   # walls behind it and on its east: all but a notch at its north-west is unit
            return [el((0, 0, 3, 16, 2, 16), "#plinth"), el((3, 0, 0, 16, 2, 3), "#plinth"),
                    el((0, 2, 2, 16, 14.5, 16), side), el((2, 2, 0, 16, 14.5, 2), side),
                    el((0, 14.5, 1, 16, 16, 16), "#top"), el((1, 14.5, 0, 16, 16, 1), "#top")]
        if shape == "_outer_left":   # the end of a run that turns back round its east: doors north and east
            return [el((0, 0, 3, 13, 2, 16), "#plinth"),
                    el((0, 2, 2, 14, 14.5, 16), side, north=door, east=door),
                    el((0, 14.5, 1, 15, 16, 16), "#top")]
        return [el((0, 0, 3, 16, 2, 16), "#plinth"), el((0, 2, 2, 16, 14.5, 16), side, north=front),
                el((0, 14.5, 1, 16, 16, 16), "#top")]

    def shaped(bid, parts_of):
        """A run piece's models and states: its five shapes, or one model for all of them."""
        for shape in ("", "_inner_left", "_outer_left"):
            elements, tex = parts_of(shape)
            k.model2(bid + shape, tex, elements)
            if shape:
                k.model2(bid + shape.replace("left", "right"), tex, mirror_x(elements))
        states_file(k, bid, lambda s: bid + ("" if s["shape"] == "straight" else "_" + s["shape"]))

    def plain(bid):
        states_file(k, bid, lambda s: bid)

    for prefix, _, base, pull in FINISHES:
        grain = prefix == "oak_"
        front = P(f"unit_front_{prefix or 'white_'}"[:-1], doors(base, pull, grain))
        side = P(f"unit_side_{prefix or 'white_'}"[:-1], wood(base) if grain else flat(base, 2))
        wall = P(f"wall_unit_front_{prefix or 'white_'}"[:-1], wall_doors(base, pull, grain))
        tex = {"front": front, "side": side, "top": top, "plinth": plinth, "steel": steel_, "bowl": sink_, "chrome": chrome}
        unit_tex = {n: tex[n] for n in ("front", "side", "top", "plinth")}
        shaped(prefix + "kitchen_unit", lambda shape: (run("#front", "#side", shape), unit_tex))
        # the sink unit: the carcass and the worktop each in a ring round the bowl, the bowl a steel floor and
        # four thin walls up to the worktop's top, a mixer tap behind it (it stands above the block: 3 pixels)
        hole = (3, 5, 13, 12)  # x0, z0, x1, z1
        x0, z0, x1, z1 = hole
        ring = lambda y0, y1, tex_, **f: [el((0, y0, 2 if y0 < 14.5 else 1, 16, y1, z0), tex_, **f),
                                           el((0, y0, z1, 16, y1, 16), tex_), el((0, y0, z0, x0, y1, z1), tex_),
                                           el((x1, y0, z0, 16, y1, z1), tex_)]
        sink = ([el((0, 0, 3, 16, 2, 16), "#plinth"), el((0, 2, 2, 16, 11, 16), "#side", north="#front")]
                + ring(11, 14.5, "#side", north="#front") + ring(14.5, 16, "#top")
                + [el((x0, 11, z0, x1, 11.5, z1), "#steel", up="#bowl"),
                   el((x0, 11.5, z0, x1, 16, z0 + 0.5), "#steel"), el((x0, 11.5, z1 - 0.5, x1, 16, z1), "#steel"),
                   el((x0, 11.5, z0, x0 + 0.5, 16, z1), "#steel"), el((x1 - 0.5, 11.5, z0, x1, 16, z1), "#steel"),
                   el((7.5, 16, 13, 8.5, 19, 14), "#chrome"), el((7.5, 18.25, 9.5, 8.5, 19, 13), "#chrome"),
                   el((9.5, 16, 13, 10.25, 17, 13.75), "#chrome")])
        k.model2(prefix + "kitchen_sink", tex, sink)
        plain(prefix + "kitchen_sink")
        # the wall unit: a cupboard 7 deep on the wall behind, the top ten pixels of its cell
        k.model2(prefix + "wall_unit", {"front": wall, "side": side, "chrome": chrome},
                 [el((0, 6, 9, 16, 16, 16), "#side", north="#front")])
        plain(prefix + "wall_unit")

    # the washer and the dryer: a white machine under the same worktop, its door a plate standing a little proud
    for bid in ("washer", "dryer"):
        face = P(bid + "_front", machine(bid))
        k.model2(bid, {"front": face, "side": P("machine_white", flat(WHITE, 2, 10)), "top": top},
                 [el((0, 0, 2, 16, 14.5, 16), "#side", north="#front"), el((0, 14.5, 1, 16, 16, 16), "#top"),
                  el((3, 1.5, 1.5, 13, 11.5, 2), "#side", north="#front")])
        plain(bid)

    # the oven: a steel cooker to the worktop's line, a black glass hob its top, a rail across its door; lit, the
    # door's glass glows
    oven_tex = {"front": P("oven_front", oven_front), "side": steel_, "hob": P("oven_hob", hob), "chrome": chrome,
                "glow": P("oven_glow", oven_glow)}
    oven = [el((0, 0, 2, 16, 14.5, 16), "#side", north="#front"), el((0, 14.5, 1, 16, 16, 16), "#side", up="#hob"),
            el((2, 11.25, 1, 14, 12, 1.5), "#chrome"), el((2, 11.25, 1.5, 2.75, 12, 2), "#chrome"),
            el((13.25, 11.25, 1.5, 14, 12, 2), "#chrome")]
    k.model2("oven", oven_tex, oven)
    k.model2("oven_lit", oven_tex, oven + [el((3, 3, 1.9, 13, 8, 2), None, glow=True, north="#glow")])
    states_file(k, "oven", lambda s: "oven_lit" if s["lit"] == "true" else "oven")

    # the hood: a canopy over the hob, a chimney up the wall behind it; its underside the filter and two lamps
    k.model2("oven_hood", {"steel": steel_, "front": P("hood_front", hood_front), "under": P("hood_under", hood_under)},
             [el((0, 5, 4, 16, 8, 16), "#steel", north="#front", down="#under"),
              el((1, 8, 6, 15, 9, 16), "#steel"), el((5, 9, 10, 11, 16, 16), "#steel")])
    plain("oven_hood")

    # the fridge-freezer: one steel cabinet two cells high (30 pixels), the freezer's door the lower three
    # quarters of the lower cell, a long pull on each door
    ftex = {"side": steel_, "lower": P("fridge_front_lower", fridge("lower")), "upper": P("fridge_front_upper", fridge("upper")),
            "chrome": chrome}
    lower = [el((0, 0, 2, 16, 16, 16), "#side", north="#lower"),
             el((12.5, 5, 1.25, 13.25, 10.5, 2), "#chrome"), el((12.5, 13, 1.25, 13.25, 16, 2), "#chrome")]
    upper = [el((0, 0, 2, 16, 14, 16), "#side", north="#upper"), el((12.5, 0, 1.25, 13.25, 7, 2), "#chrome")]
    k.model2("fridge_freezer_lower", ftex, lower)
    k.model2("fridge_freezer_upper", ftex, upper)
    tall_item(k, "fridge_freezer", ftex, lower, upper)
    states_file(k, "fridge_freezer", lambda s: "fridge_freezer_" + s["half"])

    # ---- what stands on a worktop: each at the middle of its cell
    k.model2("toaster", {"steel": steel_, "top": P("toaster_top", toaster_top), "toast": P("toast", toast), "black": black},
             [el((4.5, 0.75, 5.5, 11.5, 5.5, 10.5), "#steel", up="#top"), el((4.75, 0, 5.75, 11.25, 0.75, 10.25), "#black"),
              el((5.5, 4, 6.25, 10.5, 6.75, 7.25), "#toast"), el((5.5, 4, 8.75, 10.5, 6.75, 9.75), "#toast"),
              el((4, 2.5, 7.5, 4.5, 3.5, 8.5), "#black")])
    plain("toaster")
    k.model2("kettle", {"steel": steel_, "black": black},
             [el((5, 0, 5, 11, 0.75, 11), "#black"), el((5.5, 0.75, 5.5, 10.5, 7, 10.5), "#steel"),
              el((6.5, 7, 6.5, 9.5, 7.5, 9.5), "#steel"), el((7.5, 7.5, 7.5, 8.5, 8.25, 8.5), "#black"),
              el((4.5, 5, 7.25, 5.5, 6.75, 8.75), "#steel"),                       # the spout, to its west
              el((10.5, 5.5, 7.5, 12, 6.5, 8.5), "#black"), el((11.25, 2, 7.5, 12, 5.5, 8.5), "#black"),
              el((10.5, 2, 7.5, 11.25, 2.75, 8.5), "#black")])
    plain("kettle")
    k.model2("blender", {"black": black, "jug": P("blender_jug", jug), "chrome": chrome},
             [el((5.5, 0, 5.5, 10.5, 3.5, 10.5), "#black"), el((7.5, 1.25, 5.25, 8.5, 2.25, 5.5), "#chrome"),
              el((6, 3.5, 6, 10, 10.5, 10), whole("#jug"), up=("#jug", (0, 0, 16, 6)), down=None),
              el((5.75, 10.5, 5.75, 10.25, 11.25, 10.25), "#black"), el((7.5, 11.25, 7.5, 8.5, 11.5, 8.5), "#black"),
              el((10, 5, 7.5, 11, 9.5, 8.5), whole("#jug"))])
    plain("blender")

    def pot(x, z, wide, high, look, lid, deep=None):
        """A jar: its glass (a cell of the jars' sheet) and its lid (a cell of the plain colours)."""
        deep = deep or wide
        return [el((x, 0, z, x + wide, high, z + deep), None, **cells("#jars", look)),
                el((x - 0.25, high, z - 0.25, x + wide + 0.25, high + 1, z + deep + 0.25), None, **cells("#plain", lid))]

    def tin(x, z, wide, high, look, lid):
        return [el((x, 0, z, x + wide, high, z + wide), None, **cells("#plain", look)),
                el((x + 0.25, high, z + 0.25, x + wide - 0.25, high + 0.75, z + wide - 0.25), None, **cells("#plain", lid)),
                el((x + wide / 2 - 0.5, high + 0.75, z + wide / 2 - 0.5, x + wide / 2 + 0.5, high + 1.25, z + wide / 2 + 0.5),
                   None, **cells("#plain", CHARCOAL))]

    looks = [
        # 0: three storage jars, tall to short: pasta, rice, coffee
        pot(2.5, 6, 3.5, 7.5, STRAW, CORK) + pot(6.75, 6.5, 3, 6, CREAM, CORK) + pot(10.5, 6.5, 3, 4.5, BROWN, CORK),
        # 1: a spice set: two rows of small jars on a wooden tray
        [el((2.5, 0, 5, 13.5, 0.75, 11), None, **cells("#plain", BROWN))]
        + [e for i, (look, lid) in enumerate(((RED, CHARCOAL), (YELLOW, CHARCOAL), (GREEN, CHARCOAL), (ORANGE, CHARCOAL),
                                              (BROWN, CHARCOAL), (OLIVE, CHARCOAL), (CREAM, CHARCOAL), (PURPLE, CHARCOAL)))
           for e in [dict(b, **{"from": [b["from"][0], b["from"][1] + 0.75, b["from"][2]],
                                "to": [b["to"][0], b["to"][1] + 0.75, b["to"][2]]})
                     for b in pot(3.25 + (i % 4) * 2.6, 5.75 + (i // 4) * 2.75, 1.75, 2.75, look, lid)]],
        # 2: a crock of spoons and a jar beside it
        [el((3, 0, 6, 7.5, 5, 10.5), None, **cells("#plain", CREAM)), el((3.5, 5, 6.5, 7, 5.25, 10), None, **cells("#plain", CHARCOAL)),
         el((4, 5, 7.5, 4.75, 9, 8.25), None, **cells("#plain", CORK)), el((5.5, 5, 8, 6.25, 8.25, 8.75), None, **cells("#plain", CORK)),
         el((5, 5, 9, 5.75, 7.5, 9.75), None, **cells("#plain", METAL)), el((3.75, 8.5, 7.25, 5, 10, 8.5), None, **cells("#plain", CORK))]
        + pot(9, 6.5, 3.5, 5.5, ORANGE, METAL),
        # 3: three enamel tins
        tin(2.5, 6.25, 3.5, 6.5, RED, CREAM) + tin(6.5, 6.5, 3, 5.25, CREAM, RED) + tin(10, 6.75, 2.75, 4, AQUA, CREAM),
    ]
    for i, elements in enumerate(looks):
        k.model2(f"jars_{i}", {"jars": jars_, "plain": swatches}, elements)
    states_file(k, "jars", lambda s: "jars_" + s["style"])

    # ---- on the wall over a worktop: each at the back of its cell (z 16 is the wall)
    shelf_wood = P("rack_wood", wood((150, 112, 70)))
    rack = [el((2, 3, 13.5, 2.75, 13.5, 16), "#wood"), el((13.25, 3, 13.5, 14, 13.5, 16), "#wood"),
            el((2.75, 4, 13.5, 13.25, 4.75, 16), "#wood"), el((2.75, 9, 13.5, 13.25, 9.75, 16), "#wood"),
            el((2.75, 5.5, 13.5, 13.25, 6, 13.75), "#wood"), el((2.75, 10.5, 13.5, 13.25, 11, 13.75), "#wood")]
    order = (RED, YELLOW, GREEN, ORANGE, BROWN, CREAM, OLIVE, PURPLE)
    for row, y in enumerate((4.75, 9.75)):
        for i in range(4):
            x = 3.25 + i * 2.5
            look = order[(row * 4 + i) % len(order)]
            rack += [el((x, y, 13.9, x + 2, y + 2.5, 15.6), None, **cells("#jars", look)),
                     el((x, y + 2.5, 13.9, x + 2, y + 3.25, 15.6), None, **cells("#plain", CHARCOAL))]
    k.model2("spice_rack", {"wood": shelf_wood, "jars": jars_, "plain": swatches}, rack)
    plain("spice_rack")
    knives = [el((2, 9.5, 15.25, 14, 11.5, 16), "#black")]
    for i, (long, wide) in enumerate(((5, 1.75), (4.5, 1.25), (3.5, 1.25), (3, 1), (5.25, 2))):
        x = 2.75 + i * 2.3
        knives += [el((x, 11 - long, 14.9, x + wide, 11.25, 15.25), "#blade"),
                   el((x + wide / 2 - 0.5, 11.25, 14.6, x + wide / 2 + 0.5, 14, 15.25), None, **cells("#plain", CHARCOAL if i % 2 else BROWN))]
    k.model2("knife_rack", {"black": black, "blade": P("knife_blade", blade), "plain": swatches}, knives)
    plain("knife_rack")


WRITERS.append(kitchen)


# ==== 3. the shop ================================================================================================
# What makes whoever walks in think "shop" (owner: "a cleaer checkout with the cash register(s) ot it - and rows of
# shelves with goods ... rows of clothing on rails - goods on peg shelves - and more gneral boex on shelving"): a
# checkout with its till, aisle shelves stocked on both sides, peg walls, rails of clothes, a chiller, baskets.
#
# THE ROWS. A shelf, a peg wall and a rail join the next of their kind along their length (block/RunBlock): the
# body's cut is the same at both edges of the cell, and an end that joins nothing shows its end panel, its frame or
# its post. A shelf and a peg wall fill the height of their cell with their shelves evenly spaced, so a second one
# stood on the first carries on up. What they are stocked with is their `style`, dealt by place.
RUNS = dict(facing=FACING, style=STYLES, left=BOOL, right=BOOL)
VARY_JOIN = {"vary": ["style"], "reconnect": True}


def run_row(b, two_sided, colour="METAL", sound="METAL"):
    return clutter(b, colour, sound, cls="RunBlock", more=", " + ("true" if two_sided else "false"))


block("checkout", "Checkout", clutter((0, 0, 1, 16, 15, 15), "QUARTZ", "METAL", cls="CheckoutBlock"),
      dict(facing=FACING, left=BOOL, right=BOOL), pools=["furniture/checkout"], furniture={"reconnect": True},
      item="checkout_single")
block("till", "Till", clutter((4, 0, 4, 13, 8.5, 12)), dict(facing=FACING), pools=["shop/till"])
block("goods_shelf", "Goods Shelf", run_row((0, 0, 1, 16, 16, 15), True), RUNS,
      pools=["furniture/goods_shelf", "shop/wares", "shop/greengrocer/wares", "shop/newsagent/wares", "shop/apothecary/wares"],
      furniture=VARY_JOIN, item="goods_shelf_inventory")
block("peg_shelf", "Peg Shelf", run_row((0, 0, 12, 16, 16, 16), False), RUNS,
      pools=["furniture/peg_shelf", "shop/newsagent/wares"], furniture=VARY_JOIN, item="peg_shelf_inventory")
block("tool_peg_shelf", "Peg Shelf of Tools", run_row((0, 0, 12, 16, 16, 16), False), RUNS,
      pools=["furniture/peg_shelf", "shop/toolsmith/wares", "shop/builders_merchant/wares"], furniture=VARY_JOIN,
      item="tool_peg_shelf_inventory")
# (the rails of clothes stand two blocks high, their bar over a player's eyes: at one block "you have to bend down to
# pick off them", owner, 2026-12-29)
block("clothes_rail", "Clothes Rail", clutter((0, 3, 16, 13, 27.25), "WOOL", "METAL", cls="TallRunBlock", more=", true"),
      dict(RUNS, half=HALVES), pools=["furniture/clothes_rail", "shop/draper/wares"], furniture=dict(VARY_JOIN, layout=TALL),
      loot_when={"half": "lower"}, item="clothes_rail_inventory")
block("round_clothes_rail", "Round Clothes Rail", clutter((0.5, 0.5, 15.5, 15.5, 27.5), "WOOL", "METAL", cls="TallVariantBlock"),
      dict(facing=FACING, style=STYLES, half=HALVES), pools=["furniture/clothes_rail", "shop/draper/wares"],
      furniture={"vary": ["style"], "layout": TALL}, loot_when={"half": "lower"}, item="round_clothes_rail_inventory")
CHILLER_LIGHT = 7  # the lit cabinet: a glow on the floor before it, not a lamp
block("fridge_cabinet", "Chiller Cabinet", f"p -> new {B_}FridgeBlock(p, 0, 2, 16, 16),\n                {piece('QUARTZ', 'METAL', CHILLER_LIGHT)}",
      dict(facing=FACING, half=HALVES), pools=["furniture/chiller", "shop/butcher/wares", "shop/fishmonger/wares"],
      furniture={"layout": TALL}, loot_when={"half": "lower"}, item="fridge_cabinet_inventory")
block("shop_basket_stack", "Stack of Baskets", clutter((2, 0, 4, 14, 11.5, 12), "COLOR_RED", "WOOD"), dict(facing=FACING))


def turned(elements):
    """The same boxes seen from behind: turned half about the middle of the cell."""
    out = []
    swap = {"north": "south", "south": "north", "west": "east", "east": "west", "up": "up", "down": "down"}
    for e in elements:
        m = dict(e, faces={swap[f]: v for f, v in e["faces"].items()})
        m["from"] = [16 - e["to"][0], e["from"][1], 16 - e["to"][2]]
        m["to"] = [16 - e["from"][0], e["to"][1], 16 - e["from"][2]]
        if "rotation" in e:
            r = dict(e["rotation"])
            r["origin"] = [16 - r["origin"][0], r["origin"][1], 16 - r["origin"][2]]
            if r["axis"] != "y":
                r["angle"] = -r["angle"]
            m["rotation"] = r
        out.append(m)
    return out


def lifted(elements, dx=0, dy=0, dz=0):
    return [dict(e, **{"from": [e["from"][0] + dx, e["from"][1] + dy, e["from"][2] + dz],
                       "to": [e["to"][0] + dx, e["to"][1] + dy, e["to"][2] + dz]}) for e in elements]


def round_about(b, k):
    """The box b, given pointing north from the middle of the cell, at the k-th of sixteen points of the compass."""
    q = int((k + 1) // 4)               # the nearest quarter turn...
    x0, y0, z0, x1, y1, z1 = b
    for _ in range(q % 4):
        x0, z0, x1, z1 = 16 - z1, x0, 16 - z0, x1
    return (x0, y0, z0, x1, y1, z1), ("y", -(k * 22.5 - q * 90), (8, 8, 8))  # ...and what is left, clockwise


def upright(tex, i):
    """One of the eight pictures, 4 wide and 8 high, of a sheet of tall goods, on a face of any size."""
    cx, cy = (i % 4) * 4, (i // 4) * 8
    return (tex, (cx, cy, cx + 4, cy + 8))


def packed(b, tex, i, top=None, down=False):
    """A box of goods: its upright picture on its four sides, a plain colour on top."""
    sides = {f: upright(tex, i) for f in ("north", "south", "west", "east")}
    return el(b, None, up=cell("#plain", CREAM if top is None else top), down=cell("#plain", CHARCOAL) if down else None, **sides)


def row_states(k, bid):
    """A row piece's blockstate file: its body by its look, an end piece where it joins nothing."""
    parts = []
    for facing, y in ROT.items():
        parts += [({"facing": facing, "style": s}, f"{bid}_{s}", y) for s in STYLES]
        parts += [({"facing": facing, side: "false"}, f"{bid}_{side}", y) for side in ("left", "right")]
    parts_file(k, bid, parts)


def halves(elements):
    """A piece drawn whole, up to 32 high, as its two cells: {"lower": ..., "upper": ...}. A box that runs through the
    top of the lower cell is cut there, its pictures with it, and has no face at the cut."""
    low, high = [], []
    down16 = lambda e: dict(e, **{"from": [e["from"][0], e["from"][1] - 16, e["from"][2]], "to": [e["to"][0], e["to"][1] - 16, e["to"][2]]},
                            **({"rotation": dict(e["rotation"], origin=[e["rotation"]["origin"][0], e["rotation"]["origin"][1] - 16,
                                                                       e["rotation"]["origin"][2]])} if "rotation" in e else {}))
    for e in elements:
        foot, top = e["from"][1], e["to"][1]
        if top <= 16:
            low.append(e)
        elif foot >= 16:
            high.append(down16(e))
        else:
            at = (top - 16) / (top - foot)
            under, over_ = {}, {}
            for f, v in e["faces"].items():
                if f == "up":
                    over_[f] = v
                elif f == "down":
                    under[f] = v
                elif "uv" in v:
                    u0, v0, u1, v1 = v["uv"]
                    cut = round(v0 + (v1 - v0) * at, 3)
                    over_[f], under[f] = dict(v, uv=[u0, v0, u1, cut]), dict(v, uv=[u0, cut, u1, v1])
                else:
                    over_[f], under[f] = v, v
            low.append(dict(e, faces=under, to=[e["to"][0], 16, e["to"][2]]))
            high.append(down16(dict(e, faces=over_, **{"from": [e["from"][0], 16, e["from"][2]]})))
    return {"lower": low, "upper": high}


def tall_row_piece(k, bid, tex, bodies, left):
    """A row piece (row_piece) two blocks high, its boxes drawn whole: a model of each for each half."""
    right = mirror_x(left)
    ends = {"left": halves(left), "right": halves(right)}
    parts = []
    for half in HALVES:
        for i, body in enumerate(bodies):
            k.model2(f"{bid}_{half}_{i}", tex, halves(body)[half])
        for side in ends:
            k.model2(f"{bid}_{half}_{side}", tex, ends[side][half])
        for facing, y in ROT.items():
            parts += [({"facing": facing, "half": half, "style": s}, f"{bid}_{half}_{s}", y) for s in STYLES]
            parts += [({"facing": facing, "half": half, side: "false"}, f"{bid}_{half}_{side}", y) for side in ends]
    parts_file(k, bid, parts)
    shown = halves(bodies[0] + left + right)
    tall_item(k, bid, tex, shown["lower"], shown["upper"])


def row_piece(k, bid, tex, bodies, left, display=None):
    """A row piece's models: a body for each look, the end that shows on its left (x 16: the left hand of whoever
    looks at its front) and the same in a mirror, and the whole thing with both ends for the hand."""
    for i, body in enumerate(bodies):
        k.model2(f"{bid}_{i}", tex, body)
    right = mirror_x(left)
    k.model2(bid + "_left", tex, left)
    k.model2(bid + "_right", tex, right)
    k.model2(bid + "_inventory", tex, bodies[0] + left + right, display=display)
    row_states(k, bid)


CLOTHS = [(236, 234, 226), (186, 52, 52), (62, 98, 156), (92, 124, 168), (52, 54, 62), (186, 148, 104), (38, 50, 84),
          (124, 40, 56), (60, 96, 70), (214, 168, 62), (226, 150, 168), (158, 134, 188), (150, 192, 214), (224, 208, 176),
          (112, 116, 74), (30, 30, 34)]
(IVORY, SCARLET, BLUE_, DENIM, GREY, CAMEL, NAVY, WINE, FOREST, MUSTARD, ROSE, LILAC, SKY, SAND, KHAKI, JET) = range(16)


# (a shelf of goods: what stands on it, by its picture on the sheets "#tins", "#cartons" and "#bottles")
def tins(y, order, z=2.25, deep=4.75):
    return [packed((0.9 + i * 2.9, y, z, 3.4 + i * 2.9, y + 5, z + deep), "#tins", c, METAL) for i, c in enumerate(order)]


def cartons(y, order, z=2.25, deep=4.5):
    return [packed((0.9 + i * 3.6, y, z, 4.1 + i * 3.6, y + (5.25, 4.5)[c % 2], z + deep), "#cartons", c, (RED, BLUE, YELLOW, GREEN, PURPLE, ORANGE, SLATE, PINK)[c])
            for i, c in enumerate(order)]


def bottles(y, order, z=2.4, deep=2.1):
    out = []
    for i, c in enumerate(order):
        x = 0.95 + i * 3
        out += [packed((x, y, z, x + 2.1, y + 3.75, z + deep), "#bottles", c, CHARCOAL),
                el((x + 0.65, y + 3.75, z + deep / 2 - 0.4, x + 1.45, y + 5.25, z + deep / 2 + 0.4), None, **cells("#plain", (CREAM, RED, GREEN, YELLOW)[c % 4]))]
    return out


def packs(y, order, z=2.25):  # bottles by the six in a wrap
    return [packed((0.9 + i * 4.9, y, z, 5.3 + i * 4.9, y + 4, z + 4.75), "#bottles", c, (BROWN, RED, GREEN, YELLOW, AQUA, PURPLE, CREAM, BLUE)[c])
            for i, c in enumerate(order)]


def shop(k):
    P = k.picture
    chrome, black = k.block_texture("chrome"), k.block_texture("black_gloss")
    plain = P("room_swatches", sheet(SWATCHES, swatch))
    shelf_white, plinth = (220, 222, 222), P("unit_plinth", flat((44, 46, 52), 2))

    def edge(put, rnd):  # a shelf's front edge: white, a price ticket every few pixels, whichever row shows
        for y in range(16):
            for x in range(16):
                ticket = x % 5 in (1, 2)
                put(x, y, (250, 230, 130) if ticket else dark(shelf_white, -14))

    def holes(put, rnd):  # a board of peg holes
        for y in range(16):
            for x in range(16):
                put(x, y, (150, 146, 136) if x % 4 == 1 and y % 4 == 1 else dark((224, 220, 210), rnd.randint(-2, 2)))

    def eight(colours, draw):
        def paint(put, rnd):
            for i, c in enumerate(colours):
                draw(put, (i % 4) * 4, (i // 4) * 8, c, rnd)
        return paint

    def two_tins(put, x0, y0, c, rnd):  # two tins one on the other: a bright rim, a label with a pale patch
        for y in range(8):
            for x in range(4):
                r = y % 4
                v = (206, 210, 216) if r == 0 else (140, 144, 152) if r == 3 else c
                if r == 2 and x in (1, 2):
                    v = k.mix(c, (255, 255, 255), 0.55)
                put(x0 + x, y0 + y, dark(v, -14 if x == 3 else 10 if x == 0 else 0))

    def carton(put, x0, y0, c, rnd):  # a packet: a pale head, a round patch, a dark foot
        for y in range(8):
            for x in range(4):
                v = c
                if y == 1:
                    v = k.mix(c, (255, 255, 255), 0.75)
                elif y in (3, 4, 5) and x in (1, 2):
                    v = k.mix((255, 226, 130), c, 0.15) if y != 4 else (250, 244, 226)
                elif y == 7:
                    v = dark(c, -34)
                put(x0 + x, y0 + y, dark(v, 8 if x == 0 else -6 if x == 3 else 0))

    def bottle(put, x0, y0, c, rnd):  # what is in it, a paper label round its middle
        for y in range(8):
            for x in range(4):
                v = c if y < 2 or y > 5 else (240, 236, 222) if y != 3 else k.mix(c, (240, 236, 222), 0.4)
                put(x0 + x, y0 + y, dark(v, 26 if x == 0 and (y < 2 or y > 5) else -12 if x == 3 else 0))

    def crust(put, rnd):  # bread: golden, slashed across
        for y in range(16):
            for x in range(16):
                put(x, y, dark((204, 148, 80), (22 if (x + y // 2) % 5 == 0 else 0) + rnd.randint(-8, 8) - (24 if y > 11 else 0)))

    def wicker(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, dark((168, 122, 70), 18 if (x // 2 + y) % 2 else -14))

    def card(put, x0, y0, c, rnd):  # a card on a peg: its coloured head, the thing in its bubble
        for y in range(4):
            for x in range(4):
                put(x0 + x, y0 + y, c if y == 0 else k.mix(c, (246, 246, 240), 0.62))
        for x in (1, 2):
            put(x0 + x, y0 + 1, dark(c, -30 if x == 1 else 10))
            put(x0 + x, y0 + 2, dark(c, -44))

    def snack(put, x0, y0, c, rnd):  # a shiny bag: crimped top and foot, a pale oval
        for y in range(4):
            for x in range(4):
                put(x0 + x, y0 + y, dark(c, 40) if y == 0 else dark(c, -30) if y == 3 else k.mix(c, (255, 246, 210), 0.75) if x in (1, 2) else c)

    def cloth(put, x0, y0, c, rnd):  # folds down it
        for y in range(4):
            for x in range(4):
                put(x0 + x, y0 + y, dark(c, (12, 0, -16, 4)[x] + rnd.randint(-3, 3)))

    TINS = [(196, 60, 52), (232, 180, 60), (74, 150, 92), (70, 118, 190), (214, 110, 60), (120, 60, 120), (236, 232, 220), (60, 150, 160)]
    CARTONS = [(222, 74, 60), (70, 130, 200), (240, 190, 70), (110, 170, 90), (150, 96, 160), (236, 140, 70), (60, 80, 120), (220, 130, 150)]
    BOTTLES = [(96, 60, 30), (190, 60, 44), (70, 130, 60), (232, 170, 50), (206, 230, 238), (120, 40, 60), (246, 246, 240), (60, 96, 150)]
    goods = {"tins": P("goods_tins", eight(TINS, two_tins)), "cartons": P("goods_cartons", eight(CARTONS, carton)),
             "bottles": P("goods_bottles", eight(BOTTLES, bottle)), "crust": P("goods_crust", crust),
             "wicker": P("goods_wicker", wicker), "plain": plain}

    # ---- the aisle shelf: a middle panel, two shelves a side (y 3 and y 10 their tops), stocked on both sides
    frame_tex = {"white": P("shelf_white", flat(shelf_white, 2)), "edge": P("shelf_edge", edge), "plinth": plinth,
                 "holes": P("peg_board", holes)}

    def loaves(y):
        return [el((0.9, y, 2, 15.1, y + 1.75, 7.25), "#wicker")] + [
            el((1.4 + i * 4.6, y + 1.75, 2.5, 5.2 + i * 4.6, y + 4, 7), "#crust") for i in range(3)]

    def sliced(y, order):
        out = []
        for i, c in enumerate(order):
            x = 1 + i * 4.8
            out += [el((x, y, 2.4, x + 4, y + 4, 7), None, **cells("#plain", c)), el((x + 0.5, y + 4, 2.9, x + 3.5, y + 4.6, 6.5), "#crust")]
        return out

    # (nothing of the body has a face at the edge of the cell: the next shelf or the end panel is there)
    open_ = dict(west=None, east=None)
    body = [el((0, 0, 2.5, 16, 2, 13.5), "#plinth", down=None, **open_), el((0, 2, 1, 16, 3, 15), "#white", north="#edge", south="#edge", **open_),
            el((0, 9, 1.5, 16, 10, 14.5), "#white", north="#edge", south="#edge", **open_), el((0, 3, 7.5, 16, 9, 8.5), "#holes", **open_),
            el((0, 10, 7.5, 16, 15.94, 8.5), "#holes", **open_)]  # (a hair under the end panels' top edge, or the two fight for it)
    stocks = [(tins(10, (0, 0, 1, 1, 2)) + tins(3, (3, 3, 4, 5, 5)), tins(10, (7, 7, 0, 6, 6)) + cartons(3, (1, 1, 6, 6))),
              (cartons(10, (0, 0, 2, 5)) + cartons(3, (1, 3, 3, 4)), cartons(10, (6, 7, 7, 1)) + tins(3, (1, 4, 4, 2, 2))),
              (bottles(10, (0, 1, 1, 2, 3)) + packs(3, (4, 7, 1)), bottles(10, (5, 5, 4, 7, 0)) + packs(3, (6, 3, 2))),
              (loaves(10) + sliced(3, (RED, CREAM, BLUE)), sliced(10, (YELLOW, GREEN, CREAM)) + loaves(3))]
    ends = [el((15.25, 0, 0.9, 16, 16, 15.1), "#white")]
    row_piece(k, "goods_shelf", dict(frame_tex, **goods), [body + front + turned(back) for front, back in stocks], ends)

    # ---- the peg wall: a board on the wall behind, three rows of cards on pegs; the tools' two rows of tools
    ptex = {"holes": frame_tex["holes"], "white": frame_tex["white"], "chrome": chrome, "plain": plain,
            "toys": P("peg_toys", sheet([(230, 70, 60), (250, 200, 60), (70, 140, 220), (90, 180, 100), (230, 120, 50), (170, 90, 180), (60, 190, 190), (240, 130, 170)] * 2, card)),
            "gadgets": P("peg_gadgets", sheet([(40, 44, 52), (60, 120, 200), (120, 126, 138), (230, 230, 232), (30, 90, 110), (200, 60, 60), (90, 96, 110), (70, 70, 80)] * 2, card)),
            "seeds": P("peg_seeds", sheet([(110, 160, 80), (216, 150, 70), (150, 190, 110), (200, 90, 110), (90, 130, 70), (236, 200, 110), (140, 110, 170), (120, 170, 150)] * 2, card)),
            "snacks": P("peg_snacks", sheet([(210, 50, 44), (240, 180, 40), (50, 130, 80), (60, 100, 190), (230, 120, 40), (140, 60, 140), (40, 160, 170), (200, 80, 120)] * 2, snack))}
    board = [el((0, 0, 15, 16, 16, 16), "#holes")]

    def pegged(sheet_, columns, wide, start):
        out, step = [], (15.2 - wide - 0.8) / (columns - 1)
        for row, y in enumerate((1, 6, 11)):
            for i in range(columns):
                x = 0.8 + i * step
                look = (start + row * 3 + i // 2) % 8  # (a product hangs two pegs wide)
                b = el((x, y, 12.5 + (i + row) % 2 * 0.6, x + wide, y + 3.8, 14.75), None, **cells(sheet_, look, None))
                b["faces"].pop("south")
                mid = x + wide / 2
                peg = el((mid - 0.25, y + 3.9, 12, mid + 0.25, y + 4.3, 15), "#chrome", south=None)
                out += [b, peg]
        return out

    def hung(thing, x, y):
        """A tool on its peg, its head up: x its middle, y its foot."""
        c = lambda i: cells("#plain", i)
        peg = [el((x - 0.25, y + 6.1, 13, x + 0.25, y + 6.5, 15), "#chrome", south=None)]
        if thing == "hammer":
            return peg + [el((x - 0.35, y, 13.9, x + 0.35, y + 5, 14.6), None, **c(CORK)), el((x - 1.3, y + 4.6, 13.6, x + 1, y + 5.9, 14.9), None, **c(SLATE))]
        if thing == "driver":
            return peg + [el((x - 0.55, y + 3.4, 13.7, x + 0.55, y + 5.9, 14.8), None, **c(RED if int(x) % 2 else YELLOW)), el((x - 0.2, y + 0.4, 14.1, x + 0.2, y + 3.4, 14.5), "#chrome")]
        if thing == "spanner":
            return peg + [el((x - 0.4, y + 1, 14.2, x + 0.4, y + 5, 14.7), "#chrome"), el((x - 0.9, y + 4.8, 14.1, x + 0.9, y + 6, 14.8), "#chrome"),
                          el((x - 0.8, y, 14.1, x + 0.8, y + 1.1, 14.8), "#chrome")]
        if thing == "pliers":
            return peg + [el((x - 0.9, y, 13.9, x - 0.2, y + 3.4, 14.7), None, **c(BLUE)), el((x + 0.2, y, 13.9, x + 0.9, y + 3.4, 14.7), None, **c(BLUE)),
                          el((x - 0.6, y + 3.4, 14, x + 0.6, y + 5.8, 14.7), None, **c(SLATE))]
        if thing == "saw":
            return peg + [el((x - 1, y, 14.3, x + 0.9, y + 3.9, 14.6), "#chrome"), el((x - 1.2, y + 3.9, 13.9, x + 1.2, y + 6, 14.8), None, **c(ORANGE))]
        if thing == "brush":
            return peg + [el((x - 0.35, y + 3, 14, x + 0.35, y + 6, 14.6), None, **c(CORK)), el((x - 0.9, y + 2, 13.8, x + 0.9, y + 3, 14.8), None, **c(METAL)),
                          el((x - 0.85, y, 13.9, x + 0.85, y + 2, 14.7), None, **c(BROWN))]
        # a tape, a tin of screws: something small in a box
        return peg + [el((x - 1.1, y + 1.5, 13.2, x + 1.1, y + 3.7, 14.8), None, **c(YELLOW)), el((x - 0.6, y + 3.7, 13.9, x + 0.6, y + 5.6, 14.6), None, **c(CHARCOAL))]

    def tools(top, foot):
        return [e for row, y in ((top, 8.75), (foot, 1)) for i, thing in enumerate(row) for e in hung(thing, 1.9 + i * 3.05, y)]

    header = [el((15.25, 0, 14, 16, 16, 15), "#white")]
    row_piece(k, "peg_shelf", ptex, [board + pegged("#snacks", 4, 3.2, 0), board + pegged("#toys", 5, 2.4, 1),
                                     board + pegged("#gadgets", 5, 2.4, 2), board + pegged("#seeds", 5, 2.4, 0)], header)
    ttex = {n: ptex[n] for n in ("holes", "white", "chrome", "plain")}
    row_piece(k, "tool_peg_shelf", ttex, [board + tools(("hammer", "hammer", "hammer", "driver", "driver"), ("driver", "driver", "tape", "tape", "tape")),
                                          board + tools(("spanner", "spanner", "spanner", "spanner", "pliers"), ("pliers", "pliers", "tape", "driver", "driver")),
                                          board + tools(("saw", "saw", "saw", "hammer", "hammer"), ("brush", "brush", "brush", "brush", "brush")),
                                          board + tools(("brush", "brush", "tape", "tape", "saw"), ("spanner", "spanner", "pliers", "pliers", "hammer"))], header)

    # ---- the rails of clothes: hangers side by side on a bar, seen edge on from the front
    ctex = {"cloth": P("room_cloth", sheet(CLOTHS, cloth)), "chrome": chrome}

    # (drawn whole, in sixteenths of a block from the floor: the bar at 27, a coat's hem at 5)
    def garment(x, kind, look, wide=1.2):
        c = cells("#cloth", look)
        out = [el((x + wide / 2 - 0.25, 24.75, 7.75, x + wide / 2 + 0.25, 26.5, 8.25), "#chrome", up=None, down=None)]
        if kind == "shirt":
            out += [el((x, 23.75, 4.5, x + wide, 24.75, 11.5), None, **c), el((x, 13.5, 4.25, x + wide, 23.75, 11.75), None, **c),
                    el((x + 0.15, 16.5, 3, x + wide - 0.15, 23.75, 4.25), None, **c), el((x + 0.15, 16.5, 11.75, x + wide - 0.15, 23.75, 13), None, **c)]
        elif kind == "coat":
            out += [el((x, 23.75, 4.25, x + wide, 24.75, 11.75), None, **c), el((x, 5.5, 3.75, x + wide, 23.75, 12.25), None, **c),
                    el((x + 0.15, 12, 3, x + wide - 0.15, 23.75, 3.75), None, **c), el((x + 0.15, 12, 12.25, x + wide - 0.15, 23.75, 13), None, **c)]
        elif kind == "trousers":
            out += [el((x + 0.1, 9, 4.75, x + wide - 0.1, 24.25, 11.25), None, **c)]
        else:  # a dress
            out += [el((x, 17.5, 5.5, x + wide, 24.75, 10.5), None, **c), el((x - 0.1, 6.5, 4, x + wide + 0.1, 17.5, 12), None, **c)]
        return out

    bar = [el((0, 26.5, 7.5, 16, 27.25, 8.5), "#chrome"), el((0, 3, 7.75, 16, 3.5, 8.25), "#chrome", west=None, east=None)]
    racks = [[("shirt", c) for c in (SCARLET, IVORY, BLUE_, MUSTARD, FOREST, IVORY, SKY, WINE)],
             [("trousers", DENIM), ("trousers", NAVY), ("trousers", DENIM), ("trousers", BLUE_), ("shirt", SKY), ("shirt", DENIM), ("shirt", IVORY), ("shirt", NAVY)],
             [("coat", JET), ("coat", GREY), ("coat", CAMEL), ("coat", NAVY), ("coat", GREY), ("trousers", JET), ("trousers", KHAKI), ("coat", CAMEL)],
             [("dress", ROSE), ("dress", LILAC), ("dress", SAND), ("dress", SKY), ("dress", SCARLET), ("shirt", ROSE), ("shirt", IVORY), ("dress", MUSTARD)]]
    post = [el((15.25, 0.75, 7.5, 16, 26.5, 8.5), "#chrome"), el((15.25, 0, 3.5, 16, 0.75, 12.5), "#chrome")]
    tall_row_piece(k, "clothes_rail", ctex, [bar + [e for i, (kind, look) in enumerate(rack) for e in garment(0.75 + i * 1.88, kind, look)]
                                             for rack in racks], post)

    # the round one: a post on a cross foot, a ring on four spokes, clothes at every point of the compass
    ring = [el((7.5, 0.75, 7.5, 8.5, 27.5, 8.5), "#chrome"), el((2, 0, 7.25, 14, 0.75, 8.75), "#chrome"), el((7.25, 0, 2, 8.75, 0.69, 14), "#chrome", down=None),
            el((2.5, 26.5, 7.75, 13.5, 27, 8.25), "#chrome"), el((7.75, 26.5, 2.5, 8.25, 27, 13.5), "#chrome")]
    for i in range(8):
        up = 0.06 * (i % 2)  # (every other length of the ring a hair higher: their ends lie over each other)
        b, r = round_about((5.6, 26.4 + up, 2, 10.4, 27.1 + up, 2.8), i * 2)
        ring.append(el(b, "#chrome", rot=r if r[1] else None))
    mixes = [(SCARLET, IVORY, NAVY, MUSTARD), (DENIM, SKY, IVORY, BLUE_), (JET, CAMEL, GREY, WINE), (ROSE, SAND, LILAC, FOREST)]
    for style, mix_ in enumerate(mixes):
        hung_ = []
        for i in range(16):
            look = mix_[(i // 2) % 4]
            foot = 9.5 if i % 4 < 2 else 12
            for b in ((7.45, foot, 0.6, 8.55, 25, 5.4), (7.75, 25, 2.2, 8.25, 26.4, 2.6)):
                b, r = round_about(b, i)
                hung_.append(el(b, None, rot=r if r[1] else None, **(cells("#cloth", look) if b[4] == 25 else {f: "#chrome" for f in ("north", "south", "west", "east")})))
        shown = halves(ring + hung_)
        for half in HALVES:
            k.model2(f"round_clothes_rail_{half}_{style}", ctex, shown[half])
        if style == 0:
            tall_item(k, "round_clothes_rail", ctex, shown["lower"], shown["upper"])
    states_file(k, "round_clothes_rail", lambda s: f"round_clothes_rail_{s['half']}_{s['style']}")

    # ---- the chiller: an open white box two cells high, four lit shelves, a glass door in a frame
    # (the door is clear but for a streak of light, cut out as the game's own glass is: a part-clear pane is sorted
    # with what is behind it by the middle of each face, and seen aslant it would hide the goods)
    def door_glass(put, rnd):
        for x, y in ((3, 6), (4, 5), (5, 4), (6, 3)):
            put(x, y, (240, 250, 254))

    def grille(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (56, 60, 68) if y % 2 else (92, 96, 104))

    def sign_strip(put, rnd):  # the lit head: pale, a band of cold blue, no word on it
        for y in range(16):
            for x in range(16):
                put(x, y, (236, 246, 252) if y % 4 else (150, 206, 232))

    ftex = dict(goods, white=frame_tex["white"], edge=frame_tex["edge"], glass=P("chiller_glass", door_glass), grille=P("chiller_grille", grille),
                head=P("chiller_head", sign_strip), lit=P("chiller_back", flat((232, 242, 248), 1)), chrome=chrome)
    sides = lambda y0, y1: [el((0, y0, 2.5, 0.75, y1, 16), "#white"), el((15.25, y0, 2.5, 16, y1, 16), "#white"),
                            el((0.75, y0, 15.25, 15.25, y1, 16), None, glow=True, north="#lit"), el((0.75, y0, 15.75, 15.25, y1, 16), None, south="#white")]
    doors = lambda y0, y1: [el((0, y0, 1.5, 1, y1, 2.5), "#white"), el((15, y0, 1.5, 16, y1, 2.5), "#white"),
                            el((1, y0, 1.9, 15, y1, 2.1), None, north="#glass")]
    shelf = lambda y: [el((0.75, y - 0.5, 3.5, 15.25, y, 15.25), "#white", north="#edge")]

    def filled(what, y, order):
        return {"tins": lambda: tins(y, order, 4, 6), "bottles": lambda: bottles(y, order, 4.25, 2.4), "cartons": lambda: cartons(y, order, 4, 6)}[what]()

    for i, (low, high) in enumerate((((("bottles", (6, 6, 4, 4, 7)), ("cartons", (6, 1, 1, 3))), (("tins", (0, 0, 7, 7, 3)), ("cartons", (7, 7, 2, 2)))),
                                     ((("cartons", (1, 6, 6, 3)), ("tins", (6, 6, 1, 1, 0))), (("bottles", (3, 3, 1, 5, 5)), ("tins", (4, 4, 2, 7, 7)))),
                                     ((("tins", (2, 2, 3, 3, 6)), ("bottles", (6, 4, 4, 6, 6))), (("cartons", (0, 5, 5, 4)), ("bottles", (7, 7, 0, 2, 2)))))):
        lower = ([el((0, 0, 2.5, 16, 2.5, 16), "#white", north="#grille")] + sides(2.5, 16) + doors(2.5, 16) + shelf(3) + shelf(9.75)
                 + filled(low[0][0], 3, low[0][1]) + filled(low[1][0], 9.75, low[1][1]))
        upper = (sides(0, 11.5) + doors(0, 11.5) + shelf(0.5) + shelf(6.25) + filled(high[0][0], 0.5, high[0][1])
                 + [e for e in filled(high[1][0], 6.25, high[1][1]) if e["to"][1] <= 11.6]
                 + [el((0, 11.5, 1.5, 16, 14, 16), "#white"), el((0.5, 11.75, 1.4, 15.5, 13.75, 1.5), None, glow=True, north="#head"),
                    el((13.75, 0, 0.9, 14.25, 7, 1.5), "#chrome")])
        lower.append(el((13.75, 7, 0.9, 14.25, 16, 1.5), "#chrome"))
        k.model2(f"fridge_cabinet_lower_{i}", ftex, lower, layer="minecraft:cutout")
        k.model2(f"fridge_cabinet_upper_{i}", ftex, upper, layer="minecraft:cutout")
        if i == 0:
            tall_item(k, "fridge_cabinet", ftex, lower, upper, layer="minecraft:cutout")
    states_file(k, "fridge_cabinet", lambda s: [f"fridge_cabinet_{s['half']}_{i}" for i in range(3)])

    # ---- the till, and the checkout it stands on
    def till_top(put, rnd):  # the keys from above: rows of pale keys, three coloured ones
        fill(put, rnd, (70, 74, 84), 2)
        for y in range(2, 14, 3):
            for x in range(2, 14, 3):
                rect(put, x, y, x + 2, y + 2, (226, 228, 230) if x < 11 else ((120, 200, 120), (240, 200, 90), (220, 90, 80), (120, 160, 220))[(y - 2) // 3])

    def till_screen(put, rnd):  # lines of a bill, a total under them: bars, no figures
        fill(put, rnd, (26, 40, 58), 1)
        for y in range(2, 11, 2):
            rect(put, 2, y, 2 + rnd.randint(4, 7), y + 1, (150, 190, 220))
            rect(put, 11, y, 14, y + 1, (190, 214, 230))
        rect(put, 8, 12, 14, 14, (130, 230, 150))

    def till_total(put, rnd):  # what the customer sees: green bars
        fill(put, rnd, (18, 26, 22), 1)
        for x in range(3, 14, 3):
            rect(put, x, 4, x + 2, 12, (120, 240, 140))

    def belt(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (44, 45, 50) if x % 4 else (60, 61, 68))

    def front(put, rnd):  # a checkout's front: a pale panel, a red band along it, a dark foot
        fill(put, rnd, (228, 226, 218), 2)
        for x in range(16):
            for y in (5, 6, 7):
                put(x, y, (188, 58, 50))
            put(x, 4, (206, 204, 196))
            put(x, 13, (170, 168, 160))

    def scanner(put, rnd):
        fill(put, rnd, (24, 26, 32), 1)
        frame(put, 0, 0, 16, 16, (150, 154, 162))
        for x in range(3, 13):
            put(x, 8, (230, 60, 50))

    def paper(put, rnd):
        fill(put, rnd, (198, 160, 112), 4)
        for y in range(16):
            put(5, y, (176, 138, 92))
            put(10, y, (176, 138, 92))

    ttex = {"case": P("till_case", flat((206, 204, 194), 2)), "keys": P("till_keys", till_top), "screen": P("till_screen", till_screen),
            "total": P("till_total", till_total), "black": black, "chrome": chrome}

    def till(x, y, z):
        """The till, its keys and screen toward the north (whoever works it), the customer's figures on its back:
        x, y, z the middle of its foot."""
        return lifted([el((-3.5, 0, -3, 3.5, 2.25, 3), "#case"), el((-3, 0.5, -3.25, 3, 1.75, -3), "#black"),
                       el((-3.25, 2.25, -2.75, 3.25, 3, 0.5), "#case", up=whole("#keys")),
                       el((-0.5, 2.25, 1.25, 0.5, 4, 2.25), "#black"),
                       el((-2.75, 3.75, 0.75, 2.75, 7.75, 1.5), "#black"),
                       el((-2.4, 4.1, 0.7, 2.4, 7.4, 0.75), None, glow=True, north=whole("#screen")),
                       el((-1.75, 4.5, 1.5, 1.75, 6, 2.25), "#black"),
                       el((-1.5, 4.7, 2.25, 1.5, 5.8, 2.3), None, glow=True, south=whole("#total"))], x, y, z)

    def reader(x, y, z):  # a card reader on its stalk
        return lifted([el((-0.25, 0, -0.25, 0.25, 1.5, 0.25), "#chrome"), el((-0.8, 1.5, -1, 0.8, 2.1, 1), "#black", up=whole("#keys"))], x, y, z)

    k.model2("till", ttex, till(8, 0, 8) + reader(12.2, 0, 8))
    states_file(k, "till", lambda s: "till")

    ctex2 = dict(goods, front=P("checkout_front", front), side=P("checkout_side", flat((214, 212, 204), 2)), top=P("checkout_top", flat((150, 154, 160), 3)),
                 plinth=plinth, belt=P("checkout_belt", belt), scan=P("checkout_scanner", scanner), paper=P("paper_bag", paper), **ttex)
    counter = [el((0, 0, 3, 16, 1.5, 13), "#plinth"), el((0, 1.5, 2, 16, 13.5, 14), "#side", north="#front", south="#front"),
               el((0, 13.5, 1, 16, 15, 15), "#top")]
    # (the till's keys toward whoever works it, behind the counter; the card reader before the customer)
    clerk = lambda x: turned(till(16 - x, 15, 16 - 10)) + reader(1.1, 15, 4.5)
    lamp = lambda x: [el((x - 0.25, 15, 13.5, x + 0.25, 27, 14), "#chrome"),
                      el((x - 1.5, 27, 12.75, x + 1.5, 30, 14.75), None, glow=True, **cells("#plain", GREEN))]
    glass = lambda x0, x1: [el((x0, 15, 3.5, x1, 15.2, 6.75), "#top", up=whole("#scan"))]
    bag = lambda x, z, look: [el((x, 15, z, x + 4.5, 21, z + 3), "#paper", up=cell("#plain", BROWN)), el((x + 0.75, 21, z + 0.5, x + 2, 23, z + 1.75), "#crust"),
                              packed((x + 2.4, 21, z + 0.75, x + 4, 22.5, z + 2.25), "#cartons", look)]
    on_belt = [packed((9.5, 15.5, 5, 11.75, 19, 8), "#cartons", 1), packed((12.75, 15.5, 8, 14.5, 18.5, 9.75), "#tins", 0, METAL),
               el((12.25, 15.5, 4, 15.25, 17.25, 6.25), "#crust")]
    rubber = lambda x0, x1: [el((x0, 15, 2.5, x1, 15.5, 11.5), "#top", up="#belt")]
    ends_ = {  # (left is x 16, the left hand of the customer before it: goods go from there to the right)
        "single": counter + rubber(9, 16) + [on_belt[0]] + clerk(5.5) + lamp(14.5) + glass(3.5, 8.5),
        "left": counter + rubber(8.5, 16) + on_belt + clerk(4.5) + lamp(14.5) + glass(2, 8),
        "both": counter + bag(1.5, 4, 2) + bag(9, 6.5, 5) + [el((6.5, 15, 12.5, 9.5, 15.5, 14), "#black")],
        "right": counter + bag(8.5, 3.5, 0) + bag(2.5, 6, 4) + [el((0, 15, 1, 0.75, 17, 15), "#chrome")]}
    for name, elements in ends_.items():
        k.model2("checkout_" + name, ctex2, elements)
    # joined on the right only: the customer's left end, where the belt and the till are; on the left only: the bags
    states_file(k, "checkout", lambda s: "checkout_" + {("false", "false"): "single", ("false", "true"): "left",
                                                        ("true", "true"): "both", ("true", "false"): "right"}[(s["left"], s["right"])])

    # ---- the baskets by the door: five in one another, the top one's handles down
    def mesh(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (150, 40, 38) if x % 3 == 0 or y % 4 == 3 else (206, 62, 56))

    btex = {"mesh": P("basket_mesh", mesh), "rim": P("basket_rim", flat((222, 78, 70), 2)), "black": black}
    stack = [el((3, 0, 5, 13, 5, 11), "#mesh")]
    for i in range(4):
        y = 5 + i * 1.6
        stack += [el((2.75, y, 4.75, 13.25, y + 0.7, 11.25), "#mesh"), el((2, y + 0.7, 4, 14, y + 1.6, 12), "#rim", up=None if i == 3 else "#rim")]
    y = 5 + 4 * 1.6  # the top one is open: its rim a ring, its floor below
    stack[-1] = None
    stack = [e for e in stack if e] + [
        el((2, y - 0.9, 4, 14, y, 4.75), "#rim"), el((2, y - 0.9, 11.25, 14, y, 12), "#rim"), el((2, y - 0.9, 4.75, 2.75, y, 11.25), "#rim"),
        el((13.25, y - 0.9, 4.75, 14, y, 11.25), "#rim"), el((2.75, y, 6.75, 13.25, y + 0.4, 7.25), "#black"), el((2.75, y, 8.75, 13.25, y + 0.4, 9.25), "#black")]
    k.model2("shop_basket_stack", btex, stack)
    states_file(k, "shop_basket_stack", lambda s: "shop_basket_stack")


WRITERS.append(shop)


# ==== 4. the office ==============================================================================================
# An open floor cut into cubicles, a long table for a meeting and a board on the wall by it, the cooler everybody
# talks at, a copier, a cabinet of files (owner: "cubicals 'farms' ... meeting rooms with long desk and chairs").
#
# THE PARTITION stands a block and a half high in ONE block, as a fence's collision does: its model and its shape
# reach eight pixels into the cell above, which has to be free. It joins as a pane does: to the next partition, to a
# wall (a whole solid block, or glass), and to a pane or bars, for which it runs on seven pixels into their cell.
#
# IN A ROW OF DESKS (owner, 2026-12-28: "unconnected partitions - probablt need to replace the desk next to them with
# one. If we're feeling extra clever - a partition could connect desk to desks next to it"): it stands in a desk's
# place, its panel across the row, and the top of the desk on each side runs on to the panel, so the row is one long
# desk with screens through it. A look for each of the kit's three desks, found by a tag of its own; `desk` says on
# which sides (a row has two at most: one side, or both along x or z).
# ALONG THE BACKS OF A ROW (owner, 2026-12-29: "might need backs of desks to connect to dividers as well"): `desk` is
# back_ and the side; the tops run on to the panel on each half of the cell it runs through (north, east, south, west).
SIDES = dict(north=BOOL, east=BOOL, south=BOOL, west=BOOL)
WORKTOPS = {"laminate": "desk", "steel": "metal_desk", "black": "executive_desk"}
block("partition", "Office Partition", f"{B_}PartitionBlock::new, {piece('COLOR_LIGHT_BLUE', 'WOOL')}",
      dict(SIDES, waterlogged=BOOL, pane=BOOL, desk=["none", "north", "east", "south", "west", "x", "z"]
           + ["back_" + d for d in ("north", "east", "south", "west", "x", "z")], worktop=list(WORKTOPS)),
      pools=["furniture/partition"], furniture={"reconnect": True}, item="partition_inventory")
for _look, _desk in WORKTOPS.items():
    TAGS[f"{MODID}/tags/block/worktop/{_look}"] = [_desk]
block("meeting_table", "Meeting Table", f"{B_}TableBlock::new, {piece('WOOD', 'WOOD')}", dict(SIDES),
      pools=["furniture/meeting_table"], furniture={"reconnect": True}, tool="axe", item="meeting_table_inventory")
block("whiteboard", "Whiteboard", run_row((0, 1.5, 14, 16, 15.25, 16), False, "SNOW", "METAL"), RUNS,
      pools=["furniture/whiteboard"], furniture=VARY_JOIN, item="whiteboard_inventory")
block("water_cooler", "Water Cooler", f"p -> new {B_}WaterCoolerBlock(p), {piece('SNOW', 'METAL')}",
      dict(facing=FACING, half=HALVES), pools=["furniture/water_cooler"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="water_cooler_inventory")
block("photocopier", "Photocopier", clutter((0.5, 0, 0.5, 15.5, 16, 15.5), "QUARTZ", "METAL"), dict(facing=FACING),
      pools=["furniture/photocopier"])
# (one on another is one cabinet of four drawers: owner, "those can be 2 hight (or stackable so they can be 1 or 2 high)")
CABINETS = {"": ("", (132, 142, 136), "METAL"), "black_": ("Black ", (52, 54, 60), "COLOR_BLACK"), "beige_": ("Beige ", (206, 194, 166), "SAND")}
for _prefix, (_name, _, _map) in CABINETS.items():
    block(_prefix + "filing_cabinet", _name + "Filing Cabinet", clutter((1.5, 0, 2, 14.5, 16, 16), _map, cls="CupboardBlock", more=", 3, 1"),
          dict(facing=FACING), pools=["furniture/cabinet", "furniture/filing_cabinet"])


def office(k):
    P = k.picture
    chrome, black = k.block_texture("chrome"), k.block_texture("black_gloss")
    plain, plinth = P("room_swatches", sheet(SWATCHES, swatch)), P("unit_plinth", flat((44, 46, 52), 2))
    alu = P("office_alu", flat((186, 190, 196), 3))

    # ---- the partition
    def fabric(put, rnd):  # a woven blue-grey, a seam a third of the way down
        for y in range(16):
            for x in range(16):
                put(x, y, dark((112, 134, 156), (7 if (x + y) % 2 else -5) + rnd.randint(-3, 3) - (22 if y == 5 else 0)))

    ptex = {"fabric": P("partition_fabric", fabric), "alu": alu, "plinth": plinth}
    up_ = lambda z0, z1: (z0, 0, z1, 16)  # (a face taller than a cell shows the whole height of its picture)
    post = [el((7, 0, 7, 9, 24, 9), None, **{f: ("#alu", (7, 0, 9, 16)) for f in ("north", "south", "west", "east")}, up="#alu", down="#alu")]
    arm = [el((7.5, 0, 0, 8.5, 1.5, 7), "#plinth", south=None, north=None),
           el((7.25, 1.5, 0, 8.75, 22.5, 7), None, west=("#fabric", up_(0, 7)), east=("#fabric", up_(9, 16)), down="#fabric"),
           el((7, 22.5, 0, 9, 24, 7), None, west=("#alu", (0, 0, 7, 1.5)), east=("#alu", (9, 0, 16, 1.5)), up="#alu", down="#alu")]
    k.model2("partition_post", ptex, post)
    k.model2("partition_side", ptex, arm)
    # the last of a run (owner, 2026-12-29: "because they act like fences and go half they do this. Might need then to
    # fill block width regardless"): the panel goes on to the far edge of its cell and has a post of its own there. Drawn
    # from the joins a partition has anyway, so one that stands already is put right too
    k.model2("partition_end", ptex, [
        el((7.5, 0, 1, 8.5, 1.5, 7), "#plinth", south=None, north=None),
        el((7.25, 1.5, 1, 8.75, 22.5, 7), None, west=("#fabric", up_(1, 7)), east=("#fabric", up_(9, 15)), down="#fabric"),
        el((7, 22.5, 1, 9, 24, 7), None, west=("#alu", (1, 0, 7, 1.5)), east=("#alu", (9, 0, 15, 1.5)), up="#alu", down="#alu"),
        el((7, 0, 0, 9, 24, 1), None, **{f: ("#alu", (7, 0, 9, 16)) for f in ("north", "south")},
           west=("#alu", (0, 0, 1, 16)), east=("#alu", (0, 0, 1, 16)), up="#alu", down="#alu")])
    small = lambda scale, rotation, shift: {"rotation": rotation, "translation": shift, "scale": [scale] * 3}
    # (in the hand: a length of it, side on)
    flat_run = [el((0, 0, 7.5, 16, 1.5, 8.5), "#plinth"), el((0, 1.5, 7.25, 16, 22.5, 8.75), whole("#fabric")),
                el((0, 22.5, 7, 16, 24, 9), None, **{f: ("#alu", (0, 0, 16, 1.5)) for f in ("north", "south", "east", "west", "up", "down")})]
    k.model2("partition_inventory", dict(fabric=ptex["fabric"], alu=alu, plinth=plinth), flat_run, display={
        "gui": small(0.5, [30, 225, 0], [0, -2, 0]), "ground": small(0.25, [0, 0, 0], [0, 2, 0]),
        "fixed": small(0.4, [0, 0, 0], [0, -2, 0]), "thirdperson_righthand": small(0.3, [75, 45, 0], [0, 2.5, 0]),
        "firstperson_righthand": small(0.35, [0, 45, 0], [0, 0, 0]), "firstperson_lefthand": small(0.35, [0, 225, 0], [0, 0, 0])})
    # on to a pane in the middle of the next cell: a hair thinner and lower than the arm, so that where the arm meets
    # another partition (or a wall) instead, this stands unseen inside it
    k.model2("partition_reach", ptex, [
        el((7.625, 0, -7, 8.375, 1.4, 0), "#plinth", south=None),
        el((7.375, 1.5, -7, 8.625, 22.4, 0), None, west=("#fabric", up_(0, 7)), east=("#fabric", up_(9, 16)), down="#fabric"),
        el((7.125, 22.5, -7, 8.875, 23.875, 0), None, west=("#alu", (0, 0, 7, 1.5)), east=("#alu", (9, 0, 16, 1.5)), up="#alu", down="#alu")])
    # a desk's top, from the west side to the panel: the desk's own picture, but not the dark edge it has at its ends
    # (the desk's own end has one, and a second beside it reads as a gap)
    FURN = f"{MODID}:block/furniture/"
    for look, pictures, inset, under in (("laminate", [k.block_texture("desk_top")], 0, 14), ("black", [FURN + "black_gloss"], 1, 14.5),
                                         ("steel", [FURN + "steel_worn", FURN + "steel_worn_2", FURN + "steel_worn_3"], 1, 14.5)):
        lip = (4, 7, 12, 23 - under)  # (rows of the picture's middle, at its own scale: the desk's own edges show the same)
        for i, picture in enumerate(pictures):
            k.model2(f"partition_worktop_{look}" + (f"_{i + 1}" if i else ""), {"top": picture},
                     [el((0, under, inset, 8, 16, 16 - inset), None, up=("#top", (4, inset, 12, 16 - inset)), down=("#top", (4, inset, 12, 16 - inset)),
                         north=("#top", lip), south=("#top", lip), east=("#top", (inset, 7, 16 - inset, 23 - under)))])
            # the same from the backs of the desks on the west side, a half of the cell each; the two metal desks stand a
            # pixel short of their cell's back, so theirs begins there
            for half, z in (("north", 0), ("south", 8)):
                k.model2(f"partition_back_{look}_{half}" + (f"_{i + 1}" if i else ""), {"top": picture},
                         [el((-inset, under, z, 8, 16, z + 8), None, up=("#top", (4 - inset, 4, 12, 12)), down=("#top", (4 - inset, 4, 12, 12)),
                             north=("#top", (4 - inset, *lip[1:])), south=("#top", (4 - inset, *lip[1:])))])
    tops = {look: f"partition_worktop_{look}" for look in WORKTOPS}
    tops["steel"] = [tops["steel"] + end for end in ("", "_2", "_3")]  # (that desk is dealt one of three pictures too)
    # (where a panel's lone arm runs on to: away from its one join, or, joined to nothing, across the row it stands in)
    opposite = dict(north="south", south="north", east="west", west="east")
    alone = lambda joined: {side: "true" if side == joined else "false" for side in ROT}
    parts_file(k, "partition", [(None, "partition_post")] + [({side: "true"}, "partition_side", y) for side, y in ROT.items()]
               + [(alone(opposite[side]), "partition_end", y) for side, y in ROT.items()]
               + [(dict(alone(None), desk="east|west|x" if side in ("north", "south") else "none|north|south|z"), "partition_end", y)
                  for side, y in ROT.items()]
               + [({side: "true", "pane": "true"}, "partition_reach", y) for side, y in ROT.items()]
               + [({"desk": side + ("|x" if side in ("west", "east") else "|z"), "worktop": look}, tops[look], (y + 90) % 360)
                  for look in WORKTOPS for side, y in ROT.items()]
               + [({"desk": f"back_{side}|back_" + ("x" if side in ("west", "east") else "z"), "worktop": look,
                    list(ROT)[(list(ROT).index(side) + turn) % 4]: "true"},
                   [f"partition_back_{look}_{half}" + end for end in (("", "_2", "_3") if look == "steel" else ("",))], (y + 90) % 360)
                  for look in WORKTOPS for side, y in ROT.items() for half, turn in (("north", 1), ("south", 3))]
               # (and on the half its last panel runs on through)
               + [(dict(alone(opposite[list(ROT)[(list(ROT).index(side) + turn) % 4]]), worktop=look,
                        desk=f"back_{side}|back_" + ("x" if side in ("west", "east") else "z")),
                   [f"partition_back_{look}_{half}" + end for end in (("", "_2", "_3") if look == "steel" else ("",))], (y + 90) % 360)
                  for look in WORKTOPS for side, y in ROT.items() for half, turn in (("north", 1), ("south", 3))])

    # ---- the meeting table: one top across every table that touches, a dark edge round the whole of it, a leg
    # wherever two of its open sides meet
    def walnut(put, rnd):
        for y in range(16):
            line = rnd.randint(-7, 5)
            for x in range(16):
                put(x, y, dark((118, 80, 52), line + (-12 if (x + y * 5) % 23 == 0 else 0) + rnd.randint(-2, 2)))

    ttex = {"wood": P("table_walnut", walnut), "edge": P("table_edge", flat((62, 42, 30), 2)), "leg": P("table_leg", flat((58, 60, 66), 2))}
    # (the wood lies a hair under its edge's top: on one plane, or near it, the two fight for the rim)
    top = [el((0, 14, 0, 16, 15.94, 16), "#wood", north=None, south=None, west=None, east=None)]
    edge = [el((0, 14, 0, 16, 16, 0.75), None, north="#edge", up="#edge"), el((0, 15.9, 0, 16, 16, 0.75), None, south="#edge")]
    leg = [el((0.75, 0, 0.75, 2.75, 14, 2.75), "#leg", up=None)]                       # at the north-west corner
    k.model2("meeting_table_top", ttex, top)
    k.model2("meeting_table_edge", ttex, edge)
    k.model2("meeting_table_leg", ttex, leg)
    quarter = lambda es: [dict(e, **{"from": [16 - e["to"][2], e["from"][1], e["from"][0]], "to": [16 - e["from"][2], e["to"][1], e["to"][0]],
                                     "faces": {{"north": "east", "east": "south", "south": "west", "west": "north"}.get(f, f): v
                                               for f, v in e["faces"].items()}}) for e in es]
    whole_table, e_, l_ = list(top), edge, leg
    for _ in range(4):
        whole_table += e_ + l_
        e_, l_ = quarter(e_), quarter(l_)
    k.model2("meeting_table_inventory", ttex, whole_table)
    turn = list(ROT.items())
    parts_file(k, "meeting_table", [(None, "meeting_table_top")]
               + [({side: "false"}, "meeting_table_edge", y) for side, y in turn]
               + [({side: "false", turn[i - 1][0]: "false"}, "meeting_table_leg", y) for i, (side, y) in enumerate(turn)])

    # ---- the whiteboard: a board in a thin frame, pens on its tray; four things that might be left on one
    INK = [(40, 80, 170), (190, 50, 50), (40, 130, 70), (50, 52, 60)]

    def written(style):
        def draw(put, rnd):
            fill(put, rnd, (244, 246, 248), 1)
            if style == 0:      # wiped, not well; two notes stuck on it
                for y in (6, 9):
                    for x in range(3, 12):
                        if rnd.random() < 0.6:
                            put(x, y, (222, 226, 234))
                rect(put, 11, 3, 14, 6, (250, 226, 110))
                rect(put, 10, 8, 13, 11, (250, 170, 190))
            elif style == 1:    # a chart of bars on its two lines
                for y in range(3, 12):
                    put(2, y, INK[3])
                for x in range(2, 14):
                    put(x, 11, INK[3])
                for i, high in enumerate((3, 5, 4, 7)):
                    rect(put, 4 + i * 2 + i // 2, 11 - high, 5 + i * 2 + i // 2, 11, INK[i % 3])
            elif style == 2:    # boxes and what leads from one to the next
                for x0, y0, c in ((2, 3, 0), (10, 3, 1), (6, 8, 2)):
                    frame(put, x0, y0, x0 + 4, y0 + 3, INK[c])
                for x in range(6, 10):
                    put(x, 4, INK[3])
                for x, y in ((4, 6), (4, 7), (5, 8), (11, 6), (11, 7), (10, 8)):
                    put(x, y, INK[3])
            else:               # a list, two of it ticked; a line that goes up
                for i, y in enumerate((3, 5, 7, 9)):
                    put(2, y, INK[2] if i < 2 else INK[1])
                    for x in range(4, 8 + (i * 3) % 3):
                        put(x, y, INK[3])
                for x, y in ((9, 10), (10, 9), (11, 9), (12, 7), (13, 5), (14, 4)):
                    put(x, y, INK[0])
        return draw

    wtex = {"alu": alu, "plain": plain, **{f"board_{i}": P(f"whiteboard_{i}", written(i)) for i in range(4)}}
    boards = []
    for i in range(4):
        body = [el((0, 2.25, 15.25, 16, 14.5, 16), "#alu", north=f"#board_{i}", west=None, east=None),
                el((0, 14.5, 15, 16, 15.25, 16), "#alu", west=None, east=None), el((0, 1.5, 14, 16, 2.25, 16), "#alu", west=None, east=None)]
        pens = [(4, BLUE), (6.5, RED)] if i % 2 else [(9, GREEN), (4.5, RED)]
        body += [el((x, 2.25, 14.4, x + 2, 2.75, 14.9), None, **cells("#plain", c)) for x, c in pens]
        body.append(el((12, 2.25, 14.2, 14, 3, 15), None, **cells("#plain", CHARCOAL)))
        boards.append(body)
    row_piece(k, "whiteboard", wtex, boards, [el((15.25, 1.5, 14.9, 16, 15.25, 16), "#alu", up=None, down=None),
                                              el((15.25, 1.5, 13.95, 16, 2.25, 14.9), "#alu", south=None)])

    # ---- the water cooler: a white stand with its two taps in a dark bay, the bottle upside down on top
    def stand(put, rnd):
        fill(put, rnd, (232, 234, 236), 2)
        rect(put, 5, 3, 11, 8, (70, 76, 88))      # the bay
        rect(put, 6, 3, 7, 5, (70, 130, 220))
        rect(put, 9, 3, 10, 5, (220, 70, 60))
        rect(put, 5, 8, 11, 9, (150, 154, 162))   # the drip tray
        for x in range(4, 12):
            put(x, 15, (120, 124, 132))

    def water(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (232, 246, 252) if x in (5, 6) else k.mix((150, 206, 236), (110, 176, 220), y / 16.0), 205 if x in (5, 6) else 165)

    wctex = {"front": P("cooler_front", stand), "body": P("cooler_white", flat((232, 234, 236), 2)), "water": P("cooler_water", water),
             "cap": P("cooler_cap", flat((70, 120, 190), 3)), "plain": plain}
    lower = [el((4, 0, 4, 12, 15.5, 12), "#body", north="#front"), el((5, 7, 3, 11, 7.75, 4), None, **cells("#plain", METAL)),
             el((5, 15.5, 5, 11, 16, 11), "#cap", down=None),
             el((12, 8, 6.5, 13.25, 14, 8.5), None, **cells("#plain", CREAM))]  # paper cups in their tube
    upper = [el((6.5, 0, 6.5, 9.5, 1, 9.5), "#cap", down=None), el((4.5, 1, 4.5, 11.5, 9.5, 11.5), "#water"),
             el((5.5, 9.5, 5.5, 10.5, 10, 10.5), "#water", down=None)]
    k.model2("water_cooler_lower", wctex, lower, layer="minecraft:translucent")
    k.model2("water_cooler_upper", wctex, upper, layer="minecraft:translucent")
    tall_item(k, "water_cooler", wctex, lower, upper, layer="minecraft:translucent")
    states_file(k, "water_cooler", lambda s: "water_cooler_" + s["half"])

    # ---- the photocopier: drawers of paper, a slot with a sheet out of it, the glass's lid, a lit panel
    def drawers(put, rnd):
        fill(put, rnd, (214, 216, 214), 2)
        for y0 in (6, 9, 12):
            frame(put, 2, y0, 14, y0 + 3, (176, 178, 178))
            rect(put, 6, y0 + 1, 10, y0 + 2, (96, 100, 108))
        for x in range(1, 15):
            put(x, 15, (90, 94, 100))

    def panel(put, rnd):
        fill(put, rnd, (60, 64, 72), 1)
        rect(put, 1, 2, 10, 13, (120, 190, 230))
        rect(put, 2, 4, 8, 5, (236, 244, 250))
        rect(put, 2, 7, 6, 8, (236, 244, 250))
        rect(put, 12, 3, 15, 7, (90, 200, 110))
        rect(put, 12, 9, 15, 13, (210, 80, 70))

    pcex = {"body": P("copier_body", flat((214, 216, 214), 2)), "front": P("copier_front", drawers), "lid": P("copier_lid", flat((96, 102, 112), 2)),
            "panel": P("copier_panel", panel), "dark": plinth, "plain": plain}
    k.model2("photocopier", pcex, [
        el((1, 0, 2, 15, 10.5, 15), "#body", north="#front"),
        el((1.5, 10.5, 5, 14.5, 12.25, 15), "#dark"),                                   # the slot the copies come out in
        el((3, 10.5, 2.5, 11, 10.75, 9), None, **cells("#plain", CREAM)),               # one that has
        el((0.5, 12.25, 1.5, 15.5, 14, 15.5), "#body"),
        el((0.5, 14, 3.5, 15.5, 15.25, 15.5), "#lid"),
        el((1.5, 15.25, 5, 10.5, 16, 14.5), "#lid"),                                    # the feeder on the lid
        el((8.5, 14, 0.75, 15, 14.75, 3.25), "#dark", up=whole("#panel")),
        el((8.5, 12.75, 0.75, 15, 14, 1.5), "#body", up=None)])
    states_file(k, "photocopier", lambda s: "photocopier")

    # ---- the filing cabinet: two deep drawers, a card in a holder and a pull on each. The picture is one drawer twice,
    # eight rows each and nothing at its head or foot, so that the next cabinet's drawers follow on at the same step.
    for prefix, (_, base, _) in CABINETS.items():
        def files(put, rnd):
            fill(put, rnd, base, 2)
            for y0 in (0, 8):
                for x in range(2, 14):
                    put(x, y0, dark(base, -46))
                frame(put, 2, y0 + 1, 14, y0 + 8, dark(base, 16))
                rect(put, 6, y0 + 2, 10, y0 + 4, (236, 234, 220))

        k.model2(prefix + "filing_cabinet", {"side": P(prefix + "filing_side", flat(base, 2)), "front": P(prefix + "filing_front", files), "chrome": chrome},
                 [el((1.5, 0, 2, 14.5, 16, 16), "#side", north="#front"), el((6, 10.25, 1.25, 10, 11, 2), "#chrome"), el((6, 2.25, 1.25, 10, 3, 2), "#chrome")])
        states_file(k, prefix + "filing_cabinet", lambda s: prefix + "filing_cabinet")


WRITERS.append(office)


# ==== 5. the office's second round, and its washroom (2026-12-28, night) ==========================================
# Owner, 2026-12-28, having walked the first offices: "Can we add desk phones to offices. - and those facncy ones they
# have on meating tables for conference calls. ... And i realised - theres no bathrooms.  Unisex bathroom stalls mixed
# would be great. ... And the "brewing stand" in the kitchecn/coffe area.  Can that be a coffie machine.  Would be cool
# is it worked like a brewing stand - but was just looking like a coffee machine."
#
# WHAT STANDS ON A DESK stands at y 0 of the cell over it, its front to the sitter (north, as every piece's is).
#
# THE CUBICLES. A row of them is one block to a cubicle and a cell of panel between each two; two cells deep. A panel
# runs down the middle of its cell from the way out (north, z 0) to the wall. The cell at the way out has the front
# plate too, half a pixel in from the cell's edge and two thick; a cubicle's door, which the game stands at the outer
# edge of its cell, is drawn as thick and as deep, so plates and doors are one flat front. All of it hangs from 3 to 29
# pixels over the floor: a standing player's eyes are at 25.9.
FRONT_Z = (0.5, 2.5)
STALL_COLOURS = {"": ("", (206, 208, 200)), "blue_": ("Blue ", (92, 124, 156))}

block("coffee_machine", "Coffee Machine", f"{B_}CoffeeMachineBlock::new, {piece('COLOR_GRAY', 'METAL')}",
      dict(facing=FACING, style=["0", "1"], has_bottle_0=BOOL, has_bottle_1=BOOL, has_bottle_2=BOOL),
      pools=["furniture/coffee_machine"], furniture={"vary": ["style"]}, item="coffee_machine_0")
block("desk_phone", "Desk Phone", clutter((4, 0, 4, 12, 4, 12), "COLOR_BLACK", "WOOD", cls="VariantBlock"),
      dict(facing=FACING, style=STYLES), pools=["furniture/desk_phone"], furniture={"vary": ["style"]}, item="desk_phone_0")
block("conference_phone", "Conference Phone", clutter((2.75, 0, 3.75, 13.25, 3, 13.5), "COLOR_BLACK", "WOOD"),
      dict(facing=FACING), pools=["furniture/conference_phone"])
for _p, (_n, _c) in STALL_COLOURS.items():
    block(_p + "stall_panel", _n + "Cubicle Panel", f"{B_}StallPanelBlock::new, {piece('COLOR_BLUE' if _p else 'QUARTZ', 'WOOD')}",
          dict(facing=FACING, half=HALVES, front=BOOL), pools=["furniture/stall_panel"],
          furniture={"layout": TALL, "reconnect": True}, tool="axe", loot_when={"half": "lower"}, item=_p + "stall_panel_inventory")
    # The game's own door block. CityWorld's door setter stands it, `facing` INTO the cubicle, as the game's doors face
    # away from whoever opens them: so for a pack that lays it as furniture its front is the half turn from its facing.
    block(_p + "stall_door", _n + "Cubicle Door", "", dict(facing=FACING, half=HALVES, hinge=["left", "right"], open=BOOL),
          pools=["furniture/stall_door"], furniture={"facingOffset": 180, "layout": TALL}, tool="axe",
          loot_when={"half": "lower"}, item=_p + "stall_door_inventory")
    ROWS[-1]["java"] = f'stallDoor("{_p}stall_door", MapColor.{"COLOR_BLUE" if _p else "QUARTZ"});'
for _kind in ("block", "item"):
    TAGS[f"minecraft/tags/{_kind}/doors"] = [_p + "stall_door" for _p in STALL_COLOURS]
block("hand_dryer", "Hand Dryer", clutter((4, 0.5, 11, 12, 10, 16), "QUARTZ", "METAL"), dict(facing=FACING),
      pools=["furniture/hand_dryer"])
# what else lies about on a desk (the owner, of the candles CityWorld stood there: "candles out of office pool i think")
block("paper_tray", "Paper Trays", clutter((4, 0, 3.5, 12, 6, 12.5)), dict(facing=FACING), pools=["decor/desk"])
block("desk_organiser", "Desk Organiser", clutter((4, 0, 5.5, 12, 6.5, 12), "COLOR_BLACK", "WOOD"), dict(facing=FACING),
      pools=["decor/desk"])
block("mug", "Mug", clutter((5.75, 0, 6.5, 9.75, 3.25, 9.75), "TERRACOTTA_WHITE", "STONE", cls="VariantBlock"),
      dict(facing=FACING, style=STYLES), pools=["decor/desk"], furniture={"vary": ["style"]}, item="mug_1")
block("folder_stack", "Folders", clutter((4, 0, 4, 12, 8, 13), "COLOR_BLUE", "WOOL", cls="VariantBlock"),
      dict(facing=FACING, style=STYLES), pools=["decor/desk"], furniture={"vary": ["style"]}, item="folder_stack_1")
block("desk_lamp", "Desk Lamp", f"{B_}DeskLampBlock::new,\n                p -> piece(p, MapColor.METAL, SoundType.METAL, 0)"
      f".lightLevel(s -> s.getValue({B_}DeskLampBlock.LIT) ? 10 : 0)", dict(facing=FACING, lit=BOOL), pools=["decor/desk"],
      item="desk_lamp_on")


def about(elements, rot):
    """The same boxes, every one turned by `rot`: (axis, degrees, origin)."""
    return [dict(e, rotation={"axis": rot[0], "angle": rot[1], "origin": list(rot[2])}) for e in elements]


def office_more(k):
    P = k.picture
    chrome, black, porcelain = k.block_texture("chrome"), k.block_texture("black_gloss"), k.block_texture("porcelain")
    plain = P("room_swatches", sheet(SWATCHES, swatch))
    c = lambda i, top=None: cells("#plain", i, top)

    # ---- the coffee machine: a foot with a drip tray, a back, a head that hangs over it with three spouts
    def grid(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (34, 36, 40) if x % 2 and 1 < y < 15 else (168, 172, 180))

    def beans(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, dark((74, 46, 30), rnd.choice((-18, 0, 0, 20))))

    def head(body, pods):
        """The front of the head as whoever stands before it sees it (the rows and columns of its place in the cell)."""
        def draw(put, rnd):
            fill(put, rnd, body, 2)
            for x in range(16):
                put(x, 2, dark(body, 30))
            if pods:
                for i, colour in enumerate(((210, 70, 60), (240, 240, 236), (240, 240, 236))):
                    rect(put, 10 + i, 4, 11 + i, 5, colour)
            else:
                rect(put, 5, 3, 11, 6, (24, 40, 52))
                rect(put, 6, 4, 9, 5, (120, 214, 232))
                put(9, 4, (236, 246, 250))
                for i, y in ((3, 3), (3, 5), (12, 3), (12, 5)):
                    put(i, y, (206, 210, 216))
                put(12, 5, (90, 200, 110))
        return draw

    def mug_top(put, rnd):  # from above: a rim round the coffee
        for y in range(16):
            for x in range(16):
                rim = min(x, y, 15 - x, 15 - y) < 3
                put(x, y, (240, 240, 236) if rim else (92, 58, 36) if min(x, y, 15 - x, 15 - y) < 5 else (120, 78, 48))

    graphite, cream = (58, 60, 66), (226, 218, 198)
    looks = []
    for i, body in enumerate((graphite, cream)):
        tex = {"body": P(f"coffee_body_{i}", flat(body, 2)), "head": P(f"coffee_head_{i}", head(body, i)), "chrome": chrome,
               "grid": P("coffee_grid", grid), "beans": P("coffee_beans", beans), "black": black, "plain": plain}
        spouts = [e for x in (4.5, 8, 11.5) for e in (el((x - 0.75, 8, 5, x + 0.75, 9, 7), "#chrome", up=None),
                                                       el((x - 0.25, 7.25, 5.75, x + 0.25, 8, 6.25), "#black", up=None))]
        foot = [el((2, 0, 3.5, 14, 1.5, 15), "#black", up=None), el((2, 1.5, 3.5, 14, 1.75, 9), "#chrome", up=whole("#grid"), down=None)]
        if i == 0:  # bean to cup: a screen on its head, a hopper of beans on top
            looks.append((tex, foot + spouts + [
                el((2, 1.5, 9, 14, 9, 15), "#body", north="#chrome", up=None), el((2, 9, 3.5, 14, 14, 15), "#body", north="#head"),
                el((4, 14, 7.5, 10, 15.25, 13.5), "#beans", down=None), el((3.75, 15.25, 7.25, 10.25, 15.75, 13.75), "#black"),
                el((11, 14, 8, 13, 14.5, 12.5), "#chrome", down=None)]))
        else:       # a pod machine: cream, a chrome lever over its head, a tank of water at its side, its pods on top
            looks.append((tex, foot + spouts + [
                el((2, 1.5, 9.5, 11.75, 9, 15), "#body", up=None), el((2, 9, 3.5, 14, 12.5, 11), "#body", north="#head"),
                el((2, 9, 11, 11.75, 12.5, 15), "#body"),
                el((12, 1.5, 9.5, 14, 9, 15), None, **c(AQUA)), el((12, 9, 11, 14, 11.5, 15), None, **c(AQUA)),
                el((12, 11.5, 11, 14, 12.25, 15), "#chrome"),
                el((3.5, 12.5, 4.5, 4.5, 13.25, 9), "#chrome", down=None), el((11.5, 12.5, 4.5, 12.5, 13.25, 9), "#chrome", down=None),
                el((3.5, 12.5, 2.75, 12.5, 13.25, 4.5), "#chrome"),
                *[el((3 + n * 2.2, 12.5, 12, 4.6 + n * 2.2, 13.75, 13.6), None, **c(colour, METAL))
                  for n, colour in enumerate((RED, PURPLE, GREEN, YELLOW))]]))
        k.model2(f"coffee_machine_{i}", *looks[i])
    white = {"cup": porcelain, "top": P("mug_coffee", mug_top)}
    for n, x in enumerate((11.5, 8, 4.5)):  # (the first slot under the spout to the left of whoever faces it)
        k.model2(f"coffee_machine_cup_{n}", white, [
            el((x - 1.25, 1.75, 4.75, x + 1.25, 4.75, 7.25), "#cup", up=whole("#top")),
            el((x - 1.75, 2.25, 5.6, x - 1.25, 4.25, 6.4), "#cup", east=None)])
    parts_file(k, "coffee_machine", [p for f, y in ROT.items() for p in
                                     [({"facing": f, "style": str(i)}, f"coffee_machine_{i}", y) for i in (0, 1)]
                                     + [({"facing": f, f"has_bottle_{n}": "true"}, f"coffee_machine_cup_{n}", y) for n in range(3)]])

    # ---- the desk phone: a wedge that leans toward its user; the handset lies down their left (east), its cord curls
    # round behind. The picture of the top lies as a top's does: its first row is the row nearest the user.
    def pad(body, key):
        def draw(put, rnd):
            fill(put, rnd, body, 2)
            rect(put, 1, 11, 9, 15, (18, 24, 30))
            rect(put, 2, 12, 8, 14, (150, 206, 190))
            rect(put, 5, 13, 7, 14, (70, 110, 104))
            for row in range(4):
                for col in range(3):
                    rect(put, 1 + col * 3, 1 + row * 2 + row // 2, 3 + col * 3, 2 + row * 2 + row // 2, key)
            put(1, 1, (90, 200, 110))
            put(2, 1, (90, 200, 110))
            put(7, 1, (214, 74, 64))
            put(8, 1, (214, 74, 64))
        return draw

    lean = ("x", -22.5, (8, 0.75, 4))
    for i, (body, key) in enumerate((((44, 46, 52), (200, 204, 210)), ((206, 208, 210), (92, 98, 108)),
                                     ((214, 204, 178), (120, 106, 82)), ((52, 72, 106), (210, 216, 226)))):
        tex = {"body": P(f"phone_body_{i}", flat(body, 2)), "pad": P(f"phone_pad_{i}", pad(body, key)),
               "handset": P(f"phone_handset_{i}", flat(dark(body, -14 if i else 14), 2)), "cord": P(f"phone_cord_{i}", flat(dark(body, -26 if i else 20), 6))}
        slab = [el((4, 0.75, 4, 11.5, 2, 11.75), "#body", up=whole("#pad"))]
        handset = [el((9.35, 2.25, 4.75, 11.15, 3.25, 11), "#handset"),                   # its grip, and the ear and the
                   el((9.1, 1.9, 4.25, 11.4, 3, 6.25), "#handset"), el((9.1, 1.9, 9.5, 11.4, 3, 11.5), "#handset")]  # mouth ends
        cord = [el((11.6 + 0.3 * (n % 2), 0, 4.75 + n * 1.0, 12.1 + 0.3 * (n % 2), 0.6 + 0.15 * (n % 2), 5.45 + n * 1.0), "#cord") for n in range(6)]
        k.model2(f"desk_phone_{i}", tex, [el((4.25, 0, 4.25, 11.25, 0.9, 11), "#body"), el((4.5, 0.9, 8.75, 11, 2.4, 11), "#body")]
                 + about(slab + handset, lean) + cord)
    states_file(k, "desk_phone", lambda s: "desk_phone_" + s["style"])

    # ---- the conference phone: three lobes, a speaker in each, round a ring of keys and a small lit screen
    def ring(put, rnd):
        fill(put, rnd, (48, 50, 56), 1)
        for x, y in ((3, 2), (6, 1), (9, 1), (12, 2), (2, 5), (13, 5), (2, 8), (13, 8), (3, 11), (12, 11)):
            rect(put, x, y, x + 2 if x < 13 else 15, y + 2, (150, 154, 162))
        rect(put, 7, 12, 9, 14, (90, 200, 110))

    def mesh(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (28, 30, 34) if x % 2 and y % 2 else (70, 74, 82))

    def readout(put, rnd):
        fill(put, rnd, (120, 206, 190), 2)
        for y, w in ((4, 11), (8, 7), (11, 9)):
            rect(put, 3, y, 3 + w, y + 1, (30, 66, 64))

    ctex = {"case": P("speaker_case", flat((48, 50, 56), 1)), "ring": P("speaker_ring", ring), "mesh": P("speaker_mesh", mesh),
            "screen": P("speaker_screen", readout)}
    lobes = []
    for at in (3, 8, 13):  # (at 67 degrees either side of the front, and straight behind: 112, 112 and 135 apart)
        for b, up in (((6, 0, 3.3, 10, 1.8, 8), "#case"), ((6.75, 0, 2.6, 9.25, 1.6, 3.3), "#case"), ((6.5, 1.8, 3.7, 9.5, 2, 6.5), whole("#mesh"))):
            box, rot = round_about(b, at)
            lobes.append(el(box, "#case", up=up, down=None, rot=rot if rot[1] else None))
    middle = [el((5.25, 0, 5.25, 10.75, 2.5, 10.75), "#case", up=whole("#ring")),
              el((5.35, 0, 5.35, 10.65, 2.35, 10.65), "#case", down=None, rot=("y", 45, (8, 8, 8))),
              el((6.25, 2.5, 7, 9.75, 2.9, 9), "#case", up=("#screen", (0, 0, 16, 16)), glow=False)]
    k.model2("conference_phone", ctex, lobes + middle)
    states_file(k, "conference_phone", lambda s: "conference_phone")

    # ---- the hand dryer: a white case with rounded shoulders, its nozzle down, a chrome button that is lit round
    dtex = {"case": P("dryer_case", flat((232, 234, 236), 2)), "chrome": chrome, "black": black, "plain": plain}
    k.model2("hand_dryer", dtex, [
        el((4, 1.5, 12, 12, 9, 16), "#case", south=None), el((4.75, 2, 11, 11.25, 8.5, 12), "#case", south=None),
        el((4.75, 9, 12.75, 11.25, 10, 16), "#case", south=None, down=None),
        el((6, 0.5, 11.75, 10, 1.5, 14.75), "#chrome", down="#black"),
        el((7, 5, 10.75, 9, 7, 11), None, **c(METAL, METAL)), el((7.5, 5.5, 10.7, 8.5, 6.5, 10.8), None, **{**c(BLUE), "south": None, "up": None, "down": None, "west": None, "east": None})])
    states_file(k, "hand_dryer", lambda s: "hand_dryer")

    # ---- the desk's clutter
    def sheets(put, rnd):  # a page as it lies: lines of print, whichever rows show
        for y in range(16):
            for x in range(16):
                put(x, y, (176, 180, 188) if y % 3 == 1 and 2 < x < 13 - (y * 5) % 4 else (242, 242, 236))

    wire = {"wire": P("tray_wire", flat((52, 54, 60), 3)), "page": P("tray_page", sheets), "plain": plain}
    trays = []
    for n, y in enumerate((0, 2.5, 5)):
        trays += [el((4, y, 3.5, 12, y + 0.25, 12.5), "#wire"), el((4, y + 0.25, 3.5, 4.25, y + 1, 12.5), "#wire", down=None),
                  el((11.75, y + 0.25, 3.5, 12, y + 1, 12.5), "#wire", down=None), el((4.25, y + 0.25, 12.25, 11.75, y + 1, 12.5), "#wire", down=None)]
        deep = (1, 0.5, 0.75)[n]
        off = (0, 0.3, -0.2)[n]
        trays.append(el((4.75 + off, y + 0.25, 3.75 + off, 11.25 + off, y + 0.25 + deep, 11.75 + off), None, up="#page", **{f: cell("#plain", CREAM) for f in ("north", "south", "west", "east")}))
    trays += [el((x, 0.25, z, x + 0.25, 5, z + 0.25), "#wire", up=None, down=None) for x in (4, 11.75) for z in (5, 11)]
    k.model2("paper_tray", wire, trays)
    states_file(k, "paper_tray", lambda s: "paper_tray")

    pens = [(5, 8, 6, BLUE), (6.2, 8.4, 6.5, RED), (5.4, 9.4, 5.6, YELLOW), (6.5, 9.6, 6.2, CHARCOAL)]
    k.model2("desk_organiser", {"pot": P("tray_wire", flat((52, 54, 60), 3)), "page": wire["page"], "plain": plain}, [
        el((4.5, 0, 7.5, 7.5, 3.75, 10.5), "#pot", up=cell("#plain", CHARCOAL)),
        *[el((x, 3.75, z, x + 0.6, high, z + 0.6), None, **c(colour, CREAM)) for x, z, high, colour in pens],
        el((8.25, 0, 5.5, 12, 0.75, 9.75), None, **c(YELLOW, STRAW)),                       # a pad of notes, its pencil on it
        el((8.75, 0.75, 6.5, 11.5, 1.1, 6.9), None, **c(ORANGE)),
        el((8.5, 0, 10.25, 10, 0.75, 11.75), None, **c(PINK)), el((10.4, 0, 10.25, 11.9, 0.5, 11.75), None, **c(AQUA))])
    states_file(k, "desk_organiser", lambda s: "desk_organiser")

    for i, colour in enumerate(((238, 236, 228), (62, 104, 160), (186, 66, 56), (60, 64, 72))):
        def top(put, rnd, colour=colour):
            for y in range(16):
                for x in range(16):
                    d = min(x, y, 15 - x, 15 - y)
                    put(x, y, dark(colour, 10) if d < 3 else (84, 54, 34) if d < 5 else (112, 74, 46))
        k.model2(f"mug_{i}", {"mug": P(f"mug_{i}", flat(colour, 2)), "top": P(f"mug_top_{i}", top)}, [
            el((6.75, 0, 6.75, 9.5, 3, 9.5), "#mug", up=whole("#top")),
            el((6, 0.6, 7.75, 6.75, 1, 8.5), "#mug", east=None), el((6, 2, 7.75, 6.75, 2.4, 8.5), "#mug", east=None),
            el((5.75, 0.6, 7.75, 6, 2.4, 8.5), "#mug")])
    states_file(k, "mug", lambda s: "mug_" + s["style"])

    def lying(colours):  # folders one on another, none of them square to the next: a card cover over and under its papers
        out, y = [], 0
        for n, colour in enumerate(colours):
            dx, dz = (0, 0.5, -0.4, 0.3)[n], (0.3, -0.5, 0.4, 0)[n]
            x0, z0 = 4.5 + dx, 4.5 + dz
            out += [el((x0, y, z0, x0 + 7, y + 0.25, z0 + 8), None, **c(colour)),
                    el((x0 + 0.4, y + 0.25, z0 + 0.4, x0 + 6.9, y + 0.9, z0 + 7.6), None, **c(CREAM)),
                    el((x0, y + 0.9, z0, x0 + 7, y + 1.15, z0 + 8), None, **c(colour)),
                    el((x0, y + 0.25, z0, x0 + 0.25, y + 0.9, z0 + 8), None, **c(colour))]
            y += 1.15
        return out

    def standing(colours):  # ring binders on end, their backs to the sitter: a label and a finger hole on each
        out = []
        for n, colour in enumerate(colours):
            x0 = 4 + n * 2
            out += [el((x0, 0, 5, x0 + 1.9, 7.75, 12), None, **c(colour, CREAM)),
                    el((x0 + 0.4, 4, 4.9, x0 + 1.5, 6.75, 5), None, north=cell("#plain", CREAM)),
                    el((x0 + 0.6, 1.25, 4.9, x0 + 1.3, 2, 5), None, north=cell("#plain", CHARCOAL))]
        return out

    for i, look in enumerate((lying((BLUE, CORK, GREEN)), standing((BLUE, BLUE, RED, CHARCOAL)),
                              lying((CORK, RED, CORK, AQUA)), standing((GREEN, SLATE, SLATE, ORANGE)))):
        k.model2(f"folder_stack_{i}", {"plain": plain}, look)
    states_file(k, "folder_stack", lambda s: "folder_stack_" + s["style"])

    # the lamp: a foot at the back of the desk, an arm that leans back and one that reaches forward, a shade over the work
    for name, bulb in (("on", (255, 236, 176)), ("off", (196, 192, 178))):
        ltex = {"shade": P("lamp_shade", flat((46, 92, 82), 2)), "metal": chrome, "bulb": P("lamp_bulb_" + name, flat(bulb, 1)), "black": black}
        shade = [el((5, 8.5, 3.5, 11, 10, 8.5), "#shade", down=None), el((6.5, 10, 4.75, 9.5, 11, 7.25), "#shade", down=None),
                 el((5, 8.25, 3.5, 11, 8.5, 8.5), "#shade", up=None, down="#shade"),
                 el((5.75, 8, 4.25, 10.25, 8.25, 7.75), None, glow=name == "on", up=None, **{f: "#bulb" for f in ("north", "south", "west", "east", "down")})]
        k.model2("desk_lamp_" + name, ltex, [
            el((5.5, 0, 8.5, 10.5, 0.75, 13), "#shade", down="#black"), el((7.4, 0.75, 10, 8.6, 1.5, 11.5), "#metal", down=None),
            el((7.6, 1.25, 10.4, 8.4, 6.75, 11.2), "#metal", down=None, rot=("x", 22.5, (8, 1.25, 10.8))),
            el((7.55, 6, 12, 8.45, 7.2, 13.2), "#black"),
            el((7.7, 6.4, 6.4, 8.3, 7, 12.6), "#metal", rot=("x", 22.5, (8, 6.6, 12.6)))] + shade)
    states_file(k, "desk_lamp", lambda s: "desk_lamp_on" if s["lit"] == "true" else "desk_lamp_off")


def door_models(k, name, tex, leaf, is_open, x0, x1):
    """One half of a door, both hands of it, from the shut leaf of a left-hand one in the game's own frame: facing east, the
    leaf at x x0 to x1, its hinge at z 0. An open leaf is given a half turn about its own middle (the blockstate swings it round)."""
    if is_open:
        c0 = (x0 + x1) / 2
        opp = {"west": "east", "east": "west", "north": "south", "south": "north"}
        leaf = [dict(e, **{"from": [2 * c0 - e["to"][0], e["from"][1], 16 - e["to"][2]], "to": [2 * c0 - e["from"][0], e["to"][1], 16 - e["from"][2]],
                           "faces": {opp.get(f, f): v for f, v in e["faces"].items()}}) for e in leaf]
    for hinge in ("left", "right"):
        shown = leaf if hinge == "left" else [
            dict(e, **{"from": [e["from"][0], e["from"][1], 16 - e["to"][2]], "to": [e["to"][0], e["to"][1], 16 - e["from"][2]],
                       "faces": {{"north": "south", "south": "north"}.get(f, f): v for f, v in e["faces"].items()}}) for e in leaf]
        k.model2(f"{name}_{hinge}" + ("_open" if is_open else ""), tex, shown)


def door_file(k, door):
    """A door's blockstate file, turned as the game's own doors' files turn theirs."""
    variants = {}
    for f, y in {"east": 0, "south": 90, "west": 180, "north": 270}.items():
        for half, hinge, is_open in itertools.product(HALVES, ("left", "right"), BOOL):
            turn = (y + (0 if is_open == "false" else 90 if hinge == "left" else 270)) % 360
            look = {"model": f"{MODID}:block/{door}_{half}_{hinge}" + ("_open" if is_open == "true" else "")}
            variants[f"facing={f},half={half},hinge={hinge},open={is_open}"] = dict(look, **({"y": turn} if turn else {}))
    k.write(os.path.join(k.ASSETS, "blockstates", door + ".json"), {"variants": variants})


def washroom(k):
    P = k.picture
    plain, chrome = P("room_swatches", sheet(SWATCHES, swatch)), k.block_texture("chrome")
    alu = P("office_alu", flat((186, 190, 196), 3))
    z0, z1 = FRONT_Z
    for prefix, (_, colour) in STALL_COLOURS.items():
        def board(put, rnd):    # a laminate: one flat colour, the faintest speckle in it
            for y in range(16):
                for x in range(16):
                    put(x, y, dark(colour, rnd.choice((-3, -1, 0, 0, 1, 3))))

        def leaf(put, rnd):     # a door's: the same, a dark line down each side where it meets the plates
            board(put, rnd)
            for y in range(16):
                for x in (0, 15):
                    put(x, y, dark(colour, -52))

        tex = {"board": P(prefix + "stall_board", board), "leaf": P(prefix + "stall_leaf", leaf), "alu": alu, "chrome": chrome, "plain": plain}

        def slab(b, low, closed, face="#board"):
            """An upright board: no face where its two halves meet, a strip of metal along its top, none on the sides `closed`."""
            x0, z0_, x1, z1_ = b
            none = dict.fromkeys(closed)
            if low:
                return [el((x0, 3, z0_, x1, 16, z1_), face, **dict(none, down="#alu", up=None))]
            return [el((x0, 0, z0_, x1, 12.5, z1_), face, **dict(none, down=None, up=None)), el((x0, 12.5, z0_, x1, 13, z1_), "#alu", **dict(none, down=None))]

        def foot(x, z):
            return [el((x - 0.5, 0.5, z - 0.5, x + 0.5, 3, z + 0.5), "#chrome", up=None, down=None), el((x - 1, 0, z - 1, x + 1, 0.5, z + 1), "#chrome")]

        for half in HALVES:
            low = half == "lower"
            # (one that goes on reaches both edges of its cell and shows no end there; the last one starts behind its plate)
            wall = slab((7, 0, 9, 16), low, ("north", "south"))
            last = slab((7, z1, 9, 16), low, ("north", "south"))
            plate = slab((0, z0, 16, z1), low, ("west", "east"))
            if low:
                wall += foot(8, 13)
                last += foot(8, 13) + foot(1.5, (z0 + z1) / 2) + foot(14.5, (z0 + z1) / 2)
            k.model2(f"{prefix}stall_panel_{half}", tex, wall)
            k.model2(f"{prefix}stall_panel_{half}_front", tex, plate + last)

            # The door, in the game's own frame for one: facing east (into the cubicle), so shut it stands at x 0, its
            # outer face to the west; its hinge at z 0 (a left-hand door; the right-hand one is this in a mirror).
            shut = slab((z0, 0, z1, 16), low, ("north", "south"), "#leaf")
            shut = [dict(e, faces=dict(e["faces"], north={"texture": "#alu"}, south={"texture": "#alu"})) for e in shut]
            for y in ((5, 13) if low else (9,)):          # its hinges
                shut.append(el((z0 - 0.25, y, 0, z1 + 0.25, y + 1.5, 0.75), "#chrome", north=None))
            for is_open in (False, True):
                leaf_ = list(shut)
                if low:                                   # the lock's plate outside, red or green in it; its bolt inside
                    leaf_ += [el((z0 - 0.25, 13, 12.5, z0, 16, 14.5), "#chrome", east=None, up=None), el((z1, 13, 12, z1 + 0.5, 15, 15), "#chrome", west=None)]
                else:
                    sign = cell("#plain", GREEN if is_open else RED)
                    leaf_ += [el((z0 - 0.25, 0, 12.5, z0, 1.5, 14.5), "#chrome", east=None, down=None),
                              el((z0 - 0.3, 0.1, 12.9, z0 - 0.25, 1.1, 14.1), None, west=sign)]
                door_models(k, f"{prefix}stall_door_{half}", tex, leaf_, is_open, z0, z1)
        states_file(k, prefix + "stall_panel", lambda s: f"{prefix}stall_panel_{s['half']}" + ("_front" if s["front"] == "true" else ""))
        door = prefix + "stall_door"
        door_file(k, door)
        # in the hand: both halves of each
        import json
        shape = lambda name: json.load(open(os.path.join(k.ASSETS, "models/block", name + ".json"), encoding="utf-8"))["elements"]
        tall_item(k, prefix + "stall_panel", tex, shape(f"{prefix}stall_panel_lower_front"), shape(f"{prefix}stall_panel_upper_front"))
        tall_item(k, door, tex, quarter_turn(shape(door + "_lower_left")), quarter_turn(shape(door + "_upper_left")))


def quarter_turn(elements):
    """The same boxes a quarter turn round, clockwise from above: what looked west looks north."""
    round_ = {"north": "east", "east": "south", "south": "west", "west": "north"}
    return [dict(e, **{"from": [16 - e["to"][2], e["from"][1], e["from"][0]], "to": [16 - e["from"][2], e["to"][1], e["to"][0]],
                       "faces": {round_.get(f, f): v for f, v in e["faces"].items()}}) for e in elements]


WRITERS.append(office_more)
WRITERS.append(washroom)


# ==== 5. cells, cold cabinets, racks, the works (2026-12-30) =====================================================
# Owner: "the didgy police cel bars that connect in middle - and the iron door thats on an edge. we can fig this will our
# own cell bars that sit at the edge of the block like the door."; "probably need chiller and freezer units for shops -
# butcher has alot of ice instead. can use chillers in grocery roo for drinks and chilled foods."; of factories, "can do
# controll areas revamp starage - and the "racks" in warehouse can be here too where appropriate - we can also make a better
# racking set of blocks to use in city-kit".
#
# THE BARS stand along the edge of their cell, three deep as a door is: round the middle of that depth (1.5) go bars a pixel
# and a half thick, four to a block at 2, 6, 10 and 14, so the spacing runs on over a joint; one flat strap across them at the
# middle of the block's height, and the door's own strap is at the same height. A corner is a kerb's (block/KerbBlock).
#
# WHAT IS KEPT COLD. The drinks cooler and the freezer cabinet are the chiller cabinet's size and stand in one line with it.
# A chest freezer and a serve-over counter join the next of their kind (block/CupboardRunBlock): nothing of the body has a
# face at the edge of the cell, and an end that joins nothing has its end panel. Their glass is a model of its own, part
# clear; the goods behind it are in another, so the game draws them first whichever way they are seen.
#
# THE RACK. An upright is a frame of two posts and the lattice between them in the middle of its cell; a beam cell has its
# deck's top at 16, so what stands in the cell over it stands on it. The upright draws the beams on to its posts.
def trimmed(elements, off=1.3):
    """Thin boxes cut from a sheet's square pictures, each face showing no more of its picture than its own shape: a strip
    of it as long and as high as the face is, not the whole of it pressed flat. (Down a side the middle rows, where the
    picture is; faces that show their picture within `off` of its shape are left as they are.)"""
    for e in elements:
        d = [b - a for a, b in zip(e["from"], e["to"])]
        for f, face in e["faces"].items():
            if "uv" not in face or face.get("rotation"):
                continue
            w, h = (d[0], d[2]) if f in ("up", "down") else (d[0], d[1]) if f in ("north", "south") else (d[2], d[1])
            u0, v0, u1, v1 = face["uv"]
            if u1 <= u0 or v1 <= v0 or min(w, h) <= 0:
                continue
            tight = ((u1 - u0) / w) / ((v1 - v0) / h)
            if tight > off:
                keep = (v1 - v0) / h * w
                u0 = u0 + ((u1 - u0) - keep) / 2
                u1 = u0 + keep
            elif tight < 1 / off:
                keep = (u1 - u0) / w * h
                v0 = v0 + ((v1 - v0) - keep) / 2
                v1 = v0 + keep
            face["uv"] = [round(q, 4) for q in (u0, v0, u1, v1)]
    return elements


def cold_box(colour):
    return f"p -> new {B_}FridgeBlock(p, 0, 2, 16, 16),\n                {piece(colour, 'METAL', CHILLER_LIGHT)}"


block("cell_bars", "Cell Bars", f"{B_}CellBarsBlock::new, KitBlocks::iron", dict(facing=FACING, shape=SHAPES),
      pools=["fittings/cell_bars"], item="cell_bars_inventory")
block("cell_door", "Cell Door", "", dict(facing=FACING, half=HALVES, hinge=["left", "right"], open=BOOL, powered=BOOL),
      pools=["fittings/cell_door"], loot_when={"half": "lower"}, item="cell_door_inventory")
ROWS[-1]["java"] = 'cellDoor("cell_door");'
for _kind in ("block", "item"):
    TAGS[f"minecraft/tags/{_kind}/doors"].append("cell_door")

block("drinks_cooler", "Drinks Cooler", cold_box("COLOR_BLACK"),
      dict(facing=FACING, half=HALVES), pools=["furniture/chiller"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="drinks_cooler_inventory")
block("freezer_cabinet", "Freezer Cabinet", cold_box("QUARTZ"),
      dict(facing=FACING, half=HALVES), pools=["furniture/freezer_cabinet"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="freezer_cabinet_inventory")
block("chest_freezer", "Chest Freezer", clutter((0, 0, 1, 16, 15.5, 15), "QUARTZ", "METAL", cls="CupboardRunBlock", more=", 3, 2"),
      dict(facing=FACING, left=BOOL, right=BOOL), pools=["furniture/freezer_chest"], furniture={"reconnect": True},
      item="chest_freezer_inventory")
GOODS = ["meat", "fish", "dairy"]
block("serve_over", "Serve-Over Counter", f"{B_}ServeOverBlock::new, {piece('QUARTZ', 'METAL', CHILLER_LIGHT)}",
      dict(facing=FACING, left=BOOL, right=BOOL, goods=GOODS), pools=["furniture/serve_over"], furniture={"reconnect": True},
      item="serve_over_inventory")

block("rack_upright", "Rack Upright", f"{B_}RackUprightBlock::new, {piece('COLOR_BLUE', 'METAL')}",
      dict(facing=FACING, left=BOOL, right=BOOL, foot=BOOL), pools=["fittings/rack_upright"], item="rack_upright_inventory")
block("rack_beam", "Rack Beam", f"{B_}ShelfTopBlock.Beam::new, {piece('COLOR_ORANGE', 'METAL')}", dict(facing=FACING),
      pools=["fittings/rack_beam"])
block("pallet", "Pallet", clutter((0.5, 0, 0.5, 15.5, 2.25, 15.5), "WOOD", "WOOD"), dict(facing=FACING), pools=["furniture/pallet"],
      tool="axe")
for _id, _name, _colour, _sound, _tool in (("boxed_pallet", "Pallet of Boxes", "WOOD", "WOOD", "axe"),
                                           ("sack_pallet", "Pallet of Sacks", "SAND", "WOOL", "axe"),
                                           ("drum_pallet", "Pallet of Drums", "COLOR_BLUE", "METAL", None)):
    block(_id, _name, clutter((0.25, 0, 0.25, 15.75, 16, 15.75), _colour, _sound, cls="ShelfTopBlock"), dict(facing=FACING),
          pools=["furniture/pallet_load"], tool=_tool, item=_id + "_0")

SCREEN_LIGHT = 5  # a control desk's screens and lamps: a glow on whoever sits there
block("control_desk", "Control Desk", clutter((0, 0, 0.5, 16, 16, 16), "METAL", "METAL", SCREEN_LIGHT), dict(facing=FACING),
      pools=["furniture/control_desk"], item="control_desk_0")
block("control_cabinet", "Control Cabinet", f"p -> new {B_}TallClutterBlock(p, 0, 3, 16, 16),\n                {piece('METAL', 'METAL', 2)}",
      dict(facing=FACING, half=HALVES), pools=["furniture/control_cabinet"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="control_cabinet_inventory")
block("conveyor", "Conveyor", f"{B_}ConveyorBlock::new, {piece('COLOR_BLACK', 'METAL')}", dict(facing=FACING, ahead=BOOL, behind=BOOL),
      pools=["furniture/conveyor"], furniture={"reconnect": True}, item="conveyor_inventory")
block("factory_press", "Factory Press", f"p -> new {B_}TallClutterBlock(p, 0.5, 3, 15.5, 16),\n                {piece('COLOR_GREEN', 'METAL', 3)}",
      dict(facing=FACING, half=HALVES), pools=["furniture/factory_machine"], furniture={"layout": TALL},
      loot_when={"half": "lower"}, item="factory_press_inventory")

# Cars made of blocks for a car park's bays, whole, and wrecked for a ruined one's (owner, 2026-12-30: "can we swap put the
# blocky cars? and have wreacked/rusted ones in apocalypse"). They are drawn in scripts/car_blocks.py, from the car a
# player drives. Two blocks and four long, a little over two wide: the ground beside both and behind the tail is held (light
# blocks of level 0, CityWorld's own way), the row before the nose is not, since in a bay the bumper hangs over its end.
CAR_CELLS = [{"props": {"part": "front"}}, {"back": 1, "props": {"part": "back"}}] + [
    {"right": x, "back": z, "block": "minecraft:light", "props": {"level": "0"}}
    for x, z in ((-1, 0), (1, 0), (-1, 1), (1, 1), (-1, 2), (0, 2), (1, 2))]
# (mostly cars: with even weights a generated city's car parks held two vans to a car, 2026-12-30)
CAR_SAYS = {"car": {"layout": CAR_CELLS}, "van": {"layout": CAR_CELLS, "weight": 0.25}}
for _id, _name, _class in (("car", "Car", ""), ("van", "Van", ", true")):  # (true: a van's box in place of a cabin)
    _java = "p -> new " + B_ + "{}(p" + _class + "),\n                p -> piece(p, MapColor.METAL, SoundType.METAL, 0).strength(2.0F, 4.0F)"
    block("parked_" + _id, "Parked " + _name, _java.format("CarShellBlock"), dict(facing=FACING, part=["front", "back"]),
          pools=["fittings/block_car"], furniture=CAR_SAYS[_id], loot_when={"part": "front"})
    block("wrecked_" + _id, "Wrecked " + _name, _java.format("WreckedCarBlock"), dict(facing=FACING, part=["front", "back"], askew=BOOL),
          pools=["fittings/block_car_wreck"], furniture=CAR_SAYS[_id], loot_when={"part": "front"})


def drawn(name):
    """A picture another family draws (every family is drawn, whatever the order)."""
    return f"{MODID}:block/{name}"


def strips(put, x0, x1, c, by=12):  # an upright bar as it takes the light: bright down one side, dark down the other
    for x in range(x0, x1):
        for y in range(16):
            put(x, y, dark(c, by if (x - x0) % 4 == 1 else -by if (x - x0) % 4 == 3 else 0))


def cage(k):
    P = k.picture
    steel_ = (124, 130, 138)

    def bar(put, rnd):
        strips(put, 0, 16, steel_)

    def strap(put, rnd):  # a flat bar: lit along its top, a rivet at each upright
        for y in range(16):
            for x in range(16):
                put(x, y, dark(steel_, (8 if y % 4 == 3 else -14 if y % 4 == 0 else -4) + rnd.randint(-2, 2)))
        for x in (2, 6, 10, 14):
            put(x, 8, dark(steel_, 40))

    def lock(put, rnd):  # the lock's plate: a keyhole, a screw at each corner
        fill(put, rnd, (150, 154, 160), 2)
        frame(put, 0, 0, 16, 16, (104, 108, 116))
        for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)):
            rect(put, x - 1, y - 1, x + 1, y + 1, (92, 96, 104))
        rect(put, 6, 5, 10, 8, (24, 25, 30))
        rect(put, 7, 8, 9, 12, (24, 25, 30))

    tex = {"bar": P("cell_bar", bar), "strap": P("cell_strap", strap), "frame": P("cell_frame", flat(dark(steel_, -10), 3)), "lock": P("cell_lock", lock)}
    MID, HALF, LOW, HIGH = 1.5, 0.75, 7.25, 8.75  # where the bars stand, how thick they are, the strap's height
    post = lambda x, z: el((x - HALF, 0, z - HALF, x + HALF, 16, z + HALF), "#bar")
    flat_ = lambda x0, z0, x1, z1, **no: el((x0, LOW, z0, x1, HIGH, z1), "#strap", **no)
    along = [post(x, MID) for x in (6, 10, 14)]
    straight = [post(2, MID)] + along + [flat_(0, 0.5, 16, 2.5)]
    # an inner corner: a second run down the side to the left of whoever looks out through the first (its west), one post for both
    inner = ([post(MID, MID)] + along + [post(MID, z) for z in (6, 10, 14)]
             + [flat_(0.5, 0.5, 16, 2.5), flat_(0.5, 2.5, 2.5, 16, north=None)])
    # an outer one: only the post where the two runs beside it meet, and what is left of their straps
    outer = [post(MID, MID), flat_(0, 0.5, 2.5, 2.5), flat_(0.5, 0, 2.5, 0.5, south=None)]
    k.model2("cell_bars", tex, straight)
    k.model2("cell_bars_inner_left", tex, inner)
    k.model2("cell_bars_inner_right", tex, mirror_x(inner))
    k.model2("cell_bars_outer_left", tex, outer)
    k.model2("cell_bars_outer_right", tex, mirror_x(outer))
    k.model2("cell_bars_inventory", tex, lifted(straight, dz=8 - MID))
    states_file(k, "cell_bars", lambda s: "cell_bars" + ("" if s["shape"] == "straight" else "_" + s["shape"]))

    # the door: the game's own frame for one (facing east, shut at x 0 to 3, the hinge at z 0)
    for half in HALVES:
        low = half == "lower"
        leaf = [el((0, 0, z, 3, 16, z + 2), "#frame", **({"up": None} if low else {"down": None})) for z in (0, 14)]
        leaf += [el((MID - HALF, 0, z - HALF, MID + HALF, 16, z + HALF), "#bar", up=None, down=None) for z in (5, 8, 11)]
        leaf.append(el((0.5, LOW, 2, 2.5, HIGH, 14), "#strap", north=None, south=None))
        leaf.append(el((0, 0, 2, 3, 2.5, 14) if low else (0, 13.5, 2, 3, 16, 14), "#frame", north=None, south=None))
        leaf += [el((-0.25, y, 0, 3.25, y + 2, 1), "#strap", north=None) for y in ((3.5,) if low else (10.5,))]  # the hinge
        if low:
            leaf.append(el((-0.25, 10.25, 10, 3.25, 15.25, 14.5), "#frame", west=whole("#lock"), east=whole("#lock")))
        for is_open in (False, True):
            door_models(k, f"cell_door_{half}", tex, leaf, is_open, 0, 3)
    door_file(k, "cell_door")
    path = os.path.join(k.ASSETS, "blockstates/cell_door.json")
    import json
    looks = json.load(open(path, encoding="utf-8"))["variants"]  # (the game's file for a door does not ask whether it is powered)
    k.write(path, {"variants": {f"{state},powered={p}": look for state, look in looks.items() for p in BOOL}})
    read = lambda name: json.load(open(os.path.join(k.ASSETS, "models/block", name + ".json"), encoding="utf-8"))["elements"]

    def shape(name):  # (a face seen from above or below takes its picture where the turned box lies, not where it lay before)
        boxes = read(name)
        for box in boxes:
            for face in ("up", "down"):
                box["faces"].get(face, {}).pop("uv", None)
        return boxes
    tall_item(k, "cell_door", tex, lifted(quarter_turn(shape("cell_door_lower_left")), dz=-6.5), lifted(quarter_turn(shape("cell_door_upper_left")), dz=-6.5))


def tall_looks(k, bid, tex, looks, layer=None, by=1.0):
    """A two-high piece drawn whole, in several looks dealt by where it stands; the first is what is in the hand."""
    for i, look in enumerate(looks):
        cut = halves(look)
        for half in HALVES:
            k.model2(f"{bid}_{half}_{i}", tex, cut[half], layer=layer)
        if i == 0:
            tall_item(k, bid, tex, cut["lower"], cut["upper"], layer=layer, by=by)
    states_file(k, bid, lambda s: [f"{bid}_{s['half']}_{i}" for i in range(len(looks))])


FROZEN = [(214, 72, 54), (238, 178, 60), (92, 158, 78), (232, 128, 60), (120, 84, 160), (70, 120, 190), (196, 60, 96), (150, 104, 66),
          (96, 170, 76), (244, 206, 84), (236, 132, 52), (222, 190, 120), (170, 60, 70), (90, 70, 130), (206, 226, 236), (120, 180, 200)]


def cold(k):
    P = k.picture
    plain, chrome = P("room_swatches", sheet(SWATCHES, swatch)), k.block_texture("chrome")

    def bottle_(i):
        return [(110, 62, 30), (238, 142, 40), (104, 178, 70), (206, 232, 240), (150, 40, 70), (240, 214, 80), (66, 140, 196), (232, 236, 232)][i]

    def bottles_(put, rnd):  # eight soft drinks: a shoulder, a bright band round the middle, what is in it below
        for i in range(8):
            c, x0, y0 = bottle_(i), (i % 4) * 4, (i // 4) * 8
            band = bottle_((i * 3 + 2) % 8)
            for y in range(8):
                for x in range(4):
                    v = k.mix(c, (255, 255, 255), 0.35) if y == 0 else band if y in (3, 4) else k.mix(band, (255, 255, 255), 0.6) if y == 2 else c
                    put(x0 + x, y0 + y, dark(v, 30 if x == 0 else -20 if x == 3 else 0))

    def cans_(put, rnd):  # sixteen: a bright rim, a colour, a pale swoosh or a dot
        for i, c in enumerate(SWATCHES):
            x0, y0 = (i % 4) * 4, (i // 4) * 4
            for y in range(4):
                for x in range(4):
                    v = (212, 216, 222) if y == 0 else k.mix(c, (255, 255, 255), 0.7) if (x + y == 4 if i % 2 else (x in (1, 2) and y == 2)) else c
                    put(x0 + x, y0 + y, dark(v, -18 if x == 3 else 12 if x == 0 else 0))

    def frozen_(put, rnd):  # eight boxes with a picture of what is in them, eight bags crimped at the top
        for i, c in enumerate(FROZEN):
            x0, y0 = (i % 4) * 4, (i // 4) * 4
            for y in range(4):
                for x in range(4):
                    if i < 8:
                        v = (222, 238, 246) if y == 0 else c if not (x in (1, 2) and y in (1, 2)) else k.mix(c, (255, 244, 214), 0.7 if (x + y) % 2 else 0.45)
                    else:
                        v = (236, 244, 248) if y == 0 else k.mix(c, (244, 248, 250), 0.55) if (x * 3 + y * 5 + i) % 4 == 0 else c
                    put(x0 + x, y0 + y, dark(v, -14 if y == 3 else 0))

    def bubbles(put, rnd):  # the cooler's lit head: a deep colour, bubbles rising across it
        for y in range(16):
            for x in range(16):
                put(x, y, k.mix((30, 96, 170), (84, 190, 226), (x + 2 * (y % 4)) / 24.0))
        for x, y in ((1, 1), (4, 2), (5, 0), (8, 1), (11, 2), (12, 0), (14, 1)):
            for up in range(0, 16, 4):
                put(x, up + y, (226, 246, 252))

    def flakes(put, rnd):  # the freezer's: white, small blue crystals along it
        for y in range(16):
            for x in range(16):
                put(x, y, (238, 248, 254))
        for x0 in (1, 6, 11):
            for up in range(0, 16, 4):
                for x, y in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)):
                    put(x0 + x, up + y, (92, 164, 218))

    def frost(low):  # a freezer's glass: clear, frosted white in from its outer corners
        def draw(put, rnd):
            for y in range(16):
                for x in range(1, 15):
                    d = min(x - 1, 14 - x) + ((15 - y) if low else max(0, y - 4))
                    if y >= (0 if low else 4) and (d < 3 or (d < 6 and (x + y) % 2) or (d < 9 and x % 3 == 0 and y % 3 == 0)):
                        put(x, y, dark((236, 246, 252), rnd.randint(-6, 4)))
            for x, y in ((7, 7), (8, 6), (9, 5), (10, 4)):
                put(x, y + (0 if low else 5), (246, 252, 255))
        return draw

    def tray_edge(put, rnd):  # a wire shelf's front, a ticket here and there
        for y in range(16):
            for x in range(16):
                put(x, y, (236, 226, 150) if x % 6 in (2, 3) else (120, 126, 134))

    ctex = {"case": P("cooler_case", flat((40, 42, 49), 2)), "wire": P("cooler_wire", tray_edge), "glass": drawn("chiller_glass"), "grille": drawn("chiller_grille"),
            "lit": drawn("chiller_back"), "chrome": chrome, "head": P("cooler_head", bubbles), "drinks": P("drink_bottles", bottles_), "cans": P("drink_cans", cans_), "plain": plain}
    ftex = {"case": drawn("shelf_white"), "wire": ctex["wire"], "glass": P("frost_lower", frost(True)), "glass_up": P("frost_upper", frost(False)), "grille": ctex["grille"],
            "lit": ctex["lit"], "chrome": chrome, "head": P("freezer_head", flakes), "frozen": P("frozen_foods", frozen_), "plain": plain}

    SHELVES = [3.25, 8.5, 13.75, 19, 24.25]

    def case(upper_glass):
        """The cabinet, 30 high: a kick plate, two sides, a lit back, four wire shelves over the floor, the door, the lit head."""
        return ([el((0, 0, 2.5, 16, 2.75, 16), "#case", north="#grille"), el((0, 2.75, 2.5, 0.75, 27.25, 16), "#case", up=None, down=None),
                 el((15.25, 2.75, 2.5, 16, 27.25, 16), "#case", up=None, down=None), el((0, 27.25, 1.5, 16, 30, 16), "#case"),
                 el((0.75, 2.75, 15.25, 15.25, 27.25, 15.75), None, glow=True, north="#lit"), el((0.75, 2.75, 15.75, 15.25, 27.25, 16), None, south="#case"),
                 el((0, 2.75, 1.5, 1, 27.25, 2.5), "#case", up=None), el((15, 2.75, 1.5, 16, 27.25, 2.5), "#case", up=None), el((1, 2.75, 1.5, 15, 3.5, 2.5), "#case", west=None, east=None),
                 el((1, 3.5, 1.9, 15, 16, 2.1), None, north="#glass"), el((1, 16, 1.9, 15, 27.25, 2.1), None, north=upper_glass),
                 el((0.5, 27.6, 1.4, 15.5, 29.6, 1.5), None, glow=True, north=("#head", (0, 0, 16, 2))),
                 el((13.75, 9, 0.75, 14.5, 22, 1.5), "#chrome")]
                + [el((0.75, y - 0.5, 3.5, 15.25, y, 15.25), "#case", north="#wire", west=None, east=None) for y in SHELVES])

    def drinks(y, order):
        out = []
        for i, c in enumerate(order):
            x = 1.1 + i * 2.38
            if c < 8:   # a bottle, its neck and its cap; another behind it
                out += [el((x, y, z, x + 2, y + 3.3, z + 2), None, up=cell("#plain", CREAM), **{f: upright("#drinks", c) for f in ("north", "west", "east")}) for z in (4.25, 7)]
                out.append(el((x + 0.6, y + 3.3, 4.85, x + 1.4, y + 4.4, 5.65), None, **cells("#plain", (RED, CREAM, BLUE, GREEN)[c % 4])))
            else:       # a can, a row of them behind it
                out += [el((x, y, z, x + 2, y + 2.8, z + 2), None, up=cell("#plain", METAL), **{f: cell("#cans", c - 8) for f in ("north", "west", "east")}) for z in (4.25, 6.5)]
        return out

    # (a number under 8 is a bottle of that kind; from 8 on, a can)
    stock = [[(0, 0, 0, 1, 1, 1), (2, 2, 3, 3, 6, 6), (8, 8, 11, 11, 10, 10), (4, 4, 5, 5, 3, 3), (9, 9, 16, 16, 20, 20)],
             [(3, 3, 3, 3, 6, 6), (1, 1, 5, 5, 0, 0), (17, 17, 17, 9, 9, 9), (7, 7, 2, 2, 2, 4), (11, 11, 8, 8, 12, 12)],
             [(5, 5, 1, 1, 2, 2), (0, 0, 0, 4, 4, 4), (10, 10, 20, 20, 8, 8), (6, 6, 6, 3, 3, 3), (16, 16, 9, 9, 17, 17)]]
    tall_looks(k, "drinks_cooler", ctex, [case("#glass") + [e for y, row in zip(SHELVES, shelf) for e in drinks(y, row)] for shelf in stock], layer="minecraft:cutout")

    def frozen(y, kind, order):
        out = []
        low = y == SHELVES[-1]  # (less room under the head)
        if kind == "boxes":    # packets on end
            out = [el((1.05 + i * 3.5, y, 4, 4.35 + i * 3.5, y + (2.8 if low else 4.2), 9.5), None, **cells("#frozen", c)) for i, c in enumerate(order)]
        elif kind == "flat":   # flat boxes in piles
            for i, c in enumerate(order):
                x = 1.1 + i * 4.7
                out += [el((x + 0.2 * (j % 2), y + j * 1.3, 4, x + 4.2 + 0.2 * (j % 2), y + (j + 1) * 1.3 - 0.1, 9), None, **cells("#frozen", c)) for j in range(2 if low else 3)]
        else:                  # bags, leaning back
            for i, c in enumerate(order):
                x = 1.05 + i * 3.5
                out += [el((x, y, 4.2, x + 3.2, y + (2.6 if low else 3.8), 6.2), None, **cells("#frozen", c)), el((x + 0.3, y, 6.6, x + 3.5, y + (2.2 if low else 3.4), 8.4), None, **cells("#frozen", c))]
        return trimmed(out)

    stock = [[("bags", (8, 8, 9, 9)), ("boxes", (0, 0, 1, 1)), ("flat", (3, 3, 0)), ("bags", (11, 11, 10, 10)), ("boxes", (5, 5, 4, 4))],
             [("flat", (2, 6, 6)), ("bags", (14, 12, 12, 13)), ("boxes", (7, 7, 3, 3)), ("boxes", (2, 2, 1, 1)), ("flat", (5, 5, 4))],
             [("boxes", (4, 4, 6, 6)), ("flat", (1, 1, 7)), ("bags", (10, 10, 15, 15)), ("flat", (0, 2, 2)), ("bags", (8, 9, 9, 14))]]
    tall_looks(k, "freezer_cabinet", ftex, [case("#glass_up") + [e for y, (kind, row) in zip(SHELVES, shelf) for e in frozen(y, kind, row)] for shelf in stock], layer="minecraft:cutout")

    # ---- the chest freezer: a white tub, two panes that slide over each other on it
    def tub(put, rnd):  # its side: white, an icy band under the rim
        fill(put, rnd, (232, 236, 236), 2)
        for x in range(16):
            for y, c in ((4, (150, 200, 226)), (5, (96, 164, 208)), (6, (150, 200, 226))):
                put(x, y, c)
            put(x, 13, (196, 202, 204))

    def lining(put, rnd):  # inside: white, rimed
        for y in range(16):
            for x in range(16):
                put(x, y, dark((226, 238, 244), rnd.choice((-8, -4, 0, 0, 6))))

    def pane(put, rnd):  # part clear, a rime along its edges, a long streak
        for y in range(16):
            for x in range(16):
                rime = min(x, 15 - x, y, 15 - y)
                put(x, y, (232, 246, 252), 150 if rime == 0 else 104 if rime == 1 else 92 if (x + y) % 13 in (0, 1) else 44)

    xtex = {"tub": P("freezer_tub", tub), "lining": P("freezer_lining", lining), "rim": drawn("shelf_white"), "plinth": drawn("unit_plinth"),
            "alu": drawn("office_alu"), "frozen": ftex["frozen"], "plain": plain, "grille": ctex["grille"]}
    gtex = {"pane": P("freezer_pane", pane), "alu": xtex["alu"]}
    no_ends = dict(west=None, east=None)
    body = [el((0, 0, 2, 16, 1.5, 14), "#plinth", north="#grille", **no_ends),
            el((0, 1.5, 1, 16, 13.5, 2.5), "#tub", south="#lining", up=None, **no_ends), el((0, 1.5, 13.5, 16, 13.5, 15), "#tub", north="#lining", up=None, **no_ends),
            el((0, 3, 2.5, 16, 4, 13.5), None, up="#lining"), el((0, 13.5, 0.75, 16, 14.75, 2.75), "#rim", **no_ends), el((0, 13.5, 13.25, 16, 14.75, 15.25), "#rim", **no_ends)]
    end = [el((15, 0, 2, 16, 1.5, 14), None, east="#plinth"), el((15, 1.5, 1, 16, 13.5, 15), None, east="#tub"), el((15, 4, 2.5, 16, 13.5, 13.5), None, west="#lining"),
           el((15, 13.5, 2.75, 16, 14.75, 13.25), "#rim", north=None, south=None), el((15, 13.5, 0.75, 16, 14.75, 2.75), None, east="#rim"),
           el((15, 13.5, 13.25, 16, 14.75, 15.25), None, east="#rim")]

    def heap(piles, bags):
        """Flat boxes in piles: (x, z, how many, which); bags lying on them: (x, y, z, which, how it is turned)."""
        out = []
        for x, z, n, c in piles:
            out += [el((x + 0.15 * (j % 2), 4 + j * 1.5, z, x + 4.3 + 0.15 * (j % 2), 5.4 + j * 1.5, z + 4.6), None, **cells("#frozen", c)) for j in range(n)]
        for x, y, z, c, turn in bags:
            out.append(el((x, y, z, x + 4, y + 1.6, z + 3.2), None, rot=("y", turn, (x + 2, y, z + 1.6)), **cells("#frozen", c)))
        return trimmed(out)

    heaps = [heap([(1.2, 3, 5, 0), (1.2, 8.2, 4, 1), (6, 3, 4, 3), (6, 8.2, 5, 3), (10.4, 3, 3, 5), (10.4, 8.2, 3, 4)], [(10.6, 8.6, 3.4, 8, 22.5), (10.4, 8.6, 8.4, 9, -22.5), (10.7, 10.3, 6, 8, 0)]),
             heap([(1.2, 3, 3, 2), (1.2, 8.2, 3, 2), (6, 3, 5, 6), (6, 8.2, 4, 7), (10.4, 3, 5, 1), (10.4, 8.2, 5, 0)], [(1.4, 8.6, 3.6, 10, -22.5), (1.3, 8.6, 8.2, 11, 22.5), (1.5, 10.3, 5.8, 10, 0)]),
             heap([(1.2, 3, 4, 5), (1.2, 8.2, 5, 4), (6, 3, 2, 3), (6, 8.2, 2, 7), (10.4, 3, 4, 2), (10.4, 8.2, 4, 6)], [(6.2, 7.1, 3.2, 14, 22.5), (6.1, 7.1, 7, 12, 0), (6.3, 7.2, 9.6, 13, -22.5), (6.2, 8.8, 5.4, 15, 0)])]
    # the lids: the near one lies lower, each a pane in a frame with a grip
    lid = ([el((0.25, 14.75, 2, 8.75, 15, 14), None, up="#pane", down="#pane"), el((7.25, 15.15, 2, 15.75, 15.4, 14), None, up="#pane", down="#pane")]
           + [el((x, y, 2, x + 0.6, y + 0.4, 14), "#alu") for x, y in ((8.6, 14.7), (6.75, 15.1))])
    k.model2("chest_freezer_lid", gtex, lid, layer="minecraft:translucent")
    for i, h in enumerate(heaps):
        k.model2(f"chest_freezer_{i}", xtex, body + h)
    k.model2("chest_freezer_left", xtex, end)
    k.model2("chest_freezer_right", xtex, mirror_x(end))
    k.model2("chest_freezer_inventory", dict(xtex, **gtex), body + end + mirror_x(end) + heaps[0] + lid, layer="minecraft:translucent")
    parts = []
    for facing, y in ROT.items():
        parts += [({"facing": facing}, [f"chest_freezer_{i}" for i in range(3)], y), ({"facing": facing}, "chest_freezer_lid", y)]
        parts += [({"facing": facing, side: "false"}, f"chest_freezer_{side}", y) for side in ("left", "right")]
    parts_file(k, "chest_freezer", parts)

    # ---- the serve-over counter: trays on a chilled deck, a curved glass before them
    def cuts(put, rnd):  # sixteen things to eat, 4 by 4
        def one(i, at):
            for y in range(4):
                for x in range(4):
                    put((i % 4) * 4 + x, (i // 4) * 4 + y, at(x, y))
        red, fat = (176, 44, 46), (240, 214, 202)
        one(0, lambda x, y: fat if y == 0 or (x, y) in ((2, 2),) else dark(red, 14 if (x + y) % 3 == 0 else 0))                          # a steak
        one(1, lambda x, y: dark((198, 78, 74), (18, -14, 6)[(x * 2 + y * 3) % 3]))                                                       # mince
        one(2, lambda x, y: dark((186, 104, 84), 22 if x == 1 else -18 if x == 3 else 0))                                                 # sausages
        one(3, lambda x, y: (244, 236, 222) if x == 0 and y < 3 else dark((214, 120, 116), 10 if y == 1 else 0))                          # a chop and its bone
        one(4, lambda x, y: (238, 200, 188) if y % 2 else (188, 70, 66))                                                                  # bacon
        one(5, lambda x, y: dark((240, 206, 160), rnd.choice((-10, 0, 8))))                                                               # chicken
        one(6, lambda x, y: (250, 196, 160) if (x + y) % 3 == 0 else (238, 124, 78))                                                      # salmon
        one(7, lambda x, y: (76, 96, 116) if y == 0 else (152, 172, 186) if y == 1 else (206, 218, 226) if y == 2 else (232, 238, 240))   # a fish's side
        one(8, lambda x, y: (252, 206, 184) if (x + y) % 2 else (240, 146, 118))                                                          # prawns
        one(9, lambda x, y: dark((212, 232, 242), rnd.choice((-16, -4, 6, 14))))                                                          # ice
        one(10, lambda x, y: (250, 244, 190) if x in (1, 2) and y in (1, 2) else (244, 214, 60))                                          # lemon
        one(11, lambda x, y: dark((72, 140, 62), rnd.choice((-22, 0, 20))))                                                               # parsley
        one(12, lambda x, y: (214, 162, 54) if (x, y) in ((1, 1), (3, 2)) else (246, 204, 92))                                            # a yellow cheese
        one(13, lambda x, y: dark((206, 96, 44), 16 if y == 0 else 0))                                                                    # a red rind
        one(14, lambda x, y: (120, 146, 170) if (x, y) in ((1, 1), (2, 2), (0, 3)) else (244, 242, 230))                                  # a blue-veined one
        one(15, lambda x, y: dark((250, 236, 178), 6 if y == 0 else 0))                                                                   # butter

    def counter_glass(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (240, 250, 252), 96 if (x + y) % 16 in (0, 1, 3) else 34)

    def front_(put, rnd):  # its front: pale enamel in upright boards, a steel line under the glass
        for y in range(16):
            for x in range(16):
                put(x, y, dark((226, 230, 228), (-20 if x % 8 == 7 else 0) + rnd.randint(-2, 2)))

    stex = {"front": P("counter_front", front_), "steel": drawn("room_steel"), "plinth": drawn("unit_plinth"), "alu": drawn("office_alu"), "cuts": P("counter_cuts", cuts),
            "white": drawn("shelf_white"), "lit": drawn("chiller_back"), "plain": plain}
    wtex = {"glass": P("counter_glass", counter_glass)}
    COLOUR = {"meat": RED, "fish": BLUE, "dairy": YELLOW}
    A, B_z = (15.0, 1.1), (18.7, 2.63)   # where the glass turns: up to y 15 it stands, then it leans 22.5 back, then 45
    shell = [el((0, 0, 3, 16, 1.5, 15), "#plinth", **no_ends), el((0, 1.5, 1, 16, 9.5, 15.5), "#front", up="#steel", south="#steel", **no_ends),
             el((0, 9.5, 12, 16, 12, 16), "#steel", **no_ends), el((0, 8.75, 0.75, 16, 9.75, 1.5), "#alu", **no_ends),
             el((0, 21.25, 5.3, 16, 21.75, 10.25), None, **{f: "#alu" for f in ("north", "south")}), el((0, 20.9, 7.25, 16, 21.25, 8.25), None, glow=True, down="#lit", north="#lit", south="#lit")]
    stop = [el((15, 0, 3, 16, 1.5, 15), None, east="#plinth"), el((15, 1.5, 1, 16, 8.75, 15.5), None, east="#front"), el((15, 8.75, 1.5, 16, 9.5, 15.5), None, east="#front"), el((15, 9.5, 12, 16, 12, 16), None, east="#steel"),
            el((15, 8.75, 0.75, 16, 9.75, 1.5), None, east="#alu"),
            # the frame round the end glass: a post at the back, a bar down the curve
            el((15.4, 9.5, 9.75, 16, 21.25, 10.25), "#alu", up=None, down=None), el((15.4, 9.75, 1, 16, 15.1, 1.5), "#alu", up=None, down=None),
            el((15.4, 15, 1, 16, 19, 1.5), "#alu", rot=("x", 22.5, (8, A[0], A[1]))), el((15.46, 18.7, 2.53, 15.94, 22.7, 3.03), "#alu", rot=("x", 45, (8, B_z[0], B_z[1])))]
    glass = [el((0, 9.75, 1.1, 16, 15, 1.35), None, north="#glass", south="#glass"), el((0, 15, 1.1, 16, 19, 1.35), None, north="#glass", south="#glass", rot=("x", 22.5, (8, A[0], A[1]))),
             el((0, 18.7, 2.63, 16, 22.7, 2.88), None, north="#glass", south="#glass", rot=("x", 45, (8, B_z[0], B_z[1]))), el((0, 21.3, 5.5, 16, 21.6, 10.2), None, up="#glass", down="#glass")]
    side = [el((15.6, 9.5, 1.5, 15.8, 15, 9.75), None, east="#glass", west="#glass"), el((15.6, 15, 2.6, 15.8, 18.7, 9.75), None, east="#glass", west="#glass"),
            el((15.6, 18.7, 5, 15.8, 21.25, 9.75), None, east="#glass", west="#glass")]
    dish = lambda x, z, w, d: el((x, 9.5, z, x + w, 10, z + d), "#white")
    bit = lambda b, i, top=None, rot=None: trimmed([el(b, None, rot=rot, **cells("#cuts", i, top))])[0]

    def meat(x, z, w, d, kind):
        y, out = 10, [dish(x, z, w, d)]
        if kind == "steak":
            out += [bit((x + 0.35 + i * (w / 2 - 0.1), y, z + 0.4 + j * (d / 2 - 0.1), x + 0.15 + (i + 1) * (w / 2 - 0.1), y + 0.8, z + 0.1 + (j + 1) * (d / 2 - 0.1)), (0, 3)[j]) for i in range(2) for j in range(2)]
        elif kind == "mince":
            out += [bit((x + 0.4, y, z + 0.4, x + w - 0.4, y + 1, z + d - 0.4), 1), bit((x + 1, y + 1, z + 0.9, x + w - 1, y + 1.7, z + d - 0.9), 1)]
        elif kind == "sausage":
            out += [bit((x + 0.3 + i * 1.02, y, z + 0.4, x + 1.2 + i * 1.02, y + 0.9, z + d - 0.4), 2) for i in range(4)]
        elif kind == "bacon":
            out += [bit((x + 0.4, y + i * 0.4, z + 0.3 + i * 0.5, x + w - 0.4, y + (i + 1) * 0.4, z + d - 1.4 + i * 0.5), 4) for i in range(3)]
        else:
            out += [bit((x + 0.5, y, z + 0.5, x + 2.2, y + 1.5, z + d - 0.6), 5), bit((x + 2.5, y, z + 0.7, x + w - 0.5, y + 1.3, z + d - 0.4), 5)]
        return out

    def leaves_(put, rnd):  # a strip of parsley between the trays
        fill(put, rnd, (72, 140, 62), 20)

    stex["leaves"] = P("counter_leaves", leaves_)
    leaves = lambda x0, x1: el((x0, 9.5, 6.5, x1, 10.7, 7), "#leaves", down=None)
    trays = lambda order: [e for i, kind in enumerate(order) for e in meat(0.6 + (i % 3) * 5.05, 2.2 if i < 3 else 7.2, 4.7, 4.1, kind)]

    def fish(x, z, turn, long=5):
        r = ("y", turn, (x, 11, z))
        return [bit((x - long / 2, 10.9, z - 0.8, x + long / 2 - 1, 12, z + 0.8), 7, 7, r), bit((x + long / 2 - 1, 11.1, z - 0.4, x + long / 2 - 0.4, 11.8, z + 0.4), 7, 7, r),
                bit((x + long / 2 - 0.4, 10.95, z - 0.9, x + long / 2 + 0.5, 11.5, z + 0.9), 7, 7, r)]

    def ice(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, dark((214, 232, 242), rnd.choice((-18, -6, 0, 6, 14))))

    stex["ice"] = P("counter_ice", ice)
    bed = [el((0, 9.5, 1.75, 16, 10.9, 12), "#ice", south=None, **no_ends)]
    fillets = lambda x, z: [bit((x + i * 1.5, 10.9, z, x + 1.35 + i * 1.5, 11.6, z + 3.6), 6) for i in range(3)]
    prawns = lambda x, z: [bit((x + (i % 3) * 1.3, 10.9, z + (i // 3) * 1.4, x + 1 + (i % 3) * 1.3, 11.6, z + 1 + (i // 3) * 1.4), 8) for i in range(6)]
    lemons = lambda *at: [bit((x, 10.9, z, x + 1, 11.5, z + 1), 10) for x, z in at]
    wheel = lambda x, y, z, w, h, i, rind: bit((x, y, z, x + w, y + h, z + w), rind, i)
    pots = lambda x, z, n: [e for i in range(n) for e in (el((x + i * 2.1, 9.5, z, x + 1.7 + i * 2.1, 11.2, z + 1.7), None, **cells("#plain", CREAM)), el((x + i * 2.1 - 0.1, 11.2, z - 0.1, x + 1.8 + i * 2.1, 11.6, z + 1.8), None, **cells("#plain", (BLUE, PINK, GREEN)[i % 3])))]
    milk = lambda x, z, n: [e for i in range(n) for e in trimmed((el((x + i * 2, 9.5, z, x + 1.6 + i * 2, 13, z + 1.6), None, **cells("#plain", CREAM)), el((x + 0.4 + i * 2, 13, z + 0.4, x + 1.2 + i * 2, 14, z + 1.2), None, **cells("#plain", BLUE))))]
    shown = {"meat": [trays(("steak", "sausage", "mince", "bacon", "steak", "chicken")) + [leaves(0.8, 15.2)], trays(("sausage", "steak", "chicken", "steak", "mince", "sausage")) + [leaves(0.8, 15.2)]],
             "fish": [bed + fish(4, 3.6, 0) + fish(4.4, 6.75, 22.5) + fish(4, 9.4, 0) + fillets(8.4, 3) + prawns(8.6, 8) + lemons((13.6, 3.4), (13.8, 8), (7.2, 7.6)),
                      bed + prawns(1, 3) + fillets(1, 7.4) + fish(10.6, 3.6, 0, 6) + fish(10.4, 6.6, -22.5, 6) + fish(10.8, 9.6, 0, 6) + lemons((5.8, 4), (6.4, 9.6))],
             "dairy": [[wheel(0.8, 9.5, 2.6, 4.2, 1.8, 12, 13), wheel(1.2, 11.3, 3, 3.4, 1.4, 14, 14), wheel(5.8, 9.5, 2.4, 3.2, 1.6, 12, 12), bit((9.6, 9.5, 2.6, 12, 10.6, 5.4), 15), bit((12.6, 9.5, 2.6, 15, 10.6, 5.4), 15), wheel(5.8, 9.5, 7.2, 4, 2.2, 14, 14)]
                       + pots(10.8, 8.8, 2) + milk(1, 9.4, 2),
                       [wheel(10.8, 9.5, 2.6, 4.2, 2, 12, 13), wheel(11.2, 9.5, 7.6, 3.6, 1.6, 12, 12), wheel(5.8, 9.5, 2.6, 3.8, 1.8, 14, 14), bit((6, 9.5, 8, 9.4, 10.6, 10.4), 15)] + pots(1, 2.8, 2) + milk(1, 6.4, 2) + milk(1, 9.4, 2)]}
    parts = []
    for goods, looks in shown.items():
        band = trimmed([el((0, 7.75, 0.8, 16, 8.75, 1), None, north=cell("#plain", COLOUR[goods]), down=cell("#plain", COLOUR[goods]))])
        for i, look in enumerate(looks):
            k.model2(f"serve_over_{goods}_{i}", stex, shell + band + look)
    k.model2("serve_over_glass", wtex, glass, layer="minecraft:translucent")
    k.model2("serve_over_left", stex, stop)
    k.model2("serve_over_right", stex, mirror_x(stop))
    k.model2("serve_over_glass_left", wtex, side, layer="minecraft:translucent")
    k.model2("serve_over_glass_right", wtex, mirror_x(side), layer="minecraft:translucent")
    for facing, y in ROT.items():
        parts += [({"facing": facing, "goods": g}, [f"serve_over_{g}_{i}" for i in range(len(looks))], y) for g, looks in shown.items()]
        parts.append(({"facing": facing}, "serve_over_glass", y))
        parts += [({"facing": facing, s: "false"}, name + s, y) for s in ("left", "right") for name in ("serve_over_", "serve_over_glass_")]
    parts_file(k, "serve_over", parts)
    k.model2("serve_over_inventory", dict(stex, **wtex), shell + stop + mirror_x(stop) + shown["meat"][0] + glass + side + mirror_x(side), layer="minecraft:translucent")


def racks(k):
    P = k.picture
    plain = P("room_swatches", sheet(SWATCHES, swatch))
    blue, orange = (44, 84, 146), (228, 112, 38)

    def post(put, rnd):  # a post: a slot in it every other pixel up its middle
        for y in range(16):
            for x in range(16):
                put(x, y, dark(blue, (-46 if y % 2 else 4) if x in (7, 8) else rnd.randint(-3, 3)))

    def beam(put, rnd):  # a beam's face: its lip lit along the top, a shadow under it
        for y in range(16):
            for x in range(16):
                put(x, y, dark(orange, (26 if y % 4 == 0 else -22 if y % 4 == 3 else 0) + rnd.randint(-3, 3)))

    def mesh(put, rnd):  # a wire deck: a wire every fourth pixel along, every other one across, holes between
        for y in range(16):
            for x in range(16):
                if x % 4 == 0 or y % 4 == 0:
                    put(x, y, (176, 182, 188) if x % 4 == 0 else (150, 156, 164))

    tex = {"post": P("rack_post", post), "brace": P("rack_brace", flat(dark(blue, -8), 3)), "beam": P("rack_beam", beam), "mesh": P("rack_mesh", mesh),
           "steel": P("rack_steel", flat((160, 166, 172), 3))}
    # the frame: a post at the front and one at the back, a brace across and one aslant between them
    frame_ = [el((6.75, 0, z, 9.25, 16, z + 2), "#post", down=None) for z in (0.5, 13.5)]
    frame_ += [el((7.5, 0.5, 2.5, 8.5, 1.5, 13.5), "#brace", north=None, south=None),
               el((7.6, 6.6, 0.4, 8.4, 7.4, 15.6), "#brace", rot=("x", -45, (8, 7, 8)), north=None, south=None)]
    foot = [el((5.5, 0, z, 10.5, 0.5, z + 3), "#steel", down=None) for z in (0, 13)]

    def span(x0, x1, ends):  # the beams at the front and the back, and the deck on them
        gone = {} if ends else dict(west=None, east=None)
        return [el((x0, 12, 0.5, x1, 15.5, 2), "#beam", **gone), el((x0, 12, 14, x1, 15.5, 15.5), "#beam", **gone), el((x0, 15.5, 0.5, x1, 16, 15.5), None, up="#mesh", down="#mesh", north="#steel", south="#steel")]

    channel = lambda x: el((x, 14.5, 2, x + 1.25, 15.5, 14), "#steel", up=None, north=None, south=None)
    reach = span(9.25, 16, False) + [el((9.25, 11, z, 10.25, 16, z + 1.95), "#beam", up=None) for z in (0.3, 13.75)]
    k.model2("rack_upright", tex, frame_)
    k.model2("rack_upright_foot", tex, foot)
    k.model2("rack_upright_left", tex, reach, layer="minecraft:cutout")
    k.model2("rack_upright_right", tex, mirror_x(reach), layer="minecraft:cutout")
    k.model2("rack_upright_inventory", tex, frame_ + foot)
    k.model2("rack_beam", tex, span(0, 16, True) + [channel(3), channel(11.75)], layer="minecraft:cutout")
    states_file(k, "rack_beam", lambda s: "rack_beam")
    parts = []
    for facing, y in ROT.items():
        parts.append(({"facing": facing}, "rack_upright", y))
        parts += [({"facing": facing, side: "true"}, f"rack_upright_{side}", y) for side in ("left", "right", "foot")]
    parts_file(k, "rack_upright", parts)

    # ---- the pallet, and what stands on it
    def board(put, rnd):  # rough boards, their grain along them, a nail near each end
        for y in range(16):
            tone = rnd.randint(-8, 8)
            for x in range(16):
                put(x, y, dark((186, 146, 96), tone + rnd.randint(-5, 5)))
        for x in (1, 8, 14):
            for y in range(1, 16, 3):
                put(x, y, (112, 92, 70))

    def carton_(put, rnd):  # one box's front (0 to 8 across, 0 to 5 down), its other sides (from 8), its top (from 8 down)
        fill(put, rnd, (190, 150, 102), 3)
        for y in range(5):
            for x in (0, 7, 8, 15):
                put(x, y, (160, 122, 80))
        for x in range(16):
            put(x, 0, (206, 168, 120))
            put(x, 4, (158, 120, 78))
        rect(put, 1, 1, 4, 3, (238, 236, 226))
        for x in (1, 3):
            put(x, 2, (70, 70, 74))
        rect(put, 11, 0, 13, 5, (214, 186, 140))
        rect(put, 0, 11, 8, 13, (214, 186, 140))
        for x in range(8, 16):  # a tall one's sides (from 8 across, 6 down): the tape up its middle, two arrows for which way is up
            for y in range(6, 16):
                put(x, y, (160, 122, 80) if x in (8, 15) or y == 15 else (206, 168, 120) if y == 6 else (214, 186, 140) if x in (11, 12) else dark((190, 150, 102), rnd.randint(-3, 3)))
        for x in (9, 14):
            for y in (8, 9, 10):
                put(x, y, (96, 78, 58))

    def sack_(put, rnd):  # a paper sack's side (rows 0 to 3: stitched ends, a coloured band) and its top (from 8 down)
        fill(put, rnd, (222, 210, 184), 4)
        for x in range(16):
            put(x, 3, (176, 162, 134))
            put(x, 0, (238, 228, 206))
        for y in range(8, 16):
            for x in range(16):
                if x in (0, 15):
                    put(x, y, (184, 168, 138))
                elif 5 <= x <= 10 and 10 <= y <= 13:
                    put(x, y, (84, 128, 92) if y in (10, 13) or x in (5, 10) else (150, 182, 148))

    def drum_(c):
        def draw(put, rnd):  # its side: two hoops round it, a pale patch; its lid from 12 rows down is plain
            for y in range(16):
                for x in range(16):
                    v = dark(c, (22 if y in (4, 9) else -22 if y in (5, 10) else 0) + rnd.randint(-2, 2))
                    put(x, y, v)
        return draw

    def lid_(put, rnd):  # four drum tops where the four stand: a rim, a bung
        for y in range(16):
            for x in range(16):
                cx, cz = 4 if x < 8 else 12, 4 if y < 8 else 12
                d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cz) ** 2) ** 0.5
                put(x, y, (150, 158, 168) if d > 2.9 else (96, 104, 118))
                if (x - cx, y - cz) == (1, -2):
                    put(x, y, (206, 210, 216))

    wood = {"wood": P("pallet_wood", board)}
    base = ([el((0.5, 0, z, 15.5, 0.5, z + 2.25), "#wood") for z in (0.5, 6.875, 13.25)]
            + [el((x, 0.5, 0.6, x + 2.25, 1.65, 15.4), "#wood", up=None, down=None) for x in (0.6, 6.875, 13.15)]
            + [el((0.5, 1.65, 0.5 + i * 3.1875, 15.5, 2.25, 2.75 + i * 3.1875), "#wood") for i in range(5)])
    k.model2("pallet", wood, base)
    states_file(k, "pallet", lambda s: "pallet")
    rows = [2.25 + i * 13.75 / 3 for i in range(4)]

    def box(x, z, w, d, y0, y1, turn=0):  # (turn: which of its sides has the label)
        front, plain_, top = ("#carton", (0, 0, 8, 5)), ("#carton", (8, 0, 16, 5)), ("#carton", (0, 8, 8, 16))
        if y1 - y0 > 6:
            front = plain_ = ("#carton", (8, 6, 16, 16))
        return el((x, y0, z, x + w, y1, z + d), None, up=top, down=None, **{f: front if i == turn else plain_ for i, f in enumerate(("north", "east", "south", "west"))})

    loads = {"boxed_pallet": (dict(wood, carton=P("pallet_carton", carton_)), [
        [box(0.75 + (i % 2) * 7.35, 0.75 + (i // 2) * 7.35, 7.15, 7.15, y0, y1, (i + n) % 4) for n, (y0, y1) in enumerate(zip(rows, rows[1:])) for i in range(4)],
        [box(0.75 + (i % 2) * 7.35 + 0.15 * ((i + n) % 2), 0.75 + (i // 2) * 7.35, 7, 7.15, y0, y1, (i * 3 + n) % 4) for n, (y0, y1) in enumerate(((rows[0], rows[2]), (rows[2], rows[3]))) for i in range(4)]])}

    def sack(x, z, w, d, y0, y1, across):
        side_, top = ("#sack", (0, 0, 16, 4)), ("#sack", (0, 8, 16, 16))
        end_ = ("#sack", (4, 0, 12, 4))
        faces = dict(north=end_, south=end_, west=side_, east=side_) if not across else dict(north=side_, south=side_, west=end_, east=end_)
        low = el((x, y0, z, x + w, y1 - 0.5, z + d), None, down=None, up=None, **faces)
        up = {"up": top} if across else {"up": ("#sack", (0, 8, 16, 16))}
        high = el((x + 0.5, y1 - 0.5, z + 0.5, x + w - 0.5, y1, z + d - 0.5), None, down=None, **up, **{f: (t, (u[0], u[1], u[2], 1)) for f, (t, u) in faces.items()})
        ledge = el((x, y1 - 0.51, z, x + w, y1 - 0.5, z + d), None, up=("#sack", (1, 4, 9, 8)))
        if not across:
            for e in (high, ledge):
                e["faces"]["up"]["rotation"] = 90
        return [low, high, ledge]

    layers = [2.25 + i * 13.75 / 4 for i in range(5)]

    def sacks(first):
        out = []
        for n, (y0, y1) in enumerate(zip(layers, layers[1:])):
            for i in range(2):
                out += sack(0.6, 0.6 + i * 7.5, 14.8, 7.3, y0, y1, True) if (n + first) % 2 else sack(0.6 + i * 7.5, 0.6, 7.3, 14.8, y0, y1, False)
        return out

    loads["sack_pallet"] = (dict(wood, sack=P("pallet_sack", sack_)), [sacks(0), sacks(1)])

    def drum(cx, cz, key):  # round, in five boxes that share no place
        out = []
        for x0, z0, x1, z1, no in ((-3.6, -1.5, 3.6, 1.5, ()), (-2.6, 1.5, 2.6, 2.6, ("north",)), (-2.6, -2.6, 2.6, -1.5, ("south",)), (-1.5, 2.6, 1.5, 3.6, ("north",)), (-1.5, -3.6, 1.5, -2.6, ("south",))):
            out.append(el((cx + x0, 2.25, cz + z0, cx + x1, 16, cz + z1), key, up="#lid", down=None, **dict.fromkeys(no)))
        return out

    DRUMS = {"a": (46, 96, 164), "b": (190, 62, 48), "c": (72, 78, 88), "d": (214, 164, 48)}
    drums = lambda order: [e for i, key in enumerate(order) for e in drum(4 if i % 2 == 0 else 12, 4 if i < 2 else 12, "#" + key)]
    loads["drum_pallet"] = (dict(wood, lid=P("drum_lid", lid_), **{key: P("drum_" + key, drum_(c)) for key, c in DRUMS.items()}), [drums("aaaa"), drums("abba"), drums("cdcc")])
    for bid, (ltex, looks) in loads.items():
        for i, look in enumerate(looks):
            k.model2(f"{bid}_{i}", ltex, base + look)
        states_file(k, bid, lambda s, bid=bid, n=len(looks): [f"{bid}_{i}" for i in range(n)])


def works(k):
    """The control room and the production line."""
    P = k.picture
    plain, chrome, black = P("room_swatches", sheet(SWATCHES, swatch)), k.block_texture("chrome"), k.block_texture("black_gloss")
    enamel, slate = (138, 152, 146), (62, 68, 74)

    def doors(put, rnd):  # a console's front: two flush doors, a slotted vent in each
        for y in range(16):
            for x in range(16):
                put(x, y, dark(enamel, -26 if x in (0, 8) else 10 if x in (1, 9) else 0))
        for x0 in (3, 11):
            for y in (9, 11):
                rect(put, x0, y, x0 + 4, y + 1, dark(enamel, -52))

    def panel(put, rnd):  # the slanted top: dark, set out in groups by fine pale lines
        for y in range(16):
            for x in range(16):
                put(x, y, dark(slate, 26 if x in (5, 11) and y < 8 or y == 7 else 0))

    def meters(put, rnd):  # a row of dials, two to a cell: a pale face, its red end, a needle somewhere else on each
        for y in range(16):
            for x in range(16):
                put(x, y, slate)
        for up in range(0, 16, 4):
            for i in range(2):
                x0, at = 1 + i * 8, (1, 3, 2, 4, 2, 1, 3, 2)[(i + up // 2) % 8]
                rect(put, x0, up, x0 + 6, up + 3, (232, 230, 214))
                put(x0 + 5, up, (200, 60, 50))
                put(x0 + 4, up, (226, 150, 60))
                put(x0 + at, up + 1, (40, 42, 48))
                put(x0 + (at + 3) // 2, up + 2, (40, 42, 48))

    def screen(i):
        def draw(put, rnd):  # a trace on a dark glass: a wave, bars, a plan of pipes, levels
            for y in range(16):
                for x in range(16):
                    put(x, y, (14, 34, 32) if x % 4 and y % 4 else (24, 56, 50))
            for x in range(16):
                if i == 0:
                    put(x, 8 + (0, -2, -4, -5, -4, -2, 0, 2, 4, 5, 4, 2)[x % 12], (120, 250, 160))
                elif i == 1 and x % 3 < 2:
                    rect(put, x, 14 - (3, 7, 5, 9, 6, 11)[x // 3], x + 1, 14, (110, 210, 250))
                elif i == 2:
                    put(x, (4, 4, 4, 4, 4, 9, 9, 9, 9, 9, 12, 12, 12, 12, 12, 12)[x], (250, 196, 90))
                    put((4, 10)[x % 2], 4 + x % 6, (250, 196, 90))
                elif i == 3 and x % 4 < 3:
                    rect(put, x, 13 - (8, 4, 10, 6)[x // 4], x + 1, 13, (250, 120, 96) if x // 4 == 2 else (120, 240, 150))
        return draw

    tex = {"body": P("console_body", flat(enamel, 0)), "front": P("console_front", doors), "plinth": drawn("unit_plinth"), "panel": P("console_panel", panel), "ledge": P("console_ledge", flat((92, 98, 102), 0)),
           "meters": P("console_meters", meters), "plain": plain, "black": black, "chrome": chrome, **{f"screen{i}": P(f"console_screen_{i}", screen(i)) for i in range(4)}}
    TILT, LOW = ("x", -22.5, (8, 9.5, 3)), 9.5
    desk = [el((0, 0, 6, 16, 1.5, 15.5), "#plinth"), el((0, 1.5, 5, 16, 8.3, 16), "#body", north="#front", up=None), el((0, 8.3, 0.5, 16, LOW, 16), "#ledge"),
            # under the slope: steps that never reach its top; behind it the upright strip of dials
            el((0.1, LOW, 6.5, 15.9, 10.7, 10.5), "#body", down=None, south=None), el((0.1, 10.7, 9, 15.9, 11.8, 10.5), "#body", down=None, south=None), el((0, LOW, 10.5, 16, 16, 16), "#body", down=None),
            el((0, 8.5, 3, 16, LOW, 11.2), "#body", rot=TILT, down=None, west=None, east=None, up=("#panel", (0, 0, 16, 8.2))), el((0.05, 8.5, 3, 15.95, LOW, 11.2), None, rot=TILT, west="#body", east="#body")]
    on = lambda x, z, w, d, high, key: el((x, LOW, z, x + w, LOW + high, z + d), key, rot=TILT, down=None)
    lamp = lambda x, z, c, w=1, d=1: el((x, LOW, z, x + w, LOW + 0.25, z + d), None, glow=True, rot=TILT, **{f: v for f, v in cells("#plain", c).items() if f != "down"})
    knob = lambda x, z, c: el((x, LOW, z, x + 1, LOW + 0.5, z + 1), None, rot=TILT, **{f: v for f, v in cells("#plain", c).items() if f != "down"})
    show = lambda x, z, w, d, i: [on(x - 0.25, z - 0.25, w + 0.5, d + 0.5, 0.2, "#black"), el((x, LOW, z, x + w, LOW + 0.3, z + d), None, glow=True, rot=TILT, up=("#screen%d" % i, (0, 0, w * 16 / max(w, d), d * 16 / max(w, d))))]
    lever = lambda x, z, c: [on(x, z, 1.5, 3, 0.25, "#black"), el((x + 0.5, LOW + 0.25, z + 1, x + 1, LOW + 1.75, z + 1.5), "#chrome", rot=TILT, down=None), el((x + 0.25, LOW + 1.5, z + 0.75, x + 1.25, LOW + 2.25, z + 1.75), None, rot=TILT, **cells("#plain", c))]
    strip = lambda i: [el((0.5, 12.9, 10.4, 15.5, 15.9, 10.5), None, north=("#meters", (0, i * 4, 16, i * 4 + 3)))]
    tubes = lambda *which: [e for n, i in enumerate(which) for e in (el((0.75 + n * 5, 12.9, 10.3, 5.25 + n * 5, 15.75, 10.5), "#black", south=None), el((1.05 + n * 5, 13.15, 10.25, 4.95 + n * 5, 15.5, 10.3), None, glow=True, north=("#screen%d" % i, (2, 3, 14, 10.25))))]
    grid = lambda x0, z0, order, lit: [(lamp if (n + lit) % 3 == 0 else knob)(x0 + (n % 3) * 1.5, z0 + (n // 3) * 1.6, c) for n, c in enumerate(order)]
    looks = [desk + strip(0) + grid(0.75, 3.6, (RED, GREEN, YELLOW, CREAM, GREEN, SLATE), 0) + show(6.2, 4.1, 4.4, 3.4, 0) + grid(11.75, 3.6, (GREEN, CREAM, RED, AQUA, YELLOW, GREEN), 1) + [lamp(1 + i * 2.4, 8.4, c) for i, c in enumerate((GREEN, GREEN, RED, GREEN, YELLOW, GREEN))],
             desk + tubes(1, 0, 3) + lever(1, 4, RED) + lever(3.2, 4, CREAM) + grid(6.2, 3.6, (CREAM, GREEN, CREAM, RED, CREAM, GREEN), 1) + lever(11.8, 4, YELLOW) + lever(13.8, 4, CREAM) + [lamp(1 + i * 2.4, 8.4, c) for i, c in enumerate((YELLOW, GREEN, GREEN, GREEN, GREEN, RED))],
             desk + strip(2) + show(1, 4.1, 3.6, 3.4, 2) + grid(6.2, 3.6, (YELLOW, YELLOW, GREEN, SLATE, RED, SLATE), 2) + show(12, 4.1, 3.4, 3.4, 3) + [knob(1 + i * 2.4, 8.4, c) for i, c in enumerate((CREAM, RED, CREAM, CREAM, GREEN, CREAM))],
             desk + tubes(2, 3, 1) + grid(0.75, 3.6, (GREEN, GREEN, RED, CREAM, CREAM, YELLOW), 1) + [on(6.4, 4, 4, 3, 0.35, "#ledge"), knob(7, 4.6, RED), knob(9, 4.6, GREEN)] + lever(12, 4, CREAM) + lever(13.9, 4, RED) + [lamp(1 + i * 2.4, 8.4, c) for i, c in enumerate((GREEN, AQUA, GREEN, YELLOW, GREEN, GREEN))]]
    for i, look in enumerate(looks):
        k.model2(f"control_desk_{i}", tex, look)
    states_file(k, "control_desk", lambda s: [f"control_desk_{i}" for i in range(len(looks))])

    # ---- the switch cabinet
    grey = (150, 156, 154)

    def low_door(put, rnd):  # the door's lower half: its edge, a plate with a bolt of lightning, louvres
        for y in range(16):
            for x in range(16):
                put(x, y, dark(grey, -34 if x in (0, 15) or y == 14 else rnd.randint(-2, 2)))
        for y in (8, 10, 12):
            rect(put, 3, y, 13, y + 1, dark(grey, -64))
            rect(put, 3, y + 1, 13, y + 2, dark(grey, 14))
        rect(put, 4, 0, 11, 8, (244, 196, 44))
        for y, xs in enumerate(((7, 8), (6, 7), (5, 6, 7, 8), (7, 8), (6, 7), (6,)), 1):  # a bolt of lightning, black on yellow
            for x in xs:
                put(x, y, (30, 30, 34))

    def high_door(i):
        def draw(put, rnd):  # its upper half: two dials (the lamps and switches under them stand proud)
            for y in range(16):
                for x in range(16):
                    put(x, y, dark(grey, -34 if x in (0, 15) or y == 2 else rnd.randint(-2, 2)))
            for n, x0 in enumerate((2, 6, 10) if i == 1 else (2, 9)):
                w = 3 if i == 1 else 5
                rect(put, x0, 4, x0 + w, 4 + w - (w == 5), (236, 234, 220))
                frame(put, x0, 4, x0 + w, 4 + w - (w == 5), (60, 62, 68))
                put(x0 + 1 + (n + i) % (w - 2), 5, (196, 50, 44))
                put(x0 + w // 2, 6, (40, 42, 48))
            rect(put, 2, 13, 14, 14, dark(grey, -30))
        return draw

    ctex = {"case": P("cabinet_grey", flat(grey, 2)), "low": P("cabinet_low", low_door), "plinth": drawn("unit_plinth"), "plain": plain, "black": black, "chrome": chrome, "vent": drawn("chiller_grille"),
            **{f"high{i}": P(f"cabinet_high_{i}", high_door(i)) for i in range(3)}}
    lower = [el((0, 0, 4.5, 16, 1.5, 16), "#plinth"), el((0, 1.5, 4, 16, 16, 16), "#case", up=None), el((0.25, 1.75, 3.5, 15.75, 16, 4), "#case", north="#low", south=None, up=None),
             el((13.25, 11, 3, 14, 16, 3.5), "#chrome", up=None, south=None)]
    faces_ = []
    for i in range(3):
        up_ = [el((0, 0, 4, 16, 14, 16), "#case", down=None), el((0.25, 0, 3.5, 15.75, 13.75, 4), "#case", north=f"#high{i}", south=None, down=None), el((13.25, 0, 3, 14, 1.5, 3.5), "#chrome", down=None, south=None),
               el((2, 14, 6, 14, 14.75, 14), "#case", down=None, north="#vent", south="#vent")]
        for n in range(4):
            c = ((GREEN, GREEN, RED, YELLOW), (RED, YELLOW, GREEN, AQUA), (GREEN, GREEN, GREEN, RED))[i][n]
            up_.append(el((2.4 + n * 2.5, 5, 3.3, 3.6 + n * 2.5, 6.2, 3.5), None, glow=(n + i) % 3 != 2, south=None, **{f: v for f, v in cells("#plain", c).items() if f != "south"}))
            if i != 1 or n < 2:
                up_.append(el((2.5 + n * 2.5, 3.2, 3, 3.5 + n * 2.5, 4.4, 3.5), "#black", south=None))
        k.model2(f"control_cabinet_upper_{i}", ctex, up_)
        faces_.append(up_)
    k.model2("control_cabinet_lower", ctex, lower)
    tall_item(k, "control_cabinet", ctex, lower, faces_[0])
    states_file(k, "control_cabinet", lambda s: "control_cabinet_lower" if s["half"] == "lower" else [f"control_cabinet_upper_{i}" for i in range(3)])

    # ---- the belt: it runs north, on a frame of steel; it lies still, as what is set on it does
    def belt(put, rnd):  # black rubber, a seam across it every eight
        for y in range(16):
            for x in range(16):
                put(x, y, dark((46, 47, 52), (16 if y % 8 == 0 else -8 if y % 8 == 1 else 0) + rnd.randint(-2, 2)))

    btex = {"belt": P("conveyor_belt", belt), "frame": P("conveyor_frame", flat((118, 126, 134), 3)), "roller": P("conveyor_roller", lambda put, rnd: strips(put, 0, 16, (168, 174, 182), 16)), "black": black}
    no_ns = dict(north=None, south=None)
    middle = [el((2.5, 15, 2, 13.5, 16, 14), None, up="#belt", down="#belt"), el((2.5, 12.75, 2, 13.5, 13.25, 14), None, up="#belt", down="#belt")]
    for x0, x1, out in ((1, 2.5, 0.5), (13.5, 15, 15)):
        middle += [el((x0, 12, 0, x1, 15.75, 16), "#frame", **no_ns), el((x0 + 0.1, 0.5, 7, x1 - 0.1, 12, 9), "#frame", up=None, down=None), el((x0 - 0.25, 0, 6, x1 + 0.25, 0.5, 10), "#frame", down=None)]
        middle += [el((out, 13.25, z - 0.5, out + 0.5, 14.25, z + 0.5), "#roller", **({"east": None} if x0 == 1 else {"west": None})) for z in (2, 6, 10, 14)]
    middle.append(el((2.4, 4, 7.5, 13.6, 5, 8.5), "#frame", west=None, east=None))
    on_ = [el((2.5, 15, 0, 13.5, 16, 2), None, up="#belt", down="#belt"), el((2.5, 12.75, 0, 13.5, 13.25, 2), None, up="#belt", down="#belt")]
    # where it ends: the belt goes round its roller; the frame is closed by a plate each side
    round_ = [el((2.5, 12.75, 0.75, 13.5, 16, 2), "#belt", west="#roller", east="#roller", south=None), el((2.5, 13.35, 0.2, 13.5, 15.4, 0.75), "#belt", south=None, west="#roller", east="#roller"),
              el((1, 12, 0, 2.5, 15.75, 0.5), None, north="#frame"), el((13.5, 12, 0, 15, 15.75, 0.5), None, north="#frame")]
    k.model2("conveyor", btex, middle)
    for name, there in (("on", on_), ("end", round_)):
        k.model2(f"conveyor_ahead_{name}", btex, there)
        k.model2(f"conveyor_behind_{name}", btex, turned(there))
    k.model2("conveyor_inventory", btex, middle + round_ + turned(round_))
    parts = []
    for facing, y in ROT.items():
        parts.append(({"facing": facing}, "conveyor", y))
        parts += [({"facing": facing, way: goes}, f"conveyor_{way}_{'on' if goes == 'true' else 'end'}", y) for way in ("ahead", "behind") for goes in BOOL]
    parts_file(k, "conveyor", parts)

    # ---- the press: a housing, its panel low on the front, an arm at the top out over the belt before it
    green = (84, 122, 108)

    def hazard(put, rnd):
        for y in range(16):
            for x in range(16):
                put(x, y, (236, 184, 44) if (x + y) // 2 % 2 else (38, 38, 42))

    def housing(put, rnd):  # painted plate: a seam round it, a bolt in each corner
        for y in range(16):
            for x in range(16):
                put(x, y, dark(green, -28 if x in (1, 14) else rnd.randint(-3, 3)))
        for x in (3, 12):
            for y in (2, 13):
                put(x, y, dark(green, 44))

    ptex = {"case": P("press_case", flat(green, 3)), "plate": P("press_plate", housing), "steel": btex["roller"], "dark": P("press_dark", flat((66, 72, 80), 2)), "hazard": P("press_hazard", hazard), "vent": drawn("chiller_grille"),
            "plain": plain, "black": black, "chrome": chrome, "screen": tex["screen1"], "dial": tex["meters"]}
    button = lambda x, y, c, lit: el((x, y, 2.55, x + 1.2, y + 1.2, 2.75), None, glow=lit, **{f: v for f, v in cells("#plain", c).items() if f != "south"})
    press = [el((0.5, 0, 3.5, 15.5, 2, 16), "#dark"), el((0.5, 2, 4, 15.5, 16, 16), "#plate", west="#case", east="#case", up=None, down=None),
             # the panel, low down: a screen, buttons, the big red one
             el((3, 5, 2.75, 13, 13, 4), "#dark", south=None), el((4, 9.25, 2.6, 8.5, 12.25, 2.75), None, glow=True, north=("#screen", (0, 5, 16, 15.67))),
             button(9.6, 10.8, GREEN, True), button(11.2, 10.8, YELLOW, False), button(9.6, 9, CREAM, False), button(11.2, 9, AQUA, True), el((4.5, 6, 2.2, 7, 8.25, 2.75), None, **cells("#plain", RED)), button(9.6, 6.6, CREAM, False),
             # the column, a vent in its back, and the head on it
             el((0.5, 16, 4, 15.5, 17.5, 16), "#hazard", down=None), el((2.5, 17.5, 6, 13.5, 25, 16), "#case", south="#vent", up=None, down=None), el((1.5, 25, 3, 14.5, 30, 16), "#plate", west="#case", east="#case", up="#case", down="#dark"),
             # on the column's front, over the belt: a dial and three lamps
             el((4.5, 18.5, 5.6, 11.5, 23.5, 6), "#dark", south=None), el((5, 20.25, 5.5, 11, 23.25, 5.6), None, north=("#dial", (0, 0, 7, 3))),
             *[el((5.25 + i * 2, 18.9, 5.4, 6.5 + i * 2, 20, 5.6), None, glow=i != 1, **{f: v for f, v in cells("#plain", c).items() if f != "south"}) for i, c in enumerate((GREEN, YELLOW, RED))],
             # the arm over the belt, its cylinder, and the plate that comes down
             el((3.5, 25.75, -10, 12.5, 29.5, 3), "#case", south=None, down="#dark"), el((3.5, 25.5, -13.5, 12.5, 29.75, -10), "#hazard"),
             el((5.5, 29.5, -9.5, 10.5, 31.5, -4.5), "#dark", down=None), el((6.75, 24.75, -8.25, 9.25, 25.75, -5.75), "#steel", up=None, down=None), el((4.5, 24.1, -10.5, 11.5, 24.75, -3.5), "#dark"),
             # its lamp on a stalk, lit, so a working machine is seen from across the hall
             el((12, 30, 12.5, 12.5, 30.75, 13), "#black", down=None), el((11.5, 30.75, 12, 13, 31.9, 13.5), None, glow=True, **cells("#plain", ORANGE))]
    tall_looks(k, "factory_press", ptex, [press], by=0.8)


WRITERS += [cage, cold, racks, works]


# ---- written and checked ----------------------------------------------------------------------------------------

def write_all(k):
    for writer in WRITERS:
        writer(k)


def check(bad, assets):
    """Every block of this file: its blockstate file answers every state the block has (a state with no model is
    the purple-and-black block), and names no state the block has not; a layout in the furniture map sets only
    properties the block has, to values it has."""
    import json
    for bid, props in STATES.items():
        path = os.path.join(assets, "blockstates", bid + ".json")
        if not os.path.exists(path):
            continue  # (gen_kit's own check says so)
        state = json.load(open(path, encoding="utf-8"))
        combos = [dict(zip(props, combo)) for combo in itertools.product(*props.values())]
        if "variants" in state:
            want = {frozenset(c.items()) for c in combos}
            have = {frozenset(tuple(p.split("=")) for p in key.split(",") if p) for key in state["variants"]}
            for missing in want - have:
                bad.append(f"{bid} has no model for the state {dict(missing)}")
            for extra in have - want:
                bad.append(f"{bid}'s blockstate file names the state {dict(extra)}, which the block has not")
        else:
            for part in state["multipart"]:
                for name, value in part.get("when", {}).items():
                    if name not in props or any(v not in props[name] for v in value.split("|")):
                        bad.append(f"{bid}'s blockstate file asks about {name}={value}, which the block has not")
            for combo in combos:
                if not any(all(combo[n] in v.split("|") for n, v in part.get("when", {}).items() if n in combo)
                           for part in state["multipart"]):
                    bad.append(f"{bid} has no model for the state {combo}")
    for bid, entry in FURNITURE.items():
        for cell in entry.get("layout", []):
            if "block" in cell:
                continue
            for name, value in cell.get("props", {}).items():
                if value not in STATES[bid].get(name, []):
                    bad.append(f"the furniture map lays {bid} with {name}={value}, which the block has not")
        for name in entry.get("vary", []):
            if name not in STATES[bid]:
                bad.append(f"the furniture map varies {bid}'s {name}, which the block has not")
