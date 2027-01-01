"""Offline renderer for default.bbmodel. Reproduces the lab's component transforms and approximates
vanilla entity lighting. It is NOT Minecraft or Blockbench.  usage: render.py"""
import base64, io, json, math, os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
M = json.load(open(f'{ROOT}/default.bbmodel')); A = json.load(open(f'{ROOT}/asset.json'))
TEXS = [np.array(Image.open(io.BytesIO(base64.b64decode(t['source'].split(',')[1]))).convert('RGBA'), float) for t in M['textures']]
NAMES = [t['name'] for t in M['textures']]
ELS = {e['uuid']: e for e in M['elements']}

def rot(deg):
    x, y, z = np.radians(deg)
    X = np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]])
    Y = np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]])
    Z = np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]])
    return Z @ Y @ X

def faces(motion=None, hide=()):
    motion = motion or {}; out = []
    def walk(g, R, t):
        if g['name'] in hide: return
        if g['name'] in motion:
            r = rot(motion[g['name']]); o = np.array(g['origin'])
            t = R @ (o - r @ o) + t; R = R @ r
        for c in g['children']:
            if isinstance(c, dict): walk(c, R, t); continue
            e = ELS[c]; V = {k: R @ np.array(v) + t for k, v in e['vertices'].items()}
            for f in e['faces'].values():
                p = [V[k] for k in f['vertices']]; uv = [f['uv'][k] for k in f['vertices']]
                for i in range(1, len(p)-1):
                    out.append((np.array([p[0], p[i], p[i+1]]), np.array([uv[0], uv[i], uv[i+1]]), f['texture']))
    for g in M['outliner']: walk(g, np.eye(3), np.zeros(3))
    return out

L0 = np.array([.2, 1, -.7]); L0 /= np.linalg.norm(L0); L1 = np.array([-.2, 1, .7]); L1 /= np.linalg.norm(L1)

