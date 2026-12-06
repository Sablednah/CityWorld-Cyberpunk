#!/usr/bin/env python3
"""sky.py <probe dir> <log with SURVEY districts>: giant holograms (by what their cells show) and searchlights
(patrol craft) in a probe's chunks, by district."""
import os, sys, collections, re, glob
sys.path.insert(0, os.environ.get('CITYWORLD_SCRIPTS', os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    '..', '..', '..', 'CityWorld-ReForged', 'scripts')))  # CityWorld's region_dump.py
import region_dump as rd
probe, log = sys.argv[1], sys.argv[2]
grid={}
for line in open(log, errors='replace'):
    m=re.search(r'SURVEY districts pz\s+(-?\d+): (.*)', line)
    if m:
        names=m.group(2).split()
        for i,n in enumerate(names): grid[(i-len(names)//2,int(m.group(1)))]=n
figs=collections.Counter(); spin=collections.Counter(); chunks=0
for f in sorted(glob.glob(probe+'/region/r.*.mca')):
    rx,rz=map(int,re.findall(r'r\.(-?\d+)\.(-?\d+)',f)[0])
    for i in range(32):
        for j in range(32):
            cx,cz=rx*32+i,rz*32+j
            try: n=rd.chunk_nbt(probe+'/region',cx,cz)
            except Exception: continue
            if not n or n.get('Status','').split(':')[-1]!='full': continue
            chunks+=1
            c=collections.Counter()
            for be in n.get('block_entities',[]) or []:
                kind=str(be.get('id',''))
                if 'hologram' in kind: c[str((be.get('shown') or {}).get('Name',''))]+=1
                if 'searchlight' in kind: spin[grid.get((cx//10,cz//10),'?')]+=1
            d=grid.get((cx//10,cz//10),'?')
            # by the anchor chunk's share: the chunk that holds most of a figure
            if c.get('minecraft:orange_concrete',0)>40: figs[('koi',d)]+=1
            elif c.get('minecraft:gold_block',0)>=1 and c.get('minecraft:white_concrete',0)>100: figs[('cat',d)]+=1
            elif c.get('minecraft:yellow_concrete',0)>20: figs[('planet',d)]+=1
print('chunks',chunks); print('holograms',dict(figs), 'total',sum(figs.values())); print('spinners',dict(spin),'total',sum(spin.values()))
