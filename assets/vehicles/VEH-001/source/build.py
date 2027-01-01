"""Generates VEH-001 (1967 Chevrolet Impala 4-door hardtop). Units below are INCHES:
d = distance back from front bumper tip, x = right of centreline, h = height above ground.
Run: python3 build.py  (needs numpy, Pillow). Output: ../default.bbmodel etc."""
import base64, io, json, math, os, uuid
import numpy as np
from PIL import Image

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
U = 0.0254 * 16          # Blockbench units per inch (16 units = 1 block = 1 m)
LEN, HALF_LEN = 213.2, 106.6
FRONT_AXLE, REAR_AXLE = 34.5, 153.5
AXLE_H, TYRE_R, TYRE_W = 13.75, 13.75, 8.0
TRACK_F, TRACK_R = 62.5, 62.4
ARCH_R = 16.6

def P(x, h, d): return np.array([x, h, d], float)
def interp(d, table): return float(np.interp(d, [a for a, _ in table], [b for _, b in table]))

# ---------------- profiles traced from side / plan references ----------------
TOP = [(2,30.2),(5,31.3),(20,32.8),(34,33.8),(50,34.8),(64,35.6),(90,36.4),(107,36.8),(128,38),
       (141,39.2),(155,39.4),(166,38.8),(180,37.6),(195,36),(208,34.4),(211,33.2)]
HALF = [(2,37.6),(10,39),(34,39.9),(62,38.9),(100,38.5),(125,38.9),(153,39.95),(180,39.5),(200,38.6),(211,37.2)]
BOTTOM = [(2,17),(12,14),(18,11),(60,10.3),(150,10.3),(172,13),(190,16),(211,18)]
def top(d): return interp(d, TOP)
def half(d): return interp(d, HALF) * (39.4/39.95)
def arch_bottom(d):
    b = interp(d, BOTTOM)
    for a in (FRONT_AXLE, REAR_AXLE):
        if abs(d - a) < ARCH_R:
            b = max(b, AXLE_H + math.sqrt(ARCH_R**2 - (d - a)**2))
    return b

def section(d):
    """Side cross-section of the body, bottom to top (x for right side, h)."""
    w, t = half(d), top(d)
    b = interp(d, BOTTOM)
    pts = [(w*0.925, b), (w*0.97, b+4), (w*0.99, 19), (w*0.995, 20.4), (w, 24),
           (w*0.985, t-7), (w*0.995, t-4.5), (w*0.965, t-1.4), (w*0.90, t-0.1)]
    ab = arch_bottom(d)
    return [(x, min(max(h, ab), t-0.1)) for x, h in pts]

def side_x(d, h):
    s = section(d)
    return float(np.interp(h, [p[1] for p in s], [p[0] for p in s]))

# ---------------- geometry container ----------------
GROUPS = {}   # name -> dict(parent, pivot, meshes: {(material): [faces]})
def group(name, parent=None, pivot=(0, 0, 0)):
    GROUPS[name] = dict(parent=parent, pivot=P(*pivot), mats={})
    return name

def face(g, mat, pts, out=None):
    """Adds a tri/quad. `out` is a rough outward direction used to fix winding."""
    pts = [np.array(p, float) for p in pts]
    clean = []
    for p in pts:
        if not any(np.linalg.norm(p - q) < 1e-3 for q in clean): clean.append(p)
    if len(clean) < 3: return
    if len(clean) == 4:
        n = np.cross(clean[1]-clean[0], clean[2]-clean[0])
        L = np.linalg.norm(n)
        if L < 1e-4 or abs(np.dot(clean[3]-clean[0], n/L)) > 0.02:
            face(g, mat, [clean[0], clean[1], clean[2]], out)
            face(g, mat, [clean[0], clean[2], clean[3]], out)
            return
    n = sum(np.cross(clean[i], clean[(i+1) % len(clean)]) for i in range(len(clean)))
    if np.linalg.norm(n) < 0.02: return
    if out is not None and np.dot(n, out) < 0: clean = clean[::-1]
    GROUPS[g]['mats'].setdefault(mat, []).append(clean)

def loft(g, mat, rows, out):
    """Quad strip between successive rows of equal point count. out(centroid)->direction."""
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)-1):
            q = [a[i], a[i+1], b[i+1], b[i]]
            face(g, mat, q, out(sum(q)/4))

def box(g, mat, x0, x1, h0, h1, d0, d1):
    c = P((x0+x1)/2, (h0+h1)/2, (d0+d1)/2)
    v = lambda i, j, k: P((x0, x1)[i], (h0, h1)[j], (d0, d1)[k])
    for q in ([v(0,0,0),v(0,1,0),v(0,1,1),v(0,0,1)], [v(1,0,0),v(1,1,0),v(1,1,1),v(1,0,1)],
              [v(0,0,0),v(1,0,0),v(1,0,1),v(0,0,1)], [v(0,1,0),v(1,1,0),v(1,1,1),v(0,1,1)],
              [v(0,0,0),v(1,0,0),v(1,1,0),v(0,1,0)], [v(0,0,1),v(1,0,1),v(1,1,1),v(0,1,1)]):
        face(g, mat, q, sum(q)/4 - c)

def bar(g, mat, path, r=0.5, sides=4, closed=False):
    """Tube swept along a polyline."""
    if mat == 'chrome': mat, r = 'trim_chrome', max(r, .58)
    path = [np.array(p, float) for p in path]
    if closed: path = path + [path[0]]
    rings = []
    for i, p in enumerate(path):
        t = path[min(i+1, len(path)-1)] - path[max(i-1, 0)]
        if closed and (i == 0 or i == len(path)-1): t = path[1] - path[-2]
        t /= np.linalg.norm(t)
        a = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a)
        b = np.cross(t, a)
        rings.append([p + r*(a*math.cos(k*2*math.pi/sides+math.pi/4) + b*math.sin(k*2*math.pi/sides+math.pi/4))
                      for k in range(sides+1)])
    for i in range(len(rings)-1):
        for k in range(sides):
            q = [rings[i][k], rings[i][k+1], rings[i+1][k+1], rings[i+1][k]]
            face(g, mat, q, sum(q)/4 - (path[i]+path[i+1])/2)

