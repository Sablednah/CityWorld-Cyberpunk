"""Paintings for the city's walls (owner, 2026-11-27: "custom cyberstyle painting are replacements"): twenty one-block
pictures, 32 pixels square, and twenty bigger ones (up to four blocks square). Fourteen are stills of the billboards' own advertisements, cut square; six are drawn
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
    moving = {}
    for name, make in billboards.ADS.items():  # a still of each SQUARE advertisement
        w, h, _ms, frames = make()
        # (a wide or a tall one hangs only at its own shape, below: its middle square was half an advert; owner,
        # 2026-12-01, of twelve of them: "is middle of ad")
        if w != h:
            continue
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
    sizes = {name: (1, 1) for name in made}
    # Bigger pictures (owner, 2026-11-28: "only appearing in 1x1 paintings"; CityWorld 7.4 hangs whatever size fits
    # the wall): the advertisements again at the shapes they were drawn for, and the drawn ones redrawn wide and tall.
    def still(name, wide, high):
        w, h, _ms, frames = billboards.ADS[name]()
        fr = frames[len(frames) // 3]
        # the largest piece of the frame with the picture's proportions, from its middle
        cw, ch = (w, w * high // wide) if w * high <= h * wide else (h * wide // high, h)
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        img = Image.new("RGBA", (cw, ch))
        for y in range(ch):
            for x in range(cw):
                img.putpixel((x, y), tuple(fr.px[y0 + y][x0 + x]) + (255,))
        return _edge(img.resize((wide * S, high * S), Image.NEAREST))

    def _edge(img):
        w, h = img.size
        for i in range(w):
            img.putpixel((i, 0), (16, 16, 22, 255))
            img.putpixel((i, h - 1), (16, 16, 22, 255))
        for i in range(h):
            img.putpixel((0, i), (16, 16, 22, 255))
            img.putpixel((w - 1, i), (16, 16, 22, 255))
        return img

    def tiled(draw, wide, high, seed):
        # a drawn picture at a bigger size: the one-block drawing at double scale, as many across as it takes
        big = Image.new("RGBA", (wide * S, high * S))
        r = random.Random(seed)
        scale = min(wide, high)
        for ty in range(0, high, scale):
            for tx in range(0, wide, scale):
                big.paste(draw(r).resize((scale * S, scale * S), Image.NEAREST), (tx * S, ty * S))
        return _edge(big)

    # each at the shape it was drawn for: the wide screens two by one or four by two, the square and the tall ones so
    # (the tall ones are two by three, as they were drawn: one by two cut their sides off)
    shapes = {"weather": (4, 2), "orbital": (2, 1), "sushi": (2, 1), "nosignal": (4, 2), "noodles": (2, 1),
              "ticker": (4, 2), "glitch": (2, 1), "wire": (4, 2), "sale": (2, 1), "eye": (3, 3), "equaliser": (2, 2),
              "rain": (2, 3), "soda": (2, 3), "transit": (2, 3)}
    for name in billboards.ADS:
        wide, high = shapes.get(name, (2, 2))
        key = f"ad_{name}_{wide}x{high}"
        made[key] = (still(name, wide, high), name.capitalize())
        sizes[key] = (wide, high)
    for key, draw, wide, high, title in (
            ("skyline_4x2", skyline, 4, 2, "Sunset Over the Stacks, Twice"), ("grid_2x2", grid, 2, 2, "Horizon, Large"),
            ("circuit_2x2", circuit, 2, 2, "Board, Large"), ("visor_2x2", face, 2, 2, "Visor, Large"),
            ("glyphs_1x2", lambda r: glyph(r, (255, 70, 170)), 1, 2, "Signs, Pink"),
            ("glyphs_2x1", lambda r: glyph(r, (60, 230, 255)), 2, 1, "Signs, Cyan")):
        made[key] = (tiled(draw, wide, high, key), title)
        sizes[key] = (wide, high)
    # ...and the paintings someone drew (art/paintings/painting_<name>_<wide>x<high>.png at 32 pixels a block, its
    # title in art/paintings/titles.txt as "file | title"; the first batch 2026-12-01, forty of them). Each has
    # its own dark edge.
    import glob
    drawn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art", "paintings")
    titles = {}
    if os.path.exists(os.path.join(drawn, "titles.txt")):
        for line in open(os.path.join(drawn, "titles.txt"), encoding="utf-8-sig"):
            if "|" in line:
                f, t = line.split("|", 1)
                titles[f.strip()] = t.strip()
    for path in sorted(glob.glob(os.path.join(drawn, "painting_*.png"))):
        img = Image.open(path).convert("RGBA")
        name = os.path.basename(path)[len("painting_"):-4]
        made[name] = (img, titles.get(os.path.basename(path), name.replace("_", " ").title()))
        sizes[name] = (img.width // S, img.height // S)
    # The equaliser moves (owner, 2026-12-01: "or even animation - for random equalizer"): a painting's picture is a
    # sprite like a block's, so a strip of frames and an .mcmeta beside it animate it.
    for key, (wide, high) in (("ad_equaliser", (1, 1)), ("ad_equaliser_2x2", (2, 2))):
        w, h, ms, frames = billboards.ADS["equaliser"]()
        strip = Image.new("RGBA", (wide * S, high * S * len(frames)))
        for k, fr in enumerate(frames):
            img = Image.new("RGBA", (w, h))
            for y in range(h):
                for x in range(w):
                    img.putpixel((x, y), tuple(fr.px[y][x]) + (255,))
            strip.paste(_edge(img.resize((wide * S, high * S), Image.NEAREST)), (0, k * high * S))
        made[key] = (strip, made[key][1])
        moving[key] = max(1, round(ms / 50))
    for stale in os.listdir(tex):  # pictures this table no longer makes
        if stale.split(".")[0] not in made:
            os.remove(os.path.join(tex, stale))
    variants = os.path.join(data, MODID, "painting_variant")
    for stale in os.listdir(variants) if os.path.isdir(variants) else []:
        if stale[:-5] not in made:
            os.remove(os.path.join(variants, stale))
    for name, (img, title) in made.items():
        img.save(os.path.join(tex, name + ".png"))
        if name in moving:
            write(os.path.join(tex, name + ".png.mcmeta"), {"animation": {"frametime": moving[name]}})
        # 1.20.1: a painting's title and author are language keys on this line, not part of its file (write()
        # leaves them out of the file: scripts/mc1201.py)
        lang[f"painting.{MODID}.{name}.title"] = title
        lang[f"painting.{MODID}.{name}.author"] = "CityWorld: Cyberpunk"
        write(os.path.join(data, MODID, "painting_variant", name + ".json"),
              {"asset_id": f"{MODID}:{name}", "width": sizes[name][0], "height": sizes[name][1],
               "title": {"text": title, "color": "yellow"}, "author": {"text": "CityWorld: Cyberpunk", "color": "gray"}})
    # 1.20.1: a painting variant is no datapack file on this line (write() leaves the files out: scripts/mc1201.py);
    # they are registered in code, in pixels at the game's sixteen to a block
    java = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src/main/java/com/sablednah/cityworldcyberpunk",
                        "CyberPaintings.java")
    body = ['package com.sablednah.cityworldcyberpunk;', '',
            'import com.sablednah.cityworldcyberpunk.compat.DeferredRegister;',
            'import net.minecraft.core.registries.Registries;',
            'import net.minecraft.world.entity.decoration.PaintingVariant;', '',
            '/** GENERATED by scripts/paintings.py: do not edit. The mod\'s paintings (1.20.1 registers them in code). */',
            'public final class CyberPaintings {', '',
            '    private CyberPaintings() {', '    }', '',
            '    public static final DeferredRegister<PaintingVariant> PAINTINGS =',
            '            DeferredRegister.create(Registries.PAINTING_VARIANT, CyberpunkMod.MODID);', '',
            '    static {']
    for name in sorted(made):
        body.append(f'        PAINTINGS.register("{name}", () -> new PaintingVariant({sizes[name][0] * 16}, {sizes[name][1] * 16}));')
    body += ['    }', '}', '']
    with open(java, "w") as f:
        f.write("\n".join(body))
    ids = [f"{MODID}:{n}" for n in made]
    write(os.path.join(data, "cityworld/tags/painting_variant/look/cyberpunk/paintings.json"), {"replace": False, "values": ids})
    write(os.path.join(data, "minecraft/tags/painting_variant/placeable.json"), {"replace": False, "values": ids})
    return []
