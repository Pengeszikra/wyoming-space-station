#!/usr/bin/env python3
"""Paint the dark studio that the copper mirrors: soft windows, warm walls, and nothing at all behind the subject. usage: room.py OUT.hdr"""
import sys
import numpy as np
H, W = 512, 1024
v, u = np.meshgrid((np.arange(H)+.5)/H, (np.arange(W)+.5)/W, indexing='ij')
phi = (u-.5)*2*np.pi if len(sys.argv) < 3 else u*2*np.pi          # 0 looks along +z, to the lens
t = v*np.pi; d = np.stack([np.sin(t)*np.sin(phi), np.cos(t), np.sin(t)*np.cos(phi)], -1)
def window(at, wide, tall, soft, color):
    a = np.array(at, float); a /= np.linalg.norm(a); r = np.cross([0, 1, 0], a); r /= np.linalg.norm(r); o = np.cross(a, r)
    f = d@a; x, y = (d@r)/np.maximum(f, 1e-3), (d@o)/np.maximum(f, 1e-3)
    e = np.maximum(np.abs(x)/wide, np.abs(y)/tall)
    return (np.clip((1+soft-e)/(2*soft), 0, 1)**2*(f > 0))[..., None]*np.array(color)
c = np.clip(.5+.5*d[..., 1:2], 0, 1)**2*np.array([.16, .115, .08])+np.array([.035, .02, .012])
c = c+window((.9, .9, 1), .55, .42, .35, (4.2, 3.5, 2.6))+window((-1, .15, .7), .22, .9, .4, (1.5, 1.5, 1.6))+window((1, -.25, .5), .18, .8, .5, (1.5, 1.0, .6))+window((0, 1, .15), 1.1, .35, .5, (1.7, 1.4, 1.0))+window((-.1, -1, .7), .8, .35, .6, (.55, .28, .14))
c = c*np.clip((d[..., 2:3]*-1-.80)/-.25, 0, 1)
m = c.max(-1); e = np.ceil(np.log2(np.maximum(m, 1e-9))); q = np.zeros((H, W, 4), np.uint8)
ok = m > 1e-6; q[..., :3] = np.where(ok[..., None], np.clip(c/np.exp2(e)[..., None]*256, 0, 255), 0); q[..., 3] = np.where(ok, e+128, 0)
open(sys.argv[1], 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % (H, W)+q.tobytes())