def lathe(g, mat, profile, centre, axis, n=24, out_sign=1):
    """profile: list of (radius, offset along axis)."""
    axis = P(*axis); c = P(*centre)
    a = np.cross(axis, (0, 1, 0) if abs(axis[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    ring = lambda r, o: [c + axis*o + r*(a*math.cos(k*2*math.pi/n) + b*math.sin(k*2*math.pi/n)) for k in range(n+1)]
    for (r0, o0), (r1, o1) in zip(profile, profile[1:]):
        A, B = ring(r0, o0), ring(r1, o1)
        for k in range(n):
            q = [A[k], A[k+1], B[k+1], B[k]]
            m = sum(q)/4
            radial = (m - c) - axis*np.dot(m - c, axis)
            radial /= max(np.linalg.norm(radial), 1e-6)
            # outward normal of the (radius, offset) profile segment
            out = radial*(o1-o0) - axis*(r1-r0)
            face(g, mat, q, out*out_sign)

# ================= hierarchy =================
group('body')
group('roof')
group('hood', pivot=(0, 35.4, 62.5))
group('trunk', pivot=(0, 38.6, 166.5))
for n in ('front_bumper', 'rear_bumper', 'front_grille', 'headlights', 'rear_lights', 'window_glass', 'chrome_trim', 'interior'):
    group(n)
for n in ('front_bench', 'rear_bench', 'dashboard', 'instrument_cluster', 'floor', 'headliner'):
    group(n, 'interior')
group('steering_wheel', 'interior', (-17, 34, 82))
group('engine_bay')
for n in ('engine', 'cooling', 'electrical', 'engine_accessories', 'inner_fenders'):
    group(n, 'engine_bay')
group('lights_on')
group('tail_lights_on')
for s, sx in (('l', -1), ('r', 1)):
    for fr, hinge in (('f', 62.6), ('r', 107.2)):
        dn = f'door_{fr}{s}'
        group(dn, pivot=(sx*38.4, 24, hinge))
        group(dn+'_glass', dn); group(dn+'_trim', dn); group(dn+'_interior', dn)
    group(f'mirror_{s}', f'door_f{s}', (sx*38, 37, 69))
for n, sx, a, tr in (('fl', -1, FRONT_AXLE, TRACK_F), ('fr', 1, FRONT_AXLE, TRACK_F),
                     ('rl', -1, REAR_AXLE, TRACK_R), ('rr', 1, REAR_AXLE, TRACK_R)):
    group('wheel_'+n, pivot=(sx*tr/2, AXLE_H, a))

# ================= body sides and doors =================
def front_door_rear(h): return 106.8
def rear_door_rear(h):   # follows the rear wheel arch
    return float(np.interp(h, [10, 14, 22, 28, 32, 40], [129, 131, 134.5, 137, 141, 143]))
BELT_D0, FDOOR_D0 = 62.0, 62.6

REAR_SHUT = [rear_door_rear(p[1]) for p in section(139)]

def side_panel(g, sx, d0, d1f, n, rows_from=0, inner=None, mat='paint'):
    """Side skin between d0 and d1f(h) following section()."""
    rows = []
    for t in np.linspace(0, 1, n):
        row = []
        base = section(d0)
        for i in range(len(base)):
            end = REAR_SHUT[i] if d1f is rear_door_rear else d1f(0)
            d = d0 + t*(end - d0)
            x, h = section(d)[i]
            row.append(P(sx*x, h, d))
        rows.append(row[rows_from:])
    loft(g, mat, rows, lambda c: P(sx, 0.15, 0))

def stations(a, b, step=3.0):
    s = set(np.arange(a, b, step)) | {a, b}
    for ax in (FRONT_AXLE, REAR_AXLE):
        for k in range(17):
            v = ax - ARCH_R*math.cos(math.pi*k/16)
            if a < v < b: s.add(v)
    return sorted(s)

for sx in (-1, 1):
    # front fender
    loft('body', 'paint', [[P(sx*x, h, d) for x, h in section(d)] for d in stations(2, 62.3)], lambda c: P(sx, .15, 0))
    # rear quarter: front edge follows the rear door's curved shut line
    rows = []
    base = section(143)
    start = [v + .15 for v in REAR_SHUT]
    for t in np.linspace(0, 1, 34):
        row = []
        for i in range(len(base)):
            d = start[i] + (211-start[i])*t**1.15
            x, h = section(d)[i]
            row.append(P(sx*x, h, d))
        rows.append(row)
    loft('body', 'paint', rows, lambda c: P(sx, .15, 0))
    # rocker under the doors
    loft('body', 'paint', [[P(sx*section(d)[0][0], 10.3, d), P(sx*section(d)[1][0], 13.6, d)]
                           for d in np.linspace(62.3, 137, 12)], lambda c: P(sx, -.1, 0))
    loft('chrome_trim', 'chrome', [[P(sx*(side_x(d, 11)+.25), 10.6, d), P(sx*(side_x(d, 12.6)+.3), 12.4, d)]
                                   for d in np.linspace(51, 137, 10)], lambda c: P(sx, 0, 0))
    s = 'l' if sx < 0 else 'r'
    # doors: skin starts above the rocker (section rows 1..)
    for dn, d0, d1f in ((f'door_f{s}', FDOOR_D0, front_door_rear), (f'door_r{s}', 107.2, rear_door_rear)):
        side_panel(dn, sx, d0, d1f, 10, rows_from=1)
        mid_end = d1f(30)
        ds = np.linspace(d0+.4, mid_end-.4, 8)
        # inner trim panel, sill cap, shut faces
        loft(dn+'_interior', 'upholstery', [[P(sx*(side_x(d, h)-3.2), h, d) for h in (14, 22, 25, 33.5)] for d in ds], lambda c: P(-sx, 0, 0))
        loft(dn+'_interior', 'upholstery', [[P(sx*(side_x(d, 33.5)-3.2), 33.5, d), P(sx*side_x(d, top(d)-.1), top(d)-.1, d)] for d in ds], lambda c: P(0, 1, 0))
        for d, o in ((d0+.4, -1), (mid_end-.4, 1)):
            for h0, h1 in ((14, 25), (25, 33.5)):
                face(dn+'_interior', 'paint', [P(sx*(side_x(d,h0)-3.2), h0, d), P(sx*side_x(d,h0), h0, d), P(sx*side_x(d,h1), h1, d), P(sx*(side_x(d,h1)-3.2), h1, d)], P(0,0,o))
        arm = d0+12
        box(dn+'_interior', 'trim_black', *sorted([sx*(side_x(arm,25)-5.6), sx*(side_x(arm,25)-3.2)]), 24, 26, arm, arm+20)
        bar(dn+'_interior', 'chrome', [P(sx*(side_x(arm,29)-3.6), 29.5, arm+2), P(sx*(side_x(arm,29)-3.6), 29.5, arm+7)], .45)
        # exterior handle
        hd = mid_end - 8
        bar(dn+'_trim', 'chrome', [P(sx*(side_x(hd, 32)+.7), 32.3, hd-3), P(sx*(side_x(hd, 32)+.7), 32.3, hd+2.5)], .55)
        # belt moulding
        bar(dn+'_trim', 'chrome', [P(sx*(side_x(d, top(d)-.1)-.1), top(d)+.05, d) for d in ds], .38)

    # continuous lower body-side moulding, split per panel
    for g, a, b in (('chrome_trim', 3, 17.8), ('chrome_trim', 51.2, 62), (f'door_f{s}_trim', 63, 106.4),
                    (f'door_r{s}_trim', 107.6, 134), ('chrome_trim', 135, 137), ('chrome_trim', 170, 210)):
        loft(g, 'chrome', [[P(sx*(side_x(d, 19.7)+.3), 19.7, d), P(sx*(side_x(d, 21.2)+.45), 21.2, d)]
                           for d in np.linspace(a, b, 9)], lambda c: P(sx, 0, 0))
    # wheel arch lips and dark wheel wells
    for ax in (FRONT_AXLE, REAR_AXLE):
        arc = [(ax - ARCH_R*math.cos(a), AXLE_H + ARCH_R*math.sin(a)) for a in np.linspace(math.radians(-9), math.radians(189), 19)]
        bar('chrome_trim', 'chrome', [P(sx*(side_x(d, max(h, arch_bottom(d)))+.25), h, d) for d, h in arc], .4)
        loft('body', 'trim_black', [[P(sx*(half(d)-.9), h, d), P(sx*22, h, d)] for d, h in arc],
             lambda c, ax=ax: P(0, AXLE_H, ax) - P(0, c[1], c[2]))
        for (d0_, h0_), (d1_, h1_) in zip(arc, arc[1:]):
            face('body', 'trim_black', [P(sx*22, AXLE_H, ax), P(sx*22, h0_, d0_), P(sx*22, h1_, d1_)], P(sx, 0, 0))
    # fender-top strip between side skin and hood / trunk / greenhouse
    def inner_edge(d):
        return half(d)*(0.74 if d <= 62.3 else 0.72)
    for a, b in ((2, 62.3), (166.5, 211)):
        loft('body', 'paint', [[P(sx*section(d)[-1][0], top(d)-.1, d), P(sx*(inner_edge(d)+1.8), top(d)+.25, d),
                                P(sx*inner_edge(d), top(d)-.35, d)] for d in np.linspace(a, b, 14)], lambda c: P(0, 1, 0))
    loft('body', 'paint', [[P(sx*section(d)[-1][0], top(d)-.1, d), P(sx*(side_x(d, top(d)-.1)-3.4), top(d)+.1, d)]
                           for d in np.linspace(137, 166.5, 10)], lambda c: P(0, 1, 0))
    # spear badge on rear quarter and front marker
    bar('chrome_trim', 'chrome', [P(sx*(side_x(185, 32)+.3), 32, 180), P(sx*(side_x(192, 32)+.3), 32, 194)], .45)

# hood (centre crown ridge) and trunk lid
def lid(g, a, b, frac, crown, n=16):
    rows = []
    for d in np.linspace(a, b, n):
        w = half(d)*frac; t = top(d)-.35
        rows.append([P(u*w, t + crown*(1-u*u) + (.45 if abs(u) < .06 else 0), d)
                     for u in (-1, -.8, -.55, -.28, -.05, .05, .28, .55, .8, 1)])
    loft(g, 'paint', rows, lambda c: P(0, 1, 0))
    return rows
hood_rows = lid('hood', 3, 62.2, .74, 1.5)
trunk_rows = lid('trunk', 167, 208.5, .72, 1.0)
for g, rows in (('hood', hood_rows), ('trunk', trunk_rows)):   # underside
    loft(g, 'trim_black', [[p - P(0, .7, 0) for p in r] for r in rows], lambda c: P(0, -1, 0))
bar('hood', 'chrome', [p + P(0, .1, 0) for p in hood_rows[0]], .45)
bar('trunk', 'chrome', [P(x, top(207)+1.0, 207) for x in (-9, -3, 3, 9)], .35)   # script strip
# lips behind lids
for d, g, a in ((208.5, 'body', 211), ):
    loft(g, 'paint', [[P(u*half(d)*.72, top(d)-.35, d) for u in np.linspace(-1, 1, 9)],
                      [P(u*half(a)*.74, top(a)-.9, a) for u in np.linspace(-1, 1, 9)]], lambda c: P(0, 1, .2))
# cowl and parcel shelf
loft('body', 'paint', [[P(u*half(d)*.74, h, d) for u in np.linspace(-1, 1, 9)] for d, h in ((62.2, top(62)-.35), (66, 35.9))], lambda c: P(0, 1, 0))
for sx in (-1, 1):
    face('body', 'paint', [P(sx*half(62)*.74, top(62)-.35, 62.2), P(sx*half(62)*.90, top(62)-.1, 62.2),
                           P(sx*half(66)*.90, top(66)-.1, 66), P(sx*half(66)*.74, 35.9, 66)], P(0,1,0))
loft('interior', 'trim_black', [[P(x, h, d) for x in (-33, 33)] for d, h in ((150, 37.6), (166.5, 38.2))], lambda c: P(0, 1, 0))
# engine bay floor, firewall, boot, underside
box('body', 'trim_black', -22, 22, 12, 14, 8, 62)
box('body', 'trim_black', -34, 34, 12, 34, 62.3, 64)
box('body', 'trim_black', -22, 22, 12, 15, 137, 200)
box('body', 'trim_black', -34, 34, 14, 36, 165, 166)
for d0_, d1_ in ((8, 17.5), (51.5, 62)):
    box('body', 'trim_black', -34, 34, 13, 15, d0_, d1_)

# ================= greenhouse (hardtop) =================
RAIL = [(64,35.6),(84,50.6),(94,51.9),(109,52.5),(122,51.9),(134,50.4),(150,45),(164,39.3),(166.5,38.8)]
def rail(d): return interp(d, RAIL)
ROOF_X = 27.5
def gx(d, h):
    """x of the side-glass plane at (d,h): tumblehome from beltline to roof rail."""
    b = top(d); xb = half(d)*.965 - 2.2
    return xb + (ROOF_X - xb)*max(0, min(1, (h-b)/(51.5-b)))**1.15
def rail_pt(sx, d): return P(sx*gx(d, rail(d)), rail(d), d)

# roof skin
rows = []
for d in (84, 89, 96, 103, 110, 117, 124, 130, 134):
    w = abs(rail_pt(1, d)[0])
    rows.append([P(u*w, rail(d) + 2.0*(1-u*u), d) for u in (-1, -.92, -.75, -.45, -.15, .15, .45, .75, .92, 1)])
loft('roof', 'paint', rows, lambda c: P(0, 1, 0))
loft('headliner', 'headliner', [[p - P(0, 1.1, 0) for p in r] for r in rows], lambda c: P(0, -1, 0))
# windshield
base = [P(u*(half(66)*.965-2.2), top(66)-.1 - 0*u, 64 + 4.5*u*u) for u in np.linspace(-1, 1, 11)]
head = [P(u*gx(84, rail(84)), rail(84) + 2.0*(1-u*u) - .3, 83 + 2*u*u) for u in np.linspace(-1, 1, 11)]
mid = [(a+b)/2 + P(0, .5, -.7) for a, b in zip(base, head)]
loft('window_glass', 'glass', [base, mid, head], lambda c: P(0, 1, -1))
bar('chrome_trim', 'chrome', base, .45); bar('chrome_trim', 'chrome', head, .45)
for sx, i in ((-1, 0), (1, -1)):
    bar('body', 'paint', [base[i], mid[i], head[i]], 1.3, 4)        # A pillar
    bar('chrome_trim', 'chrome', [base[i]+P(sx*1,0,.4), mid[i]+P(sx*1,0,.4), head[i]+P(sx*1,0,.4)], .35)
for x0 in (-24, 5):                                                  # wipers
    bar('chrome_trim', 'chrome', [P(x0, 36.4, 66.3), P(x0+17, 37.3, 66.6)], .3)
# rear window and wide sail-panel C pillars
BW_TOP, BW_BOT, BW_X = 133, 158.5, 24.0
def roof_h(x, d): w = abs(rail_pt(1, d)[0]); return rail(d) + 2.0*max(0, 1-(x/w)**2)
bw = [[P(u*BW_X*(1+.06*t), roof_h(u*BW_X, BW_TOP)*(1-t) + (41.2 - 1.0*u*u)*t + 1.3*math.sin(math.pi*t),
          (BW_TOP - 1.5*u*u)*(1-t) + (BW_BOT - 3*u*u)*t) for u in np.linspace(-1, 1, 11)] for t in np.linspace(0, 1, 6)]
loft('window_glass', 'glass', bw, lambda c: P(0, 1, 1))
for edge in (bw[0], bw[-1], [r[0] for r in bw], [r[-1] for r in bw]):
    bar('chrome_trim', 'chrome', edge, .4)
loft('body', 'paint', [bw[-1], [P(p[0]*1.1, 38.7, 167.2) for p in bw[-1]]], lambda c: P(0, 1, .2))   # deck below glass
for sx, i in ((-1, 0), (1, -1)):
    loft('body', 'paint', [[P(sx*(side_x(d, top(d)-.1)-3.3), top(d)+.1, d), P(sx*x, h, d)] for d, x, h in ((150, 24.5, 39.6), (158.5, 25.4, 40.2), (167, 26.6, 38.5))], lambda c: P(0, 1, 0))
def rear_edge_d(t): return 127.5 + (142-127.5)*t                      # rear door glass rear edge (t=1 at belt)
for sx, i in ((-1, 0), (1, -1)):
    outer, inner = [], []
    for k, t in enumerate(np.linspace(0, 1, 6)):
        d = 133 + (165-133)*t
        h = rail(d)
        outer.append(P(sx*gx(d, h), h, d))
        inner.append(bw[k][i])
    # roof corner -> belt: sail panel from glass edge out to the rail, then down to the window tip
    loft('roof', 'paint', [inner, [(a+b)/2 + P(sx*.8, .7, 0) for a, b in zip(inner, outer)], outer], lambda c: P(sx, 1, .2))
    lower = [P(sx*gx(rear_edge_d(t), rail(128)*(1-t)+top(142)*t), (rail(128)-1.8*(1-t))*(1-t)+top(142)*t, rear_edge_d(t)) for t in np.linspace(0, 1, 6)]
    loft('roof', 'paint', [lower, outer], lambda c: P(sx, .3, 0))
    face('roof', 'paint', [rail_pt(sx, 128), rail_pt(sx, 133), outer[0], lower[0]], P(sx, .5, 0))
    face('body', 'paint', [lower[-1], outer[-1], P(sx*(side_x(165, 38.7)-.4), 38.7, 165), P(sx*(side_x(148, 39.2)-.4), 39.2, 150)], P(sx, 1, 0))
    loft('headliner', 'headliner', [[p - P(sx*1.2, .8, 0) for p in lower], [p - P(sx*1.2, .8, 0) for p in outer]], lambda c: P(-sx, -.5, 0))
    # roof rail drip moulding + side rail skin
    rl = [rail_pt(sx, d) for d in (66, 75, 84, 94, 109, 122, 134, 142, 150, 158, 165)]
    bar('chrome_trim', 'chrome', rl, .5)
    loft('roof', 'paint', [[rail_pt(sx, d), rail_pt(sx, d) - P(0, 1.9, 0) + P(sx*.6, 0, 0)] for d in (84, 94, 109, 122, 128)], lambda c: P(sx, .3, 0))
    s = 'l' if sx < 0 else 'r'
    def pane(g, cols):
        rows = [[P(sx*gx(d, h), h, d) for h in np.linspace(lo, hi, 5)] for d, lo, hi in cols]
        loft(g, 'glass', rows, lambda c: P(sx, .3, 0))
        return rows
    fg = pane(f'door_f{s}_glass', [(d, top(d), max(top(d)+.6, rail(d)-1.9)) for d in (67.5, 72, 78, 84, 90, 98, 106.6)])
    rg = pane(f'door_r{s}_glass', [(d, top(d), rail(d)-1.9) for d in (107.4, 114, 121, 128)] +
              [(d, top(d), float(np.interp(d, [128, 142], [rail(128)-1.8, top(142)+.3]))) for d in (132, 136, 141.5)])
    for g, rows in ((f'door_f{s}_glass', fg), (f'door_r{s}_glass', rg)):
        bar(g, 'chrome', [r[-1] for r in rows], .35)     # frameless-glass top edge
        # short stub B post below the beltline only (true hardtop)
    box('body', 'paint', *sorted([sx*33.5, sx*35.5]), 13, 35.5, 106.4, 107.6)

# ================= front end =================
def fx(n, a, b): return np.linspace(a, b, n)
# painted nose surround and recessed grille
face_d = lambda x: 3.0 + 1.6*(abs(x)/38)**4
lean = lambda h: max(0, 30.6 - h)*.17
for g, mat, h0, h1, off in (('front_grille', 'trim_black', 20.5, 30.0, 1.6),):
    loft(g, mat, [[P(x, h0, face_d(x)+off+lean(h0)), P(x, h1, face_d(x)+off+lean(h1))] for x in fx(17, -37, 37)], lambda c: P(0, 0, -1))
for h in (22.0, 23.5, 25.0, 26.6, 28.2, 29.6):
    bar('front_grille', 'polished_metal', [P(x, h, face_d(x)+.9+lean(h)) for x in fx(13, -21.5, 21.5)], .28)
for x in fx(11, -20, 20):
    bar('front_grille', 'polished_metal', [P(x, 21.5, face_d(x)+1.2+lean(21.5)), P(x, 30, face_d(x)+1.2+lean(30))], .2)
bar('front_grille', 'chrome', [P(x, 30.6 - .6*(1-abs(x)/38), face_d(x)) for x in fx(21, -37.2, 37.2)], .75)
bar('front_grille', 'chrome', [P(x, 21.0, face_d(x)+lean(21)) for x in fx(21, -37.2, 37.2)], .65)
for sx in (-1, 1):
    bar('front_grille', 'chrome', [P(sx*37.2, 21, face_d(37)+lean(21)), P(sx*37.4, 30.6, face_d(37))], .7)
    bar('front_grille', 'chrome', [P(sx*22.3, 21, face_d(22)+lean(21)), P(sx*22.3, 30.4, face_d(22))], .55)
    for x in (25.8, 33.4):
        c = (sx*x, 25.8, face_d(x)+.5+lean(25.8))
        lathe('headlights', 'chrome', [(4.0, 1.0), (3.85, -.6), (3.1, -.6), (3.1, .6)], c, (0, 0, 1), 18, -1)
        lathe('headlights', 'headlight', [(3.1, .1), (2.2, -.55), (0.01, -.85)], c, (0, 0, 1), 18, -1)
# "Chevrolet" script plate, right of centre
bar('front_grille', 'chrome', [P(6, 26.2, 2.4), P(10, 27.0, 2.4), P(16, 26.4, 2.4)], .45)
# fender tips and nose panels closing the body ends
for sx in (-1, 1):
    s2 = section(2)
    for (x0, h0), (x1, h1) in zip(s2, s2[1:]):
        face('body', 'paint', [P(sx*x0, h0, 2), P(sx*x1, h1, 2), P(sx*37.3, h1, 4.6), P(sx*37.3, h0, 4.6)], P(0, 0, -1))
    face('body', 'paint', [P(sx*s2[-1][0], 30.1, 2), P(sx*37.3, 30.7, 4.6), P(sx*29, 30.6, 3.4), P(sx*half(3)*.74, 30.3, 2.4)], P(0, 1, -1))
loft('body', 'paint', [[P(x, 30.6, face_d(x)+.4), P(x, float(np.interp(abs(x), [0, half(3)*.74], [31.4, 30.0])), 3)] for x in fx(11, -half(3)*.74, half(3)*.74)], lambda c: P(0, .5, -1))
loft('body', 'paint', [[P(x, 16.5, face_d(x)+2), P(x, 20.8, face_d(x)+.6)] for x in fx(11, -37.3, 37.3)], lambda c: P(0, 0, -1))

def bumper(g, profile, plan, out_d, xmax=39.4, side_len=None):
    """profile: (h, depth offset) pairs; plan(x)->d of the outer face; wraps round the corners."""
    cols = []
    for x in fx(27, -xmax, xmax):
        cols.append([P(x, h, plan(x) - out_d*o) for h, o in profile])
    loft(g, 'chrome', cols, lambda c: P(0, c[1]-profile[len(profile)//2][0], out_d))
    for sx, i in ((-1, 0), (1, -1)):
        end = cols[i]
        d_end = plan(xmax) - out_d*(side_len+1)
        wrap = [P(sx*min(39.9, side_x(d_end, p[1])+.9), p[1], d_end) for p in end]
        loft(g, 'chrome', [end, wrap], lambda c: P(sx, c[1]-profile[len(profile)//2][0], 0))
        for p, q in zip(wrap, wrap[1:]):
            face(g, 'chrome', [p, q, q - P(sx*3, 0, 0), p - P(sx*3, 0, 0)], P(0, 0, -out_d))
        face(g, 'chrome', [end[-1], wrap[-1], wrap[-1]-P(sx*3, 0, 0), end[-1]-P(sx*3, 0, 0)], P(0, 1, 0))
    loft(g, 'chrome', [[c[-1], c[-1] - P(0, 0, out_d*3.5)] for c in cols], lambda c: P(0, 1, 0))
front_plan = lambda x: 0.0 + 4.6*(abs(x)/39.4)**4 + .5*(abs(x) < 9)
bumper('front_bumper', [(13, 2.4), (14.2, .6), (16, 0), (17.3, .35), (19, .05), (20.2, .5), (20.8, 2.0)], front_plan, -1, side_len=9)
for sx in (-1, 1):
    box('front_bumper', 'amber', *sorted([sx*18, sx*28]), 15.2, 17.2, front_plan(23)-.15, front_plan(23)+1)
    box('front_bumper', 'chrome', *sorted([sx*11, sx*13]), 14, 20.5, -0.0, 2)          # guards
box('front_bumper', 'plate', -6, 6, 13.6, 19.4, .2, .8)

# ================= rear end =================
rear_d = lambda x: 211.2 - 2.0*(abs(x)/38)**4
loft('body', 'paint', [[P(x, 21, rear_d(x)-1), P(x, 24, rear_d(x)-.6), P(x, 31.5, rear_d(x)), P(x, float(np.interp(abs(x), [0, 28, 37.2], [34.0, 33.4, 32.9])), rear_d(x)-.5)] for x in fx(19, -37.2, 37.2)], lambda c: P(0, 0, 1))
for sx in (-1, 1):
    s2 = section(211)
    for (x0, h0), (x1, h1) in zip(s2, s2[1:]):
        face('body', 'paint', [P(sx*x0, h0, 211), P(sx*x1, h1, 211), P(sx*36.8, h1, rear_d(37)), P(sx*36.8, h0, rear_d(37))], P(0, 0, 1))
    # triple-segment lamp: red / white reversing / red in a pointed chrome bezel
    seg = lambda a, b, h0, h1, o, m: loft('rear_lights', m, [[P(sx*x, h0, rear_d(x)+o), P(sx*x, h1, rear_d(x)+o)] for x in fx(4, a, b)], lambda c: P(0, 0, 1))
    seg(11.5, 19, 26, 30, .55, 'taillight'); seg(20, 26.5, 26, 30, .55, 'reverse_lens'); seg(27.5, 35.5, 26, 30, .55, 'taillight')
    seg(10.8, 36, 25.3, 30.7, .3, 'trim_black')
    ring = [P(sx*x, h, rear_d(x)+.6) for x, h in ((10.6, 25.2), (19.5, 25.2), (27, 25.2), (34.5, 25.2), (37, 28.6), (36, 30.9), (27, 30.9), (19.5, 30.9), (10.6, 30.9))]
    bar('rear_lights', 'chrome', ring, .55, closed=True)
    for x in (19.5, 27): bar('rear_lights', 'chrome', [P(sx*x, 25.2, rear_d(x)+.6), P(sx*x, 30.9, rear_d(x)+.6)], .5)
rear_plan = lambda x: 213.2 - 3.2*(abs(x)/39.4)**4
bumper('rear_bumper', [(15, 2.6), (16.5, .6), (19, 0), (21, .25), (23, .5), (24, 2.2)], rear_plan, 1, side_len=8)
for sx in (-1, 1):
    box('rear_bumper', 'chrome', *sorted([sx*9, sx*11]), 15.5, 24.5, 211.4, 213.2)
box('rear_bumper', 'plate', -6, 6, 16.5, 22.3, 212.6, 213.2)
box('body', 'trim_black', -34, 34, 15, 21, 207, 209)
for x in (-27, -22):   # exhaust tips
    lathe('body', 'polished_metal', [(1.4, 0), (1.4, 8)], (x, 13.5, 203), (0, 0, 1), 10)

# valances close the corners behind the bumpers; perimeter frame rails
for sx in (-1, 1):
    for g_, ds_ in (('front', np.linspace(3, 18, 7)), ('rear', np.linspace(188, 211, 7))):
        loft('body', 'paint', [[P(sx*section(d)[0][0]*.98, 13.5, d), P(sx*section(d)[0][0], max(section(d)[0][1], 13.6)+.2, d)] for d in ds_], lambda c: P(sx, 0, 0))
    box('body', 'trim_black', *sorted([sx*27, sx*31]), 7.0, 10.4, 52, 137)
box('body', 'trim_black', -36.5, 36.5, 13.5, 21, 6.5, 7.5)
box('body', 'trim_black', -36.5, 36.5, 14, 22, 205.5, 206.5)

# ================= engine bay: 327 cu in Turbo-Fire V8, 4-barrel =================
def prism(g, mat, pts, d0, d1):
    """Extrudes an (x, h) cross-section from d0 to d1, with end caps."""
    c = np.mean(np.array(pts, float), axis=0)
    for (x0, h0), (x1, h1) in zip(pts, pts[1:] + pts[:1]):
        face(g, mat, [P(x0, h0, d0), P(x1, h1, d0), P(x1, h1, d1), P(x0, h0, d1)], P((x0+x1)/2-c[0], (h0+h1)/2-c[1], 0))
    for d, o in ((d0, -1), (d1, 1)):
        for (x0, h0), (x1, h1) in zip(pts, pts[1:] + pts[:1]):
            face(g, mat, [P(c[0], c[1], d), P(x0, h0, d), P(x1, h1, d)], P(0, 0, o))
def disc(g, mat, profile, centre, axis=(0, 1, 0), n=20):
    lathe(g, mat, profile, centre, axis, n, 1)
    a = P(*axis); c = P(*centre)
    u = np.cross(a, (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(a, u)
    for (r, o), end in ((profile[0], -1), (profile[-1], 1)):
        if r > .05:
            ring = [c + a*o + r*(u*math.cos(k*2*math.pi/n) + v*math.sin(k*2*math.pi/n)) for k in range(n+1)]
            for p, q in zip(ring, ring[1:]): face(g, mat, [c + a*o, p, q], a*end)

# block, oil pan, timing cover
box('engine', 'engine_orange', -7, 7, 15, 23.5, 30, 50)
box('engine', 'bay_black', -5.5, 5.5, 11.5, 15, 31, 48)
box('engine', 'engine_orange', -5, 5, 15, 24, 27.6, 30)
s2 = math.sqrt(.5)
for sx in (-1, 1):
    cx, ch = sx*8.3, 25.0
    pt = lambda s, o: (cx + sx*(s*s2 + o*s2), ch - s*s2 + o*s2)
    prism('engine', 'engine_orange', [pt(-3.6, -3.6), pt(-3.6, 0), pt(3.6, 0), pt(3.6, -3.6)], 30.5, 49.5)
    prism('engine', 'engine_orange', [pt(-3.0, 0), pt(-2.4, 2.4), pt(2.4, 2.4), pt(3.0, 0)], 31.5, 48.5)
    for d in (35, 45):   # valve cover bolts
        x, h = pt(0, 2.4); box('engine', 'polished_metal', x-.5, x+.5, h-.2, h+.6, d-.5, d+.5)
    # exhaust manifold and down pipe
    bar('engine', 'manifold', [P(sx*12.6, 19.2, d) for d in (33, 40, 47)], 1.3, 6)
    bar('engine', 'manifold', [P(sx*12.6, 19.2, 47), P(sx*11, 14, 52), P(sx*9, 12, 58)], 1.0, 6)
    # spark plug wires from distributor to each plug
    for k, d in enumerate((34, 38, 42, 46)):
        bar('electrical', 'wire_black' if k % 2 else 'wire_red',
            [P(sx*1.2, 29.6, 49.5), P(sx*(5+k*.5), 30.0, 50-k*.8), P(sx*13.2, 24.6, d+2), P(sx*12.4, 21.2, d)], .28)
box('engine', 'engine_orange', -5, 5, 23.5, 26, 33, 47)                      # intake manifold
box('engine', 'polished_metal', -2.8, 2.8, 26, 28.4, 36.5, 43.5)             # four-barrel carburettor
disc('engine', 'bay_black', [(2.5, 0), (7.6, .2), (7.8, 1.9), (7.0, 2.8), (1.2, 3.1)], (0, 28.3, 40))
disc('engine', 'chrome', [(1.0, 0), (.9, .5), (.2, .9)], (0, 31.4, 40), n=8)
box('engine', 'bay_black', -13, -6.5, 29.0, 31.0, 38, 42)                    # air cleaner snorkel
disc('electrical', 'bay_black', [(2.0, 0), (2.0, 3.2), (2.4, 3.4), (2.2, 6.2), (.4, 6.6)], (0, 23.5, 49.5), n=10)
disc('electrical', 'polished_metal', [(1.3, 0), (1.3, 4.0), (.6, 4.6)], (5.5, 24.5, 51.5), n=10)   # coil

# belts, pulleys, fan, water pump, alternator
box('engine_accessories', 'engine_orange', -4, 4, 19, 26, 25.6, 27.6)
pulleys = (((0, 16.5, 25), 3.4), ((0, 23, 24.6), 2.9), ((-11.5, 25.5, 25.4), 2.2))
for (c, r) in pulleys:
    disc('engine_accessories', 'bay_black', [(r, -.7), (r, -.3), (r-.5, 0), (r, .3), (r, .7)], c, (0, 0, 1), 16)
    disc('engine_accessories', 'polished_metal', [(.8, -1.2), (.8, 0)], c, (0, 0, 1), 8)
bar('engine_accessories', 'rubber', [P(x, h, 24.8) for x, h in ((-1.8, 13.8), (2.9, 14.7), (3.3, 17.5), (2.8, 23.6), (1.2, 25.6),
    (-2, 25.4), (-10.6, 27.6), (-13.3, 26.4), (-13.4, 24.4), (-3.2, 15))], .42, 4, closed=True)
disc('engine_accessories', 'polished_metal', [(3.0, 0), (3.2, 1), (3.2, 4.5), (2.0, 5.2)], (-11.5, 25.5, 26.5), (0, 0, 1), 14)
box('engine_accessories', 'bay_black', -11, -6.5, 20, 23.5, 28, 30)
for k in range(5):     # pitched fan blades
    t = k*2*math.pi/5 + .3
    rad, tan = P(math.cos(t), math.sin(t), 0), P(-math.sin(t), math.cos(t), 0)
    c0 = P(0, 22.2, 22.4)
    face('cooling', 'fan', [c0+rad*1.5-tan*.9, c0+rad*7.6-tan*2.0+P(0,0,-.8), c0+rad*7.6+tan*2.0+P(0,0,.8), c0+rad*1.5+tan*.9], P(0, 0, 1))
disc('cooling', 'fan', [(1.6, -.6), (1.6, .9)], (0, 22.2, 22.4), (0, 0, 1), 10)

# radiator, support, hoses
box('cooling', 'radiator', -15, 15, 14.5, 28.6, 15.2, 17.2)
for h in np.arange(15.8, 28.0, 1.5):
    box('cooling', 'bay_black', -14.6, 14.6, h, h+.35, 17.2, 17.5)
box('cooling', 'bay_black', -15.6, 15.6, 28.6, 30.8, 14.6, 18.0)
box('cooling', 'bay_black', -15.6, 15.6, 12.8, 14.5, 14.6, 18.0)
for sx in (-1, 1):
    box('cooling', 'bay_black', *sorted([sx*15.6, sx*19.5]), 13, 31, 13.4, 15.4)
    box('cooling', 'bay_black', *sorted([sx*19.5, sx*30]), 28.6, 30.4, 12.5, 16.5)
disc('cooling', 'chrome', [(1.5, 0), (1.6, .7), (.5, 1.0)], (6.5, 30.8, 16.2), n=12)
bar('cooling', 'rubber', [P(-9, 29.4, 17.8), P(-9, 30.2, 21), P(-5, 29, 27), P(-2.5, 26, 31)], 1.25, 8)
bar('cooling', 'rubber', [P(10, 15.8, 17.6), P(10, 16.5, 21), P(6, 19, 25), P(3, 20, 27.5)], 1.25, 8)
for x, x2 in ((4.5, 14), (6.5, 17)):                                          # heater hoses
    bar('cooling', 'rubber', [P(x, 25, 30), P(x+3, 29.6, 42), P(x2, 29, 55), P(x2, 27, 58)], .75, 6)

# battery (passenger side), washer bottle, firewall equipment
box('electrical', 'bay_black', 12.5, 20.8, 19.2, 20, 17.5, 28.5)
box('electrical', 'battery', 13, 20.5, 20, 27.6, 18, 28)
box('electrical', 'bay_black', 13, 20.5, 27.6, 28.4, 18, 28)
for x, m in ((14.6, 'wire_red'), (18.8, 'wire_black')):
    disc('electrical', 'polished_metal', [(.7, 0), (.6, 1.1)], (x, 28.4, 20), n=8)
    bar('electrical', m, [P(x, 29.6, 20), P(x-1.5, 30.0, 26), P(10, 27, 31), P(8, 18, 34)], .5, 5)
box('engine_accessories', 'washer_bottle', -20.5, -15, 21, 28.6, 18, 25)
disc('engine_accessories', 'bay_black', [(1.2, 0), (1.2, .9)], (-17.7, 28.6, 21.5), n=10)
bar('electrical', 'wire_black', [P(-19, 29, 30), P(-20, 30, 45), P(-18, 30.5, 61.5)], .4, 5)
bar('electrical', 'wire_red', [P(5.5, 29, 51.5), P(12, 30.5, 55), P(19, 30, 61.5)], .28)
disc('engine_accessories', 'bay_black', [(4.6, -2.2), (5.0, -1.2), (5.0, 1.6), (3.6, 2.4)], (-15.5, 28.2, 59.5), (0, 0, 1), 18)
box('engine_accessories', 'polished_metal', -17.3, -13.7, 27.2, 30.2, 51.8, 57.2)
box('engine_accessories', 'bay_black', -17.6, -13.4, 30.2, 31.0, 52.4, 56.6)
box('engine_accessories', 'bay_black', 9.5, 20, 21, 31.5, 57.5, 62.3)        # heater blower case
box('engine_accessories', 'bay_black', -8, -2.5, 29.5, 33, 59.5, 62.3)       # wiper motor
box('engine_accessories', 'bay_black', -32, 32, 32.6, 33.8, 60.5, 62.3)      # cowl seal lip

# inner fender aprons close off the wheel wells
for sx in (-1, 1):
    ds = np.linspace(14, 62.3, 17)
    loft('inner_fenders', 'bay_black', [[P(sx*21.6, 13, d), P(sx*21.6, top(d)-3.4, d), P(sx*23, top(d)-2.4, d),
         P(sx*half(d)*.76, top(d)-2.0, d), P(sx*half(d)*.90, top(d)-.6, d)] for d in ds], lambda c: P(-sx, 1, 0))
    for d in (26, 46):
        box('inner_fenders', 'polished_metal', *sorted([sx*21.0, sx*21.6]), 27, 28, d, d+1)

# ================= switchable lamps (hidden inside the housings until state "on") =================
for sx in (-1, 1):
    for x in (25.8, 33.4):
        c = (sx*x, 25.8, face_d(x)+.5+lean(25.8))
        lathe('lights_on', 'lamp_lit', [(3.0, .55), (2.1, .15), (.01, -.05)], c, (0, 0, 1), 18, -1)
    for a, b in ((11.5, 19), (27.5, 35.5)):
        loft('tail_lights_on', 'tail_lit', [[P(sx*x, 26.2, rear_d(x)-.5), P(sx*x, 29.8, rear_d(x)-.5)] for x in fx(4, a+.3, b-.3)], lambda c: P(0, 0, 1))

# ================= mirrors =================
for s, sx in (('l', -1), ('r', 1)):
    m = f'mirror_{s}'
    bar(m, 'chrome', [P(sx*36.3, 36, 70), P(sx*39.3, 38.4, 69)], .5)
    lathe(m, 'chrome', [(0.01, -1.6), (1.7, -1.0), (2.2, .4), (2.0, .6)], (sx*39.6, 39.2, 69), (0, 0, 1), 12, -1)
    lathe(m, 'polished_metal', [(2.0, .55), (0.01, .55)], (sx*39.6, 39.2, 69), (0, 0, 1), 12, 1)

# ================= wheels =================
for n, sx, a, tr in (('fl', -1, FRONT_AXLE, TRACK_F), ('fr', 1, FRONT_AXLE, TRACK_F),
                     ('rl', -1, REAR_AXLE, TRACK_R), ('rr', 1, REAR_AXLE, TRACK_R)):
    g = 'wheel_'+n; c = (sx*tr/2, AXLE_H, a); ax = (sx, 0, 0); o = -1 if sx < 0 else 1
    lathe(g, 'rubber', [(7.6, -3.2), (10, -4), (12.6, -3.9), (13.75, -2.6), (13.75, 2.6), (12.6, 3.9), (10, 4), (7.6, 3.2)], c, ax, 28, -1)
    lathe(g, 'wheel', [(7.6, 3.2), (7.2, 1.6), (6.2, 2.0)], c, ax, 28, -1)
    lathe(g, 'chrome', [(6.2, 2.0), (6.6, 3.5), (5.4, 3.9), (3.0, 3.4), (2.4, 4.7), (0.01, 5.0)], c, ax, 28, -1)
    lathe(g, 'trim_black', [(7.6, -3.2), (0.01, -3.0)], c, ax, 20, 1)
    for k in range(5):   # slots make rotation visible
        t = k*2*math.pi/5
        h, d = AXLE_H + 4.4*math.sin(t), a + 4.4*math.cos(t)
        box(g, 'trim_black', *sorted([c[0]+sx*3.4, c[0]+sx*3.95]), h-.65, h+.65, d-.65, d+.65)

# ================= interior =================
box('floor', 'carpet', -34, 34, 12.5, 13.5, 64, 150)
box('floor', 'carpet', -22, 22, 13.5, 14.5, 137, 150)
box('floor', 'carpet', -3.5, 3.5, 13.5, 16.5, 66, 140)
def bench(g, d0, seat_top, back_top, rake, w):
    n = 22
    for i in range(n):   # pleated vinyl: alternate ridge/groove strips
        x0, x1 = -w + 2*w*i/n, -w + 2*w*(i+1)/n
        xm = (x0+x1)/2
        for x_a, x_b, bump_a, bump_b in ((x0, xm, 0, .7), (xm, x1, .7, 0)):
            seat = lambda x, b: [P(x, 14, d0), P(x, seat_top-2+b*.4, d0), P(x, seat_top+b, d0+3), P(x, seat_top-1.5+b, d0+17)]
            back = lambda x, b: [P(x, seat_top-1.5, d0+17-b), P(x, seat_top+7, d0+19+rake*.4-b), P(x, back_top-1+b*.3, d0+19+rake-b), P(x, back_top, d0+22+rake)]
            loft(g, 'upholstery', [seat(x_a, bump_a), seat(x_b, bump_b)], lambda c: P(0, 1, -.3))
            loft(g, 'upholstery', [back(x_a, bump_a), back(x_b, bump_b)], lambda c: P(0, .4, -1))
    side = [(d0, 14), (d0, seat_top-2), (d0+3, seat_top), (d0+17, seat_top-1.5), (d0+19+rake*.4, seat_top+7),
            (d0+19+rake, back_top-1), (d0+22+rake, back_top), (d0+25+rake, back_top-2), (d0+22, 14)]
    for sx in (-1, 1):
        for p, q in zip(side, side[1:]):
            face(g, 'upholstery', [P(sx*w, 14, d0+14), P(sx*w, p[1], p[0]), P(sx*w, q[1], q[0])], P(sx, 0, 0))
    loft(g, 'upholstery', [[P(x, h, d) for d, h in side[-4:]] for x in (-w, w)], lambda c: P(0, .5, 1))
bench('front_bench', 92, 23.5, 39.5, 6, 32)
bench('rear_bench', 123, 23.5, 38.2, 9, 31)
# dashboard: padded top, fascia, controls
prof = [(64, 35.6), (72, 36.2), (76, 35), (75, 33.5), (73, 32.5), (74, 27), (70, 25)]
loft('dashboard', 'dashboard', [[P(x, h, d) for d, h in prof] for x in fx(9, -34, 34)], lambda c: P(0, 1, 1))
bar('dashboard', 'chrome', [P(x, 32.4, 73.4) for x in (-34, 34)], .4)
bar('dashboard', 'chrome', [P(x, 27.2, 74.2) for x in (-34, 34)], .3)
box('dashboard', 'polished_metal', -5, 7, 28, 31.5, 73, 74.2)          # radio face
for x in (-7, 9, 12, -30, -33):
    lathe('dashboard', 'chrome', [(.9, 0), (.8, 1.4), (.01, 1.5)], (x, 29.3, 73.6), (0, 0, 1), 8, -1)
bar('dashboard', 'chrome', [P(8, 30.5, 73.8), P(30, 30.5, 73.8)], .25)  # glovebox strip
box('instrument_cluster', 'trim_black', -28, -8, 28, 33, 73, 74.4)
for x, r in ((-22.5, 2.3), (-17, 2.3), (-11.5, 2.3), (-26.3, 1.2)):
    lathe('instrument_cluster', 'chrome', [(r, 0), (r, .5), (r*.8, .5)], (x, 30.5, 74.2), (0, 0, 1), 12, -1)
    lathe('instrument_cluster', 'gauge', [(r*.8, .45), (.01, .45)], (x, 30.5, 74.2), (0, 0, 1), 12, 1)
    bar('instrument_cluster', 'taillight', [P(x, 30.5, 74.85), P(x+r*.45, 30.5+r*.45, 74.85)], .1)
axis = P(0, .42, .91); axis /= np.linalg.norm(axis)
wc = P(-17, 34, 82); up = np.cross(axis, P(1, 0, 0)); up /= np.linalg.norm(up)
ring = [wc + 8.2*(P(1, 0, 0)*math.cos(t) + up*math.sin(t)) for t in np.linspace(0, 2*math.pi, 29)[:-1]]
bar('steering_wheel', 'trim_black', ring, .55, 6, closed=True)
for t in (math.radians(8), math.radians(172)):
    bar('steering_wheel', 'chrome', [wc, wc + 8*(P(1, 0, 0)*math.cos(t) + up*math.sin(t)*(1 if up[1] > 0 else -1))], .6)
lathe('steering_wheel', 'chrome', [(2.2, -.5), (2.0, .7), (.01, .9)], wc, axis, 12, -1)
bar('steering_wheel', 'polished_metal', [wc, P(-17, 30, 73.5)], 1.0, 6)
for x in (-22, -17, -12):
    box('floor', 'trim_black', x-1.5, x+1.5, 16, 19, 68, 69.5)          # pedals
box('headliner', 'chrome', -5, 5, 47.5, 50, 85.5, 86.3)                # mirror

# ================= materials / textures =================
def png(arr):
    b = io.BytesIO(); Image.fromarray(arr.astype(np.uint8), 'RGBA').save(b, 'PNG'); return b.getvalue()
def envmap(stops, side=0.0):
    """64x64 baked reflection: V = surface normal elevation, U = azimuth."""
    v = np.linspace(0, 1, 64)
    col = np.stack([np.interp(v, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], 1)
    img = np.repeat(col[:, None, :], 64, 1) + side*np.cos(np.linspace(0, 4*np.pi, 64))[None, :, None]
    return np.dstack([np.clip(img, 0, 255), np.full((64, 64), 255)])
def paintmap(n=128):
    """Neutral black (R=G=B). V = surface elevation; U = position across the car, so that
    upward panels carry two soft lengthwise highlight streaks."""
    v = np.linspace(0, 1, n)[:, None]; u = np.linspace(0, 1, n)[None, :]
    base = np.interp(v, [0, .22, .40, .55, .75, 1], [15, 13, 10, 9, 6, 4])
    g = lambda x, m, s: np.exp(-((x-m)/s)**2)
    top_w = np.clip((.36-v)/.18, 0, 1)
    img = base + top_w*(46*g(u, .30, .035) + 46*g(u, .70, .035) + 10*g(u, .50, .12))
    img = img + 50*g(v, .31, .022) + 62*g(v, .47, .026)     # shoulder and horizon reflections
    img = np.repeat(np.clip(img, 0, 255)[:, :, None], 3, 2)
    return np.dstack([img, np.full((n, n), 255)])
def flat(rgb, a=255, noise=0, seed=1):
    img = np.zeros((16, 16, 4)); img[..., :3] = rgb; img[..., 3] = a
    img[..., :3] += np.random.default_rng(seed).integers(-noise, noise+1, (16, 16, 1)) if noise else 0
    return np.clip(img, 0, 255)
# v=0 is straight up, v=0.5 horizontal, v=1 straight down
TEX = {
 'paint': paintmap(),
 'chrome': envmap([(0,(238,244,252)),(.3,(205,214,228)),(.45,(255,255,255)),(.56,(225,226,228)),(.66,(96,94,92)),(.8,(170,165,158)),(1,(110,106,100))], 14),
 'polished_metal': envmap([(0,(190,192,196)),(.5,(165,166,170)),(.6,(105,105,108)),(1,(80,80,82))], 10),
 'trim_chrome': envmap([(0,(250,250,250)),(.45,(255,255,255)),(.6,(205,205,205)),(1,(160,160,160))]),
 'lamp_lit': flat((255,250,226)), 'tail_lit': flat((255,36,28)), 'engine_orange': flat((214,84,24), noise=8),
 'bay_black': flat((30,30,31), noise=3), 'manifold': flat((66,56,50), noise=8), 'radiator': flat((52,54,56), noise=6),
 'fan': flat((44,44,46), noise=3), 'battery': flat((24,26,30), noise=3), 'washer_bottle': flat((205,208,196), 200),
 'wire_red': flat((150,24,20), noise=4), 'wire_black': flat((18,18,19)),
 'rubber': flat((24,24,25), noise=4), 'wheel': flat((42,43,47), noise=3),
 'glass': flat((125,165,185), 70), 'upholstery': flat((58,54,58), noise=5), 'dashboard': flat((46,44,49), noise=2),
 'headlight': flat((196,204,208), noise=14), 'taillight': flat((150,10,12), noise=10), 'reverse_lens': flat((205,208,205), noise=8),
 'amber': flat((218,128,22), noise=8), 'trim_black': flat((13,13,14), noise=2), 'carpet': flat((22,21,22), noise=7),
 'headliner': flat((62,60,62), noise=3), 'gauge': flat((196,200,190), noise=6), 'plate': flat((18,28,70), noise=4),
}
ENV = {'paint', 'chrome', 'trim_chrome', 'polished_metal'}
MATERIALS = {k: {'type': 'opaque', 'doubleSided': True, 'roughness': .7, 'metallic': 0.0} for k in TEX}
MATERIALS['paint'].update(roughness=.18, metallic=.35)
MATERIALS['chrome'].update(roughness=.08, metallic=1.0)
MATERIALS['polished_metal'].update(roughness=.3, metallic=.9)
MATERIALS['glass'] = {'type': 'translucent', 'doubleSided': False, 'roughness': .05, 'metallic': 0.0}
MATERIALS['trim_chrome'].update(roughness=.08, metallic=1.0)
MATERIALS['lamp_lit'] = {'type': 'emissive', 'doubleSided': True}
MATERIALS['tail_lit'] = {'type': 'emissive', 'doubleSided': True}

# ================= write bbmodel =================
names = list(TEX)
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL, 'veh001/'+s))
def conv(p): return [round(float(p[0])*U, 4), round(float(p[1])*U, 4), round(float(p[2]-HALF_LEN)*U, 4)]
def normal(f):
    n = np.cross(f[1]-f[0], f[2]-f[0]); return n/np.linalg.norm(n)

elements, nodes = [], {}
for gname, g in GROUPS.items():
    kids = []
    for mat, faces in g['mats'].items():
        verts, idx, fidx = [], {}, []
        for f in faces:
            ids = []
            for p in f:
                k = tuple(np.round(p, 3))
                if k not in idx: idx[k] = len(verts); verts.append(p)
                ids.append(idx[k])
            fidx.append(ids)
        ns = [normal(f) for f in faces]
        area = [sum(np.cross(f[i]-f[0], f[i+1]-f[0]) for i in range(1, len(f)-1)) for f in faces]
        touching = {}
        for fi, ids in enumerate(fidx):
            for i in ids: touching.setdefault(i, []).append(fi)
        mesh_faces = {}
        for fi, ids in enumerate(fidx):
            uv = {}
            for i in ids:
                if mat in ENV:
                    n = sum(area[j] for j in touching[i] if np.dot(ns[j], ns[fi]) > .55)
                    n = n/np.linalg.norm(n)
                    v = math.acos(max(-1, min(1, n[1])))/math.pi
                    u = .5 + .45*n[2]*.9 + .04*n[0]
                    size = TEX[mat].shape[0]
                    if mat == 'paint': u = min(.995, max(.005, (float(verts[i][0])+42)/84))
                    uv[f'v{i}'] = [round(u*size, 2), round(v*(size-1)+.5, 2)]
                else:
                    p = verts[i]
                    uv[f'v{i}'] = [round(float(p[0]+p[2]*.37) % 15, 2)+.5, round(float(p[1]+p[2]*.21) % 15, 2)+.5]
            mesh_faces[f'f{fi}'] = {'vertices': [f'v{i}' for i in ids], 'uv': uv, 'texture': names.index(mat)}
        e = {'name': f'{gname}__{mat}', 'type': 'mesh', 'uuid': uid(gname+mat), 'origin': [0, 0, 0], 'rotation': [0, 0, 0],
             'visibility': True, 'export': True, 'vertices': {f'v{i}': conv(p) for i, p in enumerate(verts)}, 'faces': mesh_faces}
        elements.append(e); kids.append(e['uuid'])
    nodes[gname] = {'name': gname, 'uuid': uid(gname), 'origin': conv(g['pivot']), 'rotation': [0, 0, 0],
                    'visibility': True, 'export': True, 'isOpen': False, 'children': kids}
roots = []
for gname, g in GROUPS.items():
    (nodes[g['parent']]['children'] if g['parent'] else roots).append(nodes[gname])

textures = []
for i, n in enumerate(names):
    data = png(TEX[n]); open(f'{OUT}/textures/{n}.png', 'wb').write(data)
    size = TEX[n].shape[0]
    textures.append({'name': n, 'id': str(i), 'uuid': uid('tex'+n), 'width': size, 'height': size, 'uv_width': size, 'uv_height': size,
                     'source': 'data:image/png;base64,' + base64.b64encode(data).decode()})
model = {'meta': {'format_version': '4.10', 'model_format': 'free', 'box_uv': False}, 'name': 'VEH-001 1967 Chevrolet Impala',
         'resolution': {'width': 16, 'height': 16}, 'elements': elements, 'outliner': roots, 'textures': textures}
json.dump(model, open(f'{OUT}/default.bbmodel', 'w'), separators=(',', ':'))

def spin(): return {'rotation': [[0, 0, 0, 0], [1, -360, 0, 0]]}
comps = {'hood': {'states': {'open': {'rotation': [42, 0, 0]}}}, 'trunk': {'states': {'open': {'rotation': [-55, 0, 0]}}},
         'steering_wheel': {'states': {}}}
del comps['steering_wheel']
comps['lights_on'] = {'states': {'on': {'position': [0, 0, round(-1.8*U, 3)]}}}
comps['tail_lights_on'] = {'states': {'on': {'position': [0, 0, round(1.5*U, 3)]}}}
for s, a in (('l', -62), ('r', 62)):
    for fr in 'fr': comps[f'door_{fr}{s}'] = {'states': {'open': {'rotation': [0, a, 0]}}}
asset = {'name': '1967 Chevrolet Impala', 'description': '1967 Impala 4-door hardtop (Sport Sedan), black. Status: in progress.',
         'category': 'vehicles', 'model': 'default.bbmodel', 'scale': 1.0, 'units_per_block': 16, 'materials': MATERIALS,
         'components': comps,
         'animations': {'wheels_roll': {'length': 1, 'loop': True, 'tracks': {f'wheel_{w}': spin() for w in ('fl','fr','rl','rr')}},
             'doors_open': {'length': 1.2, 'loop': False, 'interpolation': 'smooth', 'tracks': {f'door_{fr}{s}': {'rotation': [[0,0,0,0],[1.2,0,a,0]]} for s, a in (('l',-62),('r',62)) for fr in 'fr'}}},
         'attachments': {'vehicle_driver': {'component': 'body', 'position': [round(-17*U,2), round(24*U,2), round((100-HALF_LEN)*U,2)]},
                         'vehicle_passenger': {'component': 'body', 'position': [round(17*U,2), round(24*U,2), round((100-HALF_LEN)*U,2)]}}}
json.dump(asset, open(f'{OUT}/asset.json', 'w'), indent=2)
allv = np.array([v for e in elements for v in e['vertices'].values()])
print('faces', sum(len(e['faces']) for e in elements), 'meshes', len(elements))
for gn, gg in GROUPS.items():
    pts = [p for fs in gg['mats'].values() for f in fs for p in f]
    if gn in ('body','mirror_l','front_bumper','rear_bumper','roof','wheel_fl'):
        q = np.array(pts); print(gn, q.min(0).round(2), q.max(0).round(2))
q = np.array([p for gn, g in GROUPS.items() if not gn.startswith('mirror') for fs in g['mats'].values() for f in fs for p in f])
print('no-mirror inches min', q.min(0).round(2), 'max', q.max(0).round(2))
print('units', allv.min(0), allv.max(0))
