"""The trains: the maglev's and the metro's boxes, their skins, their four items' pictures and model files, their
names and settings' names, and the tags a train in automatic mode reads. Called from gen_blocks.py
(`trains.trains(lang, write, ASSETS, DATA)`, with the other kits); alone, `python3 scripts/trains.py` writes
everything but the names (lang/en_us.json is gen_blocks.py's to write), and `python3 scripts/trains.py --check`
writes nothing and measures every box against the space CityWorld leaves a train (SECTIONS below). This writes

  client/RailTrainMeshes.java              each vehicle's boxes (GENERATED: change the boxes here)
  entity/RailTrainSizes.java               what the entity takes from the boxes (GENERATED): the box the game
                                           collides, the seats, the name's height
  textures/entity/train/<family>.png       one sheet a family, laid out by material from the same boxes
  textures/item, models/item, items        the four in the hand
  data/<mod>/tags/...                      what a train in automatic mode stops for, and what it takes for a train
  data/cityworld_citykit/tags/block/...    our two markers, for the City Kit's trains (where that mod is installed)

The Java is CyberEntities.java, entity/RailTrainEntity.java, entity/RailTrainItem.java, client/RailTrainModel.java
and client/RailTrainRenderer.java; the recipes are scripts/catalogue.py's; the two marker blocks a train stops over
are rows of gen_blocks.py's BLOCKS, and CityWorld is told to lay them by gen_data.py's POOLS. scripts/train_view.py
draws these boxes against SECTIONS.

EVERYTHING DRAWN HERE IS A PLACEHOLDER: boxes and flat colours with a little grain, for an artist to replace.

A box is (part, material, left, foot, front, wide, high, deep) in pixels, sixteen to a block: its left edge (0 is the
middle of the track), its foot's height over the rail's surface, its front edge (the nose is toward -z), then its
size. `part` is how it is drawn (client/RailTrainRenderer): "body", "lights" (at full brightness) or "glass"
(see-through, after everything solid). A sheet is laid out by MATERIAL, not by box: every box of a material starts
at that material's patch, which is as big as the biggest box of it.

THE SPACE (owner, 2026-12-28: "The subway monorail trains needs to be taller. - its carrage clips into into the
station platforms. Need the bottom block to be 1 block wide - and only go outside 1 block wide above 1 block tall.
the mainline trains are small in general - those have alot more space - likewise the doors etc need to be level
with platform."). Measured in CityWorld's source (its files and lines are beside each of SECTIONS). A rail lies in
its block and a train stands a pixel over that block's bottom, so in a box's own measure the rail's block is from
-1 to 15 up and from -8 to 8 across:
  - a platform's top is the top of the rail's own block, on both lines: 15;
  - a subway hall's platform edge, and a plain platform on CityWorld's land, is the block next to the rail's: its
    face is 8 from the middle of the track. So nothing under 15 is wider than a block (SKIRT);
  - a subway tunnel is three blocks high beside the track's column (47) and its wall is 24 from the middle; over
    the track it is five high (79), and round a bend that upper part is narrower than the block. So a metro is
    under 47 high altogether (TOP);
  - a railway's bore for two tracks is three blocks high in the column beside the track (47, and 55 in the nearer
    half of it), four over the track (63); a station's platform, a viaduct's parapet and a bore's wall are 24 from
    the middle;
  - CityWorld parks coupled vehicles 3.35 blocks apart, middle to middle (53.6): a vehicle is 52 long and its
    couplings reach 0.75 past each end.
"""
import json
import math
import os
import random
import sys

from PIL import Image

MODID = "cityworld_cyberpunk"
PKG = "com/sablednah/cityworldcyberpunk"
SHEET = 512

END = 26          # half a vehicle's length: its end walls are here
NUB = 0.75        # how far a coupling reaches past an end wall
SKIRT = 7.5       # half its width from the rail up to the platform's top
PLATFORM = 15     # a platform's top, on both lines
UNDER = 15.25     # the underside of everything wider than the skirt: a quarter of a pixel over the platform
FLOOR = 16        # the saloon floor's top, and a door's foot
BENCH = 22        # a bench's top
SILL, HEAD, EAVE, TOP = 27, 41, 43, 45   # a window's foot and head, the roof's underside and its top
# half a vehicle's width above the platform. The metro's: a subway hall's pillars stand 8 from the middle of each
# track on the side away from the platform, so ANY width over a block stands in them (SECTIONS, "pillar"); a
# tunnel's glowing rod is 14 out, a post half a block thick would be 12. The maglev's: a station's platform, a
# viaduct's parapet and a bore's wall are 24 out.
HALF = {"metro": 11, "maglev": 20}
PROUD = 0.25      # how far a door's frame, a strip of light or a lamp stands out of the wall it is on
# THE DOORS (owner, 2026-12-28: "opening and lcosing doors at station would be good too"). A door is a doorway cut
# in the side and two leaves that part, each sliding along the train into the wall beside it: a leaf is thinner than
# the wall and stands inside its thickness, so it goes out of sight below the windows and is seen through the glass
# above them. A box of a leaf names its part "<part>/<leaf>"; the renderer slides the four leaves (RailTrainModel),
# the entity says which side's are open. The model's nose is toward -z, so its right is toward -x. A doorway wants
# its leaf's width of wall at each side of it, and no other door's leaf in that wall (doorways() says so).
LEAVES = ("left_fore", "left_aft", "right_fore", "right_aft")
DOORS = {
    "metro_train": [(-12, -2), (10, 20)], "metro_car": [(-20, -10), (10, 20)],
    "maglev_train": [(2, 14)], "maglev_car": [(-19, -7), (7, 19)],
}
LEAF_IN, LEAF_THICK = 0.3, 0.4   # how far inside the wall's outer face a leaf stands, and how thick it is

# id -> (family, driven, the name in the hand)
KINDS = {
    "maglev_train": ("maglev", True, "Maglev Train"),
    "maglev_car": ("maglev", False, "Maglev Carriage"),
    "metro_train": ("metro", True, "Metro Train"),
    "metro_car": ("metro", False, "Metro Carriage"),
}

