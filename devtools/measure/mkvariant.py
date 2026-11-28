#!/usr/bin/env python3
"""mkvariant.py <mod jar> <out jar> facade: the same jar with its street spans back on "facade" spots (the baseline
before CityWorld's "overstreet")."""
import json, sys, zipfile
src, out, mode = sys.argv[1:4]
n = 0
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if '/cityworld/spawn/' in item.filename and item.filename.endswith('.json'):
            d = json.loads(data)
            if d.get('run') == 'span' and d.get('lots') == ['RoadLot'] and str(d.get('at', '')).startswith('overstreet:'):
                d['at'] = 'facade:' + d['at'][len('overstreet:'):]
                data = json.dumps(d, indent=2).encode(); n += 1
        zout.writestr(item, data)
print(n, 'files put back on facade')
