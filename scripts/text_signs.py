"""The neon text signs: their textures, the neon font, block and item models, loot, tags and names.
Called from gen_blocks.py (one run writes everything); the Java is hand-written in sign/ and client/.

A sign here is vanilla's sign on a "wood" of its own (WoodType cityworld_cyberpunk:neon), so its pictures sit where
the sign renderers look for a wood's: textures/entity/signs/neon.png and textures/entity/signs/hanging/neon.png, each
laid out as the vanilla model's boxes unwrap (64 x 32), and textures/gui/hanging_signs/neon.png for the editor.
The font is a bitmap of tube letters drawn from strokes below: one stroke weight, round ends, like bent glass.
"""
import json
import math
import os

from PIL import Image, ImageDraw

MODID = "cityworld_cyberpunk"

FRAME = (59, 63, 71, 255)
FRAME_LIT = (88, 93, 104, 255)
FRAME_DARK = (36, 38, 44, 255)
FACE = (12, 14, 19, 255)
FACE_LINE = (18, 21, 28, 255)
POLE = (44, 47, 53, 255)
POLE_LIT = (70, 74, 82, 255)
CABLE = (30, 31, 35, 255)
CABLE_LIT = (58, 60, 66, 255)
PINK = (255, 79, 216, 255)
PINK_CORE = (255, 196, 244, 255)
CYAN = (60, 230, 255, 255)
CYAN_CORE = (200, 250, 255, 255)
CLEAR = (0, 0, 0, 0)


def fill(img, x0, y0, x1, y1, colour):
    for x in range(x0, x1):
        for y in range(y0, y1):
            img.putpixel((x, y), colour)


def metal(img, x0, y0, x1, y1):
    """Brushed dark metal: lit on the top row, dark on the bottom."""
    for x in range(x0, x1):
        for y in range(y0, y1):
            c = FRAME_LIT if y == y0 else FRAME_DARK if y == y1 - 1 else FRAME
            if (x * 7 + y * 3) % 11 == 0 and y not in (y0, y1 - 1):
                c = FRAME_LIT
            img.putpixel((x, y), c)


def face(img, x0, y0, x1, y1):
    """A panel of black glass in a one-pixel metal frame, with the faintest scan lines."""
    metal(img, x0, y0, x1, y1)
    for x in range(x0 + 1, x1 - 1):
        for y in range(y0 + 1, y1 - 1):
            img.putpixel((x, y), FACE_LINE if (y - y0) % 3 == 0 else FACE)
    # a glint across the top left corner
    for i in range(3):
        if x0 + 1 + i < x1 - 1:
            img.putpixel((x0 + 1 + i, y0 + 1), FACE_LINE)


def pole(img, x0, y0, x1, y1):
    for x in range(x0, x1):
        for y in range(y0, y1):
            img.putpixel((x, y), POLE_LIT if (x - x0) % 2 == 0 else POLE)


def sign_texture():
    """The standing/wall sign model: board box 24x12x2 at UV (0,0), stick 2x14x2 at UV (0,14)."""
    img = Image.new("RGBA", (64, 32), CLEAR)
    metal(img, 2, 0, 50, 2)       # top and bottom of the board
    metal(img, 0, 2, 2, 14)       # its ends
    metal(img, 26, 2, 28, 14)
    face(img, 2, 2, 26, 14)       # front
    face(img, 28, 2, 52, 14)      # back
    pole(img, 2, 14, 6, 16)       # stick top/bottom
    pole(img, 0, 16, 8, 30)       # stick sides
    return img


def hanging_texture():
    """The hanging sign model: bar 16x2x4 at UV (0,0), chains at (0,6) (6,6) and (14,6), board 14x10x2 at (0,12)."""
    img = Image.new("RGBA", (64, 32), CLEAR)
    metal(img, 4, 0, 36, 4)       # the bar: top, bottom
    metal(img, 0, 4, 40, 6)       # and its sides
    for x0 in (0, 6):             # the two straight hangers: a thin cable
        for y in range(6, 12):
            img.putpixel((x0 + 1, y), CABLE_LIT if y % 2 == 0 else CABLE)
    for i in range(6):            # the V hangers, from the board's corners to the bar's middle
        img.putpixel((14 + i, 11 - i), CABLE_LIT if i % 2 == 0 else CABLE)
        img.putpixel((25 - i, 11 - i), CABLE_LIT if i % 2 == 0 else CABLE)
    metal(img, 2, 12, 30, 14)     # board top, bottom
    metal(img, 0, 14, 2, 24)      # its ends
    metal(img, 16, 14, 18, 24)
    face(img, 2, 14, 16, 24)      # front
    face(img, 18, 14, 32, 24)     # back
    return img