# family -> material -> (red, green, blue, alpha, grain): the maglev white with cyan light, the metro dark steel
# with orange. The glass is see-through (it is drawn as glass: RailTrainRenderer); the lights are drawn lit.
SKINS = {
    "maglev": {
        "hull": (232, 236, 240, 255, 4), "under": (58, 64, 76, 255, 5), "glass": (120, 200, 226, 96, 0),
        "light": (80, 235, 255, 255, 0), "seat": (44, 66, 104, 255, 6), "trim": (30, 32, 38, 255, 4),
        "lamp": (255, 250, 225, 255, 0), "tail": (255, 48, 48, 255, 0), "floor": (88, 94, 106, 255, 5),
        "door": (196, 204, 214, 255, 4),
    },
    "metro": {
        "hull": (66, 72, 82, 255, 6), "under": (36, 38, 44, 255, 5), "glass": (150, 190, 210, 96, 0),
        "light": (255, 150, 40, 255, 0), "seat": (124, 62, 30, 255, 6), "trim": (20, 20, 24, 255, 4),
        "lamp": (255, 250, 225, 255, 0), "tail": (255, 48, 48, 255, 0), "floor": (52, 54, 60, 255, 5),
        "door": (92, 98, 108, 255, 5),
    },
}


# ---- the boxes ---------------------------------------------------------------------------------------------------

def between(front, back, doors):
    """The stretches of a side from front to back that are not doorway."""
    out, z = [], front
    for z0, z1 in sorted(doors) + [(back, back)]:
        if z0 > z:
            out.append((z, z0))
        z = z1
    return out


def doorways(front, back, doors):
    """Stops a build whose door leaves have no wall to slide into, or would slide into one another."""
    reach = [(z0 - (z1 - z0) / 2, z1 + (z1 - z0) / 2) for z0, z1 in sorted(doors)]
    if any(a < front + 1 or b > back - 1 for a, b in reach) or any(b > c for (_, b), (c, _) in zip(reach, reach[1:])):
        raise SystemExit(f"trains: the doors {doors} have no wall to slide into between {front} and {back}")


def shell(out, half, front, posts, doors):
    """A saloon from `front` back to the tail: its floor a pixel over the platform, walls with a band of windows and
    a doorway at each of `doors` (from z to z, from the floor to the windows' head), its two leaves shut, a frame a
    little proud of the wall round it and a lit sill at the floor's own height, which is the platform's; a roof, a
    strip of light along each side between the doors, and the tail wall with its door through and its coupling."""
    deep = END - front
    doorways(front, END, doors)
    walls = between(front, END, doors)
    out.append(("body", "floor", -half, UNDER, front, 2 * half, FLOOR - UNDER, deep))
    out.append(("body", "hull", -half, EAVE, front, 2 * half, TOP - EAVE, deep))
    for side in (-half, half - 1):
        out.append(("body", "hull", side, HEAD, front, 1, EAVE - HEAD, deep))
        for z0, z1 in walls:
            out.append(("body", "hull", side, FLOOR, z0, 1, SILL - FLOOR, z1 - z0))
            # the panes stand inside the wall's thickness, so no pane's face lies in a post's
            out.append(("glass", "glass", side + 0.25, SILL, z0, 0.5, HEAD - SILL, z1 - z0))
        for z in posts:
            out.append(("body", "hull", side, SILL, z, 1, HEAD - SILL, 2))
        name, within = ("right", side + LEAF_IN) if side < 0 else ("left", side + 1 - LEAF_IN - LEAF_THICK)
        for z0, z1 in doors:
            wide = (z1 - z0) / 2
            for leaf, z in ((f"{name}_fore", z0), (f"{name}_aft", z0 + wide)):
                body, glass = "body/" + leaf, "glass/" + leaf
                out.append((body, "door", within, FLOOR, z, LEAF_THICK, SILL - FLOOR, wide))
                out.append((body, "door", within, SILL, z, LEAF_THICK, HEAD - SILL, 1))
                out.append((body, "door", within, SILL, z + wide - 1, LEAF_THICK, HEAD - SILL, 1))
                out.append((body, "door", within, HEAD - 1, z + 1, LEAF_THICK, 1, wide - 2))
                out.append((glass, "glass", within + 0.1, SILL, z + 1, LEAF_THICK - 0.2, HEAD - 1 - SILL, wide - 2))
    for out_of in (-half - PROUD, half):
        for z0, z1 in doors:
            out.append(("body", "door", out_of, HEAD, z0 - 1, PROUD, 1, z1 - z0 + 2))
            out.append(("body", "door", out_of, FLOOR, z0 - 1, PROUD, HEAD - FLOOR, 1))
            out.append(("body", "door", out_of, FLOOR, z1, PROUD, HEAD - FLOOR, 1))
            out.append(("lights", "light", out_of, UNDER, z0, PROUD, FLOOR - UNDER, z1 - z0))
        for z0, z1 in between(front, END, [(a - 1, b + 1) for a, b in doors]):
            out.append(("lights", "light", out_of, 24, z0, PROUD, 1, z1 - z0))
    end_wall(out, half, 1)


def end_wall(out, half, end):
    """The wall across a vehicle's tail (1) or a carriage's front (-1): a door through to the next, a coupling."""
    out.append(("body", "hull", -half + 1, FLOOR, END - 1 if end > 0 else -END, 2 * half - 2, EAVE - FLOOR, 1))
    out.append(("body", "trim", -3, FLOOR, END if end > 0 else -END - PROUD, 6, HEAD - FLOOR, PROUD))
    out.append(("body", "trim", -1.5, 8, END - 1 if end > 0 else -END - NUB, 3, 3, 1 + NUB))


def tail_lamps(out, half):
    out.append(("lights", "tail", -half + 2, 18, END, 2, 2, PROUD))
    out.append(("lights", "tail", half - 4, 18, END, 2, 2, PROUD))


