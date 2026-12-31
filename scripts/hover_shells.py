"""The hover cars as blocks: parked, on their pads, and wrecked, down on the ground. Called from gen_blocks.py after rooms.py
(it adds to the furniture map that one writes); the Java is block/CarShellBlock and WreckedCarBlock, the City Kit's.

Owner, 2026-12-30, of CityWorld's own cars of granite and glass in a car park: "can we swap put the blocky cars? and have
wreacked/rusted ones in apocalypse".

The meshes are the entities' own (scripts/cars.py reads them), all three designs; scripts/car_blocks.py, brought from the
City Kit, cuts them into two blocks, copies each face's picture out of the car's sheet, and lays rust. Pools of this look
only (POOLS in scripts/gen_data.py): fittings/block_car, fittings/block_car_wreck.
"""
import json
import os
import sys

from PIL import Image

import car_blocks as B
import cars

MODID = "cityworld_cyberpunk"

# each design's boxes by tag (the left is the left of one who sits in it): its sides and what is over them, its pads, its lids,
# where a front door begins and ends
DESIGN = {
    "commuter": dict(sides={"right": ("body:8", "left_shoulder_slope:0", "glass:0", "glass:1", "glass:2"),
                            "left": ("body:9", "right_shoulder_slope:0", "glass:3", "glass:4", "glass:5")}, door=(-10, 5),
                     bonnet="sloped_bonnet_slope:0", boot="sloped_rear_deck_slope:0", under=0.0),
    "executive": dict(sides={"right": ("body:8", "body:9", "left_shoulder_slope:0", "glass:0", "glass:1", "glass:2"),
                             "left": ("body:10", "body:11", "right_shoulder_slope:0", "glass:3", "glass:4", "glass:5")}, door=(-7, 8),
                      bonnet="long_sloped_bonnet_slope:0", boot="sloped_boot_slope:0", under=1.99),
    "outrider": dict(sides={"right": ("body:10", "left_shoulder_slope:0", "glass:0", "glass:1", "glass:2"),
                            "left": ("body:13", "right_shoulder_slope:0", "glass:3", "glass:4", "glass:5")}, door=(-9, 6),
                     bonnet="sloped_centre_bonnet_slope:0", boot="engine_cover_slope:0", under=None),
}
PADS = {"commuter": {"fl": "body:1", "rl": "body:2", "fr": "body:3", "rr": "body:4"}, "executive": {"fl": "body:1", "rl": "body:2", "fr": "body:3", "rr": "body:4"},
        "outrider": {"fl": "body:2", "rl": "body:3", "fr": "body:4", "rr": "body:5"}}
# an outrider's front pod: its casing, its lamp, the arm that holds it
POD = {"r": ("body:8", "body:9", "left_front_arm_slope:0", "left_pod_bevel_slope:0", "body:4"),
       "l": ("body:11", "body:12", "right_front_arm_slope:0", "right_pod_bevel_slope:0", "body:2")}


def shell(design, paint):
    """A design's boxes in one of its paints."""
    folder, cls = next((f, c) for d, f, c in cars.DESIGNS if d == design)
    at = os.path.join(cars.MODELS, folder)
    body, _, _ = cars.mesh(os.path.join(at, cls + "Model.java"))
    glass, _, _ = cars.mesh(os.path.join(at, cls + "GlassModel.java"))
    (body, glass), _, _ = cars.apart([body, glass])
    skin = Image.open(os.path.join(at, f"hover_{folder}_{paint}.png")).convert("RGBA")
    clear = Image.open(os.path.join(at, f"hover_{folder}_glass.png")).convert("RGBA")
    return B.outward(B.from_mesh(body, skin, cars) + B.from_mesh(glass, clear, cars, True))


def as_painted(c, p, face, tag):
    """The car's own colours: nothing over them."""
    return c[:3] + ((c[3] if len(c) > 3 else 255) if tag == "glass" else 255,)


# (parked cars are switched off, so nothing of one is lit; its paints and how often each is dealt)
PARKED = [("commuter", "red", 2), ("commuter", "white", 3), ("commuter", "black", 3), ("commuter", "blue", 2), ("commuter", "yellow", 2),
          ("executive", "black", 3), ("executive", "white", 2), ("executive", "blue", 1), ("outrider", "red", 1), ("outrider", "blue", 1),
          ("outrider", "yellow", 1)]


