"""Where the mod's blocks stand: a height histogram per block (blocks above the street), the wires' lowest ends,
and what stands under a bin. usage: heights.py <hooks-7.4 dir>"""
import collections, glob, os, re, sys, math
root = sys.argv[1]
sys.path.insert(0, root + '/scripts')
import region_dump as rd
d = root + '/run/world/region'; prefix = 'cityworld_cyberpunk:'; STREET = 64
pos = collections.defaultdict(list); wires = []
for f in sorted(glob.glob(d + '/r.*.mca')):
    rx, rz = map(int, re.findall(r'r\.(-?\d+)\.(-?\d+)', f)[0])
    for i in range(32):
        for j in range(32):
            cx, cz = rx * 32 + i, rz * 32 + j
            try: n = rd.chunk_nbt(d, cx, cz)
            except Exception: continue
            if not n: continue
            for be in n.get('block_entities', []):
                if 'cityworld_spans' in be:
                    s = list(be['cityworld_spans'])
                    for k in range(0, len(s), 3):
                        wires.append((be['x'], be['y'], be['z'], s[k], s[k + 1], s[k + 2]))
            for sec in n.get('sections', []):
                bs = sec.get('block_states') or {}
                pal = bs.get('palette') or []
                hits = {k for k, p in enumerate(pal) if p['Name'].startswith(prefix)}
                data = bs.get('data')
                if not hits or data is None: continue
                y0 = sec['Y'] * 16
                bits = max(4, (len(pal) - 1).bit_length()); per = 64 // bits; mask = (1 << bits) - 1
                for idx in range(4096):
                    v = (data[idx // per] & 0xFFFFFFFFFFFFFFFF) >> ((idx % per) * bits) & mask
                    if v in hits:
                        pos[pal[v]['Name'][len(prefix):]].append((cx * 16 + (idx & 15), y0 + (idx >> 8), cz * 16 + ((idx >> 4) & 15)))
bands = [(1, 1), (2, 3), (4, 7), (8, 15), (16, 31), (32, 63), (64, 127), (128, 400)]
print('above street:      ' + ''.join(f'{a}-{b}'.rjust(9) for a, b in bands))
for name in ('air_conditioner', 'vent_box', 'exhaust_fan', 'vent_plate', 'wall_duct', 'junction_box', 'cable_bracket',
             'rusty_truss', 'steel_truss', 'garbage_can', 'fire_escape_grate', 'fire_escape_stairs', 'wall_pipe'):
    ys = [y - STREET for _, y, _ in pos.get(name, [])]
    print(name.ljust(19) + ''.join(str(sum(1 for y in ys if a <= y <= b)).rjust(9) for a, b in bands) + f'   max {max(ys) if ys else 0}')
low = collections.Counter()
for x, y, z, dx, dy, dz in wires:
    run = math.hypot(dx, dz); length = math.sqrt(dx * dx + dy * dy + dz * dz)
    sag = (0.15 + length * 0.055) * (run / length if length else 1)
    lowest = min(y, y + dy) + 0.5 - (sag if abs(dy) < 2 else sag / 2) - STREET
    low[min(12, int(lowest))] += 1
print('wires:', len(wires), ' lowest point above the street ->', sorted(low.items()))
# horizontal truss: a truss with one beside it at its own height
for name in ('rusty_truss', 'steel_truss'):
    cells = set(pos.get(name, []))
    flat = sum(1 for x, y, z in cells if (x + 1, y, z) in cells or (x - 1, y, z) in cells or (x, y, z + 1) in cells or (x, y, z - 1) in cells)
    print(name, 'in a level run:', flat, 'of', len(cells))
at = rd.block_at_fn(d)
under = collections.Counter(at(x, y - 1, z)[0] if at(x, y - 1, z) else None for x, y, z in pos.get('garbage_can', []))
print('under a garbage can:', under.most_common(6))