def spaced(front, back, every, doors):
    """Where the posts between the windows stand (two pixels each): one at each end, one at each side of a doorway,
    the rest so far apart, none in a doorway and none in another."""
    out = [front, back - 2]
    out += [z for z0, z1 in doors for z in (z0 - 2, z1) if all(abs(z - other) >= 2 for other in out)]
    z = front + every
    while z < back - 2:
        if not any(z0 - 2 < z < z1 for z0, z1 in doors) and all(abs(z - other) >= 3 for other in out):
            out.append(z)
        z += every
    return sorted(out)


def metro(driven):
    """A monorail's car, dark and square: below the platform a skirt no wider than the beam's own block, astride
    the beam; from the platform up the saloon, a block and three eighths wide, with two pairs of doors a side, small
    square windows and a strip of orange light under and over them. The driving car has a flat front with a wide
    windscreen, a lit board over it and a strip across it."""
    out, half = [], HALF["metro"]
    doors = DOORS["metro_train" if driven else "metro_car"]
    shell(out, half, -END, spaced(-END, END, 8, doors), doors)
    for out_of in (-half - PROUD, half):  # the second strip, over the windows
        out.append(("lights", "light", out_of, HEAD + 0.5, -END, PROUD, 1, 2 * END))
    # astride the beam: the underframe, and a skirt down each side of it
    out.append(("body", "under", -SKIRT, 6, -END + 1, 2 * SKIRT, UNDER - 6, 2 * END - 2))
    for side in (-SKIRT, SKIRT - 2.5):
        out.append(("body", "under", side, 0.5, -END + 1, 2.5, 5.5, 2 * END - 2))
    out.append(("body", "seat", -4, FLOOR, -END + (6 if driven else 2), 8, BENCH - FLOOR, 2 * END - (8 if driven else 4)))
    if not driven:
        end_wall(out, half, -1)
        return out
    out.append(("body", "hull", -half + 1, FLOOR, -END, 2 * half - 2, SILL - FLOOR, 1))  # the front, under the windscreen
    out.append(("body", "hull", -half + 1, HEAD, -END, 2 * half - 2, EAVE - HEAD, 1))  # and over it
    out.append(("glass", "glass", -half + 1, SILL, -END + 0.25, 2 * half - 2, HEAD - SILL, 0.5))
    out.append(("lights", "lamp", -half + 2, 18, -END - PROUD, 3, 2, PROUD))
    out.append(("lights", "lamp", half - 5, 18, -END - PROUD, 3, 2, PROUD))
    out.append(("lights", "light", -half + 1, 23, -END - PROUD, 2 * half - 2, 1, PROUD))  # a strip across the front
    out.append(("lights", "light", -5, HEAD + 0.25, -END - PROUD, 10, 1.5, PROUD))  # the board
    tail_lamps(out, half)
    return out


def maglev(driven):
    """A maglev's car, white and wide: below the platform a skirt no wider than the guideway's block, with a line
    of light down each side of it; from the platform up the saloon, two blocks and a half wide, two pairs of doors
    a side (one on the driving car), wide windows, a strip of cyan light under them, and a roof that steps in twice toward its crown
    (as a bore's roof does over it). The driving car has a nose in three steps down from the cab: a windscreen,
    a bonnet, a low tip with the headlamps."""
    out, half = [], HALF["maglev"]
    front = -10 if driven else -END
    doors = DOORS["maglev_train" if driven else "maglev_car"]
    shell(out, half, front, spaced(front, END, 13, doors), doors)
    # the roof's crown: it steps in over the saloon, and stops short of each end
    crown = front + 4
    out.append(("body", "hull", -15, TOP, crown, 30, 5, END - 4 - crown))
    out.append(("body", "hull", -7, TOP + 5, crown + 2, 14, 4, END - 8 - crown))
    # over the guideway: the skirt, and the light under it
    out.append(("body", "under", -SKIRT + PROUD, 2.5, -END + 1, 2 * (SKIRT - PROUD), UNDER - 2.5, 2 * END - 2))
    for side in (-SKIRT, SKIRT - PROUD):
        out.append(("lights", "light", side, 5, -END + 1, PROUD, 1, 2 * END - 2))
    for bench in (-11, 3):  # two benches down the middle: the floor along each side is clear, inside the doors
        out.append(("body", "seat", bench, FLOOR, front + 4, 8, BENCH - FLOOR, END - 2 - (front + 4)))
    if not driven:
        end_wall(out, half, -1)
        return out
    # the cab: a pixel narrower than the saloon and two lower, glazed from the bonnet's height up
    cab, hood, tip = half - 1, half - 3, half - 7
    out.append(("body", "floor", -cab, UNDER, -16, 2 * cab, FLOOR - UNDER, 6))
    out.append(("body", "hull", -cab, HEAD, -16, 2 * cab, EAVE - HEAD, 6))
    for side in (-cab, cab - 1):
        out.append(("body", "hull", side, FLOOR, -16, 1, 30 - FLOOR, 6))
        out.append(("body", "hull", side, 30, -16, 1, HEAD - 30, 1))
        out.append(("glass", "glass", side + 0.25, 30, -15, 0.5, HEAD - 30, 5))
    out.append(("glass", "glass", -cab + 1, 30, -15.75, 2 * cab - 2, HEAD - 30, 0.5))
    out.append(("body", "seat", -4, FLOOR, -15, 8, BENCH - FLOOR, 6))  # the driver's seat
    out.append(("body", "hull", -hood, UNDER, -21, 2 * hood, 30 - UNDER, 5))  # the bonnet
    out.append(("body", "hull", -tip, UNDER, -END, 2 * tip, 24 - UNDER, 5))  # the tip
    out.append(("lights", "lamp", -tip + 2, 19, -END - PROUD, 4, 2, PROUD))
    out.append(("lights", "lamp", tip - 6, 19, -END - PROUD, 4, 2, PROUD))
    out.append(("lights", "light", -tip, 22, -END - PROUD, 2 * tip, 0.75, PROUD))
    # the strips run on down the nose
    for sign in (-1, 1):
        out.append(("lights", "light", sign * cab - (PROUD if sign < 0 else 0), 24, -16, PROUD, 1, 6))
        out.append(("lights", "light", sign * hood - (PROUD if sign < 0 else 0), 24, -21, PROUD, 1, 5))
        out.append(("lights", "light", sign * tip - (PROUD if sign < 0 else 0), 20, -END, PROUD, 1, 5))
    tail_lamps(out, half)
    return out


