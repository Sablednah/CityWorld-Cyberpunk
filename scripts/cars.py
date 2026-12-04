#!/usr/bin/env python3
"""The hover cars' models and skins, from art/models into the mod. Called from creatures.py (so gen_blocks.py).

art/models/<folder>/ holds a design as it was delivered (owner, 2026-12-03: three, from an image model working in
Blockbench): a Blockbench project and its Java export for the body and for the glass, five paints and a glass
picture. This reads the two exports' mesh (the statements of createBodyLayer, nothing else of the class), checks
that every statement is one model part and its boxes and nothing more, and writes them all into
client/HoverCarMeshes.java; and copies the pictures to textures/entity/hover_car/<design>_<paint>.png and
<design>_glass.png. A new design is a folder and a line in DESIGNS (and HoverCarEntity.DESIGNS, same order).
"""
import os, re, shutil

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODELS = os.path.join(ROOT, "art", "models")
JAVA = os.path.join(ROOT, "src/main/java/com/sablednah/cityworldcyberpunk/client/HoverCarMeshes.java")
PAINTS = ["red", "white", "black", "blue", "yellow"]
# design (its name in the game), folder, the export's class name
DESIGNS = [("commuter", "everyday", "HoverEveryday"), ("executive", "executive", "HoverExecutive"),
           ("outrider", "split_arm", "HoverSplitArm")]

NUM = r"-?\d+(?:\.\d+)?F"
BOX = rf"\.texOffs\(\d+, \d+\)(?:\.mirror\(\))?\.addBox\({NUM}, {NUM}, {NUM}, {NUM}, {NUM}, {NUM}, new CubeDeformation\({NUM}\)\)(?:\.mirror\(false\))?"
POSE = rf"PartPose\.(?:ZERO|offset\({NUM}, {NUM}, {NUM}\)|offsetAndRotation\({NUM}, {NUM}, {NUM}, {NUM}, {NUM}, {NUM}\))"
PART = re.compile(rf'PartDefinition \w+ = \w+\.addOrReplaceChild\("\w+", CubeListBuilder\.create\(\)(?:{BOX})+, {POSE}\);')


def mesh(path):
    """The statements between the root and the return of an export's createBodyLayer, and its texture's size."""
    text = open(path, encoding="utf-8").read()
    m = re.search(r"PartDefinition partdefinition = meshdefinition\.getRoot\(\);(.*?)return LayerDefinition\.create\(meshdefinition, (\d+), (\d+)\);", text, re.S)
    if not m:
        raise SystemExit(f"{path}: no createBodyLayer body found")
    parts = [re.sub(r"\s+\.", ".", " ".join(s.split())) + ";" for s in m.group(1).split(";") if s.strip()]
    for part in parts:
        if not PART.fullmatch(part):
            raise SystemExit(f"{path}: not a plain model part, refused:\n  {part[:200]}")
    return parts, int(m.group(2)), int(m.group(3))


# ---- faces on one plane ---------------------------------------------------------------------------------------
# Two boxes that end on the same plane, facing the same way, where one overlaps the other: the game cannot tell
# which is in front, and the place flickers (owner, 2026-12-04, of the delivered cars: "some z fighting in the cars
# - flickery bits - might need to do that invisible offsets on parts of the models"; a bumper flush with the tail, a
# sill strip flush with the door). Every such pair is found, body and glass together since both are drawn, and the
# boxes are given levels so that no two of a pair share one; a box's level is how far it is puffed out all round
# (a model box's own "deformation", which moves its faces and not its picture). The biggest boxes stay as drawn:
# it is the trim laid on them that comes forward, a twentieth of a pixel a level.

STEP = 0.08
BOXES = re.compile(rf"\.addBox\(({NUM}), ({NUM}), ({NUM}), ({NUM}), ({NUM}), ({NUM}), new CubeDeformation\(({NUM})\)\)")
HEAD = re.compile(r'PartDefinition (\w+) = (\w+)\.addOrReplaceChild\(')
POSED = re.compile(rf"PartPose\.(ZERO|offset|offsetAndRotation)(?:\(([^)]*)\))?\);$")


def _f(text):
    return float(text.rstrip("F"))


def _rot(v, rx, ry, rz):
    """A part's turn as the game makes it: about x, then y, then z."""
    import math
    x, y, z = v
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    return (x, y, z)


