#!/usr/bin/env python3
"""Bake a pie and four balls for Bloodshot: true relief from formulas, colours in the vertices, one node per finish.
usage: bake.py OUT.glb [detail, 1 = full]   needs numpy and scipy. One unit is the radius of the pie."""
import json, struct, sys
import numpy as np
from scipy.spatial import cKDTree
out = sys.argv[1]; detail = float(sys.argv[2]) if len(sys.argv) > 2 else 1
rng = np.random.default_rng(7)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
mix = lambda a, b, t: np.asarray(a)*(1-t[:, None])+np.asarray(b)*t[:, None]
TABLE = rng.random((64, 64, 64))
def value(p):
    i = np.floor(p).astype(int); f = p-i; f = f*f*f*(f*(f*6-15)+10); r = 0
    for c in range(8):
        d = [(c >> k) & 1 for k in range(3)]
        w = np.prod([f[:, k] if d[k] else 1-f[:, k] for k in range(3)], axis=0)
        r = r+w*TABLE[tuple(((i[:, k]+d[k]) % 64) for k in range(3))]
    return r
def fbm(p, scale, n=5, gain=.5):
    a = t = 0; k = 1
    for i in range(n): a = a+k*value(p*scale*2**i+i*17.3); t += k; k *= gain
    return a/t
def warp(p, scale, amount): return p+amount*np.stack([fbm(p+s, scale, 3)-.5 for s in (3.1, 41.7, 80.3)], 1)
def chunks(p, size, seed):
    """Pieces of fruit: how high (0 in the gaps), how deep in a gap, and a number per piece."""
    q = np.random.default_rng(seed); lo, hi = p.min(0)-size*2, p.max(0)+size*2
    n = np.ceil((hi-lo)/size).astype(int)
    g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3)
    c = lo+(g+.5+(q.random(g.shape)-.5)*.95)*size
    d, i = cKDTree(c).query(warp(p, 5/size/5, size*.35), k=2, workers=-1)
    edge = (d[:, 1]-d[:, 0])/size; own = q.random((len(c), 5))[i[:, 0]]
    lean = np.sum((p-c[i[:, 0]])*(own[:, :3]-.5), 1)/size
    up = sm(.02, .30, edge)*(.62+.38*own[:, 3])+lean*1.1*sm(.05, .3, edge)
    return up, 1-sm(.03, .17, edge), own[:, 4]
def dough(p, k=1.):
    """Lumps, and how toasted: pale cream to peach."""
    w = warp(p, 4*k, .12/k)
    lump = fbm(w, 12*k, 4, .5); fine = fbm(p, 48*k, 3)
    toast = np.clip(sm(.42, .66, fbm(w+9, 11*k, 5, .62))*.75+(.52-lump)*2.2, 0, 1)
    return (lump-.5)*1.5+(fine-.5)*.22, mix((.84, .50, .24), (.74, .19, .045), toast)*(.84+.32*fine[:, None])
def fruit(p, size, seed):
    up, gap, own = chunks(p, size, seed); fine = fbm(p, 6/size, 4)
    body = mix((.80, .46, .17), (.62, .20, .045), np.clip(own*.75+(fine-.5)*1.4, 0, 1))
    col = mix(body, (.30, .045, .010), gap)
    h = up+(fine-.5)*.22; level = .24+.10*(fbm(p, .8/size, 2)-.5)      # the syrup stands in the gaps, and stains what it touches
    near = 1-sm(.0, .34, h-level); col = mix(col, (.42, .085, .015), near*.85); wet = h < level
    col = np.where(wet[:, None], np.array([.26, .034, .006])*(.6+.9*fine[:, None]), col)
    return np.maximum(h, level+.10*np.clip(h-level, -.5, 0)), col, sm(-.012, .012, level-h)
nodes = []
def put(name, P, F, C, wet=None):
    """Weld, smooth and store. Every body is closed, or light would leak out of it; how wet a place is goes into U."""
    _, first, back = np.unique(np.round(P, 6), axis=0, return_index=True, return_inverse=True); back = back.ravel()
    P, C, F = P[first], C[first], back[F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, F[:, k], n)
    N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12
    nodes.append((name, P, N, C, F, None if wet is None else np.stack([.02+.96*wet[first], np.full(len(P), .5)], 1)))
def sheet(nu, nv):
    a = (np.arange(nu-1)[:, None]*nv+np.arange(nv-1)[None]).ravel()
    return np.concatenate([np.stack([a, a+nv, a+nv+1], 1), np.stack([a, a+nv+1, a+1], 1)])
