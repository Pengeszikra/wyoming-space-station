#!/usr/bin/env python3
"""Puts every known moon of the Solar System into data/deepsky.json, out of data/moons.csv:   python3 data/make-moons.py

moons.csv holds what is known. Place and speed, seen from the planet, are of 2026-11-14 00:00 TDB (the day of the planets in the
sky), axes of the ICRF, from JPL Horizons (Daphnis: 2018-01-16, the last known; its orbit is right, where on it it is now is not known); radii from JPL's table of physical parameters, and where that has none, diameters,
half-axes and absolute magnitudes from the lists of moons of Wikipedia. `sure`: 3 the shape is measured, 2 the size, 1 the size
is reckoned from the brightness, 0 not known. The surfaces below are drawn after pictures where there are any; the colours, lumps
and craters of the small ones are made up. (After make-deepsky.py this has to run again.)"""
import csv, json, math, os
here = os.path.dirname(os.path.abspath(__file__))
sky = json.load(open(here + '/deepsky.json'))
GM = {'Earth': 398600.436 + 4902.8, 'Mars': 42828.374, 'Jupiter': 126686531.9, 'Saturn': 37931206.2, 'Uranus': 5793951.3, 'Neptune': 6835099.97, 'Pluto': 869.3}
CHARON = 105.9
# colours (two of the ground, one of what `mark` draws), craters, mark
LOOK = {
    'Moon': ((0xa09c94, 0xc9c4ba, 0x5f5d5c), 1.0, 6), 'Phobos': ((0x6d625a, 0x8a7c70, 0x51473f), 1.3, 1), 'Deimos': ((0x857769, 0xa39482, 0x6a5e52), 0.4, 0),
    'Io': ((0xd9c04a, 0xefdf8d, 0xc0562a), 0.0, 5), 'Europa': ((0xd8cdb8, 0xf0ebdf, 0x8a5636), 0.06, 3), 'Ganymede': ((0x9b9184, 0xc4bbad, 0x5d5148), 0.7, 8), 'Callisto': ((0x5b5248, 0x857a6b, 0x3b342d), 1.3, 0),
    'Amalthea': ((0x8f4b34, 0xb0664a, 0x5c2f22), 1.0, 0), 'Thebe': ((0x7d5140, 0x966553, 0x553528), 1.0, 1), 'Metis': ((0x7a5546, 0x936a58, 0x553a2f), 0.8, 0), 'Adrastea': ((0x7a5546, 0x936a58, 0x553a2f), 0.8, 0),
    'Mimas': ((0xb7b7b5, 0xdcdcda, 0x909090), 1.3, 1), 'Enceladus': ((0xe9eff2, 0xfbfdfe, 0x7fb4c9), 0.25, 4), 'Tethys': ((0xc9c7c1, 0xe9e7e2, 0xa5a29b), 1.1, 1), 'Dione': ((0xb9b5ad, 0xe0ddd6, 0x8d887f), 1.0, 0), 'Rhea': ((0xb3aca2, 0xd9d3c9, 0x8a837a), 1.1, 0),
    'Hyperion': ((0x9a7f66, 0xbfa58a, 0x4e3b2e), 2.2, 0), 'Iapetus': ((0xc9c0b1, 0xe9e3d8, 0x3a2a1e), 1.0, 2), 'Phoebe': ((0x4a443f, 0x6a625b, 0x312c29), 1.4, 0),
    'Pan': ((0xc9c2b4, 0xe2dccf, 0xa39c8f), 0.1, 0), 'Atlas': ((0xc9c2b4, 0xe2dccf, 0xa39c8f), 0.1, 0), 'Daphnis': ((0xc9c2b4, 0xe2dccf, 0xa39c8f), 0.1, 0),
    'Miranda': ((0x9c9c9c, 0xc6c6c4, 0x6d6d6e), 0.8, 3), 'Ariel': ((0xaaa6a0, 0xd0ccc5, 0x7f7a74), 0.7, 3), 'Umbriel': ((0x55534f, 0x6f6c68, 0x3a3836), 1.1, 0), 'Titania': ((0x94877d, 0xb8aca1, 0x6a5f57), 0.8, 3), 'Oberon': ((0x877a72, 0xa99b91, 0x4e433d), 1.1, 8),
    'Triton': ((0xc9b3a6, 0xe9dcd2, 0x94786c), 0.08, 8), 'Proteus': ((0x5e5a56, 0x78736d, 0x3f3c39), 1.3, 1), 'Nereid': ((0x86827d, 0xa19c96, 0x5f5b57), 0.9, 0),
    'Charon': ((0x8f8a84, 0xb3aea7, 0x7d4a38), 0.8, 7), 'Nix': ((0xb5aea6, 0xd6d0c9, 0x8f5f4d), 0.8, 0), 'Hydra': ((0xc2bfba, 0xe0deda, 0x908d88), 0.7, 0)}