def boxes(kind):
    family, driven, _ = KINDS[kind]
    return metro(driven) if family == "metro" else maglev(driven)


# Where the riders sit, the driver first: (how far ahead of the vehicle's middle, how far to one side), in blocks.
# The metro's sit in single file on its one bench; the maglev's two abreast on its two (the driver in the middle).
SEATS = {
    "metro_train": [(0.85, 0), (0.05, 0), (-0.75, 0)],
    "metro_car": [(1.125, 0), (0.375, 0), (-0.375, 0), (-1.125, 0)],
    "maglev_train": [(0.75, 0), (-0.125, 0.4375), (-0.125, -0.4375), (-0.9375, 0.4375), (-0.9375, -0.4375)],
    "maglev_car": [(1.0625, 0.4375), (1.0625, -0.4375), (0.3125, 0.4375), (0.3125, -0.4375),
                   (-0.4375, 0.4375), (-0.4375, -0.4375), (-1.1875, 0.4375), (-1.1875, -0.4375)],
}
# The box the game collides: a minecart's width, so a train never stands in the platform beside its rail, and two
# blocks and a half high (it was one, which is all below a floor that is level with the platform: a click on the
# doors found nothing). The height has a price. On a sloping rail the game moves a minecart a block up while it
# moves it along (OldMinecartBehavior.moveAlongTrack), so over a slope's rail this box needs three blocks and a
# half clear, and four and a half where the next rail down slopes too. CityWorld's lowest roof over a track is
# four (a railway's bore under another line: its ramps are a block in three or four, never two slopes together),
# and the subway's, whose ramps slope rail after rail, is five. A click finds the box and so much round it as the
# saloon is wider (the game's "pick radius": pick() below).
BOX_WIDE, BOX_HIGH = 0.98, 2.5


def pick(kind):
    """How far past the box a click still finds the train: to the saloon's side."""
    return round(extent(kind)[0] / 16 - BOX_WIDE / 2, 4)


def extent(kind):
    """(half its greatest width, its top), in pixels."""
    its = boxes(kind)
    return max(max(-b[2], b[2] + b[5]) for b in its), max(b[3] + b[6] for b in its)


# ---- the space CityWorld leaves (measured in its source, 2026-12-28; read only: /mnt/d/Repos/sable/CityWorld-ReForged,
# src/main/java/me/daddychurchill/CityWorld) ----------------------------------------------------------------------
# A section is what stands across the track at one kind of place: solid rectangles (x0, x1, y0, y1, what) in a
# box's own measure, the track's middle at x 0, toward the platform or the wall negative. `twin`: where the other
# track's middle is (a train of the same family is drawn and measured there too). `waived`: the names of solids
# this section is known to fail, with the reason: said each time, and never silently.
B = 16


def cell(k):
    """The pixels of the block `k` cells across from the rail's (or up from it)."""
    return 16 * k - 8, 16 * k + 8


def up(j0, j1=None):
    """The pixels of blocks j0..j1 up from the rail's own (0)."""
    return 16 * j0 - 1, 16 * (j0 if j1 is None else j1) + 15


def both_halves(middle, solids):
    """The solids, and their mirror image about x = middle."""
    return solids + [(2 * middle - x1, 2 * middle - x0, y0, y1, what) for x0, x1, y0, y1, what in solids]


