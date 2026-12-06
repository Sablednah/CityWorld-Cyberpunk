#!/usr/bin/env python3
"""spans.py <region dir> <probe log with SURVEY districts lines>: wires by district, kind of bracket and length.
A wire is one far end in a bracket's block entity (cityworld_spans); "street" is one 15 or more blocks long on the
level, which only a wire across a street is (a gap is 8 at most, a drape 8)."""
import collections, glob, os, re, sys
sys.path.insert(0, os.environ.get('CITYWORLD_SCRIPTS', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    '..', '..', '..', 'CityWorld-ReForged', 'scripts')))  # CityWorld's region_dump.py
import region_dump as rd
d, log = sys.argv[1], sys.argv[2]
grid = {}
for line in open(log, errors='replace'):
    m = re.search(r'SURVEY districts pz\s+(-?\d+): (.*)', line)
    if m:
        names = m.group(2).split()
        for i, n in enumerate(names):
            grid[(i - len(names) // 2, int(m.group(1)))] = n
blk = rd.block_at_fn(d)
wires = collections.Counter(); chunks = collections.Counter()
for f in sorted(glob.glob(d + '/r.*.mca')):
    rx, rz = map(int, re.findall(r'r\.(-?\d+)\.(-?\d+)', f)[0])
    for i in range(32):
        for j in range(32):
            cx, cz = rx * 32 + i, rz * 32 + j
            try: n = rd.chunk_nbt(d, cx, cz)
            except Exception: continue
            if not n or n.get('Status', '').split(':')[-1] != 'full': continue
            dist = grid.get((cx // 10, cz // 10), '?')
            chunks[dist] += 1
            for be in n.get('block_entities', []):
                spans = be.get('cityworld_spans')
                if spans is None: continue
                kind = (blk(be['x'], be['y'], be['z']) or '?').split('[')[0].split(':')[-1].replace('_bracket', '')
                for k in range(0, len(spans), 3):
                    flat = max(abs(spans[k]), abs(spans[k + 2]))
                    wires[(dist, kind, 'street' if flat >= 15 else 'other')] += 1
print('district      chunks  ' + '  '.join(f'{k}/{w}'.rjust(15) for k in ('cable', 'festoon', 'banner') for w in ('street', 'other')))
for dist in sorted(chunks):
    print(dist.ljust(13), str(chunks[dist]).rjust(6), ' ', '  '.join(str(wires[(dist, k, w)]).rjust(15) for k in ('cable', 'festoon', 'banner') for w in ('street', 'other')))