def ball():
    n = int(260*detail); t = np.tan(np.linspace(-np.pi/4, np.pi/4, n)); u, v = [k.ravel() for k in np.meshgrid(t, t, indexing='ij')]; o = np.ones_like(u); P, F = [], []
    for k, q in enumerate([(o, u, v), (-o, v, u), (v, o, u), (u, -o, v), (u, v, o), (v, u, -o)]): P.append(np.stack(q, 1)); F.append(sheet(n, n)+k*n*n)
    P = np.concatenate(P); return P/np.linalg.norm(P, axis=1, keepdims=True), np.concatenate(F)
D, F = ball(); R = .42
h, c, g = fruit(D*R, .135, 3); put('ball.fruit', D*(R-.035+.072*h)[:, None], F, c, g)
h, c = dough(D*R+5, 1.5); put('ball.dough', D*(R+.030*h)[:, None], F, c)
a = np.arctan2(D[:, 2], D[:, 0]); s = np.abs(np.sin(a*13+(fbm(D, 3, 3)-.5)*1.2)); r = np.hypot(D[:, 0], D[:, 2])
h, c = dough(D*R+11, 1.7); fold = (s**.6)*sm(0, .5, r)
put('ball.folds', D*(R-.018+.026*fold+.020*h)[:, None], F, c*(.80+.25*fold[:, None]))
put('ball.copper', D*np.array([.36, R, .36]), F, np.ones_like(D))
# the tin: a profile turned round
prof = np.array([(0, 0), (.90, 0), (.925, .008), (.94, .03), (1.0, .36), (1.012, .385), (1.03, .392), (1.042, .38), (1.036, .366)][::-1]+[]); inner = np.array([(1.012, .385), (.985, .36), (.93, .04), (0, .03)])
def lathe(name, pr):
    fine = [pr[0]]
    for a, b in zip(pr, pr[1:]): fine += [a+(b-a)*t for t in np.linspace(0, 1, 9)[1:]]
    pr = np.array(fine); th = np.linspace(0, 2*np.pi, 361); th[-1] = 0
    P = np.stack([np.outer(np.cos(th), pr[:, 0]), np.tile(pr[:, 1], (361, 1)), np.outer(np.sin(th), pr[:, 0])], -1).reshape(-1, 3)
    put(name, P, sheet(361, len(pr)), np.ones_like(P))
lathe('tin', prof); lathe('tin.inside', inner)
dome = lambda x, z: .055*(1-x*x-z*z)
# the filling
n = int(760*detail); t = np.linspace(-.97, .97, n); x, z = [k.ravel() for k in np.meshgrid(t, t, indexing='ij')]
P = np.stack([x, 0*x, z], 1); h, c, g = fruit(P, .125, 5); P[:, 1] = .225+dome(x, z)+.115*h
F = sheet(n, n)[:, ::-1]; F = F[(np.hypot(x, z)[F] < .965).all(1)]
e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = np.sort(e, 1)@np.array([len(P), 1]); _, i, k = np.unique(key, return_index=True, return_counts=True); e = e[i[k == 1]]; m = len(P)
F = np.concatenate([F, F[:, ::-1]+m, np.stack([e[:, 1], e[:, 0], e[:, 0]+m], 1), np.stack([e[:, 1], e[:, 0]+m, e[:, 1]+m], 1)])
used, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); P = np.concatenate([P, P*[.93, 0, .93]+[0, .08, 0]])[used]; put('filling', P, F, np.concatenate([c, c])[used], np.concatenate([g, g])[used])
def tube(name, mid, side, up, wide, tall, power, seed, relief):
    """A strip of dough along a line: a rounded section, lumpy."""
    m, k = len(mid), int(110*detail); a = np.linspace(0, 2*np.pi, k); a[-1] = 0
    f = lambda q: np.sign(q)*np.abs(q)**power
    cu, su = f(np.cos(a)), f(np.sin(a)); off = side[:, None]*(cu[None, :, None]*wide[:, None, None])+up[:, None]*(su[None, :, None]*tall[:, None, None])
    nr = side[:, None]*(np.cos(a)[None, :, None])*.6+up[:, None]*(np.sin(a)[None, :, None]); nr = nr/np.linalg.norm(nr, axis=2, keepdims=True)
    P = (mid[:, None]+off).reshape(-1, 3); h, c = dough(P+seed*3.7, 1.25)
    put(name, P+nr.reshape(-1, 3)*(h*relief)[:, None], sheet(m, k), c*(.93+.12*sm(-.6, .9, np.tile(su, m)))[:, None])