SECTIONS = {
    "metro": {
        # Support/Subway.java hall(), 1060-1152: the bed across 6..9 (1073), rails on 6 and 9 (rails(), 865), the
        # platform's blocks at the rail's own height on 1..5 and 10..14, yellow on 5 and 10 (1077); the ceiling at
        # floor + 7 (1062), so six blocks of air from the rail's block.
        "subway hall": dict(twin=48, solids=[
            (-88, -8, *up(0), "platform"), (-104, -88, *up(0, 5), "hall wall"), (-104, 152, *up(6), "ceiling"),
            (56, 136, *up(0), "platform"), (136, 152, *up(0, 5), "hall wall")]),
        # the same at a pillar: across 7..8, floor + 1 to the ceiling, at 2, 7 and 12 along every hall chunk (1093-1095)
        "subway hall, at a pillar": dict(twin=48, solids=[
            (-88, -8, *up(0), "platform"), (-104, -88, *up(0, 5), "hall wall"), (-104, 152, *up(6), "ceiling"),
            (56, 136, *up(0), "platform"), (136, 152, *up(0, 5), "hall wall"), (8, 40, *up(0, 5), "pillar")],
            waived={"pillar": "CityWorld stands the hall's pillars in the two cells between the tracks, 8 from the "
                              "middle of each: anything wider than a block is in them (PLAN.md 6q asks CityWorld)"}),
        # tunnel(), 644-685, lo()/hi(), 628-634: inside across 5..10 for the rail's block and two more, 6..9 for
        # the next two, 7..8 in the crown; a rod of light at floor + 3 on 5 and 10 (681: an end rod, 4 wide)
        "subway tunnel": dict(twin=48, solids=[
            (-40, -24, *up(0, 2), "tunnel wall"), (-40, -8, *up(3, 4), "tunnel wall"), (-40, 8, *up(5), "tunnel roof"),
            (-18, -14, 37, 41, "rod of light"), (62, 66, 37, 41, "rod of light"),
            (72, 88, *up(0, 2), "tunnel wall"), (56, 88, *up(3, 4), "tunnel wall"), (40, 88, *up(5), "tunnel roof"),
            (-40, 88, *up(6), "tunnel roof")]),
    },
    "maglev": {
        # worldgen/StationDrawing.java plan(), 868-880: a station of a kind has its platform on rows 2..4 from the
        # track, its top block at the rail's height (class note, 56-57); canopy posts in the edge row at y 2..4
        # (1045-1055), a flat canopy at y 5 over rows 2..4, a pitched one over 1..5 (1019-1028); the second
        # track 4 away on the other side (Railways.TWIN, CountryRailDrawing.TWIN 73)
        "station of a kind": dict(twin=-64, solids=[
            (24, 72, *up(0), "platform"), (24, 40, *up(1, 3), "canopy post"), (8, 88, *up(4), "pitched canopy")]),
        # worldgen/CountryRailDrawing.java drawStation(), 1255-1261: the plain platform's edge is the cell next to
        # the track's (edge = TRACK - 1), its top at the rail's height, a slab of roof at y + 5 over it
        "plain platform": dict(twin=64, solids=[
            (-72, -8, *up(0), "platform"), (-72, -8, 63, 71, "platform roof")]),
        # CountryRailDrawing.java deck()/arch(), 872-875 and 937-940: a viaduct's parapets on FRONT = TRACK - 2 and
        # BACK = TRACK + TWIN + 2, one block, at the rail's height
        "viaduct": dict(twin=64, solids=[(-40, -24, *up(0), "parapet"), (88, 104, *up(0), "parapet")]),
        # CountryRailDrawing.java bore(), 1072-1105, two tracks (lo 5, hi 11, deepest 3): walls on 4 and 12; the
        # column beside the track clear for three blocks under an upturned stair (its back to the wall), the
        # track's own for four under another, the middle for five
        # (the half beyond the middle is this half's mirror image)
        "bore for two tracks": dict(twin=64, solids=both_halves(32, [
            (-40, -24, *up(0, 6), "bore wall"), (-24, -16, 47, 63, "haunch"), (-24, -8, 55, 63, "haunch"),
            (-24, -8, *up(4, 6), "bore roof"), (-8, 0, 63, 79, "haunch"), (-8, 8, 71, 79, "haunch"),
            (-8, 8, *up(5, 6), "bore roof"), (8, 32, *up(5, 6), "bore roof")])),
        # the same where the other line's floor is right over it (low: the crown a block lower), one track
        # (lo 5, hi 7, deepest 1): beside the track three blocks under a stair, over it four
        "low bore": dict(twin=None, solids=[
            (-40, -24, *up(0, 5), "bore wall"), (24, 40, *up(0, 5), "bore wall"),
            (-24, -16, 47, 63, "haunch"), (-24, -8, 55, 63, "haunch"), (16, 24, 47, 63, "haunch"),
            (8, 24, 55, 63, "haunch"), (-24, 24, *up(4, 5), "bore roof")]),
    },
}


def clashes(family, its, section):
    """Every (solid's name, box) where a box of a vehicle on this track, or of one on the other, stands in a solid
    of the section; and every pair of boxes where the two trains stand in one another."""
    out = []
    twin = section.get("twin")
    for box in its:
        _, _, left, foot, _, wide, high, _ = box
        for at in ([0] if twin is None else [0, twin]):
            for x0, x1, y0, y1, what in section["solids"]:
                if left + at < x1 and left + at + wide > x0 and foot < y1 and foot + high > y0:
                    out.append((what, box, at))
    if twin is not None:
        half = max(max(-b[2], b[2] + b[5]) for b in its)
        if 2 * half > abs(twin):
            out.append(("the other track's train", None, twin))
    return out


def measure(old=None):
    """Every vehicle against every section of its line. Answers (faults, waived): the first stops a build."""
    faults, waived = [], []
    for kind, (family, _, _) in KINDS.items():
        its = old[kind] if old else boxes(kind)
        for name, section in SECTIONS[family].items():
            found = {}
            for what, box, at in clashes(family, its, section):
                found.setdefault(what, []).append((box, at))
            for what, hits in sorted(found.items()):
                deepest = 0
                for box, at in hits:
                    if box is None:
                        continue
                    for x0, x1, y0, y1, w in section["solids"]:
                        if w == what:
                            over = min(box[2] + at + box[5], x1) - max(box[2] + at, x0)
                            if over > 0 and box[3] < y1 and box[3] + box[6] > y0:
                                deepest = max(deepest, over)
                count = len({id(box) for box, _ in hits if box is not None})
                line = f"{kind} in the {name}: {count} of its boxes in the {what}" + (
                    f", up to {deepest:g} px" if deepest else "")
                if what in section.get("waived", {}):
                    waived.append(line)
                else:
                    faults.append(line)
        # a coupling's length holds one and the next: CityWorld's Support/Railway.java SPACING, 326
        reach = max(max(-b[4], b[4] + b[7]) for b in its)
        if 2 * reach > 3.35 * 16:
            faults.append(f"{kind} is {2 * reach:g} long with its couplings: over the {3.35 * 16:g} CityWorld parks them apart")
    return faults, waived


# ---- the skins, the Java, the pictures -----------------------------------------------------------------------------

def patches(family):
    """{material: (left, top, wide, high)} on the family's sheet: each as big as the biggest box of it (a box
    of w, h, d unwraps 2(w + d) across and d + h down), set out in rows, tallest first, a pixel apart."""
    need = {}
    for kind, (its, _, _) in KINDS.items():
        if its != family:
            continue
        for _, material, _, _, _, wide, high, deep in boxes(kind):
            w, h = need.get(material, (0, 0))
            need[material] = (max(w, math.ceil(2 * (wide + deep))), max(h, math.ceil(deep + high)))
    out, x, y, row = {}, 0, 0, 0
    for material, (w, h) in sorted(need.items(), key=lambda item: (-item[1][1], item[0])):
        if x + w > SHEET:
            x, y, row = 0, y + row + 1, 0
        out[material] = (x, y, w, h)
        x, row = x + w + 1, max(row, h)
    if y + row > SHEET or any(w > SHEET for _, _, w, _ in out.values()):
        raise SystemExit(f"trains: the {family}'s boxes do not fit a {SHEET} pixel sheet")
    return out


