#!/usr/bin/env python3
"""Draw the trains against the space CityWorld leaves them, without the game.

    python3 scripts/train_view.py <out dir> [--old | --open]

For each family (the metro, the maglev), from scripts/trains.py's boxes and its SECTIONS (what stands across the
track at each kind of place, measured in CityWorld's source):

  <family>-front-<place>.png   looking along the track: the place's solids, this track's train and the other
                               track's, the box the game collides (dashed), and in RED every part of a train
                               that stands in a solid
  <family>-side.png            from the side: the driving car and a carriage a coupling apart, the platform's
                               top, the seats, a player standing on the platform and one seated at each seat
  <family>-view.png            the two vehicles from above and one side, shaded: for the shape

--open draws them with their doors open (under names open-<family>-...).
--old draws the trains as they were before 2026-12-28 (OLD below, copied from the hand-written model this
replaced) under the names old-<family>-...: the known fault the check and these pictures are proved on (the
metro's side stood in the platform).

WHAT IT IS NOT: the game. It is a drawing of the generator's numbers; whether the game draws the same boxes in
the same place (the model's foot on the rail's surface, a sixteenth over the rail block's bottom) is taken from
the renderer's source and from the old model as it was seen in the game, not proved here.
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trains  # noqa: E402

S = 6  # picture pixels to one of the model's


def old_boxes(kind):
    """The model as it was (client/RailTrainModel.java before 2026-12-28), in trains.py's own form."""
    family, driven, _ = trains.KINDS[kind]
    maglev, END, out = family == "maglev", 24, []

    def box(part, skin, left, foot, front, wide, high, deep):
        out.append((part, skin, left, foot, front, wide, high, deep))
    front = -END if not driven else -12 if maglev else -20
    deep = END - front
    box("body", "under", -10, 3, front, 20, 2, deep)
    for side in (-10, 9):
        box("body", "hull", side, 5, front, 1, 10, deep)
        box("body", "hull", side, 25, front, 1, 3, deep)
        z = END - 2
        while z > front + 2:
            box("body", "hull", side, 15, z, 1, 10, 2)
            z -= 12 if maglev else 8
        box("body", "hull", side, 15, front, 1, 10, 2)
        box("glass", "glass", side + 0.25, 15, front, 0.5, 10, deep)
    box("body", "hull", -9, 5, END - 1, 18, 23, 1)
    box("body", "trim", -3, 5, END, 6, 19, 0.25)
    box("body", "trim", -1.5, 3, END, 3, 2, 2)
    if maglev:
        box("body", "hull", -10, 28, front, 20, 1, deep)
        box("body", "hull", -8, 29, front + 2, 16, 1, deep - 4)
    else:
        box("body", "hull", -10, 28, front, 20, 2, deep)
    box("body", "seat", -4, 5, front + 1, 8, 2, deep - 2)
    for side in (-10.25, 10):
        box("lights", "light", side, 9, front, 0.25, 1, deep)
        if not maglev:
            box("lights", "light", side, 26, front, 0.25, 1, deep)
    if maglev:
        box("body", "under", -9, 0, -22 if driven else -23, 18, 3, 45 if driven else 46)
    else:
        for z in (-21, 9):
            box("body", "under", -6, 1, z, 12, 2, 12)
            for wheel in (z + 1, z + 7):
                box("body", "trim", -7.5, 0, wheel, 1.5, 4, 4)
                box("body", "trim", 6, 0, wheel, 1.5, 4, 4)
        box("body", "under", -7, 1, -6, 14, 2, 12)
    if not driven:
        box("body", "hull", -9, 5, -END, 18, 23, 1)
        box("body", "trim", -3, 5, -END - 0.25, 6, 19, 0.25)
        box("body", "trim", -1.5, 3, -END - 2, 3, 2, 2)
    elif maglev:
        box("body", "hull", -9, 5, -12, 18, 10, 1)
        box("body", "hull", -9, 25, -12, 18, 3, 1)
        box("glass", "glass", -9, 15, -11.75, 18, 10, 0.5)
        box("body", "hull", -8, 15, -16, 16, 4, 4)
        box("body", "hull", -9, 3, -20, 18, 12, 8)
        box("body", "hull", -7, 3, -END, 14, 8, 4)
        box("lights", "lamp", -6, 7, -END - 0.25, 3, 2, 0.25)
        box("lights", "lamp", 3, 7, -END - 0.25, 3, 2, 0.25)
    else:
        box("body", "hull", -10, 5, -20, 2, 23, 1)
        box("body", "hull", 8, 5, -20, 2, 23, 1)
        box("body", "hull", -8, 3, -END, 16, 12, 4)
        box("body", "hull", -8, 25, -END, 16, 3, 4)
        box("body", "hull", -8, 15, -END, 1, 10, 4)
        box("body", "hull", 7, 15, -END, 1, 10, 4)
        box("glass", "glass", -7, 15, -END + 0.25, 14, 10, 0.5)
        box("lights", "lamp", -7, 6, -END - 0.25, 3, 2, 0.25)
        box("lights", "lamp", 4, 6, -END - 0.25, 3, 2, 0.25)
    if driven:
        box("lights", "tail", -8, 7, END, 2, 2, 0.25)
        box("lights", "tail", 6, 7, END, 2, 2, 0.25)
    return out