def _faces(parts):
    """Every box of a layer's statements, as (statement, which box of it, its volume, its six faces in the model's
    own space): a face is its outward way and its four corners."""
    poses, out = {"partdefinition": ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), None)}, []
    for n, part in enumerate(parts):
        name, parent = HEAD.match(part).groups()
        kind, args = POSED.search(part).groups()
        nums = [_f(a) for a in args.split(", ")] if args else []
        poses[name] = (tuple(nums[:3]) if nums else (0.0, 0.0, 0.0), tuple(nums[3:6]) if len(nums) > 3 else (0.0, 0.0, 0.0), parent)

        def placed(v, part_name=name):
            while part_name is not None:
                off, rot, up = poses[part_name]
                v = tuple(a + b for a, b in zip(_rot(v, *rot), off))
                part_name = up
            return v

        def way(v, part_name=name):
            while part_name is not None:
                _, rot, up = poses[part_name]
                v = _rot(v, *rot)
                part_name = up
            return v

        for k, m in enumerate(BOXES.finditer(part)):
            x, y, z, w, h, d = (_f(g) for g in m.groups()[:6])
            lo, hi = (x, y, z), (x + w, y + h, z + d)
            faces = []
            for axis in range(3):
                for sign, at in ((-1, lo[axis]), (1, hi[axis])):
                    u, v = [a for a in range(3) if a != axis]
                    corners = []
                    for cu, cv in ((lo[u], lo[v]), (hi[u], lo[v]), (hi[u], hi[v]), (lo[u], hi[v])):
                        p = [0.0, 0.0, 0.0]
                        p[axis], p[u], p[v] = at, cu, cv
                        corners.append(placed(tuple(p)))
                    normal = [0.0, 0.0, 0.0]
                    normal[axis] = sign
                    faces.append((way(tuple(normal)), corners))
            out.append((n, k, w * h * d, faces))
    return out


def _overlap(a, b, normal):
    """The area two flat four-cornered faces on one plane share (the one clipped by the other's edges)."""
    drop = max(range(3), key=lambda i: abs(normal[i]))
    flat = lambda pts: [tuple(p[i] for i in range(3) if i != drop) for p in pts]
    poly, clip = flat(a), flat(b)
    area = lambda pts: sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
    if area(clip) < 0:
        clip = clip[::-1]
    for i in range(len(clip)):
        (x0, y0), (x1, y1) = clip[i], clip[(i + 1) % len(clip)]
        inside = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0) >= -1e-9
        cut = []
        for j in range(len(poly)):
            p, q = poly[j], poly[(j + 1) % len(poly)]
            if inside(p) != inside(q):
                t = ((x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)) / (((y1 - y0) * (q[0] - p[0]) - (x1 - x0) * (q[1] - p[1])) or 1e-12)
                cut.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            if inside(q):
                cut.append(q)
        poly = cut
        if len(poly) < 3:
            return 0.0
    return abs(area(poly))


def apart(layers):
    """The layers' statements with their boxes puffed apart, and how many pairs were on one plane."""
    boxes = [(li, n, k, vol, faces) for li, parts in enumerate(layers) for n, k, vol, faces in _faces(parts)]
    clash = {i: set() for i in range(len(boxes))}
    pairs = 0
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            hit = False
            for na, ca in boxes[i][4]:
                for nb, cb in boxes[j][4]:
                    if sum(x * y for x, y in zip(na, nb)) < 0.9999:
                        continue  # not facing the same way
                    if abs(sum(n * (p - q) for n, p, q in zip(na, ca[0], cb[0]))) > 0.002:
                        continue  # not on one plane
                    if _overlap(ca, cb, na) > 0.01:
                        hit = True
            if hit:
                clash[i].add(j)
                clash[j].add(i)
                pairs += 1
    level = {}
    for i in sorted(clash, key=lambda i: -boxes[i][3]):  # the biggest first: they keep the lowest levels
        taken = {level[j] for j in clash[i] if j in level}
        level[i] = next(l for l in range(len(boxes)) if l not in taken)
    out = [list(parts) for parts in layers]
    for i, (li, n, k, vol, faces) in enumerate(boxes):
        if level[i]:
            seen = [-1]

            def puff(m, k=k, lvl=level[i], seen=seen):
                seen[0] += 1
                return m.group(0) if seen[0] != k else m.group(0)[:m.group(0).rindex("new CubeDeformation(")] + f"new CubeDeformation({lvl * STEP:.2f}F))"
            out[li][n] = BOXES.sub(puff, out[li][n])
    return out, pairs, max(level.values(), default=0)


# ---- the other hand -------------------------------------------------------------------------------------------
# The cars are drawn with the steering wheel on the right, as in the UK. A world that drives on the right has them
# the other way about (owner, 2026-12-04: "can we mirror them for USA"), and that is a second mesh: every box and
# every part put across the car's middle, its picture turned over with it (the builder's own `mirror`, which is how
# the game makes a left arm of a right one). Drawing the one mesh through a mirror was tried first and came out
# dark: a mirror turns every face inside out, and the game lights the back of a face as facing away.

