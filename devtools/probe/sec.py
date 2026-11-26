import sys, os, collections
sys.path.insert(0, 'scripts')
from region_dump import block_at_fn
blk = block_at_fn('run/world/region')
M = {'asphalt_slab_kerb':'K','asphalt_slab_half_broken_line':'L','asphalt_slab':'a','asphalt':'A','asphalt_half_broken_line':'H',
     'sidewalk_step':'k','paving_slab':'p','chainlink_fence':'#','smooth_stone':'s','air':'.','water':'~','street_light':'!',
     'market_stall':'M','market_paving_slab':'m','crane_hook':'J','crane_cable':'|','crane_magnet':'G','crane_grab':'X','warning_light':'*',
     'steel_truss':'T','rusty_truss':'t','vent_box':'V'}
def ch(x,y,z):
    b = blk(x,y,z) or '?'
    n = b.split('[')[0].split(':')[-1]
    c = M.get(n, n[0])
    if n in ('asphalt_slab','paving_slab','asphalt_slab_half_broken_line') and 'double' in b: c = c.upper() if c.islower() else c.lower()
    return c
mode = sys.argv[1]
a = list(map(int, sys.argv[2:]))
if mode == 'zsec':
    x, z0, z1, y0, y1 = a
    for y in range(y1, y0-1, -1): print(f'{y:4d} ' + ''.join(ch(x,y,z) for z in range(z0, z1+1)))
elif mode == 'xsec':
    z, x0, x1, y0, y1 = a
    for y in range(y1, y0-1, -1): print(f'{y:4d} ' + ''.join(ch(x,y,z) for x in range(x0, x1+1)))
elif mode == 'plan':
    y, x0, x1, z0, z1 = a
    for z in range(z0, z1+1): print(f'{z:4d} ' + ''.join(ch(x,y,z) for x in range(x0, x1+1)))
elif mode == 'state':
    print(blk(*a))
