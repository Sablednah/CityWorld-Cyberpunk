#!/usr/bin/env python3
"""paintings.py <probe dir>: paintings saved with the generated chunks, by variant."""
import os, collections, glob, re, sys
sys.path.insert(0, os.environ.get('CITYWORLD_SCRIPTS', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    '..', '..', '..', 'CityWorld-ReForged', 'scripts')))  # CityWorld's region_dump.py
import region_dump as rd
probe = sys.argv[1]
kinds = collections.Counter(); where = {}
for f in sorted(glob.glob(probe + '/region/r.*.mca')):
    rx, rz = map(int, re.findall(r'r\.(-?\d+)\.(-?\d+)', f)[0])
    for i in range(32):
        for j in range(32):
            cx, cz = rx * 32 + i, rz * 32 + j
            ents = []
            try:
                n = rd.chunk_nbt(probe + '/region', cx, cz)
                if n: ents += list(n.get('entities', []) or [])
            except Exception: pass
            try:
                e = rd.chunk_nbt(probe + '/entities', cx, cz)
                if e: ents += list(e.get('Entities', []) or [])
            except Exception: pass
            for ent in ents:
                if str(ent.get('id')) == 'minecraft:painting':
                    v = str(ent.get('variant'))
                    kinds[v] += 1
                    where.setdefault(v, (ent.get('block_pos'), ent.get('facing'), ent.get('Pos')))
for v, n in kinds.most_common():
    print(n, v, where[v])
print(sum(kinds.values()), 'paintings')
