"""Paintings for the city's walls (owner, 2026-11-27: "custom cyberstyle painting are replacements"): twenty one-block
pictures, 32 pixels square. Fourteen are stills of the billboards' own advertisements, cut square; six are drawn
here. CityWorld 7.4 hangs a look's own paintings in place of the game's (painting-variant tag
cityworld:look/<look>/paintings); players may place them like any other (minecraft:placeable).
"""
import os
import random

from PIL import Image

MODID = "cityworld_cyberpunk"
S = 32


def _frame(img):
    for i in range(S):
        for x, y in ((i, 0), (i, S - 1), (0, i), (S - 1, i)):
            img.putpixel((x, y), (16, 16, 22, 255))
    return img


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def skyline(rnd):
    img = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            img.putpixel((x, y), _mix((255, 96, 160), (40, 16, 96), y / (S - 1)))
    for dx in range(-6, 7):
        for dy in range(-6, 7):
            if dx * dx + dy * dy <= 36 and (11 + dy) % 3 != 2:
                img.putpixel((16 + dx, 11 + dy), (255, 226, 130, 255))
    x = 1
    while x < S - 1:
        w, h = rnd.randint(2, 5), rnd.randint(8, 20)
        for xx in range(x, min(S - 1, x + w)):
            for yy in range(S - 1 - h, S - 1):
                lit = rnd.random() < 0.18 and yy % 2 == 0
                img.putpixel((xx, yy), (255, 220, 120, 255) if lit else (14, 10, 28, 255))
        x += w + rnd.randint(0, 1)
    return img


def grid(rnd):
    img = Image.new("RGBA", (S, S))
    for y in range(S):
        for x in range(S):
            img.putpixel((x, y), _mix((24, 8, 60), (250, 80, 170), y / 15) if y < 16 else (10, 6, 30, 255))
    for k in range(8):  # the floor's lines, closer together toward the horizon
        y = 16 + int((k / 7) ** 2 * 15)
        for x in range(S):
            img.putpixel((x, y), (60, 230, 255, 255))
    for k in range(-6, 7):
        for y in range(16, S):
            x = int(16 + k * (y - 14) * 0.45)
            if 0 <= x < S:
                img.putpixel((x, y), (60, 230, 255, 255))
    return img


def circuit(rnd):
    img = Image.new("RGBA", (S, S), (10, 20, 22, 255))
    for _ in range(9):
        x, y = rnd.randrange(2, S - 2), rnd.randrange(2, S - 2)
        for _leg in range(rnd.randint(2, 4)):
            dx, dy = rnd.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            for _step in range(rnd.randint(3, 9)):
                if 1 <= x < S - 1 and 1 <= y < S - 1:
                    img.putpixel((x, y), (40, 220, 190, 255))
                x, y = x + dx, y + dy
        if 1 <= x < S - 1 and 1 <= y < S - 1:
            img.putpixel((x, y), (255, 210, 80, 255))
    for cx, cy in ((9, 9), (22, 20)):
        for xx in range(cx - 3, cx + 4):
            for yy in range(cy - 3, cy + 4):
                img.putpixel((xx, yy), (26, 28, 34, 255))
    return img


def glyph(rnd, tone):
    img = Image.new("RGBA", (S, S), (12, 10, 18, 255))
    for _ in range(rnd.randint(4, 6)):  # strokes on a grid: reads as a sign in a script nobody here can read
        x0, y0 = rnd.choice((7, 12, 16, 20, 25)), rnd.choice((6, 11, 16, 21, 26))
        across = rnd.random() < 0.5
        n = rnd.choice((8, 12, 18))
        for i in range(n):
            x, y = (x0 - n // 2 + i, y0) if across else (x0, y0 - n // 2 + i)
            for t in (0, 1):
                xx, yy = (x, y + t) if across else (x + t, y)
                if 2 <= xx < S - 2 and 2 <= yy < S - 2:
                    img.putpixel((xx, yy), tone + (255,))
    return img


def face(rnd):
    img = Image.new("RGBA", (S, S), (18, 12, 30, 255))
    for y in range(S):  # a head in profile-less silhouette, a visor of light across it
        for x in range(S):
            dx, dy = (x - 16) / 9.0, (y - 14) / 11.0
            if dx * dx + dy * dy <= 1 or (y > 22 and abs(x - 16) < 12):
                img.putpixel((x, y), (40, 30, 56, 255))
    for x in range(8, 25):
        for y in (12, 13, 14):
            img.putpixel((x, y), (255, 60, 150, 255) if (x + y) % 5 else (255, 200, 230, 255))
    return img


def paintings(lang, write, assets, data):
    import billboards
    tex = os.path.join(assets, "textures/painting")
    os.makedirs(tex, exist_ok=True)
    made = {}
    for name, make in billboards.ADS.items():  # a still of each advertisement, its middle square
        w, h, _ms, frames = make()
        fr = frames[len(frames) // 3]
        side = min(w, h)
        x0, y0 = (w - side) // 2, (h - side) // 2
        img = Image.new("RGBA", (side, side))
        for y in range(side):
            for x in range(side):
                img.putpixel((x, y), tuple(fr.px[y0 + y][x0 + x]) + (255,))
        made["ad_" + name] = (_frame(img.resize((S, S), Image.NEAREST)), name.capitalize())
    rnd = random.Random("paintings")
    made["skyline"] = (_frame(skyline(rnd)), "Sunset Over the Stacks")
    made["grid"] = (_frame(grid(rnd)), "Horizon")
    made["circuit"] = (_frame(circuit(rnd)), "Board")
    made["glyph_pink"] = (_frame(glyph(rnd, (255, 70, 170))), "Sign, Pink")
    made["glyph_cyan"] = (_frame(glyph(rnd, (60, 230, 255))), "Sign, Cyan")
    made["visor"] = (_frame(face(rnd)), "Visor")
    for name, (img, title) in made.items():
        img.save(os.path.join(tex, name + ".png"))
        write(os.path.join(data, MODID, "painting_variant", name + ".json"),
              {"asset_id": f"{MODID}:{name}", "width": 1, "height": 1,
               "title": {"text": title, "color": "yellow"}, "author": {"text": "CityWorld: Cyberpunk", "color": "gray"}})
    ids = [f"{MODID}:{n}" for n in made]
    write(os.path.join(data, "cityworld/tags/painting_variant/look/cyberpunk/paintings.json"), {"replace": False, "values": ids})
    write(os.path.join(data, "minecraft/tags/painting_variant/placeable.json"), {"replace": False, "values": ids})
    return []