def parked():
    smoke = B.pane((46, 70, 92), 150)
    return [B.Look(f"{design}_{paint}", B.windows(shell(design, paint), smoke), as_painted, weight) for design, paint, weight in PARKED]


def wrecks():
    crazed = lambda seed: B.pane((46, 62, 74), 150, broken="hover" + seed)
    red = {d: shell(d, "red") for d in DESIGN}  # (ruin() lays its paint over the sheet's red)
    drop = lambda d, boxes, *corners: B.without(boxes, *(PADS[d][c] for c in corners))
    door = lambda d, boxes, side, ajar=None: B.no_door(boxes, side, ajar, DESIGN[d]["sides"], DESIGN[d]["door"])
    lid = lambda d, boxes, which, deg: B.lid(boxes, DESIGN[d][which], deg)
    engine = lambda d: [B.ENGINE.but(lo=tuple(v + (DESIGN[d]["under"] if i == 1 else 0) for i, v in enumerate(B.ENGINE.lo)),
                                     hi=tuple(v + (DESIGN[d]["under"] if i == 1 else 0) for i, v in enumerate(B.ENGINE.hi)))]
    fl, fr, rl, rr = (-13, 1, -28), (13, 1, -28), (-13, 1, 28), (13, 1, 28)
    com, exe, out = red["commuter"], red["executive"], red["outrider"]
    return [
        # a front pad gone, the bonnet up
        B.Look("commuter_bonnet", B.windows(lid("commuter", drop("commuter", com, "fl"), "bonnet", 44), crazed("a")) + engine("commuter"),
               B.ruin((206, 156, 26), 0.02, seed="h1"), feet=(rl, fr, (-17, 4, -32))),
        # burnt out, flat on its belly, a door hanging
        B.Look("commuter_burnt", B.windows(door("commuter", drop("commuter", com, "fl", "fr", "rl", "rr"), "left", 26), None),
               B.ruin((88, 92, 98), burnt=True, seed="h2")),
        # both back pads and a door gone
        B.Look("executive_doorless", B.windows(B.windows(door("executive", drop("executive", exe, "rl", "rr"), "right"), None, "rear"), crazed("c")),
               B.ruin((214, 216, 218), 0.0, 0.1, seed="h3"), feet=(fl, fr, (0, 4, 32))),
        # stripped: its bonnet and its windows taken, on its belly
        B.Look("executive_stripped", B.windows(B.without(drop("executive", exe, "fl", "fr", "rl", "rr"), DESIGN["executive"]["bonnet"]), None, "glass:") + engine("executive"),
               B.ruin((40, 42, 50), 0.03, 0.04, seed="h4")),
        # a front pod torn off
        B.Look("outrider_pod", B.windows(B.without(out, *POD["r"]), crazed("e")), B.ruin((30, 60, 170), 0.01, 0.06, seed="h5"),
               feet=((-15, 1, -31), rl, (17, 4, -10))),
        # everything growing on it, down on one side
        B.Look("outrider_grown", B.windows(lid("outrider", drop("outrider", out, "fl", "rl"), "boot", 40), crazed("f")), B.ruin((150, 34, 34), 0.04, 0.34, seed="h6"),
               feet=((15, 1, -31), rr, (-18, 4, -30))),
    ]


BLOCKS = [("parked_hover_car", "Parked Hover Car"), ("wrecked_hover_car", "Wrecked Hover Car")]


def hover_shells(lang, write, assets, data):
    B.write_block(write, assets, MODID, "parked_hover_car", parked())
    B.write_block(write, assets, MODID, "wrecked_hover_car", wrecks(), askew=B.ASKEW)
    path = os.path.join(data, "cityworld/data_maps/block/furniture.json")
    known = json.load(open(path, encoding="utf-8"))
    import room_shapes
    for bid, name in BLOCKS:
        lang[f"block.{MODID}.{bid}"] = name
        known["values"][f"{MODID}:{bid}"] = {"facingOffset": 0, **json.loads(json.dumps(room_shapes.FURNITURE["parked_car"]).replace("parked_car", bid))}
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {"type": "minecraft:block", "pools": [{
            "rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{bid}"}],
            "conditions": [{"condition": "minecraft:survives_explosion"},
                           {"condition": "minecraft:block_state_property", "block": f"{MODID}:{bid}", "properties": {"part": "front"}}]}]})
    write(path, known)
    return [bid for bid, _ in BLOCKS]
