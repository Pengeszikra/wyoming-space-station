#!/usr/bin/env python3
"""Turn a .3draft model into a .glb for Bloodshot: one node per material, smooth normals up to a crease angle.
usage: to-glb.py MODEL.3draft OUT.glb [crease degrees] [parts]   parts: a node per object and material, named object/material (~clear: one sees through it), and what glows glows"""
import json, math, struct, sys
from collections import defaultdict
src, out = sys.argv[1:3]
apart = 'parts' in sys.argv[3:]
crease = math.cos(math.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 38))
d = json.load(open(src))
pal = {m['name']: m for m in d['palette']}
lin = lambda h: [((c/255+.055)/1.055)**2.4 if c > 10 else c/255/12.92 for c in (int(h[i:i+2], 16) for i in (1, 3, 5))]
sub = lambda a, b: (a[0]-b[0], a[1]-b[1], a[2]-b[2])
dot = lambda a, b: a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def unit(a):
    l = math.sqrt(dot(a, a)); return (a[0]/l, a[1]/l, a[2]/l) if l > 1e-12 else None
parts = defaultdict(lambda: ([], []))
for o in d['objects']:
    m = o.get('mesh')
    if not m: continue
    p = [tuple(m['pos'][i:i+3]) for i in range(0, len(m['pos']), 3)]
    fm = m['faceMats']; mats = []
    if len(fm) == len(m['faces']) and max(fm) < len(m['mats']): mats = fm
    else:
        for i in range(0, len(fm), 2): mats += [fm[i]]*fm[i+1]
    assert len(mats) == len(m['faces']), (o['name'], len(mats), len(m['faces']))
    area, near = [], defaultdict(list)
    for k, f in enumerate(m['faces']):
        n = [0, 0, 0]
        for a, b in zip(f, f[1:]+f[:1]):
            a, b = p[a], p[b]
            n[0] += (a[1]-b[1])*(a[2]+b[2]); n[1] += (a[2]-b[2])*(a[0]+b[0]); n[2] += (a[0]-b[0])*(a[1]+b[1])
        area.append((unit(n), n))
        for i in f: near[tuple(round(c, 5) for c in p[i])].append(k)
    for k, f in enumerate(m['faces']):
        nf = area[k][0]
        if not nf: continue
        P, N = parts[(o['name']+'/' if apart else '')+m['mats'][mats[k]]]
        ns = []
        for i in f:
            s = [0, 0, 0]
            for j in near[tuple(round(c, 5) for c in p[i])]:
                if area[j][0] and dot(area[j][0], nf) > crease:
                    for c in range(3): s[c] += area[j][1][c]
            ns.append(unit(s) or nf)
        for t in range(1, len(f)-1):
            tri = [p[f[0]], p[f[t]], p[f[t+1]]]
            a, b = sub(tri[1], tri[0]), sub(tri[2], tri[0])
            if not unit((a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])): continue
            P += tri; N += [ns[0], ns[t], ns[t+1]]
buf, views, acc, meshes, nodes, mats = bytearray(), [], [], [], [], []
for name, (P, N) in sorted(parts.items()):
    at = []
    for q, box in ((P, True), (N, False)):
        views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(q)*12, 'target': 34962})
        buf += b''.join(struct.pack('<3f', *v) for v in q)
        a = {'bufferView': len(views)-1, 'componentType': 5126, 'count': len(q), 'type': 'VEC3'}
        if box: a['min'] = [min(v[i] for v in q) for i in range(3)]; a['max'] = [max(v[i] for v in q) for i in range(3)]
        acc.append(a); at.append(len(acc)-1)
    views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(P)*4, 'target': 34963})
    buf += struct.pack(f'<{len(P)}I', *range(len(P)))
    acc.append({'bufferView': len(views)-1, 'componentType': 5125, 'count': len(P), 'type': 'SCALAR'})
    q = pal[name.split('/')[-1]]
    if apart and q.get('alpha', 1) < .9: name += '~clear'
    glow = q.get('emit', 0)*3 if apart else 0
    mats.append({'name': name, 'emissiveFactor': lin(q['color']) if glow else [0, 0, 0], 'extensions': {'KHR_materials_emissive_strength': {'emissiveStrength': glow or 1}}, 'pbrMetallicRoughness': {'baseColorFactor': lin(q['color'])+[1], 'metallicFactor': q.get('metal', 0), 'roughnessFactor': q.get('rough', .6)}})
    meshes.append({'name': name, 'primitives': [{'attributes': {'POSITION': at[0], 'NORMAL': at[1]}, 'indices': len(acc)-1, 'material': len(mats)-1}]})
    nodes.append({'name': name, 'mesh': len(meshes)-1})
js = json.dumps({'asset': {'version': '2.0'}, 'extensionsUsed': ['KHR_materials_emissive_strength'], 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': mats, 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}).encode()
js += b' '*(-len(js) % 4)
with open(out, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(buf)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
print(out, len(buf)//1024, 'KB', {k: len(v[0])//3 for k, v in sorted(parts.items())})
