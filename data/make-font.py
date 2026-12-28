#!/usr/bin/env python3
"""font.sdf: a distance-field atlas from Barlow Condensed (OFL) and two Hangul signs from Noto Sans CJK (OFL).
   python3 make-font.py barlow-latin.woff2 barlow-latin-ext.woff2 NotoSansCJK-Bold.ttc font.sdf"""
import sys, io, numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from scipy.ndimage import distance_transform_edt as edt
def face(p, size, index=0):
    if p.endswith('woff2'):
        f = TTFont(p); f.flavor = None; b = io.BytesIO(); f.save(b); b.seek(0)
        return ImageFont.truetype(b, size), set(f.getBestCmap())
    return ImageFont.truetype(p, size, index=index), None
EM, K, PAD, W = 44, 4, 5, 1024
latin, ext, cjk = (face(p, EM * K) for p in sys.argv[1:4])
want = [chr(c) for c in range(32, 127)] + list('ÁÉÍÓÖŐÚÜŰáéíóöőúüű–—„”“’‘…·•×°«»→←↑↓↔') + list('식당')
rows, x, y, high, img = [], 0, 0, 0, np.zeros((640, W), np.uint8)
base = latin[0].getmetrics()[0]
def arrow(ch):  # drawn here: the font has none
    s = EM * K; im = Image.new('L', (s, s * 3 // 2), 0); d = ImageDraw.Draw(im); m = s // 2; c = s
    t = s // 12
    d.line([(s * .12, c - m * .1), (s * .88, c - m * .1)], fill=255, width=t); q = c - m * .1
    if ch in '→↔': d.polygon([(s * .95, q), (s * .66, q - s * .2), (s * .66, q + s * .2)], fill=255)
    if ch in '←↔': d.polygon([(s * .05, q), (s * .34, q - s * .2), (s * .34, q + s * .2)], fill=255)
    if ch in '↑↓':
        im = Image.new('L', (s, s * 3 // 2), 0); d = ImageDraw.Draw(im); a, b = c - s * .7, c + s * .05
        d.line([(m, a), (m, b)], fill=255, width=t); e = 1 if ch == '↑' else -1; q = a if e > 0 else b
        d.polygon([(m, q - e * s * .06), (m - s * .2, q + e * s * .22), (m + s * .2, q + e * s * .22)], fill=255)
    return im, s
for ch in want:
    o = ord(ch)
    if ch in '→←↑↓↔': big, adv = arrow(ch); ox, top = 0, 0; big = np.asarray(big); oy = 0; off = base - EM * K
    else:
        f = latin[0] if o in latin[1] else ext[0] if o in ext[1] else cjk[0]
        adv = f.getlength(ch); l, t, r, b = f.getbbox(ch)
        im = Image.new('L', (max(1, r - l) , max(1, b - t)), 0); ImageDraw.Draw(im).text((-l, -t), ch, font=f, fill=255)
        big, ox, oy = np.asarray(im), l, t; off = base - f.getmetrics()[0]
    p = PAD * K; big = np.pad(big, p); h, w = (-(-n // K) * K for n in big.shape); big = np.pad(big, ((0, h - big.shape[0]), (0, w - big.shape[1]))) > 127
    d = edt(big) - edt(~big); d = d.reshape(h // K, K, w // K, K).mean((1, 3)) / K
    g = np.clip(128 + d * 127 / PAD, 0, 255).astype(np.uint8)
    if x + g.shape[1] > W: x, y, high = 0, y + high, 0
    img[y:y + g.shape[0], x:x + g.shape[1]] = g
    rows.append((o, x, y, g.shape[1], g.shape[0], ox / K - PAD, (oy + off) / K - PAD, adv / K)); x += g.shape[1]; high = max(high, g.shape[0])
H = y + high; print(len(rows), H)
with open(sys.argv[4], 'wb') as f:
    f.write(f'{W} {H} {EM} {len(rows)} {base / K:g}\n'.encode())
    for r in rows: f.write((' '.join(f'{v:g}' for v in r) + '\n').encode())
    f.write(img[:H].tobytes())
