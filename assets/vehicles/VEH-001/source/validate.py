"""Structural checks on the exported asset (mirrors the lab parser's rules; not the Java parser)."""
import numpy as np, json, base64, io
from PIL import Image
import render as R
M, A = R.M, R.A
ids = [e['uuid'] for e in M['elements']]; assert len(ids) == len(set(ids))
groups, seen = {}, []
def walk(g):
    groups[g['name']] = g
    for c in g['children']:
        if isinstance(c, dict): walk(c)
        else: seen.append(c)
for g in M['outliner']: walk(g)
assert sorted(seen) == sorted(ids), 'every element in outliner exactly once'
bad = 0
for e in M['elements']:
    for f in e['faces'].values():
        p = [np.array(e['vertices'][v]) for v in f['vertices']]
        assert len(p) in (3, 4) and set(f['uv']) == set(f['vertices'])
        assert 0 <= f['texture'] < len(M['textures'])
        n = np.cross(p[1]-p[0], p[2]-p[0]); bad += not (n @ n > 1e-9)
assert bad == 0, f'{bad} degenerate faces'
for t in M['textures']: Image.open(io.BytesIO(base64.b64decode(t['source'].split(',')[1]))).load()
for k in list(A['components']) + [t for a in A['animations'].values() for t in a['tracks']]: assert k in groups, k
assert set(A['materials']) == set(t['name'] for t in M['textures'])
print('structure OK:', len(groups), 'components,', len(ids), 'meshes,', sum(len(e['faces']) for e in M['elements']), 'faces')
def centre(names, motion):
    def pts(m):
        out = []
        def w(g, Rm, t, inside):
            inside = inside or g['name'] in names
            if g['name'] in m:
                r = R.rot(m[g['name']]); o = np.array(g['origin']); t = Rm @ (o - r @ o) + t; Rm = Rm @ r
            for c in g['children']:
                if isinstance(c, dict): w(c, Rm, t, inside)
                elif inside: out.extend(Rm @ np.array(v) + t for v in R.ELS[c]['vertices'].values())
        for g in M['outliner']: w(g, np.eye(3), np.zeros(3), False)
        return np.array(out)
    return pts({}), pts(motion)
for n, c in A['components'].items():
    if 'open' not in c['states']: continue
    a, b = centre([n], {n: c['states']['open']['rotation']})
    d = b.mean(0) - a.mean(0)
    if n.startswith('door'): assert d[0]*(-1 if n.endswith('l') else 1) > 0, n+' must swing outward'
    else: assert d[1] > 0, n+' must lift'
    print(f'{n:8} pivot={groups[n]["origin"]} open={c["states"]["open"]["rotation"]} centroid shift={d.round(2)}')
for n in ('wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr'):
    a, b = centre([n], {n: [-37, 0, 0]}); o = np.array(groups[n]['origin'])
    ra = np.linalg.norm((a-o)[:, 1:], axis=1); rb = np.linalg.norm((b-o)[:, 1:], axis=1)
    assert np.allclose(ra, rb) and np.allclose(a[:, 0], b[:, 0])
    mid = (a.max(0)+a.min(0))/2
    print(n, 'pivot', groups[n]['origin'], 'off-axle error', np.abs(mid[1:]-o[1:]).max().round(4))
print('mirrors follow front doors:', all(any(c['name'] == f'mirror_{s}' for c in groups[f'door_f{s}']['children'] if isinstance(c, dict)) for s in 'lr'))
def tree(g, depth=0):
    yield depth, g['name']
    for c in g['children']:
        if isinstance(c, dict): yield from tree(c, depth+1)
rows = [r for g in M['outliner'] for r in tree(g)]
from PIL import ImageDraw, ImageFont
font = ImageFont.load_default(size=18)
img = Image.new('RGB', (900, 30 + 24*((len(rows)+1)//2)), (32, 34, 38)); D = ImageDraw.Draw(img)
half = (len(rows)+1)//2
for i, (d, n) in enumerate(rows):
    D.text((30 + 440*(i//half) + 28*d, 16 + 24*(i % half)), ('- ' if d else '+ ') + n, fill=(230, 232, 236), font=font)
img.save(f'{R.ROOT}/screenshots/component_hierarchy.png')
