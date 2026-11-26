"""How many places a beam could cross a street: a row of 16 open cells in one chunk with a full block at each end."""
import sys, collections
root = sys.argv[1]
sys.path.insert(0, root + '/scripts')
import region_dump as rd
at = rd.block_at_fn(root + '/run/world/region')
def solid(x, y, z):
    b = at(x, y, z)
    return b is not None and b not in ('air', 'cave_air') and 'glass' not in b and 'cityworld_cyberpunk' not in b
def open_(x, y, z):
    return at(x, y, z) in ('air', 'cave_air')
fits = collections.Counter(); near = collections.Counter(); gaps = collections.Counter()
for cx in range(-8, 9):
    for cz in range(-8, 9):
        for y in range(72, 84):
            for k in range(16):
                # along x
                x0, z = cx * 16, cz * 16 + k
                if solid(x0 - 1, y, z) and open_(x0, y, z):
                    near['x'] += 1
                    run = 0
                    while run < 40 and open_(x0 + run, y, z): run += 1
                    gaps[min(run, 40)] += 1
                    if run == 16 and solid(x0 + 16, y, z): fits[(cx, cz)] += 1
                x, z0 = cx * 16 + k, cz * 16
                if solid(x, y, z0 - 1) and open_(x, y, z0):
                    run = 0
                    while run < 40 and open_(x, y, z0 + run): run += 1
                    gaps[min(run, 40)] += 1
                    if run == 16 and solid(x, y, z0 + 16): fits[(cx, cz)] += 1
print('chunks where a 16 beam fits:', len(fits), 'cells:', sum(fits.values()))
print('open run from a flush wall ->', sorted(gaps.items()))