def render(az, el, W=1600, H=900, motion=None, hide=(), target=None, span=None, eye=None, fov=None, label=''):
    S = 2; w, h = W*S, H*S
    tris = faces(motion, hide)
    az_, el_ = math.radians(az), math.radians(el)
    # az 0 = looking at the front (camera at -Z); 90 = camera at -X (car's left side)
    toCam = np.array([-math.sin(az_)*math.cos(el_), math.sin(el_), -math.cos(az_)*math.cos(el_)])
    fwd = -toCam
    if eye is not None:
        fwd = np.array(target, float) - np.array(eye, float); fwd /= np.linalg.norm(fwd)
    up0 = np.array([0, 1, 0.]) if abs(fwd[1]) < .99 else np.array([1, 0, 0.])
    right = np.cross(fwd, up0); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    B = np.array([right, up, fwd])
    img = np.zeros((h, w, 3)); img[:] = np.linspace(178, 112, h)[:, None, None]
    z = np.full((h, w), np.inf)
    persp = eye is not None
    tgt = np.array(target if target is not None else (0, 12, 0), float)
    if persp: f = (w/2)/math.tan(math.radians(fov)/2)
    else:
        allp = np.concatenate([t[0] for t in tris]) @ B.T
        lo, hi = allp.min(0), allp.max(0)
        scale = span if span else min(w*.92/(hi[0]-lo[0]), h*.9/(hi[1]-lo[1]))
        cx, cy = (lo[0]+hi[0])/2, (lo[1]+hi[1])/2
    opaque, clear = [], []
    for t in tris: (clear if NAMES[t[2]] == 'glass' else opaque).append(t)
    clear.sort(key=lambda t: -np.dot(t[0].mean(0), fwd))
    for tri, uv, ti in opaque + clear:
        n = np.cross(tri[1]-tri[0], tri[2]-tri[0]); L = np.linalg.norm(n)
        if L < 1e-9: continue
        n /= L
        mat = A['materials'][NAMES[ti]]
        view = (np.array(eye)-tri.mean(0)) if persp else toCam
        if not mat.get('doubleSided', True) and np.dot(n, view) <= 0: continue
        if persp:
            c = (tri - np.array(eye)) @ B.T
            if (c[:, 2] < 1).any(): continue
            sx = w/2 + f*c[:,0]/c[:,2]; sy = h/2 - f*c[:,1]/c[:,2]; iz = 1/c[:,2]
        else:
            c = tri @ B.T
            sx = w/2 + (c[:,0]-cx)*scale; sy = h/2 - (c[:,1]-cy)*scale; iz = np.ones(3); 
        x0, x1 = max(int(sx.min()), 0), min(int(sx.max())+2, w); y0, y1 = max(int(sy.min()), 0), min(int(sy.max())+2, h)
        if x0 >= x1 or y0 >= y1: continue
        den = (sy[1]-sy[2])*(sx[0]-sx[2]) + (sx[2]-sx[1])*(sy[0]-sy[2])
        if abs(den) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5)
        a = ((sy[1]-sy[2])*(X-sx[2]) + (sx[2]-sx[1])*(Y-sy[2]))/den
        b = ((sy[2]-sy[0])*(X-sx[2]) + (sx[0]-sx[2])*(Y-sy[2]))/den
        g = 1-a-b
        inside = (a >= -1e-6) & (b >= -1e-6) & (g >= -1e-6)
        if not inside.any(): continue
        bary = np.stack([a, b, g], -1)
        if persp:
            q = bary*iz; depth = 1/q.sum(-1); bary = q*depth[..., None]
        else: depth = bary @ c[:, 2]
        hit = inside & (depth < z[y0:y1, x0:x1])
        if not hit.any(): continue
        tex = TEXS[ti]; th, tw = tex.shape[:2]
        st = bary[hit] @ uv
        col = tex[np.clip(st[:,1].astype(int), 0, th-1), np.clip(st[:,0].astype(int), 0, tw-1)]
        light = 1.0 if mat['type'] == 'emissive' else min(1, .4 + .6*(max(0, np.dot(n, L0)) + max(0, np.dot(n, L1))))
        rgb = col[:, :3]*light; al = col[:, 3:4]/255
        region = img[y0:y1, x0:x1]
        region[hit] = rgb*al + region[hit]*(1-al)
        if mat['type'] != 'translucent':
            zz = z[y0:y1, x0:x1]; zz[hit] = depth[hit]
    out = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    if label: ImageDraw.Draw(out).text((14, 10), label, fill=(20, 20, 20))
    return out

def states(*names):
    return {n: A['components'][n]['states']['open']['rotation'] for n in names}

if __name__ == '__main__':
    S = f'{ROOT}/screenshots'
    shots = {'front': (0, 3), 'rear': (180, 3), 'left': (90, 0), 'right': (-90, 0), 'front_left_34': (40, 14),
             'front_right_34': (-40, 14), 'rear_left_34': (140, 14), 'rear_right_34': (-140, 14), 'roof': (90, 90)}
    for n, (az, el) in shots.items():
        render(az, el, label=n).save(f'{S}/{n}.png')
    render(40, 24, motion=states('door_fl','door_rl','door_fr','door_rr','hood','trunk'), label='doors, hood, trunk open').save(f'{S}/open_components.png')
    render(90, 0, motion={f'wheel_{w}': [-36, 0, 0] for w in ('fl','fr','rl','rr')}, label='wheels rotated 36 deg').save(f'{S}/wheels_rotated.png')
    cut = ('roof','headliner','door_fl','door_rl','chrome_trim','window_glass')
    render(65, 52, hide=cut, label='interior cutaway (roof and left doors hidden)').save(f'{S}/interior.png')
    render(0, 0, eye=(-1.5, 18.2, 0.5), target=(-4, 13.5, -15), fov=90, label='dashboard from front bench').save(f'{S}/dashboard.png')