def drawn(kind, open_=False):
    """A vehicle's boxes with every door's leaves where they are: shut, or slid their own width into the wall. A
    leaf's part comes back plain ("body", "glass")."""
    out = []
    for part, material, left, foot, front, wide, high, deep in trains.boxes(kind):
        part, _, leaf = part.partition("/")
        if leaf and open_:
            z0, z1 = trains.DOORS[kind][0]
            front += (z1 - z0) / 2 * (-1 if leaf.endswith("fore") else 1)
        out.append((part, material, left, foot, front, wide, high, deep))
    return out


OLD = {"box": (0.98, 1.0), "seat": 0.45,
       "seats": {"maglev_train": [(0.25, 0), (-0.5625, 0)], "metro_train": [(0.25, 0), (-0.5625, 0)],
                 "maglev_car": [(a, 0) for a in (0.797, 0.094, -0.609, -1.3125)],
                 "metro_car": [(a, 0) for a in (0.797, 0.094, -0.609, -1.3125)]}}
STONE = {"platform": (150, 146, 120), "pillar": (120, 120, 132), "canopy post": (120, 120, 132)}


def colour(family, material):
    r, g, b, a, _ = trains.SKINS[family].get(material, trains.SKINS[family]["hull"])
    return (r, g, b, a)


def front(family, its, name, section, box_size, path):
    """Looking along the track at one place."""
    solids = section["solids"]
    twin = section.get("twin")
    x0 = min([s[0] for s in solids] + [-40]) - 8
    x1 = max([s[1] for s in solids] + [40, (twin or 0) + 30]) + 8
    y0, y1 = -20, max([s[3] for s in solids] + [70]) + 6
    W, H = int((x1 - x0) * S), int((y1 - y0) * S)
    img = Image.new("RGBA", (W, H), (24, 26, 32, 255))

    def px(x, y):
        return (x - x0) * S, (y1 - y) * S

    def rect(draw, xa, xb, ya, yb, **kw):
        (ax, ay), (bx, by) = px(xa, yb), px(xb, ya)
        draw.rectangle([ax, ay, bx - 1, by - 1], **kw)
    d = ImageDraw.Draw(img, "RGBA")
    # the grid of blocks, faint; the bed under the rails
    for k in range(-12, 13):
        gx = px(16 * k - 8, 0)[0]
        d.line([gx, 0, gx, H], fill=(44, 48, 58, 255))
    for j in range(-1, 9):
        gy = px(0, 16 * j - 1)[1]
        d.line([0, gy, W, gy], fill=(44, 48, 58, 255))
    rect(d, x0, x1, y0, -1, fill=(52, 54, 62, 255))
    for sx0, sx1, sy0, sy1, what in solids:
        rect(d, sx0, sx1, sy0, sy1, fill=STONE.get(what, (96, 98, 108)) + (255,), outline=(20, 20, 24, 255))
    ats = [0] if twin is None else [0, twin]
    for at in ats:
        # the track: the monorail's beam or the maglev's guideway (scripts/rail_kit.py), as a block's own pixels
        if family == "metro":
            rect(d, at - 4, at + 4, -1, 0, fill=(70, 74, 84, 255))
            rect(d, at - 2, at + 2, 0, 3, fill=(70, 74, 84, 255))
            rect(d, at - 4, at + 4, 3, 5, fill=(96, 100, 112, 255))
            rect(d, at - 1, at + 1, 5, 5.2, fill=(255, 122, 30, 255))
        else:
            rect(d, at - 7, at + 7, -1, 0, fill=(70, 74, 84, 255))
            for a, b in ((-7, -5), (5, 7)):
                rect(d, at + a, at + b, 0, 1, fill=(96, 100, 112, 255))
            rect(d, at - 3, at + 3, 0, 2.2, fill=(96, 100, 112, 255))
    for at in ats:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer, "RGBA")
        # back to front: the tail first (the picture looks at the nose)
        for part, material, left, foot, zf, wide, high, deep in sorted(its, key=lambda b: -(b[4] + b[7])):
            r, g, b, a = colour(family, material)
            rect(ld, at + left, at + left + wide, foot, foot + high, fill=(r, g, b, 255 if part != "glass" else 110))
        img.alpha_composite(layer)
    d = ImageDraw.Draw(img, "RGBA")
    # in red: where a train stands in something
    hits = 0
    for box in its:
        _, _, left, foot, _, wide, high, _ = box
        for at in ats:
            for sx0, sx1, sy0, sy1, what in solids:
                ax, bx = max(left + at, sx0), min(left + at + wide, sx1)
                ay, by = max(foot, sy0), min(foot + high, sy1)
                if ax < bx and ay < by:
                    rect(d, ax, bx, ay, by, fill=(255, 30, 30, 255))
                    hits += 1
    for at in ats:
        w, h = box_size
        (ax, ay), (bx, by) = px(at - 8 * w, h * 16), px(at + 8 * w, 0)
        for x in range(int(ax), int(bx), 8):
            d.line([x, ay, x + 4, ay], fill=(255, 255, 0, 255))
            d.line([x, by, x + 4, by], fill=(255, 255, 0, 255))
        for y in range(int(ay), int(by), 8):
            d.line([ax, y, ax, y + 4], fill=(255, 255, 0, 255))
            d.line([bx, y, bx, y + 4], fill=(255, 255, 0, 255))
    # the platform's top, right across: nothing wider than the rail's block may be under this line
    py = px(0, trains.PLATFORM)[1]
    for x in range(0, W, 10):
        d.line([x, py, x + 5, py], fill=(80, 255, 120, 255))
    d.text((6, 4), f"{family} in the {name}: looking along the track; a square is a block; green: the platform's top; "
                   f"yellow: the box the game collides; RED: in a solid ({hits} boxes)", fill=(235, 235, 235, 255))
    seen = set()
    for sx0, sx1, sy0, sy1, what in solids:
        if what not in seen:
            seen.add(what)
            tx, ty = px(max(sx0, x0 + 1) + 1, min(sy1, y1 - 1) - 1)
            d.text((tx, ty), what, fill=(0, 0, 0, 255))
    img.convert("RGB").save(path)
    return hits


