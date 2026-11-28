#!/usr/bin/env python3
"""respawn.py <mod jar> <out jar> <spawn dir>: the jar with its spawn files replaced by the folder's (a quick variant
for a probe, without a Gradle build)."""
import os, sys, zipfile
src, out, folder = sys.argv[1:4]
prefix = 'data/cityworld_cyberpunk/cityworld/spawn/'
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        if not (item.filename.startswith(prefix) and item.filename.endswith('.json')):
            zout.writestr(item, zin.read(item.filename))
    n = 0
    for name in sorted(os.listdir(folder)):
        if name.endswith('.json'):
            zout.write(os.path.join(folder, name), prefix + name); n += 1
print(n, 'spawn files')
