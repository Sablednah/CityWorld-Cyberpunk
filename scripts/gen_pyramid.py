#!/usr/bin/env python3
"""Draw the corporate pyramid and write it as a schematic CityWorld places (a Sponge v2 .schem and its sidecar).
Run from the repo root:  python3 scripts/gen_pyramid.py

A building made by code rather than built in game: a stepped pyramid of ten tiers on a 48 by 48 plot (three chunks
square), dark panel and glass, a lit slit up the middle of each face, a flat top with a pad and a beacon. It is
shipped as a datapack file, the public way a mod gives CityWorld a building (CityWorld 7.4):

    data/<namespace>/cityworld/schematics/highrise/corp_pyramid.schem      (the family folder in lower case)
    data/<namespace>/cityworld/schematics/highrise/corp_pyramid.schem.yml  ("Look: cyberpunk" keeps it to us)

The research behind the shape is in docs/research/REPORT.md ("the corporate landmark"): one strong solid, one dark
material, a grid of small lit windows instead of signs, a bare plaza, a roof pad, and much the tallest thing near.
"""
import gzip
import os
import struct

MODID = "cityworld_cyberpunk"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "src/main/resources/data", MODID, "cityworld/schematics/highrise")

W = L = 48
TIERS, TIER_H = 10, 5
H = 1 + TIERS * TIER_H + 9


def mod(name):
    return f"{MODID}:{name}"


AIR = "minecraft:air"
PLAZA = mod("grimy_tiles")
WALL = mod("carbon_panel")
PILLAR = mod("dark_metal_panel")
GLASS = mod("corporate_glass")
SLAB = mod("dark_concrete")
EDGE = mod("gunmetal_plating")
SLIT = mod("cyan_neon")
TRIM = mod("blue_neon")
LAMP = mod("white_neon")
PAD = mod("amber_neon")
MAST = mod("ribbed_steel")
BEACON = mod("red_neon")  # steady: red never blinks here
CORE = mod("gunmetal_plating")
LADDER = "minecraft:ladder[facing=north,waterlogged=false]"


def build():
    cells = {}

    def put(x, y, z, block):
        if 0 <= x < W and 0 <= y < H and 0 <= z < L:
            cells[(x, y, z)] = block

    for x in range(W):  # the plaza: bare, the whole plot
        for z in range(L):
            put(x, 0, z, PLAZA)
    mid_lo, mid_hi = W // 2 - 1, W // 2  # the two middle columns of a face
    for tier in range(TIERS):
        m = 2 + 2 * tier
        lo, hi = m, W - 1 - m
        y0 = 1 + tier * TIER_H
        top = y0 + TIER_H - 1
        for x in range(lo, hi + 1):
            for z in range(lo, hi + 1):
                edge = x in (lo, hi) or z in (lo, hi)
                # the tier's lid: its own ceiling, and the terrace the next tier stands back from
                if edge:
                    put(x, top, z, TRIM if tier % 3 == 2 else EDGE)
                else:
                    lamp = (x - lo) % 6 == 3 and (z - lo) % 6 == 3
                    put(x, top, z, LAMP if lamp else SLAB)
                if not edge:
                    continue
                along = x if z in (lo, hi) else z
                for y in range(y0, top):
                    row = y - y0
                    if along in (mid_lo, mid_hi):
                        block = SLIT  # the lit slit up the middle of the face
                    elif row in (1, 2) and (along - lo) % 4 != 0 and along not in (lo, hi):
                        block = GLASS  # a band of small windows between pillars
                    elif (along - lo) % 4 == 0 or along in (lo, hi):
                        block = PILLAR
                    else:
                        block = WALL
                    put(x, y, z, block)
    # the way in: the south face of the bottom tier, four wide and three high, where the slit meets the ground
    south = W - 1 - 2
    for x in range(mid_lo - 1, mid_hi + 2):
        for y in range(1, 4):
            put(x, y, south, AIR)
    # the core: a column up the middle with a ladder on its north face, through every lid to the roof
    roof = TIERS * TIER_H
    for y in range(1, roof + 1):
        for x in (mid_lo, mid_hi):
            for z in (mid_lo, mid_hi):
                put(x, y, z, CORE)
        put(mid_lo, y, mid_lo - 1, LADDER)
    # the inside (it was bare floors): a lobby at the bottom, floors of desks above it, the directors' at the top.
    # Furniture is the mod's sleek set; a desk's front (and its screens) faces north, to a chair that looks south.
    def piece(name, facing):
        return f"{mod(name)}[facing={facing}]"

    for tier in range(TIERS - 1):
        m = 2 + 2 * tier
        lo, hi = m + 1, W - 2 - m  # the floor inside the walls
        y = 1 + tier * TIER_H

        def free(x, z):
            if not (lo <= x <= hi and lo <= z <= hi) or (x, y, z) in cells:
                return False
            if abs(x - 23.5) < 4 and abs(z - 23.5) < 4:
                return False  # round the core and its ladder
            return not (tier == 0 and abs(x - 23.5) < 4 and z > 23)  # the way in from the door

        def stand(x, z, block, on=None):
            if free(x, z):
                put(x, y, z, block)
                if on:  # what stands on it: a computer is its own block, in the cell above its desk
                    put(x, y + 1, z, on)

        if tier == 0:
            # the lobby: sofas down both sides with a low table before each pair, a reception desk facing the door
            for z in range(lo + 2, hi - 1, 4):
                for x, face, inward in ((lo, "east", 1), (hi, "west", -1)):
                    stand(x, z, piece("leather_sofa", face))
                    stand(x, z + 1, piece("leather_sofa", face))
                    stand(x + 2 * inward, z, mod("glass_table") + "[facing=north]")
            for x in range(20, 28):
                # the receptionists sit behind it, facing the door
                stand(x, 17, piece("executive_desk", "north"), piece("workstation", "north") if x % 2 == 0 else None)
                if x % 2 == 0:
                    stand(x, 16, piece("office_chair", "south"))
        elif tier < TIERS - 2:
            # offices: rows of desks in fours, each with its chair; a wall of server racks at the back
            for z in range(lo + 3, hi - 1, 4):
                for x in range(lo + 1, hi):
                    if (x - lo) % 5 != 0:
                        stand(x, z, piece("executive_desk", "north"),
                              piece("laptop" if (x + z) % 4 == 0 else "workstation", "north"))
                        stand(x, z - 1, piece("office_chair", "south"))
            for x in range(lo + 1, hi, 2):
                stand(x, lo, piece("server_rack", "south"))
        else:
            # the directors: one long glass table, chairs down both sides, sofas at the windows, a screen wall
            for x in range(lo + 2, hi - 1):
                stand(x, 20, mod("glass_table") + "[facing=north]", piece("laptop", "north") if x % 3 == 0 else None)
                stand(x, 19, piece("office_chair", "south"))
                stand(x, 21, piece("office_chair", "north"))
            for z in range(lo + 1, hi, 3):
                stand(lo, z, piece("leather_sofa", "east"))
                stand(hi, z, piece("leather_sofa", "west"))
    # the top: a pad edged in amber and a mast with a steady red beacon
    m = 2 + 2 * (TIERS - 1)
    lo, hi = m, W - 1 - m
    for x in range(lo, hi + 1):
        for z in range(lo, hi + 1):
            if x in (lo, hi) or z in (lo, hi):
                put(x, roof, z, PAD)
    for y in range(roof + 1, roof + 8):
        put(mid_hi, y, mid_hi, MAST)
    put(mid_hi, roof + 8, mid_hi, BEACON)
    return cells


