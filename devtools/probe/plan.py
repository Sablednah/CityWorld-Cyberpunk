import sys
root, x0, y0, z0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
sys.path.insert(0, root + '/scripts')
import region_dump as rd
at = rd.block_at_fn(root + '/run/world/region')
def ch(b):
    if b == 'air': return ' . '
    if 'grate' in b:
        return ('g' + ''.join(s[0] for s in ('north', 'east', 'south', 'west') if s + '=true' in b)).ljust(3)[:3]
    if 'stairs' in b: return '/' + b.split('facing=')[1][0] + ' '
    if 'ladder' in b: return 'H' + b.split('facing=')[1][0] + ' '
    return 'XX '
for y in range(y0, y0 + int(sys.argv[5]) if len(sys.argv) > 5 else y0 + 5):
    print('y', y)
    for z in range(z0 - 5, z0 + 6):
        print('  z%5d ' % z + ''.join(ch(at(x, y, z)) for x in range(x0 - 3, x0 + 5)))