Y = np.array([0, 1., 0]); gap = .315
for way in (0, 1):
    for i in range(-2, 3):
        o = i*gap+rng.normal()*.012; end = np.sqrt(.93**2-o*o); s = np.linspace(-end, end, int(520*detail)*1)
        bend = (value(np.stack([s*2.2, s*0+i*5+way*31, s*0], 1))-.5)*.05; across = o+bend
        lift = .034*np.cos(np.pi*(s/gap+i))*(1 if way == 0 else -1)*sm(0, .16, end-np.abs(s))
        y = .372+dome(across, s)+lift-.02*(1-sm(0, .10, end-np.abs(s)))
        mid = np.stack([across, y, s] if way == 0 else [s, y, across], 1)
        side = np.tile([1., 0, 0] if way == 0 else [0, 0, -1.], (len(s), 1)); w = .071*(1+.22*(value(np.stack([s*3, s*0+i*9+way*57, s*0+4], 1))-.5))
        tube(f'crust.{way}{i+2}', mid, side, np.tile(Y, (len(s), 1)), w, np.full(len(s), .026), .62, i+way*7+20, .010)
a = np.linspace(0, 2*np.pi, int(2200*detail)); a[-1] = 0
crimp = .5+.5*np.sin(a*34+1.2*np.sin(a*3)); rr = .915+.012*np.sin(a*5+1)+.012*crimp
mid = np.stack([np.cos(a)*rr, .372+.016*crimp, np.sin(a)*rr], 1); side = np.stack([np.cos(a), 0*a, np.sin(a)], 1)
F0 = len(nodes); tube('crust.rim', mid, side, np.tile(Y, (len(a), 1)), .070+.014*crimp, .036+.018*crimp, .85, 3, .012)
# file
buf, views, acc, meshes, js_nodes, mats = bytearray(), [], [], [], [], []
def add(q, kind, comp, target, box=False):
    views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': q.nbytes, 'target': target}); buf.extend(q.tobytes())
    a = {'bufferView': len(views)-1, 'componentType': comp, 'count': len(q), 'type': kind}
    if box: a['min'] = q.min(0).tolist(); a['max'] = q.max(0).tolist()
    acc.append(a); return len(acc)-1
for k, (name, P, N, C, F, U) in enumerate(nodes):
    # turn a surface that came out inside out
    mid = P.mean(0) if not name.startswith(('filling', 'tin', 'crust.rim')) else None
    if mid is not None and name.startswith('ball') and np.sum(N*P) < 0: N, F = -N, F[:, ::-1]
    if name.startswith('filling') and np.sum(np.cross(P[F[:, 0]], P[F[:, 1]])*P[F[:, 2]]) < 0: N, F = -N, F[:, ::-1]
    if name.startswith('crust'):
        v = np.sum(np.cross(P[F[:, 0]], P[F[:, 1]])*P[F[:, 2]])
        if v < 0: N, F = -N, F[:, ::-1]
    if name == 'tin' and np.sum(N[:, [0, 2]]*P[:, [0, 2]]) < 0: N, F = -N, F[:, ::-1]
    if name == 'tin.inside' and N[:, 1].mean() < 0: N, F = -N, F[:, ::-1]
    at = {'POSITION': add(P.astype('<f4'), 'VEC3', 5126, 34962, True), 'NORMAL': add(N.astype('<f4'), 'VEC3', 5126, 34962), 'COLOR_0': add(np.clip(C, 0, 1).astype('<f4'), 'VEC3', 5126, 34962)}
    if U is not None: at['TEXCOORD_0'] = add(U.astype('<f4'), 'VEC2', 5126, 34962)
    ix = add(F.astype('<u4').ravel(), 'SCALAR', 5125, 34963)
    mats.append({'name': name, 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'metallicFactor': 0, 'roughnessFactor': .5}})
    meshes.append({'name': name, 'primitives': [{'attributes': at, 'indices': ix, 'material': k}]}); js_nodes.append({'name': name, 'mesh': k})
js = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(js_nodes)))}], 'nodes': js_nodes, 'meshes': meshes, 'materials': mats, 'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}).encode()
js += b' '*(-len(js) % 4)
with open(out, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(buf))+struct.pack('<I4s', len(js), b'JSON')+js+struct.pack('<I4s', len(buf), b'BIN\0')+buf)
print(out, len(buf)>>20, 'MB', sum(len(n[4]) for n in nodes), 'triangles', [n[0] for n in nodes])