def skin(family):
    """The family's sheet: each material's patch filled with its colour, grained."""
    rnd = random.Random("train " + family)
    img = Image.new("RGBA", (SHEET, SHEET), (0, 0, 0, 0))
    px = img.load()
    for material, (x0, y0, w, h) in sorted(patches(family).items()):
        r, g, b, a, grain = SKINS[family][material]
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                d = rnd.randint(-grain, grain) if grain else 0
                px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)
    return img


def _f(n):
    return f"{float(n)}F"


def meshes_java():
    """client/RailTrainMeshes.java: the four meshes, a part to each way of drawing."""
    methods = []
    for kind, (family, _, _) in KINDS.items():
        at = patches(family)
        lines = []
        for part, material, left, foot, front, wide, high, deep in boxes(kind):
            u, v = at[material][:2]
            if "/" in part:  # a door's leaf: "body/left_fore" is the first of the body's four
                part, leaf = part.split("/")
                part = f"{part}Leaves[{LEAVES.index(leaf)}]"
            lines.append(f"        {part}.texOffs({u}, {v}).addBox({_f(left)}, {_f(24 - foot - high)}, {_f(front)}, "
                         f"{_f(wide)}, {_f(high)}, {_f(deep)});")
        methods.append(f"""    private static LayerDefinition {kind}() {{
        CubeListBuilder body = CubeListBuilder.create(), lights = CubeListBuilder.create(), glass = CubeListBuilder.create();
        CubeListBuilder[] bodyLeaves = leaves(), glassLeaves = leaves();
{chr(10).join(lines)}
        return layer(body, lights, glass, bodyLeaves, glassLeaves);
    }}
""")
    cases = "\n".join(f'            case "{kind}" -> {kind}();' for kind in KINDS)
    slides = "\n".join(f'            case "{kind}" -> {_f((DOORS[kind][0][1] - DOORS[kind][0][0]) / 2)};' for kind in KINDS)
    return f"""package com.sablednah.cityworldcyberpunk.client;

import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;

/**
 * GENERATED by scripts/gen_blocks.py (scripts/trains.py): do not edit, change its boxes there and re-run. The trains'
 * meshes: PLACEHOLDERS, boxes until an artist draws them. A mesh has three parts, each drawn its own way
 * (RailTrainRenderer): the body, the lights (at full brightness) and the glass (see-through, after everything solid).
 * Its nose is toward -z and it stands on the rail's surface. Every box of a material starts at that material's patch
 * of the family's sheet (textures/entity/train/), which the same script paints.
 */
public final class RailTrainMeshes {{

    private RailTrainMeshes() {{
    }}

    /** The mesh of the vehicle of this id (RailTrainEntity.Kind's). */
    public static LayerDefinition mesh(String kind) {{
        return switch (kind) {{
{cases}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}

    /** The door leaves that slide (RailTrainModel): the left side's and the right's, those that go toward the nose and the tail. */
    public static final String[] LEAVES = {{{", ".join(f'"{leaf}"' for leaf in LEAVES)}}};

    /** How far each leaf slides to open, in the model's pixels: its own width. */
    public static float slide(String kind) {{
        return switch (kind) {{
{slides}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}

    private static CubeListBuilder[] leaves() {{
        CubeListBuilder[] out = new CubeListBuilder[LEAVES.length];
        for (int i = 0; i < out.length; i++)
            out[i] = CubeListBuilder.create();
        return out;
    }}

    private static LayerDefinition layer(CubeListBuilder body, CubeListBuilder lights, CubeListBuilder glass,
            CubeListBuilder[] bodyLeaves, CubeListBuilder[] glassLeaves) {{
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition solid = root.addOrReplaceChild("body", body, PartPose.ZERO);
        root.addOrReplaceChild("lights", lights, PartPose.ZERO);
        PartDefinition panes = root.addOrReplaceChild("glass", glass, PartPose.ZERO);
        for (int i = 0; i < LEAVES.length; i++) {{
            solid.addOrReplaceChild(LEAVES[i], bodyLeaves[i], PartPose.ZERO);
            panes.addOrReplaceChild(LEAVES[i], glassLeaves[i], PartPose.ZERO);
        }}
        return LayerDefinition.create(mesh, {SHEET}, {SHEET});
    }}

{chr(10).join(methods)}}}
"""


def sizes_java():
    """entity/RailTrainSizes.java: what the entity takes from the boxes."""
    def cases(value):
        return "\n".join(f'            case "{kind}" -> {value(kind)};' for kind in KINDS)

    def seats(kind):
        return "new double[][] {" + ", ".join(f"{{{a}, {s}}}" for a, s in SEATS[kind]) + "}"

    def doors(kind):
        return "new double[] {" + ", ".join(str(-(z0 + z1) / 32) for z0, z1 in DOORS[kind]) + "}"
    return f"""package com.sablednah.cityworldcyberpunk.entity;

/**
 * GENERATED by scripts/gen_blocks.py (scripts/trains.py): do not edit, change the boxes there and re-run. What a
 * train's entity takes from its model, in blocks: the box the game collides and a click finds, where its riders
 * sit, how high and how wide it is drawn.
 */
public final class RailTrainSizes {{

    private RailTrainSizes() {{
    }}

    /**
     * The box the game collides: a minecart's width, so a train never stands in the platform beside its rail,
     * and high enough that a click on its doors from a platform finds it (CyberEntities says what that costs).
     */
    public static final float BOX_WIDE = {BOX_WIDE}F, BOX_HIGH = {BOX_HIGH}F;
    /** How high over the rail a rider's seat is (a bench's top, in the model). */
    public static final double SEAT_HEIGHT = {BENCH / 16 + 0.0125};

    /** A seat to each rider, the driver's first: how far ahead of the vehicle's middle, and how far to one side. */
    public static double[][] seats(String kind) {{
        return switch (kind) {{
{cases(seats)}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}

    /** Its doors, the same on both sides: how far ahead of the vehicle's middle each one's is. */
    public static double[] doors(String kind) {{
        return switch (kind) {{
{cases(doors)}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}

    /** Its top over the rail: where its name is shown. */
    public static float top(String kind) {{
        return switch (kind) {{
{cases(lambda kind: _f(extent(kind)[1] / 16))}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}

    /** Half its greatest width. */
    public static float halfWide(String kind) {{
        return switch (kind) {{
{cases(lambda kind: _f(extent(kind)[0] / 16))}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}

    /** How far past the box a click still finds it: to the saloon's side. */
    public static float pickRadius(String kind) {{
        return switch (kind) {{
{cases(lambda kind: _f(pick(kind)))}
            default -> throw new IllegalArgumentException("no train is called " + kind);
        }};
    }}
}}
"""


