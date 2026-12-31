# BROUGHT from CityWorld: City Kit (scripts/car_blocks.py) by scripts/rooms.py --bring: do not edit here.
"""Cars made of blocks, whole and wrecked, out of an entity's own mesh. Called from gen_kit.py (car() there reads the mesh)
and, in CityWorld: Cyberpunk, from its hover_shells.py for the hover cars.

Owner, 2026-12-30, of a ruined car park full of CityWorld's own granite-and-glass cars: "can we swap put the blocky cars?
and have wreacked/rusted ones in apocalypse".

A car is two blocks, `part=front` and `part=back` one cell behind it, each a block model that reaches at most a cell past
its own block (the game refuses more): four blocks long, so the entity's 68 pixels are drawn at 15/16. Every box of the
mesh becomes an element with the box's own turn (1.21.11 takes a turn about all three axes at any angle: a line of an
older version would have to bake them another way), cut in two where the two blocks meet. The pictures are not the
entity's 256 by 256 sheet: each face that can be seen is copied out of it at a pixel a pixel and laid, side by side, on a
sheet of the look's own, so eight paints are eight small pictures in the block atlas.

A LOOK is what the game deals by the place the car's front stands (block/CarShellBlock answers the same dice for both its
halves): a paint of the whole car, or one of the wrecks. A wreck is the same boxes with some taken away, moved or added
(edit), a skin of rust laid by where a point is on the car, so that it runs across the panels, and the whole of it let
down on the corner whose wheel has gone (rest).

Space: "car space" is pixels, x to the right of one who sits in it, y up from the road, z toward the tail, 0 between the
two blocks. The nose points north.
"""
import json
import math
import os
import random
import re

from PIL import Image

SCALE = 15 / 16
FACES = ("north", "south", "west", "east", "up", "down")
NORMAL = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
# which way a face's picture runs in the box: (axis, toward its high end) for u, then for v (block models' own rule)
AXES = {"north": ((0, False), (1, False)), "south": ((0, True), (1, False)), "west": ((2, True), (1, False)),
        "east": ((2, False), (1, False)), "up": ((0, True), (2, True)), "down": ((0, True), (2, False))}


# ---- turns ------------------------------------------------------------------------------------------------------