def side(family, kinds, get, seats, seat_height, box_size, path):
    """From the side: the driving car and a carriage a coupling apart, standing at a platform."""
    gap = 3.35 * 16
    z0, z1, y0, y1 = -40, gap + 40, -20, 84
    W, H = int((z1 - z0) * S), int((y1 - y0) * S)
    img = Image.new("RGBA", (W, H), (24, 26, 32, 255))
    d = ImageDraw.Draw(img, "RGBA")

    def px(z, y):
        return (z - z0) * S, (y1 - y) * S

    def rect(draw, za, zb, ya, yb, **kw):
        (ax, ay), (bx, by) = px(za, yb), px(zb, ya)
        draw.rectangle([ax, ay, bx - 1, by - 1], **kw)
    for k in range(-4, 12):
        gx = px(16 * k, 0)[0]
        d.line([gx, 0, gx, H], fill=(44, 48, 58, 255))
    for j in range(-1, 6):
        gy = px(0, 16 * j - 1)[1]
        d.line([0, gy, W, gy], fill=(44, 48, 58, 255))
    rect(d, z0, z1, y0, -1, fill=(52, 54, 62, 255))
    # the platform BEHIND the train (its top the top of the rail's block), drawn first
    rect(d, z0, z1, -1, trains.PLATFORM, fill=(110, 106, 88, 255))
    rect(d, z0, z1, 0, 5.2 if family == "metro" else 2.2, fill=(96, 100, 112, 255))
    for n, kind in enumerate(kinds):
        at = n * gap
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer, "RGBA")
        for part, material, left, foot, zf, wide, high, deep in sorted(get(kind), key=lambda b: b[2]):
            r, g, b, a = colour(family, material)
            rect(ld, at + zf, at + zf + deep, foot, foot + high, fill=(r, g, b, 255 if part != "glass" else 110))
        img.alpha_composite(layer)
        d = ImageDraw.Draw(img, "RGBA")
        # a rider at each seat: the game stands a player's feet 0.6 under the seat; 1.8 high, the eyes at 1.62
        for ahead, _ in seats[kind]:
            z, feet = at - ahead * 16, (seat_height - 0.6) * 16
            rect(d, z - 4.8, z + 4.8, feet, feet + 28.8, outline=(255, 120, 255, 255))
            ex, ey = px(z, feet + 1.62 * 16)
            d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 120, 255, 255))
        w, h = box_size
        (ax, ay), (bx, by) = px(at - 8 * w, h * 16), px(at + 8 * w, 0)
        d.rectangle([ax, ay, bx, by], outline=(255, 255, 0, 255))
    # someone standing on the platform, in front of the gap between the two
    z = gap / 2
    rect(d, z - 4.8, z + 4.8, trains.PLATFORM, trains.PLATFORM + 28.8, outline=(120, 220, 255, 255))
    ex, ey = px(z, trains.PLATFORM + 1.62 * 16)
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(120, 220, 255, 255))
    py = px(0, trains.PLATFORM)[1]
    for x in range(0, W, 10):
        d.line([x, py, x + 5, py], fill=(80, 255, 120, 255))
    d.text((6, 4), f"{family}: from the platform's side, the nose to the left; green: the platform's top (it is behind "
                   "the train); yellow: the box the game collides; pink: a rider at each seat; blue: a player on the "
                   "platform", fill=(235, 235, 235, 255))
    img.convert("RGB").save(path)


