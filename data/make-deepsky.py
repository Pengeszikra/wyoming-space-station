#!/usr/bin/env python3
"""data/deepsky.json from the deepsky scene of Spider Paint:   python3 data/make-deepsky.py path/to/deepsky.3draft

One unit is one light year, the Sun is the origin. Every place, radius and colour is taken over as it stands there;
only what the game does not draw is left out."""
import json, os, sys

src = json.load(open(sys.argv[1]))
assert src['format'] == '3draft-scene'
KIND = {'star': 0, 'planet': 1, 'ghost': 2, 'hole': 3}
number = lambda c: int(c.lstrip('#'), 16)
out, index = [], {}
for o in src['objects']:
    if o['proto'] not in KIND:
        continue
    q = {'n': o['name'], 'k': KIND[o['proto']], 'at': o['at'], 'r': o['scale'], 'glow': o.get('glow', 0), 'c': number(o.get('glowColor') or o['color'])}
    if 'rot' in o:
        q['rot'] = o['rot']
    if 'planet' in o:
        p = o['planet']
        w = {'kind': p['kind'], 'colors': [number(c) for c in p['colors']], 'seed': p['seed'], 'pole': p['pole']}
        for k in ('detail', 'light'):
            if k in p:
                w[k] = p[k]
        if p.get('spot'):
            w['spot'] = True
        if 'atmosphere' in p:
            w['air'] = p['atmosphere'].get('size', 0.025)
            w['tint'] = number(p['atmosphere']['color'])
        if 'ring' in p:
            w['ring'] = [p['ring']['inner'], p['ring']['outer']]
            w['tint'] = number(p['ring']['color'])
        q['planet'] = w
    if 'exo' in o:
        e = o['exo']
        q['exo'] = {'host': e['host'], 'a': e['a'] or 0, 'size': e['rE'] or 0, 'heat': e['teq'] or 0, 'year': e['year'] or 0}
    if 'galaxy' in o:
        g = dict(o['galaxy'])
        # (Blood's own names for them; `first` says whether the first of a pair is drawn)
        q['galaxy'] = {{'armShare': 'share', 'kind2': 'other', 'size2': 'size'}.get(k, k): v for k, v in g.items()}
    index.setdefault(o['name'], len(out))
    out.append(q)
figures = []
for f in src['figures']:
    lines = [[index[n] for n in l if n in index] for l in f['lines']]
    figures.append({'name': f['name'], 'lines': [l for l in lines if len(l) > 1]})
paths = [{'name': p['name'], 'c': number(p['color']), 'pts': [x for q in p['pts'] for x in q]} for p in src['paths']]
c = src['cloud']
to = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deepsky.json')
with open(to, 'w') as f:
    json.dump({'bodies': out, 'figures': figures, 'paths': paths, 'cloud': {k: c[k] for k in ('unit', 'p', 'r', 'c', 'l')}}, f, separators=(',', ':'), ensure_ascii=False)
print(to, os.path.getsize(to), 'bytes,', len(out), 'bodies')
