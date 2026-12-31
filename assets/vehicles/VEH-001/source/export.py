"""default.bbmodel -> exports/VEH-001.obj+.mtl (flat groups) and VEH-001.glb (hierarchy + pivots). Metres."""
import base64, io, json, struct
import numpy as np
import render as R
M, A, ROOT = R.M, R.A, R.ROOT
k = 1/16.0
names = R.NAMES; sizes = [t.shape[1] for t in R.TEXS]
def parts(g, parent=None):
    meshes = [R.ELS[c] for c in g['children'] if not isinstance(c, dict)]
    yield g, parent, meshes
    for c in g['children']:
        if isinstance(c, dict): yield from parts(c, g)
ALL = [p for g in M['outliner'] for p in parts(g)]
def tris(e):
    V = e['vertices']
    for f in e['faces'].values():
        v = f['vertices']
        for i in range(1, len(v)-1):
            yield [(np.array(V[n])*k, np.array(f['uv'][n])/sizes[f['texture']]) for n in (v[0], v[i], v[i+1])], f['texture']

with open(f'{ROOT}/exports/VEH-001.mtl', 'w') as m:
    for n in names:
        m.write(f'newmtl {n}\nKd 1 1 1\nmap_Kd ../textures/{n}.png\nd {0.3 if n == "glass" else 1}\n\n')
with open(f'{ROOT}/exports/VEH-001.obj', 'w') as o:
    o.write('mtllib VEH-001.mtl\n'); i = 1
    for g, _, meshes in ALL:
        if not meshes: continue
        o.write(f'o {g["name"]}\n')
        for e in meshes:
            for t, ti in tris(e):
                o.write(f'usemtl {names[ti]}\n')
                for p, uv in t: o.write('v %.5f %.5f %.5f\nvt %.5f %.5f\n' % (*p, uv[0], 1-uv[1]))
                o.write(f'f {i}/{i} {i+1}/{i+1} {i+2}/{i+2}\n'); i += 3

blob = bytearray(); views, accs = [], []
def view(data):
    while len(blob) % 4: blob.append(0)
    views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)}); blob.extend(data); return len(views)-1
def acc(a, kind):
    a = np.asarray(a, '<f4'); d = {'bufferView': view(a.tobytes()), 'componentType': 5126, 'count': len(a), 'type': kind}
    if kind == 'VEC3': d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    accs.append(d); return len(accs)-1
images = [{'bufferView': view(base64.b64decode(t['source'].split(',')[1])), 'mimeType': 'image/png'} for t in M['textures']]
mats = []
for i, n in enumerate(names):
    a = A['materials'][n]
    d = {'name': n, 'doubleSided': a.get('doubleSided', True),
         'pbrMetallicRoughness': {'baseColorTexture': {'index': i}, 'metallicFactor': a.get('metallic', 0), 'roughnessFactor': a.get('roughness', .7)}}
    if a['type'] == 'translucent': d['alphaMode'] = 'BLEND'
    mats.append(d)
index = {g['name']: i for i, (g, _, _) in enumerate(ALL)}
nodes, meshes_out = [], []
for g, parent, meshes in ALL:
    o = np.array(g['origin'])*k
    po = np.array(parent['origin'])*k if parent else np.zeros(3)
    node = {'name': g['name'], 'translation': (o-po).tolist()}
    prims = []
    for e in meshes:
        pos, nrm, uvs = [], [], []
        for t, ti in tris(e):
            n = np.cross(t[1][0]-t[0][0], t[2][0]-t[0][0]); n /= np.linalg.norm(n)
            for p, uv in t: pos.append(p-o); nrm.append(n); uvs.append(uv)
        prims.append({'attributes': {'POSITION': acc(pos, 'VEC3'), 'NORMAL': acc(nrm, 'VEC3'), 'TEXCOORD_0': acc(uvs, 'VEC2')}, 'material': ti})
    if prims: node['mesh'] = len(meshes_out); meshes_out.append({'name': g['name'], 'primitives': prims})
    kids = [index[c['name']] for c in g['children'] if isinstance(c, dict)]
    if kids: node['children'] = kids
    nodes.append(node)
gl = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [index[g['name']] for g in M['outliner']]}], 'nodes': nodes,
      'meshes': meshes_out, 'materials': mats, 'textures': [{'source': i, 'sampler': 0} for i in range(len(names))], 'images': images,
      'samplers': [{'magFilter': 9728, 'minFilter': 9728}], 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
j = json.dumps(gl).encode(); j += b' '*(-len(j) % 4); blob.extend(b'\0'*(-len(blob) % 4))
with open(f'{ROOT}/exports/VEH-001.glb', 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