OTHERS = {'Mars': (0x857769, 0xa39482), 'Jupiter': (0x5f564c, 0x7b7063), 'Saturn': (0x6b6157, 0x8b7f72), 'Uranus': (0x5a5754, 0x74706c), 'Neptune': (0x575452, 0x706c69), 'Pluto': (0x99938c, 0xbab4ac)}
FAR = {'Jupiter': 4e6, 'Saturn': 4e6, 'Uranus': 6.2e5, 'Neptune': 3.7e5, 'Mars': 1e9, 'Earth': 1e9, 'Pluto': 2e4} # nearer than this a moon turns one side to its planet
turned = lambda a: [a[0], a[2], -a[1]] # the axes of the sky: y to the celestial north
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
short = lambda x: float('%.7g' % x)
rows = list(csv.DictReader(open(here + '/moons.csv')))
charon = next(r for r in rows if r['name'] == 'Charon')
state = lambda r, k: [float(r[a + k]) for a in ('x', 'y', 'z')] if k == '_km' else [float(r['v' + a + k]) for a in ('x', 'y', 'z')]
out = []
for i, r in enumerate(rows):
    at, v, mu, mid = state(r, '_km'), state(r, '_km_s'), GM[r['planet']], [0, 0, 0]
    if r['planet'] == 'Pluto':
        mu += CHARON
        if r['name'] != 'Charon': # the small ones go round the middle of the pair
            f = CHARON / mu
            mid = [f * x for x in state(charon, '_km')]
            at = [a - b for a, b in zip(at, mid)]
            v = [a - f * b for a, b in zip(v, state(charon, '_km_s'))]
    l = math.sqrt(dot(at, at))
    a = 1 / (2 / l - dot(v, v) / mu)
    h = cross(at, v)
    e = [x / mu - y / l for x, y in zip(cross(v, h), at)]
    ecc = math.sqrt(dot(e, e))
    assert 0 < ecc < 1 and a > 0, r['name']
    p = [x / ecc * a for x in e]
    n = math.sqrt(dot(h, h))
    q = [x / n * math.sqrt(1 - ecc * ecc) for x in cross(h, p)]
    middle = [m - ecc * x for m, x in zip(mid, p)]
    name, mean, sure = r['name'], float(r['radius_km']), int(r['sure'])
    tied = a < FAR[r['planet']] and name != 'Hyperion'
    days = 2 * math.pi * math.sqrt(a ** 3 / mu) / 86400
    tilt = 0.40909280
    back = name == 'Triton' if tied or r['planet'] == 'Pluto' else dot(h, [0, -math.sin(tilt), math.cos(tilt)]) < 0
    size = [float(r[k]) for k in ('to_planet_km', 'polar_km', 'third_km')]
    rough = 0.0 if mean > 180 else 0.14 if sure == 3 else 0.4
    if rough == 0.4: # nobody has seen its shape: a lump of its size
        s = 0.12 * math.sin(i * 2.7)
        size = [mean * (1.12 + s), mean * (0.9 - s / 2), mean * (0.99 - s / 2)]
    size = [x / (1 - 0.58 * rough) for x in size] # the lumps only take away
    colors, craters, mark = LOOK.get(name, ((*OTHERS.get(r['planet'], (0x777777, 0x999999)), 0x4a4541), 0.9, 0))
    if name not in LOOK and r['planet'] == 'Saturn':
        if 'Inuit' in r['group'] or 'Gallic' in r['group']: colors = (0x7a5a48, 0x977260, 0x503a2e)
        elif tied: colors, craters = (0xbdb7ac, 0xdcd7cd, 0x918b81), 0.6
    m = {'n': name, 'host': r['planet'], 'at': [short(x) for x in turned(state(r, '_km'))], 'path': [short(x) for w in (middle, p, q) for x in turned(w)], 'size': [short(x) for x in size],
         'mean': mean, 'sure': sure, 'year': int(r['year'] or 0), 'days': short(-days if back else days), 'group': r['group'], 'tied': tied, 'colors': list(colors), 'detail': craters, 'rough': rough, 'mark': mark}
    if name == 'Titan': # one sees only its haze
        m.update(kind='cloud', colors=[0xc98f3c, 0xd9a650, 0xb07a30], detail=0.0, air=0.07, tint=0x9a86d8, mark=0)
    out.append(m)
sky['moons'] = out
with open(here + '/deepsky.json', 'w') as f:
    json.dump(sky, f, separators=(',', ':'), ensure_ascii=False)
print(len(out), 'moons,', os.path.getsize(here + '/deepsky.json'), 'bytes')