def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def app(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def flip(m):
    return tuple(zip(*m))


def turn(axis, rad):
    c, s = math.cos(rad), math.sin(rad)
    return {"x": ((1, 0, 0), (0, c, -s), (0, s, c)), "y": ((c, 0, s), (0, 1, 0), (-s, 0, c)), "z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[axis]


ONE = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
MIRROR = ((-1, 0, 0), (0, -1, 0), (0, 0, 1))  # an entity's space (y down, x the other way) to the car's


class Box:
    """A box lo..hi in a frame of its own (turned by `r`, moved by `t` into the car), its picture art(face, q, n) -> a
    colour for the point q of that frame, puffed out by `puff` as an entity's box is. `tag` says what it is."""

    def __init__(self, lo, hi, art, tag, r=ONE, t=(0, 0, 0), puff=0.0, glass=False, faces=FACES):
        self.lo, self.hi, self.art, self.tag, self.r, self.t = tuple(lo), tuple(hi), art, tag, r, tuple(t)
        self.puff, self.glass, self.faces = puff, glass, tuple(faces)

    def but(self, **changes):
        out = Box(self.lo, self.hi, self.art, self.tag, self.r, self.t, self.puff, self.glass, self.faces)
        for name, value in changes.items():
            setattr(out, name, value)
        return out

    def at(self, q):
        return add(app(self.r, q), self.t)

    def holds(self, p, slack=-0.02):
        q = app(flip(self.r), tuple(a - b for a, b in zip(p, self.t)))
        return all(self.lo[i] - self.puff - slack < q[i] < self.hi[i] + self.puff + slack for i in range(3))

    def corners(self):
        lo, hi = [v - self.puff for v in self.lo], [v + self.puff for v in self.hi]
        return [self.at(((lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2])) for i in (0, 1) for j in (0, 1) for k in (0, 1)]

    def cut(self, axis, at):
        """The parts before and after a plane across the car (axis 0 or 2), where the box runs straight along it; the cut
        ends have no face. A box that only lies on one side comes back whole."""
        lo, hi = self.lo[axis] + self.t[axis], self.hi[axis] + self.t[axis]
        if hi <= at + 0.01:
            return self, None
        if lo >= at - 0.01:
            return None, self
        if abs(self.r[axis][axis] - 1) > 1e-6:
            raise ValueError(f"{self.tag}: turned across the cut at {at}")
        low, high = (("west", "east"), None, ("north", "south"))[axis]
        a, b = self.but(), self.but()
        a.hi = tuple(at - self.t[i] if i == axis else v for i, v in enumerate(self.hi))
        b.lo = tuple(at - self.t[i] if i == axis else v for i, v in enumerate(self.lo))
        a.faces, b.faces = tuple(f for f in self.faces if f != high), tuple(f for f in self.faces if f != low)
        a.seam, b.seam = {high}, {low}  # (no puffing past the cut: the two would overlap)
        for half in (a, b):
            half.seam = half.seam | getattr(self, "seam", set())
        return a, b

    def moved(self, r, about):
        """The box turned by `r` about a point of the car."""
        return self.but(r=mul(r, self.r), t=add(app(r, tuple(a - b for a, b in zip(self.t, about))), about))


# ---- an entity's mesh -------------------------------------------------------------------------------------------

def from_mesh(parts, image, faces_of, glass=False):
    """The boxes of a layer's statements (gen_kit.mesh, set apart by gen_kit.apart). faces_of: gen_kit, for its patterns."""
    g, poses, out = faces_of, {"partdefinition": (ONE, (0.0, 0.0, 0.0))}, []
    whole = re.compile(rf"\.texOffs\((\d+), (\d+)\)(\.mirror\(\))?\.addBox\(({g.NUM}), ({g.NUM}), ({g.NUM}), ({g.NUM}), ({g.NUM}), ({g.NUM}), new CubeDeformation\(({g.NUM})\)\)")
    for part in parts:
        name, parent = g.HEAD.match(part).groups()
        kind, args = g.POSED.search(part).groups()
        nums = [float(a.rstrip("F")) for a in args.split(", ")] if args else []
        off, rot = tuple(nums[:3]) if nums else (0.0, 0.0, 0.0), nums[3:6] if len(nums) > 3 else (0.0, 0.0, 0.0)
        r = mul(turn("z", rot[2]), mul(turn("y", rot[1]), turn("x", rot[0])))
        up_r, up_t = poses[parent]
        poses[name] = (mul(up_r, r), add(app(up_r, off), up_t))
        r, t = poses[name]
        for n, m in enumerate(whole.finditer(part)):
            u, v = int(m.group(1)), int(m.group(2))
            x, y, z, w, h, d, puff = (float(a.rstrip("F")) for a in m.groups()[3:])
            car_r, car_t = mul(MIRROR, mul(r, MIRROR)), add(app(MIRROR, t), (0, 24, 0))
            out.append(Box((-(x + w), -(y + h), z), (-x, -y, z + d), sheet_art(image, (u, v), (x, y, z), (w, h, d), bool(m.group(3))),
                           f"{name}:{n}", car_r, car_t, puff, glass))
    return out


def sheet_art(image, uv, at, size, mirror):
    """What an entity's box shows: where a point of a face lies on the sheet (ModelPart.Cube's unwrapping)."""
    (u, v), (x0, y0, z0), (w, h, d) = uv, at, size

    def art(face, q):
        x, y, z = -q[0] - x0, -q[1] - y0, q[2] - z0  # from the box's low corner, in the entity's space
        if mirror:
            x = w - x
        model = {"west": "east", "east": "west", "up": "down", "down": "up"}.get(face, face)
        if mirror:
            model = {"west": "east", "east": "west"}.get(model, model)
        pu, pv = {"down": (u + d + x, v + d - z), "up": (u + d + w + x, v + d - z), "west": (u + d - z, v + d + y),
                  "north": (u + d + x, v + d + y), "east": (u + d + w + z, v + d + y), "south": (u + d + w + d + w - x, v + d + y)}[model]
        return image.getpixel((max(0, min(image.width - 1, int(pu))), max(0, min(image.height - 1, int(pv)))))
    return art


def plain(c, jitter=0, seed="plain"):
    """A colour all over, a little uneven."""
    def art(face, q):
        d = int((noise(q, 1.0, seed + face) - 0.5) * 2 * jitter) if jitter else 0
        return tuple(max(0, min(255, v + d)) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)
    return art


# ---- what lies on a wreck ---------------------------------------------------------------------------------------

_HASH = {}


def _lattice(i, j, k, seed):
    key = (i, j, k, seed)
    if key not in _HASH:
        _HASH[key] = random.Random(f"{seed}/{i}/{j}/{k}").random()
    return _HASH[key]


def noise(p, cell, seed):
    """A smooth 0..1 over space, its lumps `cell` pixels wide."""
    f = [v / cell for v in p]
    i = [math.floor(v) for v in f]
    t = [(v - n) ** 2 * (3 - 2 * (v - n)) for v, n in zip(f, i)]
    total = 0.0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                total += (t[0] if a else 1 - t[0]) * (t[1] if b else 1 - t[1]) * (t[2] if c else 1 - t[2]) * _lattice(i[0] + a, i[1] + b, i[2] + c, seed)
    return total


def blend(a, b, by):
    return tuple(int(x + (y - x) * by) for x, y in zip(a[:3], b[:3]))


RUST = ((62, 41, 33), (86, 54, 39), (107, 66, 44), (129, 84, 57))
MOSS = ((66, 76, 47), (82, 92, 56))


def is_paint(c):
    """The red a car's sheet is painted in (not its lamps, which are brighter)."""
    r, g, b = c[:3]
    return r > 1.5 * g and r > 1.5 * b and 60 < r < 225 and not (r > 200 and g < 90)


def is_lamp(c):
    r, g, b = c[:3]
    return (b > 150 and g > 140 and b - r > 45) or (r > 210 and b < 110 and g < 200)


PAINTED = ("body:11", "body:12", "left_a_pillar", "right_a_pillar", "left_c_pillar", "right_c_pillar")  # the roof and what holds it


def coat(tint, keep=0.9, town=True):
    """A paint in place of the sheet's red, its lights and darks kept; and the lamps out. town: the blue trim of a car of
    Cyberpunk's goes too, painted on the roof and its posts, black everywhere else."""
    def skin(c, p, face, tag):
        r, g, b = c[:3]
        if town and tag != "glass" and not is_paint(c) and not is_lamp(c) and b > r + 8:
            light = 0.3 * r + 0.59 * g + 0.11 * b
            if tag.startswith(PAINTED) and face != "down":
                return tuple(max(0, min(255, int(v + (light - 40) * 0.35))) for v in tint) + (255,)
            return (int(light * 0.9 + 6), int(light * 0.9 + 7), int(light * 0.9 + 9), 255)
        if is_paint(c):
            d = (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2] - 52) * keep
            return tuple(max(0, min(255, int(v + d))) for v in tint) + (255,)
        if is_lamp(c):
            return ((196, 204, 208) if c[2] > 150 and c[0] > 100 else (150, 30, 34) if c[0] > 210 and c[1] < 90 else (52, 60, 66)) + (255,)
        return c[:3] + (c[3] if tag == "glass" else 255,)
    return skin


def ruin(tint, rust=0.0, moss=0.0, burnt=False, seed="wreck"):
    """A faded paint with rust over it: in lumps that run across the panels, more of it low down and along the edges a
    panel's picture is darkest at; streaks down the sides; dirt and moss on what faces the sky."""
    base = coat(blend(tint, (150, 142, 130), 0.24))

    def skin(c, p, face, tag):
        glass = tag == "glass"
        if glass:
            return c
        was_paint, dark = is_paint(c), sum(c[:3]) < 110
        c = base(c, p, face, tag)
        if burnt:
            soot = 0.5 + 0.5 * noise(p, 7, seed + "soot")
            c = blend(c, (27, 25, 24), 0.80 * soot + 0.12)
            k = noise(p, 8, seed) * 0.6 + noise(p, 3, seed + "b") * 0.4 + max(0, 12 - p[1]) * 0.008
            if k > 0.5 and not dark:
                c = blend(c, RUST[1 if k < 0.6 else 2], min(0.85, (k - 0.5) * 7))
            ash = noise(p, 2.5, seed + "ash")
            if face == "up" and ash > 0.66:
                c = blend(c, (122, 118, 112), 0.55)
            return c + (255,)
        streak = noise((p[0] * 1.0, p[1] * 0.18, p[2] * 1.0), 1.6, seed + "s") if face not in ("up", "down") else 0.4
        k = (0.50 * noise(p, 10, seed) + 0.27 * noise(p, 4, seed + "b") + 0.23 * streak + max(0, 13 - p[1]) * 0.011 + rust
             + (0.05 if not was_paint else 0))
        if dark and tag != "tyre":
            k -= 0.16
        if k > 0.575 and tag != "tyre":
            fine = noise(p, 1.4, seed + "f")
            c = blend(c, RUST[min(3, int(fine * 4.4))], 1.0 if k > 0.61 else 0.5)
        elif was_paint and noise(p, 2.2, seed + "chip") > 0.80:
            c = blend(c, (120, 112, 104), 0.5)
        if face == "up" and moss and noise(p, 5, seed + "moss") + 0.25 * noise(p, 1.5, seed + "m") > 0.92 - moss:
            c = MOSS[noise(p, 1.2, seed + "mm") > 0.5]
        return c[:3] + (255,)
    return skin


def pane(colour=(40, 50, 57), alpha=150, broken=None):
    """A window: dark, a slant of light across it. broken: a seed; it is dull with dirt then, cracks run out from where
    something hit it, and of some panes only the edges are left."""
    def art(face, q):
        slant = (q[1] * 1.0 + q[2] * 0.55 + q[0] * 0.8) % 17
        c, a = colour, alpha
        if not broken:
            return (blend(colour, (206, 220, 226), 0.35) + (alpha + 14,)) if slant < 1.6 else tuple(c) + (a,)
        c, a = blend(colour, (128, 124, 110), 0.35 + 0.35 * noise(q, 5, broken + "dirt")), 168
        along, up = (q[0] if face in ("north", "south") else q[2]), q[1]
        for n in range(3):  # (where it was hit: some of the three lie off the glass)
            dice = random.Random(f"{broken}/{face}/{n}")
            x, y = dice.uniform(-15, 20), dice.uniform(-15, 15)
            dx, dy = along - x, up - y
            far = math.hypot(dx, dy)
            if far > 13:
                continue
            if far < 2.6 and n == 0:
                return (0, 0, 0, 0)
            spokes, start = dice.randint(5, 8), dice.uniform(0, 6)
            spoke = (math.atan2(dy, dx) + start + 0.25 * noise(q, 3, broken)) * spokes / (2 * math.pi) % 1
            if min(spoke, 1 - spoke) * 2 * math.pi / spokes * far < 0.52 or abs(far - 5.5) < 0.45 and spoke < 0.7:
                return (188, 196, 196, 214)
        return tuple(c) + (a,)
    return art


# ---- a look, drawn ----------------------------------------------------------------------------------------------

def seen(box, face, others):
    """Whether any of a face is outside every other solid box of the car."""
    axis = next(i for i in range(3) if NORMAL[face][i])
    u, v = [i for i in range(3) if i != axis]
    lo, hi = [a - box.puff for a in box.lo], [a + box.puff for a in box.hi]
    out = (hi[axis] + 0.06) if sum(NORMAL[face]) > 0 else (lo[axis] - 0.06)
    nu, nv = max(2, int((hi[u] - lo[u]) / 1.5)), max(2, int((hi[v] - lo[v]) / 1.5))
    for i in range(nu):
        for j in range(nv):
            q = [0.0, 0.0, 0.0]
            q[axis], q[u], q[v] = out, lo[u] + (hi[u] - lo[u]) * (i + 0.5) / nu, lo[v] + (hi[v] - lo[v]) * (j + 0.5) / nv
            p = box.at(q)
            if not any(o.holds(p) for o in others):
                return True
    return False


def face_picture(box, face, skin):
    """The face's own picture, a pixel a pixel: an image, and how much of it the face covers (in its pixels)."""
    (ua, uh), (va, vh) = AXES[face]
    axis = 3 - ua - va
    w, h = box.hi[ua] - box.lo[ua], box.hi[va] - box.lo[va]
    nw, nh = max(1, math.ceil(w - 0.02)), max(1, math.ceil(h - 0.02))
    img = Image.new("RGBA", (nw, nh))
    tag = "glass" if box.glass else "tyre" if box.tag.startswith("wheel") else box.tag
    for y in range(nh):
        for x in range(nw):
            q = [0.0, 0.0, 0.0]
            a, b = min(w - 0.01, x + 0.5), min(h - 0.01, y + 0.5)
            q[ua] = box.lo[ua] + a if uh else box.hi[ua] - a
            q[va] = box.lo[va] + b if vh else box.hi[va] - b
            q[axis] = (box.hi if sum(NORMAL[face]) > 0 else box.lo)[axis]
            img.putpixel((x, y), tuple(skin(box.art(face, q), box.at(q), face, tag)))
    if face == "down" and box.at(box.lo)[1] < 9:  # (under the car nobody looks: one colour for all of it)
        img = Image.new("RGBA", (1, 1), img.resize((1, 1), Image.BOX).getpixel((0, 0)))
    if len(set(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata())) == 1:
        return img.crop((0, 0, 1, 1)), (1, 1)  # (one colour all over: a pixel of it will do)
    return img, (w, h)


def pack(pictures):
    """Pictures laid side by side on a sheet whose sides are powers of two: the sheet, and where each lies."""
    keys = {}
    for img, _ in pictures:
        keys.setdefault((img.size, img.tobytes()), img)
    order = sorted(keys, key=lambda k: (-k[0][1], -k[0][0], k[1]))
    best = None
    for width in (32, 64, 128, 256, 512):
        if max(k[0][0] for k in order) > width:
            continue
        spots, x, y, row = {}, 0, 0, 0
        for k in order:
            (w, h) = k[0]
            if x + w > width:
                x, y, row = 0, y + row, 0
            spots[k] = (x, y)
            x, row = x + w, max(row, h)
        height = 1
        while height < y + row:
            height *= 2
        height = max(height, 16)
        if height > width:  # (never taller than wide: a tall picture is how a moving one is written)
            continue
        if best is None or width * height < best[0] * best[1] or (width * height == best[0] * best[1] and abs(width - height) < abs(best[0] - best[1])):
            best = (width, height, spots)
    width, height, spots = best
    sheet = Image.new("RGBA", (width, height))
    for k, (x, y) in spots.items():
        sheet.paste(keys[k], (x, y))
    return sheet, [spots[(img.size, img.tobytes())] for img, _ in pictures]


def halves(boxes):
    """The boxes of the front block and of the back one, cut where the two meet."""
    front, back = [], []
    for box in boxes:
        if abs(box.r[2][2] - 1) < 1e-6:
            a, b = box.cut(2, 0)
        else:  # (a turned box lies wholly in one half or leans over a little: it goes where its middle is)
            mid = sum(c[2] for c in box.corners()) / 8
            a, b = (box, None) if mid < 0 else (None, box)
        front += [a] if a else []
        back += [b] if b else []
    return front, back


def element(box, pose, move, uvs, scale=SCALE):
    """A box as a block model's element: posed (a turn of the whole car and how far it is moved), scaled, moved into its block."""
    turned, shift = pose
    r = mul(turned, box.r)
    mid = [(a + b) / 2 for a, b in zip(box.lo, box.hi)]
    c = add(app(turned, box.at(mid)), shift)
    c = tuple(v * scale + m for v, m in zip(c, move))
    lo = [(a - m - box.puff) * scale + p for a, m, p in zip(box.lo, mid, c)]
    hi = [(a - m + box.puff) * scale + p for a, m, p in zip(box.hi, mid, c)]
    for face in getattr(box, "seam", ()):  # (no puffing past a cut)
        axis = next(i for i in range(3) if NORMAL[face][i])
        if sum(NORMAL[face]) > 0:
            hi[axis] -= box.puff * scale
        else:
            lo[axis] += box.puff * scale
    e = {"from": [round(v, 5) for v in lo], "to": [round(v, 5) for v in hi], "faces": uvs}
    y = math.degrees(math.asin(max(-1, min(1, -r[2][0]))))
    x, z = math.degrees(math.atan2(r[2][1], r[2][2])), math.degrees(math.atan2(r[1][0], r[0][0]))
    x, y, z = (0.0 if abs(v) < 0.01 else round(v, 5) for v in (x, y, z))
    if x or y or z:
        origin, by = inside(lo, hi, c, r)
        e["from"], e["to"] = [round(v + d, 5) for v, d in zip(lo, by)], [round(v + d, 5) for v, d in zip(hi, by)]
        lo, hi = e["from"], e["to"]
        e["rotation"] = dict({"origin": [round(v, 5) for v in origin]}, **({"x": x, "y": y, "z": z} if (x != 0) + (y != 0) + (z != 0) > 1
                             else {"axis": "x" if x else "y" if y else "z", "angle": x or y or z}))
    if min(lo) < -16.001 or max(hi) > 32.001:
        raise ValueError(f"{box.tag} reaches {[round(v, 2) for v in lo + hi]}: more than a cell past its block")
    return e


def elements(box, pose, move, uvs, scale=SCALE, deep=0):
    """The box as one element; or, where it cannot be written within the game's limits as one, as two or more, each with its
    part of the pictures."""
    try:
        return [element(box, pose, move, uvs, scale)]
    except ValueError:
        if deep > 3:
            raise
    last = None
    for axis in sorted(range(3), key=lambda i: box.lo[i] - box.hi[i])[:2]:
        mid, out = (box.lo[axis] + box.hi[axis]) / 2, []
        low, high = (("west", "east"), ("down", "up"), ("north", "south"))[axis]
        for first in (True, False):
            part = box.but(**{"hi" if first else "lo": tuple(mid if i == axis else v for i, v in enumerate(box.hi if first else box.lo))})
            part.seam = getattr(box, "seam", set()) | {high if first else low}
            own = {}
            for face, spec in uvs.items():
                if face == (high if first else low):
                    continue
                uv = list(spec["uv"])
                for k, (a, up) in enumerate(AXES[face]):
                    if a == axis and face not in (low, high):
                        half = (uv[k] + uv[k + 2]) / 2
                        uv[k + 2 if first == up else k] = half
                own[face] = dict(spec, uv=uv)
            try:
                out += elements(part, pose, move, own, scale, deep + 1)
            except ValueError as e:
                last, out = e, None
                break
        if out:
            return out
    raise last


def inside(lo, hi, c, r):
    """A turned box whose unturned one would begin past what the game allows (-16 to 32) is written moved a little and turned
    about another point, which brings it to the same place: that point, and by how much the box is moved."""
    if min(lo) >= -16 and max(hi) <= 32:
        return c, (0, 0, 0)
    angle = math.acos(max(-1, min(1, (r[0][0] + r[1][1] + r[2][2] - 1) / 2)))
    n = tuple(v / (2 * math.sin(angle)) for v in (r[2][1] - r[1][2], r[0][2] - r[2][0], r[1][0] - r[0][1]))
    # the move must lie across the turn's axis and leave the box inside: the one after the other, until both hold
    by = [0.0, 0.0, 0.0]
    for _ in range(2000):
        by = [max(-15.99 - a, min(31.99 - b, v)) for a, b, v in zip(lo, hi, by)]
        off = sum(a * b for a, b in zip(by, n))
        by = [a - off * b for a, b in zip(by, n)]
        if min(a + v for a, v in zip(lo, by)) >= -16 and max(b + v for b, v in zip(hi, by)) <= 32:
            break
    v = tuple(-a for a in app(r, by))
    cross = (n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0])
    cot = 1 / math.tan(angle / 2)
    return tuple(p + (a + cot * b) / 2 for p, a, b in zip(c, v, cross)), by