def hanging_gui():
    img = Image.new("RGBA", (16, 16), CLEAR)
    metal(img, 1, 0, 15, 2)
    for y in range(2, 5):
        img.putpixel((4, y), CABLE_LIT)
        img.putpixel((11, y), CABLE_LIT)
    face(img, 1, 5, 15, 15)
    return img


def squiggle(img, x0, x1, y, glow, core):
    """A line of lit "lettering" for an item icon."""
    for x in range(x0, x1):
        dy = 0 if (x // 2) % 3 else -1
        img.putpixel((x, y + dy), core)
        for yy in (y + dy - 1, y + dy + 1):
            if img.getpixel((x, yy))[3] and img.getpixel((x, yy)) != core:
                img.putpixel((x, yy), glow)


def sign_icon():
    img = Image.new("RGBA", (16, 16), CLEAR)
    face(img, 0, 2, 16, 11)
    squiggle(img, 3, 13, 6, PINK, PINK_CORE)
    pole(img, 7, 11, 9, 16)
    return img


def hanging_icon():
    img = Image.new("RGBA", (16, 16), CLEAR)
    metal(img, 1, 0, 15, 2)
    for y in range(2, 4):
        img.putpixel((4, y), CABLE_LIT)
        img.putpixel((11, y), CABLE_LIT)
    face(img, 1, 4, 15, 14)
    squiggle(img, 4, 12, 9, CYAN, CYAN_CORE)
    return img


# --- the font: strokes on an 8 x 12 box (y down, 12 = the baseline) ------------------------------------------------
def arc(cx, cy, rx, ry, a0, a1):
    return ("arc", cx, cy, rx, ry, a0, a1)


O_RING = [arc(4, 6, 4, 6, 0, 360)]
GLYPHS = {
    "A": [[(0, 12), (0, 4), arc(4, 4, 4, 4, 180, 360), (8, 12)], [(0, 7.5), (8, 7.5)]],
    "B": [[(0, 0), (0, 12)], [(0, 0), (4.5, 0), arc(4.5, 3, 3, 3, -90, 90), (0, 6)],
          [(0, 6), (5, 6), arc(5, 9, 3, 3, -90, 90), (0, 12)]],
    "C": [[arc(4.5, 6, 4.5, 6, 40, 320)]],
    "D": [[(0, 0), (0, 12), (3, 12), arc(3, 6, 5, 6, 90, -90), (0, 0)]],
    "E": [[(8, 0), (0, 0), (0, 12), (8, 12)], [(0, 6), (6, 6)]],
    "F": [[(8, 0), (0, 0), (0, 12)], [(0, 6), (6, 6)]],
    "G": [[arc(4.5, 6, 4.5, 6, -45, -360), (9, 7), (9, 6), (5, 6)]],
    "H": [[(0, 0), (0, 12)], [(8, 0), (8, 12)], [(0, 6), (8, 6)]],
    "I": [[(3, 0), (3, 12)], [(1, 0), (5, 0)], [(1, 12), (5, 12)]],
    "J": [[(8, 0), (8, 8), arc(4, 8, 4, 4, 0, 180)]],
    "K": [[(0, 0), (0, 12)], [(8, 0), (0, 7)], [(3, 4.5), (8, 12)]],
    "L": [[(0, 0), (0, 12), (8, 12)]],
    "M": [[(0, 12), (0, 0), (4, 7), (8, 0), (8, 12)]],
    "N": [[(0, 12), (0, 0), (8, 12), (8, 0)]],
    "O": [O_RING],
    "P": [[(0, 12), (0, 0), (5, 0), arc(5, 3.5, 3, 3.5, -90, 90), (0, 7)]],
    "Q": [O_RING, [(5, 9), (8.5, 12.5)]],
    "R": [[(0, 12), (0, 0), (5, 0), arc(5, 3.5, 3, 3.5, -90, 90), (0, 7)], [(4, 7), (8, 12)]],
    "S": [[arc(4, 3, 4, 3, -15, -270), arc(4, 9, 4, 3, -90, 165)]],
    "T": [[(0, 0), (8, 0)], [(4, 0), (4, 12)]],
    "U": [[(0, 0), (0, 8), arc(4, 8, 4, 4, 180, 0), (8, 0)]],
    "V": [[(0, 0), (4, 12), (8, 0)]],
    "W": [[(0, 0), (2, 12), (4, 5), (6, 12), (8, 0)]],
    "X": [[(0, 0), (8, 12)], [(8, 0), (0, 12)]],
    "Y": [[(0, 0), (4, 6), (8, 0)], [(4, 6), (4, 12)]],
    "Z": [[(0, 0), (8, 0), (0, 12), (8, 12)]],
    "0": [[arc(4, 6, 4, 6, 0, 360)], [(6.5, 2), (1.5, 10)]],
    "1": [[(1.5, 2.5), (4, 0), (4, 12)], [(1, 12), (7, 12)]],
    "2": [[arc(4, 3.5, 4, 3.5, 180, 385), (0, 12), (8, 12)]],
    "3": [[arc(4, 3, 4, 3, 200, 450), arc(4, 9, 4, 3, -90, 160)]],
    "4": [[(6, 12), (6, 0), (0, 8), (8, 8)]],
    "5": [[(8, 0), (0, 0), (0, 5.2), arc(4, 8.6, 4, 3.4, -90, 160)]],
    "6": [[arc(4, 6, 4, 6, 300, 180), arc(4, 8.5, 4, 3.5, 180, 540)]],
    "7": [[(0, 0), (8, 0), (3, 12)]],
    "8": [[arc(4, 3, 3.5, 3, 0, 360)], [arc(4, 9, 4, 3, 0, 360)]],
    "9": [[arc(4, 3.5, 4, 3.5, 0, 360)], [(8, 3.5), arc(4, 6, 4, 6, 0, 120)]],
    ".": [[(1, 12)]],
    ",": [[(1.5, 11), (0, 14)]],
    "'": [[(1, 0), (1, 3)]],
    "\"": [[(0, 0), (0, 3)], [(3, 0), (3, 3)]],
    "!": [[(1, 0), (1, 8.5)], [(1, 12)]],
    "?": [[arc(4, 3, 4, 3, 180, 450), (4, 8.5)], [(4, 12)]],
    "-": [[(0, 6.5), (5, 6.5)]],
    ":": [[(1, 4)], [(1, 11)]],
    "/": [[(0, 12), (6, 0)]],
    "+": [[(0, 6), (6, 6)], [(3, 3), (3, 9)]],
}

CELL = 16
SUPER = 4  # drawn four times larger, then brought down: round, even strokes


def points(stroke, sx, sy, ox, oy):
    out = []
    for item in stroke:
        if isinstance(item, tuple) and item and item[0] == "arc":
            _, cx, cy, rx, ry, a0, a1 = item
            steps = max(6, int(abs(a1 - a0) / 8))
            for i in range(steps + 1):
                a = math.radians(a0 + (a1 - a0) * i / steps)
                out.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        else:
            out.append(item)
    return [((ox + x * sx) * SUPER, (oy + y * sy) * SUPER) for x, y in out]


def glyph(strokes, small):
    big = Image.new("L", (CELL * SUPER, CELL * SUPER), 0)
    draw = ImageDraw.Draw(big)
    # caps: 8 x 12 box to pixels 1.5..9.5 x 0.6..12.6, so the bottom stroke sits on the baseline row (ascent 7 = 14 px)
    sx, sy, ox, oy = 1.0, 1.0, 1.5, 0.6
    width = 2 * SUPER
    for stroke in strokes:
        if small:  # lower case: small capitals, 70% of the height, a little narrower
            stroke = [item if (isinstance(item, tuple) and item and item[0] == "arc") else item for item in stroke]
            pts = points(stroke, 0.85, 0.7, ox, oy + 12 * 0.3)
        else:
            pts = points(stroke, sx, sy, ox, oy)
        if len(pts) == 1:
            x, y = pts[0]
            r = width * 0.62
            draw.ellipse((x - r, y - r, x + r, y + r), fill=255)
            continue
        draw.line(pts, fill=255, width=width, joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width / 2
            draw.ellipse((x - r, y - r, x + r, y + r), fill=255)
    small_img = big.resize((CELL, CELL), Image.BOX)
    out = Image.new("RGBA", (CELL, CELL), CLEAR)
    for x in range(CELL):
        for y in range(CELL):
            if small_img.getpixel((x, y)) >= 100:
                out.putpixel((x, y), (255, 255, 255, 255))
    return out


def font():
    chars = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] + [c.lower() for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"] \
        + [c for c in GLYPHS if not c.isalpha()]
    rows = (len(chars) + 15) // 16
    sheet = Image.new("RGBA", (16 * CELL, rows * CELL), CLEAR)
    lines = []
    for r in range(rows):
        line = ""
        for c in range(16):
            i = r * 16 + c
            if i < len(chars):
                ch = chars[i]
                sheet.paste(glyph(GLYPHS[ch.upper()], ch.islower()), (c * CELL, r * CELL))
                line += ch
            else:
                line += "\u0000"
        lines.append(line)
    return sheet, lines


def text_signs(lang, write, assets, data):
    tex = os.path.join(assets, "textures")
    for path, img in (("entity/signs/neon.png", sign_texture()), ("entity/signs/hanging/neon.png", hanging_texture()),
                      ("gui/hanging_signs/neon.png", hanging_gui()), ("item/neon_sign.png", sign_icon()),
                      ("item/neon_hanging_sign.png", hanging_icon())):
        os.makedirs(os.path.dirname(os.path.join(tex, path)), exist_ok=True)
        img.save(os.path.join(tex, path))
    sheet, lines = font()
    os.makedirs(os.path.join(tex, "font"), exist_ok=True)
    sheet.save(os.path.join(tex, "font/neon.png"))
    write(os.path.join(assets, "font/neon.json"), {"providers": [
        {"type": "bitmap", "file": f"{MODID}:font/neon.png", "height": 8, "ascent": 7, "chars": lines},
        {"type": "reference", "id": "minecraft:default"},  # anything the tubes lack
    ]})
    blocks = {"neon_sign": ("Neon Sign", "neon_sign"), "neon_wall_sign": ("Neon Wall Sign", "neon_sign"),
              "neon_hanging_sign": ("Neon Hanging Sign", "neon_hanging_sign"),
              "neon_wall_hanging_sign": ("Neon Wall Hanging Sign", "neon_hanging_sign")}
    for bid, (name, item) in blocks.items():
        write(os.path.join(assets, "blockstates", bid + ".json"), {"variants": {"": {"model": f"{MODID}:block/{item}"}}})
        write(os.path.join(data, MODID, "loot_table/blocks", bid + ".json"), {
            "type": "minecraft:block",
            "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MODID}:{item}"}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        })
        lang[f"block.{MODID}.{bid}"] = name
    for item in ("neon_sign", "neon_hanging_sign"):
        write(os.path.join(assets, "models/block", item + ".json"),
              {"textures": {"particle": f"{MODID}:block/dark_metal_panel"}})
        write(os.path.join(assets, "models/item", item + ".json"),
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MODID}:item/{item}"}})
        write(os.path.join(assets, "items", item + ".json"),
              {"model": {"type": "minecraft:model", "model": f"{MODID}:item/{item}"}})
    for tag, bid in (("standing_signs", "neon_sign"), ("wall_signs", "neon_wall_sign"),
                     ("ceiling_hanging_signs", "neon_hanging_sign"), ("wall_hanging_signs", "neon_wall_hanging_sign")):
        write(os.path.join(data, "minecraft/tags/block", tag + ".json"), {"replace": False, "values": [f"{MODID}:{bid}"]})
    return list(blocks)