def view(family, kinds, get, path):
    """The two vehicles from above and one side, each box's three seen faces shaded, nearest surface at each pixel
    (a depth to every pixel, as the game has: the solid first, the glass over it far to near)."""
    import numpy as np
    gap = 3.35 * 16
    solid, glass = [], []
    for n, kind in enumerate(kinds):
        for part, material, left, foot, zf, wide, high, deep in get(kind):
            r, g, b, _ = colour(family, material)
            x0, x1, y0, y1, z0, z1 = left, left + wide, foot, foot + high, zf + n * gap, zf + n * gap + deep
            # seen from the nose's left and above: the top, the -x side and the -z end
            for quad, shade in (([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 1.0),
                                ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], 0.8),
                                ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], 0.62)):
                (glass if part == "glass" else solid).append((quad, (int(r * shade), int(g * shade), int(b * shade))))
    k = S * 0.8

    def flat(p):
        x, y, z = p
        return (z - x) * 0.82 * k, (-y - (x + z) * 0.42) * k  # (what is further is higher on the page)

    def depth(p):  # further from the eye is greater: the eye is toward -x, +y, -z
        x, y, z = p
        return x + z - 0.9 * y
    pts = [flat(p) for quad, _ in solid + glass for p in quad]
    minx, miny = min(p[0] for p in pts) - 20, min(p[1] for p in pts) - 30
    W, H = int(max(p[0] for p in pts) - minx + 20), int(max(p[1] for p in pts) - miny + 20)
    rgb = np.zeros((H, W, 3), dtype=np.float32) + np.array([24, 26, 32], dtype=np.float32)
    zbuf = np.full((H, W), 1e9, dtype=np.float32)

    def cover(quad):
        """The pixels a face covers, and its depth at each (a plane: fitted through three of its corners)."""
        scr = [(x - minx, y - miny) for x, y in map(flat, quad)]
        xa, xb = max(0, int(min(p[0] for p in scr)) - 1), min(W, int(max(p[0] for p in scr)) + 2)
        ya, yb = max(0, int(min(p[1] for p in scr)) - 1), min(H, int(max(p[1] for p in scr)) + 2)
        if xa >= xb or ya >= yb:
            return None
        mask = Image.new("L", (xb - xa, yb - ya), 0)
        ImageDraw.Draw(mask).polygon([(x - xa, y - ya) for x, y in scr], fill=1)
        m = np.asarray(mask, dtype=bool)
        A = np.array([[scr[i][0], scr[i][1], 1.0] for i in (0, 1, 2)])
        try:
            plane = np.linalg.solve(A, np.array([depth(quad[i]) for i in (0, 1, 2)]))
        except np.linalg.LinAlgError:
            return None
        ys, xs = np.mgrid[ya:yb, xa:xb]
        return (slice(ya, yb), slice(xa, xb)), m, (plane[0] * xs + plane[1] * ys + plane[2]).astype(np.float32)
    for quad, col in solid:
        c = cover(quad)
        if c is None:
            continue
        where, m, dz = c
        near = m & (dz < zbuf[where] - 1e-3)
        zbuf[where][near] = dz[near]
        rgb[where][near] = col
    for quad, col in sorted(glass, key=lambda f: -sum(depth(p) for p in f[0])):
        c = cover(quad)
        if c is None:
            continue
        where, m, dz = c
        near = m & (dz < zbuf[where] - 1e-3)
        rgb[where][near] = rgb[where][near] * 0.6 + np.array(col, dtype=np.float32) * 0.4
    img = Image.fromarray(rgb.clip(0, 255).astype("uint8"), "RGB")
    ImageDraw.Draw(img).text((6, 4), f"{family}: the driving car and a carriage (boxes, flat colour; not the game's light)",
                             fill=(235, 235, 235))
    img.save(path)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    out = args[0]
    old, open_ = "--old" in sys.argv, "--open" in sys.argv
    os.makedirs(out, exist_ok=True)
    get = old_boxes if old else lambda kind: drawn(kind, open_)
    box_size = OLD["box"] if old else (trains.BOX_WIDE, trains.BOX_HIGH)
    seats = OLD["seats"] if old else trains.SEATS
    seat_height = OLD["seat"] if old else trains.BENCH / 16 + 0.0125
    lead = "old-" if old else "open-" if open_ else ""
    if old:
        faults, waived = trains.measure({kind: old_boxes(kind) for kind in trains.KINDS})
        trains.report(faults, waived)
        print(f"the trains as they were: {len(faults)} faults, {len(waived)} known")
    for family in trains.SKINS:
        kinds = [k for k, v in trains.KINDS.items() if v[0] == family]
        widest = max(kinds, key=lambda k: max(b[2] + b[5] for b in get(k)))
        for name, section in trains.SECTIONS[family].items():
            path = os.path.join(out, f"{lead}{family}-front-{name.replace(',', '').replace(' ', '-')}.png")
            hits = front(family, get(widest), name, section, box_size, path)
            print(f"{path}: {hits} boxes in a solid")
        side(family, kinds, get, seats, seat_height, box_size, os.path.join(out, f"{lead}{family}-side.png"))
        view(family, kinds, get, os.path.join(out, f"{lead}{family}-view.png"))
    print("written to", out)


if __name__ == "__main__":
    main()
