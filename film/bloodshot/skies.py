#!/usr/bin/env python3
"""Paint the starry sky (sky.hdr) and Saturn (saturn.rgba 2048x1024, rings.rgba, ringgaps.rgba 1024x4). usage: skies.py FOLDER"""
import sys, numpy as np
out = sys.argv[1]; r = np.random.default_rng(7)
W, H = 4096, 2048
sky = np.zeros((H, W, 3), np.float32) + np.array([.0006, .0008, .0013], np.float32)
def soft(h, w, cell, rng):
    g = rng.random((h//cell+2, w//cell+2)); y, x = np.mgrid[0:h, 0:w]/cell
    i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = a*a*(3-2*a), b*b*(3-2*b)
    return (g[i, j]*(1-a)*(1-b)+g[i+1, j]*a*(1-b)+g[i, j+1]*(1-a)*b+g[i+1, j+1]*a*b)
neb = (soft(H, W, 400, r)*.6+soft(H, W, 130, r)*.3+soft(H, W, 40, r)*.1)
sky += (np.clip(neb-.55, 0, 1)**1.5)[..., None]*np.array([.05, .03, .06], np.float32)
n = 9000; z = r.uniform(-1, 1, n); y = (np.arccos(z)/np.pi*(H-2)).astype(int); x = r.integers(0, W-2, n)
s = .16*r.pareto(1.5, n).clip(0, 40)+.05; t = r.random(n)[:, None]
c = (1-t)*np.array([1, .75, .5])+t*np.array([.65, .8, 1.0])
for k in range(n):
    sky[y[k], x[k]] += s[k]*c[k]
    if s[k] > 4: sky[y[k]:y[k]+2, x[k]:x[k]+2] += .5*s[k]*c[k]
m = sky.max(2); f, e = np.frexp(m); k = np.where(m > 1e-32, f*256/np.maximum(m, 1e-32), 0)
rgbe = np.dstack([(sky*k[..., None]).clip(0, 255), (e+128)]).astype(np.uint8)
open(out+'/sky.hdr', 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (H, W)+rgbe.tobytes())
# Saturn's bands, a little stirred
H, W = 1024, 2048
v = np.linspace(0, 1, H)[:, None]+(soft(H, W, 128, r)-.5)*.006+(soft(H, W, 32, r)-.5)*.002
k = r.random(90); band = np.interp(v, np.linspace(0, 1, 90), np.convolve(k, [.25, .5, .25], 'same'))
fine = np.interp(v, np.linspace(0, 1, 400), r.random(400))
q = (.72*band+.28*fine)[..., None]
sat = np.array([150, 116, 76])*(1-q)+np.array([238, 212, 164])*q
sat *= (1-.25*np.abs(np.linspace(-1, 1, H))**3)[:, None, None]
np.dstack([sat.clip(0, 255), np.full((H, W), 255)]).astype(np.uint8).tofile(out+'/saturn.rgba')
# the rings, from the inner edge (left) to the outer: C, B, Cassini's gap, A with Encke's gap
u = np.linspace(0, 1, 1024); d = 1.24+u*1.03
fine = np.interp(u, np.linspace(0, 1, 260), r.random(260))
a = np.where(d < 1.53, .18+.2*fine, np.where(d < 1.95, .78+.22*fine, np.where(d < 2.03, .05, .55+.25*fine)))
a = np.where(np.abs(d-2.21) < .006, .05, a)*np.clip((d-1.24)/.02, 0, 1)*np.clip((2.27-d)/.01, 0, 1)
col = np.array([176, 150, 112])*(1-fine[:, None])+np.array([232, 212, 176])*fine[:, None]
np.repeat(np.dstack([col[None], np.full((1, 1024), 255)]), 4, 0).astype(np.uint8).tofile(out+'/rings.rgba')
g = (a*255).astype(np.uint8); np.repeat(np.dstack([g[None]]*3+[np.full((1, 1024), 255, np.uint8)]), 4, 0).astype(np.uint8).tofile(out+'/ringgaps.rgba')
# the Earth: seas, lands and clouds; it goes on over every edge
H, W = 2048, 4096
def fbm(seed, cell, n=6):
    q = np.random.default_rng(seed); a = 0; k = 1; t = 0
    for i in range(n):
        g = soft(H, W, max(cell >> i, 2), q); g = g[:, :W]
        b = np.linspace(0, 1, W)[None]**8; g = g*(1-b)+g[:, ::-1]*b; c = np.linspace(0, 1, H)[:, None]**8; a = a+k*(g*(1-c)+g[::-1]*c); t += k; k *= .52
    return a/t
land = fbm(11, 480, 8); dry = fbm(5, 400); 
cl = fbm(21, 170, 8); cl = np.clip((cl-.5)*7, 0, 1)
sea = np.array([9, 38, 84.])+np.clip((land-.40)*8, 0, 1)[..., None]*np.array([8, 40, 40.])
ground = np.array([62, 84, 40.])*(1-dry[..., None])+np.array([176, 142, 92.])*dry[..., None]
col = np.where((land > .515)[..., None], ground*(.65+.6*fbm(3, 60, 4))[..., None], sea)
col = col*(1-cl[..., None])+244*cl[..., None]
np.dstack([col.clip(0, 255), np.full((H, W), 255)]).astype(np.uint8).tofile(out+'/earth.rgba')
