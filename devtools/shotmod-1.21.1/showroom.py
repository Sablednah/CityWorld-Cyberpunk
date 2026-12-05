#!/usr/bin/env python3
"""Writes a shots.txt that builds a showroom of blocks at y 280 and photographs each.

    showroom.py <shots.txt> <x> <z> <prefix> <block>...

Each block gets a bay along +x (10 blocks apart): on a glass platform at y 280 it stands alone, in a run of
three side by side, and stacked three high, left to right; the camera stands south of the bay looking north
and takes `shot <prefix>_<n>` (n from 1, in argument order). A block may carry properties,
`yuushya:package_0[facing=north]`. `<block>!tall` is a THREE-CELL piece (Yuushya's fridge, vending machine,
cars: pos=bottom/middle/top one above another; only the middle has a model, one cell alone is invisible): each
"one" of it is the three cells, so its stack is nine high.

Yuushya's `facing` is the piece's BACK: facing=north turns its front to the camera (south). With no facing given
the block's default state is used (north for Yuushya).

Options (before the positional arguments):  --first-wait N (default 400), --wait N (after a teleport, default 70)
"""
import sys


def with_props(block, extra):
    """yuushya:x[facing=north] + 'pos=bottom' -> yuushya:x[facing=north,pos=bottom]"""
    if not extra:
        return block
    if block.endswith("]"):
        return block[:-1] + "," + extra + "]"
    return block + "[" + extra + "]"


def main(argv):
    first_wait, wait = 400, 70
    args = []
    i = 0
    while i < len(argv):
        if argv[i] == "--first-wait":
            first_wait = int(argv[i + 1]); i += 2
        elif argv[i] == "--wait":
            wait = int(argv[i + 1]); i += 2
        else:
            args.append(argv[i]); i += 1
    if len(args) < 5:
        sys.exit(__doc__)
    out, x, z, prefix, blocks = args[0], int(args[1]), int(args[2]), args[3], args[4:]
    floor, y = 280, 281
    bay = 10
    lines = [
        "# showroom: " + " ".join(blocks),
        "# cmd lines run as the SERVER: @p, never @s",
        "cmd gamemode spectator @p",  # a spectator does not fall when teleported into the air
        "cmd time set noon",
        "cmd gamerule doDaylightCycle false",
        "cmd weather clear",
        "cmd gamerule doWeatherCycle false",
        "cmd gamerule doMobSpawning false",
        f"cmd tp @p {x + 4} {floor + 6} {z + 10} 180 20",
        f"cmd forceload add {x - 2} {z - 3} {x + bay * len(blocks) + 2} {z + 3}",
        f"wait {first_wait}",
    ]
    for n, spec in enumerate(blocks):
        tall = spec.endswith("!tall")
        block = spec[:-5] if tall else spec
        cells = 3 if tall else 1          # cells one item takes, upwards
        bx = x + n * bay
        top = y + 3 * cells               # first cell above the stack
        lines.append(f"# bay {n + 1}: {spec}")
        lines.append(f"cmd fill {bx - 1} {y} {z - 2} {bx + 7} {top + 2} {z + 2} minecraft:air")
        lines.append(f"cmd fill {bx - 1} {floor} {z - 2} {bx + 7} {floor} {z + 2} minecraft:glass")

        def item(px, py):
            """one item with its lowest cell at py"""
            if tall:
                for k, pos in enumerate(("bottom", "middle", "top")):
                    lines.append(f"cmd setblock {px} {py + k} {z} {with_props(block, 'pos=' + pos)}")
            else:
                lines.append(f"cmd setblock {px} {py} {z} {block}")

        item(bx, y)                        # alone
        for k in range(3):                 # a run of three
            item(bx + 2 + k, y)
        for k in range(3):                 # stacked three high
            item(bx + 6, y + k * cells)
    lines.append("wait 20")
    for n, spec in enumerate(blocks):
        tall = spec.endswith("!tall")
        h = 9 if tall else 3               # the stack's height
        bx = x + n * bay
        dist = 6 + (h - 3)                 # back off for a tall stack
        lines.append(f"cmd tp @p {bx + 3.5} {y + h * 0.75 + 1.5} {z + 0.5 + dist} 180 {20 if h == 3 else 25}")
        lines.append(f"wait {wait}")
        lines.append(f"shot {prefix}_{n + 1}")
    lines.append(f"cmd forceload remove {x - 2} {z - 3} {x + bay * len(blocks) + 2} {z + 3}")
    lines.append("quit")
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{out}: {len(blocks)} bays, shots {prefix}_1..{prefix}_{len(blocks)}")


if __name__ == "__main__":
    main(sys.argv[1:])