STILL = (ONE, (0.0, 0.0, 0.0))


def rest(boxes, feet, yaw=0.0):
    """How a car lies that stands on three points of itself (feet, in car space): the turn that lays their plane on the road,
    then a turn about the middle, and up or down until its lowest corner touches."""
    turned = ONE
    if feet:
        a, b, c = feet
        n = tuple((b[(i + 1) % 3] - a[(i + 1) % 3]) * (c[(i + 2) % 3] - a[(i + 2) % 3]) - (b[(i + 2) % 3] - a[(i + 2) % 3]) * (c[(i + 1) % 3] - a[(i + 1) % 3]) for i in range(3))
        size = math.sqrt(sum(v * v for v in n)) * (1 if n[1] > 0 else -1)
        n = tuple(v / size for v in n)
        turned = mul(turn("z", math.atan2(n[0], n[1])), ONE)
        m = app(turned, n)
        turned = mul(turn("x", -math.atan2(m[2], m[1])), turned)
    turned = mul(turn("y", math.radians(yaw)), turned)
    low = min(app(turned, p)[1] for box in boxes for p in box.corners())
    return turned, (0.0, -low, 0.0)


class Look:
    """One of the looks a car block has: its name, its boxes, its skin, how often it is dealt, how it lies."""

    def __init__(self, name, boxes, skin, weight=1, feet=None):
        self.name, self.boxes, self.skin, self.weight, self.feet = name, boxes, skin, weight, feet


