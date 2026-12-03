#!/usr/bin/env python3
"""The hover car as it is now, as a Blockbench project: art/models/hover_car.bbmodel.

The car is built in code (client/HoverCarModel.java: boxes only, a body and a see-through glass layer with a texture
of its own). This writes the same boxes as a Blockbench "Modded Entity" project for the owner to remodel from
(2026-12-03: "can you export the existing car as a .bbmodel"). The boxes below are HoverCarModel's, by hand: change
both together.

One difference from the game's files, so that one project shows the whole car: the glass's 128 by 64 texture is
laid into the unused foot of the body's 256 by 256 one (from y 184), and the glass boxes point there. The five
paints are written beside the project the same way (art/models/hover_car_<paint>.png) and all five are in it.
Blockbench's x runs the other way from the model's code (its Java export turns it back): a box at code x -18 is at
+16..+18 here.
"""
import base64, json, os, uuid
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TEX = os.path.join(ROOT, "src/main/resources/assets/cityworld_cyberpunk/textures/entity")
OUT = os.path.join(ROOT, "art", "models")
PAINTS = ["red", "white", "black", "blue", "yellow"]
GLASS_AT = 184  # where the glass texture sits in the combined picture

# name, u, v, x, y (up from the ground), z, width, height, depth: as HoverCarModel.box takes them
BODY = [
    ("pan", 0, 0, -18, 4, -34, 36, 2, 68),
    ("nose", 0, 72, -18, 6, -34, 36, 7, 22),
    ("tail", 120, 72, -18, 6, 22, 36, 9, 12),
    ("roof", 0, 104, -17, 28, -12, 34, 2, 34),
    ("door_left", 140, 104, -18, 6, -12, 2, 9, 34),
    ("door_right", 140, 104, 16, 6, -12, 2, 9, 34),
    ("dash", 0, 142, -16, 6, -12, 32, 9, 2),
    ("bulkhead", 0, 142, -16, 6, 20, 32, 9, 2),
] + [("pillar%d" % i, 72, 142, x, 15, z, 2, 13, 2) for i, (x, z) in enumerate([(-17, -12), (-17, 20), (15, -12), (15, 20)])] + [
    ("seat_left", 84, 142, -14, 6, 2, 12, 2, 12),
    ("seat_right", 84, 142, 2, 6, 2, 12, 2, 12),
    ("back_left", 0, 156, -14, 8, 13, 12, 11, 2),
    ("back_right", 0, 156, 2, 8, 13, 12, 11, 2),
    ("yoke", 32, 156, -10, 13, -9, 4, 2, 1),
] + [("pad%d" % i, 48, 158, x, 1, z, 6, 3, 12) for i, (x, z) in enumerate([(-16, -28), (-16, 16), (10, -28), (10, 16)])]
GLASS = [
    ("windscreen", 0, 0, -15, 15, -11.5, 30, 13, 1),
    ("rear", 0, 0, -15, 15, 20.5, 30, 13, 1),
    ("side_left", 0, 16, -17.5, 15, -10, 1, 13, 30),
    ("side_right", 0, 16, 16.5, 15, -10, 1, 13, 30),
]


def cube(name, u, v, x, y, z, w, h, d):
    faces = {  # the box layout every Minecraft model box has
        "east": [u, v + d, u + d, v + d + h], "north": [u + d, v + d, u + d + w, v + d + h],
        "west": [u + d + w, v + d, u + 2 * d + w, v + d + h], "south": [u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h],
        "up": [u + d + w, v + d, u + d, v], "down": [u + d + 2 * w, v, u + d + w, v + d],
    }
    return {
        "name": name, "box_uv": True, "rescale": False, "locked": False, "render_order": "default",
        "allow_mirror_modeling": True, "from": [-(x + w), y, z], "to": [-x, y + h, z + d], "autouv": 0, "color": 0,
        "origin": [0, 0, 0], "uv_offset": [u, v],
        "faces": {side: {"uv": uv, "texture": 0} for side, uv in faces.items()},
        "type": "cube", "uuid": str(uuid.uuid4()),
    }


def group(name, cubes):
    return {"name": name, "origin": [0, 0, 0], "color": 0, "uuid": str(uuid.uuid4()), "export": True,
            "mirror_uv": False, "isOpen": True, "locked": False, "visibility": True, "autouv": 0,
            "children": [c["uuid"] for c in cubes]}


def main():
    os.makedirs(OUT, exist_ok=True)
    glass = Image.open(os.path.join(TEX, "hover_car_glass.png")).convert("RGBA")
    textures = []
    for i, paint in enumerate(PAINTS):
        img = Image.open(os.path.join(TEX, f"hover_car_{paint}.png")).convert("RGBA")
        assert img.size == (256, 256) and not img.crop((0, GLASS_AT, 256, 256)).getbbox(), "the foot of the body texture is in use"
        img.paste(glass, (0, GLASS_AT))
        path = os.path.join(OUT, f"hover_car_{paint}.png")
        img.save(path)
        textures.append({
            "path": "", "name": f"hover_car_{paint}.png", "folder": "", "namespace": "", "id": str(i),
            "width": 256, "height": 256, "uv_width": 256, "uv_height": 256, "particle": False, "use_as_default": i == 0,
            "layers_enabled": False, "sync_to_project": "", "render_mode": "default", "render_sides": "auto",
            "frame_time": 1, "frame_order_type": "loop", "frame_order": "", "frame_interpolate": False,
            "visible": True, "internal": True, "saved": False, "uuid": str(uuid.uuid4()),
            "relative_path": f"hover_car_{paint}.png",
            "source": "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode(),
        })
    body = [cube(*b) for b in BODY]
    panes = [cube(n, u, v + GLASS_AT, *rest) for n, u, v, *rest in GLASS]
    project = {
        "meta": {"format_version": "4.10", "model_format": "modded_entity", "box_uv": True},
        "name": "hover_car", "model_identifier": "", "modded_entity_entity_class": "", "modded_entity_version": "1.17",
        "modded_entity_flip_y": True, "visible_box": [5, 3, 1.5], "variable_placeholders": "",
        "variable_placeholder_buttons": [], "timeline_setups": [], "unhandled_root_fields": {},
        "resolution": {"width": 256, "height": 256},
        "elements": body + panes,
        "outliner": [group("body", body), group("glass", panes)],
        "textures": textures,
    }
    out = os.path.join(OUT, "hover_car.bbmodel")
    json.dump(project, open(out, "w"), separators=(",", ":"))
    xs = [v for c in body + panes for v in (c["from"][0], c["to"][0])]
    ys = [v for c in body + panes for v in (c["from"][1], c["to"][1])]
    zs = [v for c in body + panes for v in (c["from"][2], c["to"][2])]
    print(f"{out}: {len(body)} body boxes, {len(panes)} panes, {len(textures)} paints; "
          f"x {min(xs)}..{max(xs)}, y {min(ys)}..{max(ys)}, z {min(zs)}..{max(zs)} (sixteenths of a block)")


if __name__ == "__main__":
    main()