# The four in the hand: a side view sixteen pixels long, nose to the left. '#' hull, 'g' glass, 'c' the light
# strip, 'd' a door, '=' what is under the floor, 'h' a headlamp, 't' a tail lamp.
ICONS = {
    "maglev_train": [
        ".......######...",
        "......#########.",
        "....gg#gg#g#gg#.",
        "...ggg#gg#g#gg#.",
        "..####d#####d##.",
        ".hcccdccccccdcct",
        ".#####d#####d##.",
        "....========....",
        "....cccccccc....",
    ],
    "maglev_car": [
        "...##########...",
        ".##############.",
        ".#gg#gg#gg#gg##.",
        ".#gg#gg#gg#gg##.",
        ".d############d.",
        ".dccccccccccccd.",
        ".d############d.",
        "....========....",
        "....cccccccc....",
    ],
    "metro_train": [
        ".##############.",
        ".cccccccccccccc.",
        ".gg#gdg#g#gdg##.",
        ".gg#gdg#g#gdg##.",
        ".cccccdccccdccc.",
        ".h####d####d##t.",
        ".#####d####d###.",
        "...==========...",
        "...==......==...",
    ],
    "metro_car": [
        ".##############.",
        ".cccccccccccccc.",
        ".#gdg#g#g#gdg##.",
        ".#gdg#g#g#gdg##.",
        ".ccdcccccccdccc.",
        ".##d#######d###.",
        ".##d#######d###.",
        "...==========...",
        "...==......==...",
    ],
}
ICON_COLOUR = {"#": "hull", "g": "glass", "c": "light", "d": "door", "=": "under", "h": "lamp", "t": "tail"}


def icon(kind):
    colours = SKINS[KINDS[kind][0]]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(ICONS[kind]):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            r, g, b = colours[ICON_COLOUR[ch]][:3]
            if ch == "#":
                tone = 1.0 - 0.03 * y  # a little darker toward the ground
                r, g, b = int(r * tone), int(g * tone), int(b * tone)
            img.putpixel((x, y + 4), (r, g, b, 255))
    return img


# ---- the data ------------------------------------------------------------------------------------------------------
# What a train of ours takes for a train on its line (it stops a coupling's length short of one): its own four, and
# where they are installed the City Kit's and Choo Choo's.
OTHER_TRAINS = ["cityworld_citykit:metro_train", "cityworld_citykit:metro_car", "cityworld_citykit:mainline_train",
                "cityworld_citykit:mainline_car", "choochoo:locomotive", "choochoo:passenger_cart"]
# What a train in automatic mode stops for (entity/RailTrainEntity.java, as the City Kit's). Under its rail: a stop
# (it waits, and goes on) or a terminus (it waits, and goes back). Our two markers (gen_blocks.py's BLOCKS; laid by
# CityWorld in this look's worlds: gen_data.py's POOLS), the City Kit's where it is installed, and the two blocks
# CityWorld lays with Improvement Minecarts. Beside its rail, at the rail's height: a platform's edge, of which it
# stops at the middle: the yellow line of a CityWorld subway hall (Support/Subway.java EDGE).
STOPS = {
    "station_stop": [f"{MODID}:station_marker", {"id": "cityworld_citykit:station_marker", "required": False},
                     "minecraft:lapis_block"],
    "station_terminus": [f"{MODID}:terminus_marker", {"id": "cityworld_citykit:terminus_marker", "required": False},
                         "minecraft:gold_block"],
    "platform_edge": ["minecraft:yellow_concrete"],
}
# ...and the City Kit's trains stop over our markers too (its own tags of the same names, added to from here: a
# tag nobody reads where that mod is not installed)
KIT_STOPS = {"station_stop": [f"{MODID}:station_marker"], "station_terminus": [f"{MODID}:terminus_marker"]}


def tags(write, data):
    write(os.path.join(data, MODID, "tags/entity_type/trains.json"),
          {"replace": False, "values": [f"{MODID}:{k}" for k in KINDS] + [{"id": i, "required": False} for i in OTHER_TRAINS]})
    for tag, ids in STOPS.items():
        write(os.path.join(data, MODID, "tags/block", tag + ".json"), {"replace": False, "values": ids})
    for tag, ids in KIT_STOPS.items():
        write(os.path.join(data, "cityworld_citykit/tags/block", tag + ".json"), {"replace": False, "values": ids})