def draw(look):
    """[(box, face -> uv in pixels)] for the solid boxes and for the glass, and their two sheets."""
    solid = [b for b in look.boxes if not b.glass]
    out = {}
    for kind in ("body", "glass"):
        pieces, pictures = [], []
        for half, boxes in zip(("front", "back"), halves([b for b in look.boxes if b.glass == (kind == "glass")])):
            for box in boxes:
                own = [o for o in solid if o.tag != box.tag or o.t != box.t]
                for face in box.faces:
                    if seen(box, face, own):
                        pieces.append((half, box, face))
                        pictures.append(face_picture(box, face, look.skin))
        if not pieces:
            out[kind] = (None, {"front": [], "back": []})
            continue
        sheet, spots = pack(pictures)
        uvs = {}
        for (half, box, face), (_, size), (x, y) in zip(pieces, pictures, spots):
            uv = [x / sheet.width, y / sheet.height, (x + size[0]) / sheet.width, (y + size[1]) / sheet.height]
            uvs.setdefault((half, id(box)), (box, {}))[1][face] = {"texture": "#car", "uv": [round(v * 16, 4) for v in uv]}
        out[kind] = (sheet, {half: [v for (h, _), v in uvs.items() if h == half] for half in ("front", "back")})
    return out


MOVE = {"front": (8, 0, 16), "back": (8, 0, 0)}  # where the car's middle is in each of its two blocks