def _num(v):
    v = round(v, 6)
    return f"{0.0 if v == 0 else v}F"


def mirrored(parts):
    out = []
    for part in parts:
        def box(m):
            x, y, z, w, h, d = (_f(g) for g in m.groups()[:6])
            return f".addBox({_num(-(x + w))}, {_num(y)}, {_num(z)}, {_num(w)}, {_num(h)}, {_num(d)}, new CubeDeformation({m.group(7)}))"

        def pose(m):
            kind, args = m.groups()
            if kind == "ZERO":
                return m.group(0)
            n = [_f(a) for a in args.split(", ")]
            n[0] = -n[0]
            if len(n) > 3:
                n[4], n[5] = -n[4], -n[5]  # a turn about the car's length or its height goes the other way
            return f"PartPose.{kind}({', '.join(_num(v) for v in n)}));"
        part = BOXES.sub(box, part)
        part = POSED.sub(pose, part)
        if "CubeListBuilder.create()" not in part:
            raise SystemExit(f"cars: a part with no box list, not mirrored: {part[:120]}")
        out.append(part.replace("CubeListBuilder.create()", "CubeListBuilder.create().mirror()"))
    return out


def lay(assets):
    out = ['package com.sablednah.cityworldcyberpunk.client;', '',
           'import net.minecraft.client.model.geom.PartPose;',
           'import net.minecraft.client.model.geom.builders.CubeDeformation;',
           'import net.minecraft.client.model.geom.builders.CubeListBuilder;',
           'import net.minecraft.client.model.geom.builders.LayerDefinition;',
           'import net.minecraft.client.model.geom.builders.MeshDefinition;',
           'import net.minecraft.client.model.geom.builders.PartDefinition;', '',
           '/**', ' * GENERATED by scripts/cars.py from the Blockbench exports in art/models: do not edit. The hover cars\' meshes,',
           ' * a body and a glass layer for each design, as drawn (the wheel on the right) and mirrored.', ' */', '@SuppressWarnings("unused")', 'final class HoverCarMeshes {', '',
           '    private HoverCarMeshes() {', '    }']
    tex = os.path.join(assets, "textures/entity/hover_car")
    if os.path.isdir(tex):
        shutil.rmtree(tex)
    os.makedirs(tex)
    for old in os.listdir(os.path.join(assets, "textures/entity")):
        if re.fullmatch(r"hover_car_\w+\.png", old):  # the placeholder's
            os.remove(os.path.join(assets, "textures/entity", old))
    boxes = 0
    for design, folder, cls in DESIGNS:
        meshes = [mesh(os.path.join(MODELS, folder, cls + suffix + ".java")) for suffix in ("Model", "GlassModel")]
        spread, pairs, levels = apart([m[0] for m in meshes])
        print(f"cars: {design}: {pairs} pairs of faces on one plane, set apart over {levels} levels")
        for (layer, suffix), (_, w, h), parts in zip((("Body", "Model"), ("Glass", "GlassModel")), meshes, spread):
            boxes += sum(p.count(".addBox(") for p in parts)
            out += ['', f'    static LayerDefinition {design}{layer}() {{', '        MeshDefinition meshdefinition = new MeshDefinition();',
                    '        PartDefinition partdefinition = meshdefinition.getRoot();']
            out += ['        ' + p for p in parts]
            out += [f'        return LayerDefinition.create(meshdefinition, {w}, {h});', '    }']
            out += ['', f'    static LayerDefinition {design}{layer}Mirrored() {{', '        MeshDefinition meshdefinition = new MeshDefinition();',
                    '        PartDefinition partdefinition = meshdefinition.getRoot();']
            out += ['        ' + p for p in mirrored(parts)]
            out += [f'        return LayerDefinition.create(meshdefinition, {w}, {h});', '    }']
        for paint in PAINTS + ["glass"]:
            shutil.copyfile(os.path.join(MODELS, folder, f"hover_{folder}_{paint}.png"), os.path.join(tex, f"{design}_{paint}.png"))
    out += ['}', '']
    open(JAVA, "w", encoding="utf-8").write("\n".join(out))
    print(f"cars: {len(DESIGNS)} designs, {boxes} boxes, {len(DESIGNS) * (len(PAINTS) + 1)} pictures")


if __name__ == "__main__":
    lay(os.path.join(ROOT, "src/main/resources/assets/cityworld_cyberpunk"))