# the settings (ServerOptions, the "trains" group) as the config screen shows them, and what a train says on the
# action bar (RailTrainEntity.say)
LANG = {
    f"{MODID}.configuration.trains": "Trains",
    f"{MODID}.configuration.trains.tooltip": "The maglev and metro trains: how fast, how hard they pull away and brake, how far apart they couple, and how one runs by itself.",
    f"{MODID}.configuration.trainTopSpeed": "Top speed",
    f"{MODID}.configuration.trainTopSpeed.tooltip": "A train's top speed with a driver, in blocks a tick. A minecart's is 0.4, which is 8 blocks a second.",
    f"{MODID}.configuration.trainAcceleration": "Acceleration",
    f"{MODID}.configuration.trainAcceleration.tooltip": "How much speed a tick of throttle adds, in blocks a tick.",
    f"{MODID}.configuration.trainBraking": "Braking",
    f"{MODID}.configuration.trainBraking.tooltip": "How much speed a tick of braking takes off, in blocks a tick: the driver's brake, a train nobody is driving, and a train in automatic mode coming to a stop.",
    f"{MODID}.configuration.trainCouplingLength": "Coupling length",
    f"{MODID}.configuration.trainCouplingLength.tooltip": "How far apart coupled vehicles ride, middle to middle, in blocks. CityWorld parks them 3.35 apart.",
    f"{MODID}.configuration.trainAutomatic": "Automatic mode",
    f"{MODID}.configuration.trainAutomatic.tooltip": "Whether a train can be switched to run by itself (the driver's jump key). Off: every train is driven by hand.",
    f"{MODID}.configuration.trainCruiseSpeed": "Automatic: cruise speed",
    f"{MODID}.configuration.trainCruiseSpeed.tooltip": "The speed a train in automatic mode runs at, in blocks a tick (never more than the top speed).",
    f"{MODID}.configuration.trainStationDwell": "Automatic: wait at a station",
    f"{MODID}.configuration.trainStationDwell.tooltip": "How long a train in automatic mode waits at a station and at the end of the line, in ticks (20 to a second).",
    f"message.{MODID}.train.driving": "%s: automatic on or off. Forward and back drive.",
    f"message.{MODID}.train.auto_on": "Automatic: on. It stops at stations and turns back at the end of the line.",
    f"message.{MODID}.train.auto_off": "Automatic: off. The driver has the controls.",
    f"message.{MODID}.train.auto_disabled": "Automatic mode is switched off on this server.",
    f"{MODID}.configuration.trainCouplingReach": "Coupling by hand: reach",
    f"{MODID}.configuration.trainCouplingReach.tooltip": "How near the free end of a train a vehicle must be to be coupled to it, in blocks, middle to middle. A train's item used on a rail this near the end of a train on the same track joins it; sneak and use a loose carriage to couple it, or a coupled vehicle to let it go.",
    f"{MODID}.configuration.trainStartAutomatic": "Parked trains start on automatic",
    f"{MODID}.configuration.trainStartAutomatic.tooltip": "A train CityWorld parked at a station or in a subway hall starts in automatic mode the first time it is loaded: it waits one station's wait and sets off. Off: it stands until someone drives or switches it. It changes nothing for a train that has been loaded before, nor for one a player stands.",
    f"{MODID}.configuration.trainBlockedPatience": "Automatic: patience behind a train",
    f"{MODID}.configuration.trainBlockedPatience.tooltip": "How long a train in automatic mode stands behind another train in its way before it goes back the way it came, in ticks (20 to a second). Keep it longer than the wait at a station. 0: it never turns back.",
    f"{MODID}.configuration.trainEdgeWait": "Automatic: wait at the edge of the running area",
    f"{MODID}.configuration.trainEdgeWait.tooltip": "How long a train in automatic mode stands at the edge of the area the server is running (the simulation distance round the players) before it goes back the way it came, in ticks (20 to a second). 0: it stays at the edge until a player comes nearer.",
    f"message.{MODID}.train.coupled": "Coupled to the %s.",
    f"message.{MODID}.train.coupled_ahead": "Coupled: the %s follows this one.",
    f"message.{MODID}.train.uncoupled": "Uncoupled.",
    f"message.{MODID}.train.nothing_to_couple": "Nothing to couple to: it joins the free end of a train within reach on its own track.",
}


def report(faults, waived):
    for line in waived:
        print("trains: KNOWN, left: " + line)
    for line in faults:
        print("trains: FAULT: " + line)


def trains(lang, write, assets, data):
    faults, waived = measure()
    report(faults, waived)
    if faults:
        raise SystemExit("trains: a vehicle does not fit the space CityWorld leaves it (SECTIONS): nothing written")
    os.makedirs(os.path.join(assets, "textures/entity/train"), exist_ok=True)
    for family in SKINS:
        skin(family).save(os.path.join(assets, f"textures/entity/train/{family}.png"))
    for kind, (_, _, name) in KINDS.items():
        icon(kind).save(os.path.join(assets, f"textures/item/{kind}.png"))
        write(os.path.join(assets, f"models/item/{kind}.json"),
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/{kind}"}})
        write(os.path.join(assets, f"items/{kind}.json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{kind}"}})
        lang[f"item.{MODID}.{kind}"] = name
        lang[f"entity.{MODID}.{kind}"] = name
    lang.update(LANG)
    tags(write, data)
    java = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src/main/java", PKG)
    write(os.path.join(java, "client/RailTrainMeshes.java"), meshes_java())
    write(os.path.join(java, "entity/RailTrainSizes.java"), sizes_java())
    return []  # (the kits return the blocks a pickaxe mines: the trains have none)


if __name__ == "__main__":
    def write(path, obj):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            if isinstance(obj, str):
                f.write(obj)
            else:
                json.dump(obj, f, indent=2)
                f.write("\n")

    if "--check" in sys.argv:
        faults, waived = measure()
        report(faults, waived)
        for kind in KINDS:
            half, top = extent(kind)
            print(f"trains: {kind}: {len(boxes(kind))} boxes, {2 * half:g} wide, {top:g} high, "
                  f"{2 * max(max(-b[4], b[4] + b[7]) for b in boxes(kind)):g} long with its couplings")
        sys.exit(1 if faults else 0)
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src/main/resources")
    names = {}
    trains(names, write, os.path.join(root, "assets", MODID), os.path.join(root, "data"))
    print(f"2 skins, {len(KINDS)} items, 2 Java files; {len(names)} names for gen_blocks.py to write "
          "(lang/en_us.json is not touched here)")