def model(pieces, half, pose, texture, layer=None):
    return dict({"parent": "minecraft:block/block", "ambientocclusion": False, "textures": {"car": texture, "particle": texture},
                 "elements": [e for box, uvs in pieces[half] for e in elements(box, pose, MOVE[half], uvs)]}, **({"render_type": layer} if layer else {}))


def write_block(write, assets, modid, bid, looks, folder="car", askew=()):
    """The models, pictures, blockstate and item of one car block. askew: the turns (degrees) of the property's looks."""
    ways = {"": [0.0]} if not askew else {"false": [0.0], "true": list(askew)}
    tex, where = os.path.join(assets, "textures/block", folder), f"{modid}:block/{folder}/"
    os.makedirs(tex, exist_ok=True)
    os.makedirs(os.path.join(assets, "models/block", folder), exist_ok=True)
    states, totals = [], {}
    drawn = {look.name: draw(look) for look in looks}
    for look in looks:
        for kind in ("body", "glass"):
            sheet, pieces = drawn[look.name][kind]
            name = f"{bid}_{look.name}" + ("_glass" if kind == "glass" else "")
            if sheet:
                sheet.save(os.path.join(tex, name + ".png"))
                totals[name] = sheet.size
    dealt = {}
    for value, yaws in ways.items():
        for look in looks:
            for yaw in yaws:
                pose = rest(look.boxes, look.feet, yaw)
                for kind in ("body", "glass"):
                    sheet, pieces = drawn[look.name][kind]
                    for half in ("front", "back"):
                        name = f"{bid}_{look.name}" + ("_glass" if kind == "glass" else "") + (f"_{'l' if yaw > 0 else 'r'}" if yaw else "") + f"_{half}"
                        body = (model(pieces, half, pose, f"{where}{bid}_{look.name}" + ("_glass" if kind == "glass" else ""),
                                      "minecraft:translucent" if kind == "glass" else None) if sheet and pieces[half]
                                else {"textures": {"particle": f"{where}{bid}_{look.name}"}, "elements": []})
                        write(os.path.join(assets, "models/block", folder, name + ".json"), body)
                        dealt.setdefault((value, half, kind), []).append((where + name, look.weight))
    parts = []
    for (value, half, kind), names in dealt.items():
        for facing, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            when = dict({"facing": facing, "part": half}, **({"askew": value} if value else {}))
            apply = [dict({"model": n}, **({"y": y} if y else {}), **({"weight": w} if w > 1 else {})) for n, w in names]
            parts.append({"when": when, "apply": apply if len(apply) > 1 else apply[0]})
    write(os.path.join(assets, "blockstates", bid + ".json"), {"multipart": parts})
    # in the hand: the whole car, small enough for one model
    first, small = looks[0], []
    pose = rest(first.boxes, first.feet)
    for kind in ("body", "glass"):
        sheet, pieces = drawn[first.name][kind]
        if not sheet:
            continue
        name = f"{bid}_item" + ("_glass" if kind == "glass" else "")
        texture = f"{where}{bid}_{first.name}" + ("_glass" if kind == "glass" else "")
        write(os.path.join(assets, "models/block", folder, name + ".json"), dict(
            {"parent": "minecraft:block/block", "textures": {"car": texture, "particle": texture},
             "display": {"gui": {"rotation": [28, 215, 0], "translation": [0, 1.5, 0], "scale": [0.52, 0.52, 0.52]},
                         "ground": {"translation": [0, 3, 0], "scale": [0.5, 0.5, 0.5]}, "fixed": {"scale": [0.6, 0.6, 0.6]},
                         "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.4, 0.4, 0.4]},
                         "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [0.45, 0.45, 0.45]}},
             "elements": [element(box, pose, (8, 0, 8), uvs, 0.5) for half in ("front", "back") for box, uvs in pieces[half]]},
            **({"render_type": "minecraft:translucent"} if kind == "glass" else {})))
        small.append({"type": "minecraft:model", "model": where + name})
    write(os.path.join(assets, "items", bid + ".json"), {"model": {"type": "minecraft:composite", "models": small} if len(small) > 1 else small[0]})
    faces = sum(len(uvs) for look in looks for kind in ("body", "glass") for half in ("front", "back") for _, uvs in drawn[look.name][kind][1][half])
    print(f"{bid}: {len(looks)} looks, {faces // len(looks)} faces a car, sheets {sum(w * h for w, h in totals.values())} pixels "
          f"({', '.join(sorted({f'{w}x{h}' for w, h in totals.values()}))})")


# ---- the everyday car (art/models/commuter): what may happen to it ----------------------------------------------
# Its boxes by tag, once the lift pads are off: body:4 its side on the right of one who sits in it, body:5 on the left; the
# shoulder over each, three strips of window over that; body:1 what lies under the bonnet; body:11 and 12 the roof.
SIDE = {"right": ("body:4", "left_shoulder_slope:0", "glass:0", "glass:1", "glass:2"),
        "left": ("body:5", "right_shoulder_slope:0", "glass:3", "glass:4", "glass:5")}
DOOR = (-10, 5)  # a front door, from its hinge to its lock
BONNET, BOOT = "sloped_bonnet_slope:0", "sloped_rear_deck_slope:0"
# (the wheels are named by the car's own sides, as from_mesh lays them: with the two taken for each other the car lay down on
# a corner that had its wheel, and the one without stood in the air. ~/.cache/cityworld-citykit/wreck_stance.py measures it)
WHEEL = {(end, side): f"wheel_{end}_{side}" for end in ("front", "rear") for side in ("left", "right")}
AT = {"left": -1, "right": 1, "front": -22, "rear": 26}


ASKEW = (22, -18)  # how far a car left across the street stands off its block's own way, in degrees: one of these


def without(boxes, *tags):
    return [b for b in boxes if b.tag not in tags]


def no_wheel(boxes, end, side):
    name = WHEEL[(end, side)]
    return [b for b in boxes if not b.tag.startswith((name + ":", name + "_"))]


def windows(boxes, glass=None, only=None):
    """The windows as pane() draws them; glass None takes them out. only: a part of their tags."""
    out = []
    for b in boxes:
        if b.glass and (only is None or b.tag.startswith(only)):
            if glass is None:
                continue
            b = b.but(art=glass)
        out.append(b)
    return out


def outward(boxes):
    """Only the outer face of each window: what is seen through the near one is the inside, not the far one's back."""
    out = []
    for b in boxes:
        if b.glass:
            east = sum(c[0] for c in b.corners()) / 8
            b = b.but(faces=(("north",) if b.tag.startswith("windscreen") else ("south",) if b.tag.startswith("rear") else ("east",) if east > 0 else ("west",)))
        out.append(b)
    return out


def no_door(boxes, side, ajar=None, sides=SIDE, door=DOOR):
    """A front door taken off its hinges, its window with it; or standing open so many degrees. sides, door: another car's."""
    out = []
    for b in boxes:
        if b.tag not in sides[side]:
            out.append(b)
            continue
        in_ = 0.25 if "shoulder" in b.tag else 0  # (its cut end and the panel's would lie on one plane)
        before, rest_ = b.cut(2, door[0] + in_)
        leaf, after = rest_.cut(2, door[1] - in_)
        for part in (before, after):
            if part:
                out.append(part if part.glass else part.but(faces=FACES))
        if ajar and not b.glass:
            way = AT[side]
            out.append(leaf.but(faces=FACES, tag="door:" + leaf.tag, puff=leaf.puff - 0.05).moved(turn("y", math.radians(ajar) * way), (17.0 * way, 0, door[0])))
    return out


def lid(boxes, tag, degrees):
    """The bonnet or the boot's lid open so far, on its hinge by the windows."""
    return [b.moved(turn("x", math.radians(degrees if "bonnet" in tag else -degrees)), b.t) if b.tag == tag else b for b in boxes]


def engine(face, q):
    """Under a bonnet: a block, its cover, hoses and a battery, all old."""
    x, z = q[0], q[2]
    c = (52, 50, 48)
    if face == "up":
        if -5 < x < 5 and -27 < z < -17:
            c = (74, 70, 64) if (int(z) % 3) else (44, 42, 40)
        elif x > 6 and z > -20:
            c = (40, 48, 60) if x < 9 else (92, 84, 60)
        elif x < -6 and int(x + z) % 5 == 0:
            c = (30, 28, 28)
    return tuple(int(v + (noise(q, 1.2, "engine") - 0.5) * 22) for v in c) + (255,)


ENGINE = Box((-12, 9.02, -30), (12, 12.2, -14), engine, "engine", faces=("up", "north", "west", "east"))

PAINTS = [("white", (214, 216, 218), 4), ("silver", (150, 156, 164), 4), ("black", (34, 35, 40), 3), ("grey", (88, 92, 98), 3),
          ("blue", (30, 48, 98), 2), ("red", (140, 14, 22), 2), ("green", (32, 76, 52), 1), ("sand", (164, 148, 118), 1)]


def settled(boxes):
    """The mesh's boxes with no two faces left on one plane where both can be seen."""
    out = []
    for b in outward(boxes):
        if re.fullmatch(r"wheel_\w+_\d:0", b.tag):  # (four slabs through one axle: each a little prouder than the last)
            b = b.but(puff=0.07 * int(b.tag[-3]))
        elif b.tag == "body:8":  # (the boot's front, on the plane of the back wheels')
            b = b.but(lo=(b.lo[0], b.lo[1] + 0.05, b.lo[2] - 0.05))
        out.append(b)
    return out


def everyday(boxes):
    """(the looks of a whole one, the looks of a wreck) from its mesh."""
    boxes = settled(boxes)
    whole = windows(boxes, pane())
    parked = [Look(name, whole, coat(tint), weight) for name, tint, weight in PAINTS]
    crazed = lambda seed: pane(broken="glass" + seed)
    f_left, f_right, r_left, r_right = (-15.5, 0.4, -22), (15.5, 0.4, -22), (-15.5, 0.4, 26), (15.5, 0.4, 26)
    tints = {name: tint for name, tint, _ in PAINTS}
    wrecks = [
        # a front wheel gone, the bonnet up
        Look("bonnet", windows(lid(no_wheel(boxes, "front", "left"), BONNET, 47), crazed("a")) + [ENGINE],
             ruin(tints["red"], 0.03, seed="w1"), feet=(r_left, f_right, (-17, 4, -32))),
        # both back wheels and the driver's door gone
        Look("doorless", windows(windows(no_door(no_wheel(no_wheel(boxes, "rear", "left"), "rear", "right"), "right"), None, "rear"), crazed("b")),
             ruin(tints["white"], 0.0, 0.1, seed="w2"), feet=(f_left, f_right, (0, 4, 32))),
        # burnt out: no wheels, no glass, no paint
        Look("burnt", windows(no_door(lid([b for b in boxes if not b.tag.startswith("wheel")], BONNET, 16), "left", 24), None) + [ENGINE],
             ruin(tints["grey"], burnt=True, seed="w3")),
        # left with a door open and a back wheel gone
        Look("open", windows(windows(no_door(no_wheel(boxes, "rear", "right"), "left", 28), None, "glass:"), crazed("d")),
             ruin(tints["blue"], 0.02, 0.06, seed="w4"), feet=(f_right, r_left, (17, 4, 32))),
        # the bonnet gone, and everything growing on it
        Look("grown", windows(without(no_wheel(boxes, "front", "right"), BONNET), crazed("e")) + [ENGINE],
             ruin(tints["green"], 0.04, 0.34, seed="w5"), feet=(f_left, r_right, (17, 4, -32))),
        # down on one side, the boot open
        Look("side", windows(windows(lid(no_wheel(no_wheel(boxes, "front", "left"), "rear", "left"), BOOT, 58), None, "rear"), crazed("f")),
             ruin(tints["silver"], 0.05, 0.08, seed="w6"), feet=(f_right, r_right, (-17, 4, 0))),
    ]
    return parked, wrecks


# ---- the van: the everyday car's nose, cab and wheels, and a box behind the seats ------------------------------

def panel(face, q):
    """A van's sheet metal, in the red a skin paints over: ribs along the sides, two doors at the back with their handles, a
    seam round every panel."""
    c, dark = (146, 14, 22), (22, 24, 28)
    x, y, z = q
    shade_ = int((noise(q, 6, "van") - 0.5) * 14)
    if face in ("east", "west"):
        if y < 18 or y > 32 or int(z) == 19:
            shade_ -= 26
        if 21 < y < 22.2 or 27 < y < 28.2:
            shade_ += 16
    elif face == "south":
        if abs(x) < 0.7 or y > 32 or abs(x) > 15.6 or y < 10.5:
            return dark + (255,)
        if 1.5 < abs(x) < 3.2 and 17 < y < 20:
            return (150, 152, 156, 255)
        if 3 < abs(x) < 13 and 24 < y < 30:
            return (40, 48, 54, 255)
    elif face == "up" and (int(z) % 8 == 0 or abs(x) > 15.6):
        shade_ -= 18
    return tuple(max(8, min(190, v + shade_)) if i == 0 else max(4, v + shade_ // 4) for i, v in enumerate(c)) + (255,)


VAN_PAINTS = [("white", (214, 216, 218), 5), ("silver", (150, 156, 164), 2), ("blue", (36, 62, 112), 1), ("sand", (176, 146, 84), 1)]


def van(boxes):
    """(whole, wrecked) from the everyday car's boxes, as everyday() is given them."""
    boxes = settled(boxes)
    cab = without([b for b in boxes if not b.tag.startswith(("left_c_pillar", "right_c_pillar", "rear_glass"))],
                  BOOT, "body:7", "body:8", "body:9", "body:11", "body:12")
    out = []
    for b in cab:
        if b.glass and b.tag.startswith("glass:"):
            b, _ = b.cut(2, 4.5)
        elif "shoulder" in b.tag:
            b, _ = b.cut(2, 4.8)
        elif b.tag in ("body:13", "body:14", "body:15", "body:16", "body:17", "body:18"):  # (the seats, forward of the box's wall)
            b = b.but(t=(b.t[0], b.t[1], b.t[2] - 11), hi=(b.hi[0], b.hi[1], min(b.hi[2], 15.3)))
        elif b.tag == "body:20":  # (and what is between them no further back than it)
            b, _ = b.cut(2, 4.3)
        out.append(b)
    lamps = lambda face, q: (238, 43, 57, 255) if q[1] < 13 else (214, 130, 40, 255)
    box = [Box((side * 17.3 - 0.8, 15.8, 5), (side * 17.3 + 0.8, 31.2, 33.0), panel, "van:side", faces=FACES) for side in (-1, 1)]
    box += [Box((-16.4, 30, -5.6), (16.4, 32.4, 33.3), panel, "van:roof"), Box((-16.4, 6.1, 4.4), (16.4, 30, 5.6), panel, "van:wall", faces=("north", "south"))]
    box += [Box((side * 15.6 - 0.4, 6.1, 20.8), (side * 15.6 + 0.4, 15.9, 32.9), panel, "van:quarter", faces=("east", "west")) for side in (-1, 1)]
    lights = [Box((side * 16.9 - 0.7, 10, 33.1), (side * 16.9 + 0.7, 15, 34.0), lamps, "van:lamp") for side in (-1, 1)]
    leaf = [Box((-15.9, 9.4, 32.6), (-0.02, 29.9, 33.6), panel, "van:leaf_left"), Box((0.02, 9.4, 32.6), (15.9, 29.9, 33.6), panel, "van:leaf_right")]
    floor = [Box((-15.9, 6.2, 5.8), (15.9, 9.3, 32.4), plain((40, 40, 42), 6, "bed"), "van:bed", faces=("up", "south"))]
    whole = windows(out, pane()) + box + lights + leaf + floor
    dirty = lambda seed: pane(broken="van" + seed)
    swung = lambda deg: [leaf[0].moved(turn("y", math.radians(-deg)), (-15.9, 0, 33.6)).but(tag="van:open"), leaf[1]]
    old = windows(out, dirty("a")) + box + lights + floor
    f_right, r_left = (15.5, 0.4, -22), (-15.5, 0.4, 26)
    tints = {name: tint for name, tint, _ in VAN_PAINTS}
    wrecks = [
        Look("robbed", no_wheel(old, "rear", "right") + swung(24), ruin(tints["white"], 0.0, 0.08, seed="v1"), feet=(f_right, r_left, (17, 4, 32))),
        Look("burnt", windows([b for b in old if not b.tag.startswith("wheel")], None) + leaf[1:], ruin(tints["silver"], burnt=True, seed="v2")),
        Look("grown", lid(no_wheel(old, "front", "left"), BONNET, 40) + leaf + [ENGINE], ruin(tints["blue"], 0.02, 0.32, seed="v3"),
             feet=(r_left, f_right, (-17, 4, -32))),
        Look("sand", no_wheel(no_wheel(old, "rear", "left"), "rear", "right") + leaf, ruin(tints["sand"], 0.03, 0.05, seed="v4"),
             feet=((-15.5, 0.4, -22), f_right, (0, 4, 32))),
    ]
    return [Look(name, whole, coat(tint), weight) for name, tint, weight in VAN_PAINTS], wrecks


# ---- a look as an entity's mesh: what is driven about and not laid as a block (the van) -------------------------------

def entity_layer(looks, glass, leave=()):
    """The boxes of looks that differ only in their skin, as an entity's model: (the statements of a layer, the size of its
    sheet, {look: its sheet}). A box is a whole number of pixels to the game, puffed out or in to its real size, so its
    pictures lie on whole pixels of the sheet; a face it does not show is left clear. leave: pictures to keep room for
    (the wheels', which are parts of their own), [(width, height)]; where they went comes last. The looks' wheels are left out."""
    boxes = [b for b in looks[0].boxes if b.glass == glass and not b.tag.startswith("wheel")]
    real = [[h - l for l, h in zip(b.lo, b.hi)] for b in boxes]
    whole = [[max(1, round(v)) for v in r] for r in real]
    nets = [(2 * (d + w), d + h) for w, h, d in whole] + list(leave)
    spots, width, height = _shelves(nets)
    level, turned = [], []
    for n, (b, size, (w, h, d)) in enumerate(zip(boxes, real, whole)):
        grow = [(a - k) / 2 + b.puff for a, k in zip(size, (w, h, d))]
        straight = all(abs(b.r[i][k] - ONE[i][k]) < 1e-9 for i in range(3) for k in range(3))
        t = b.t if straight else (0, 0, 0)
        low = (-(b.hi[0] + t[0]), (24 if straight else 0) - (b.hi[1] + t[1]), b.lo[2] + t[2])
        at = [a + (s - k) / 2 for a, s, k in zip(low, size, (w, h, d))]
        box = (f".texOffs({spots[n][0]}, {spots[n][1]}).addBox({at[0]:.4f}F, {at[1]:.4f}F, {at[2]:.4f}F, {w}.0F, {h}.0F, {d}.0F, "
               f"new CubeDeformation({grow[0]:.4f}F, {grow[1]:.4f}F, {grow[2]:.4f}F))")
        if straight:
            level.append(box)
            continue
        r = mul(MIRROR, mul(b.r, MIRROR))
        ry, rx, rz = math.asin(max(-1, min(1, -r[2][0]))), math.atan2(r[2][1], r[2][2]), math.atan2(r[1][0], r[0][0])
        back = mul(turn("z", rz), mul(turn("y", ry), turn("x", rx)))
        if any(abs(back[i][k] - r[i][k]) > 1e-6 for i in range(3) for k in range(3)):
            raise SystemExit(f"car_blocks: {b.tag} is turned a way the game's three turns do not give")
        turned.append(f'partdefinition.addOrReplaceChild("part_{n}", CubeListBuilder.create(){box}, PartPose.offsetAndRotation('
                      f"{-b.t[0]:.4f}F, {24 - b.t[1]:.4f}F, {b.t[2]:.4f}F, {rx:.6f}F, {ry:.6f}F, {rz:.6f}F));")
    statements = ['partdefinition.addOrReplaceChild("frame", CubeListBuilder.create()' + "".join(level) + ", PartPose.ZERO);"] + turned
    sheets = {}
    for look in looks:
        sheet = Image.new("RGBA", (width, height))
        for b, size, dims, spot in zip([b for b in look.boxes if b.glass == glass and not b.tag.startswith("wheel")], real, whole, spots):
            _unfold(sheet, b, size, dims, spot, look.skin)
        sheets[look.name] = sheet
    return statements, (width, height), sheets, spots[len(boxes):]


def _shelves(sizes):
    """Where each picture lies on one sheet, its sides powers of two, and that sheet's size."""
    order = sorted(range(len(sizes)), key=lambda n: (-sizes[n][1], -sizes[n][0], n))
    best = None
    for width in (64, 128, 256, 512):
        if max(w for w, _ in sizes) > width:
            continue
        spots, x, y, row = {}, 0, 0, 0
        for n in order:
            if x + sizes[n][0] > width:
                x, y, row = 0, y + row, 0
            spots[n] = (x, y)
            x, row = x + sizes[n][0], max(row, sizes[n][1])
        height = 16
        while height < y + row:
            height *= 2
        if best is None or width * height < best[1] * best[2] or (width * height == best[1] * best[2] and abs(width - height) < abs(best[1] - best[2])):
            best = ([spots[n] for n in range(len(sizes))], width, height)
    return best


def _unfold(sheet, box, real, whole, spot, skin):
    """A box's six pictures laid out as the game unwraps a box: sheet_art, the other way round."""
    (w, h, d), (u, v) = whole, spot
    tag = "glass" if box.glass else box.tag
    places = {"down": (u + d, v, w, d), "up": (u + d + w, v, w, d), "west": (u, v + d, d, h), "north": (u + d, v + d, w, h),
              "east": (u + d + w, v + d, d, h), "south": (u + 2 * d + w, v + d, w, h)}
    for model, (left, top, wide, high) in places.items():
        face = {"west": "east", "east": "west", "up": "down", "down": "up"}.get(model, model)
        if face not in box.faces:
            continue
        for i in range(wide):
            for j in range(high):
                a, b = i + 0.5, j + 0.5
                x, y, z = {"down": (a, 0, d - b), "up": (a, h, d - b), "west": (0, b, d - a), "north": (a, b, 0),
                           "east": (w, b, a), "south": (w - a, b, d)}[model]
                q = (box.hi[0] - x / w * real[0], box.hi[1] - y / h * real[1], box.lo[2] + z / d * real[2])
                sheet.putpixel((left + i, top + j), tuple(skin(box.art(face, q), box.at(q), face, tag)))