# --- a minimal NBT writer: just what a Sponge v2 schematic needs -------------------------------------------------
def tag_string(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def named(tag_id, name):
    return struct.pack(">b", tag_id) + tag_string(name)


def varints(values):
    out = bytearray()
    for v in values:
        while True:
            byte = v & 0x7F
            v >>= 7
            if v:
                out.append(byte | 0x80)
            else:
                out.append(byte)
                break
    return bytes(out)


def schematic(cells):
    palette = {AIR: 0}
    data = []
    for y in range(H):
        for z in range(L):
            for x in range(W):
                block = cells.get((x, y, z), AIR)
                if block not in palette:
                    palette[block] = len(palette)
                data.append(palette[block])
    body = bytearray()
    body += named(3, "Version") + struct.pack(">i", 2)
    body += named(3, "DataVersion") + struct.pack(">i", 3465)  # Minecraft 1.20.1: the oldest line CityWorld ships
    body += named(2, "Width") + struct.pack(">h", W)
    body += named(2, "Height") + struct.pack(">h", H)
    body += named(2, "Length") + struct.pack(">h", L)
    body += named(3, "PaletteMax") + struct.pack(">i", len(palette))
    body += named(10, "Palette")
    for name, index in palette.items():
        body += named(3, name) + struct.pack(">i", index)
    body += b"\x00"
    blocks = varints(data)
    body += named(7, "BlockData") + struct.pack(">i", len(blocks)) + blocks
    body += named(9, "BlockEntities") + struct.pack(">bi", 10, 0)
    return named(10, "Schematic") + bytes(body) + b"\x00", palette


SIDECAR = """# The corporate pyramid (generated by scripts/gen_pyramid.py). CityWorld schematic sidecar.
GroundLevelY: 0
FlipableX: false
FlipableZ: false
OddsOfAppearance: 0.1
Decayable: false
Title: Corporate Pyramid
Look: cyberpunk
"""


def main():
    cells = build()
    nbt, palette = schematic(cells)
    os.makedirs(OUT, exist_ok=True)
    with gzip.open(os.path.join(OUT, "corp_pyramid.schem"), "wb") as f:
        f.write(nbt)
    with open(os.path.join(OUT, "corp_pyramid.schem.yml"), "w") as f:
        f.write(SIDECAR)
    solid = sum(1 for b in cells.values() if b != AIR)
    print(f"corp_pyramid: {W}x{H}x{L}, {solid} blocks, {len(palette)} kinds")


if __name__ == "__main__":
    main()
