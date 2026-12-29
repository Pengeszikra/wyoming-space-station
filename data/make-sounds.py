#!/usr/bin/env python3
"""Packs every sound file of the game into data/sounds.bank: python3 data/make-sounds.py (needs ffmpeg and numpy).

The bank: "WYS1", the number of clips, then 32 bytes for each: a name of 16 bytes, where its data begins, how many samples,
1 if it goes round and round, and the state its decoder begins with (the sample, and 65536 times the index). Little endian.
The data is IMA ADPCM: 22050 Hz, one channel, 4 bits a sample, the low half of a byte first. src/sound.blood plays it.
"""
import os, struct, subprocess, sys
import numpy as np
RATE = 22050
here = os.path.dirname(os.path.abspath(__file__))
FILM, NEW = os.path.join(here, '../film/sound'), os.path.join(here, 'sound')
# name, file, from, to (seconds, None: the end), level (dB, of its loudest half second), goes round, lowest pitch (Hz)
CLIPS = [
    ('music', FILM, 'music', 0, None, -15, 1, 30), ('canteen', FILM, 'canteen', 0, None, -25, 1, 60),
    ('robot', FILM, 'robot1', .3, 3.6, -23, 0, 80), ('undock', FILM, 'undock', 0, 9, -15, 0, 35),
    ('lark', FILM, 'lark1', .3, 6.2, -15, 0, 40), ('lift', FILM, 'lift1', 1.6, 3.8, -22, 0, 60),
    ('car', FILM, 'car', 0, 9, -14, 0, 40), ('fast', FILM, 'fast', 0, None, -17, 0, 40), ('land', FILM, 'land', .3, None, -21, 0, 50),
    ('door', NEW, 'door', 0, 1.2, -23, 0, 80), ('shield', NEW, 'shield', 0, 2.8, -20, 0, 60), ('dock', NEW, 'dock', 0, 3.6, -16, 0, 40),
    ('gate', NEW, 'gate', .2, 4.6, -20, 0, 60), ('engine', NEW, 'engine', 0, None, -16, 1, 40), ('turbine', NEW, 'turbine', 0, None, -17, 1, 40),
    ('bridge', NEW, 'bridge', 0, None, -29, 1, 60), ('breath', NEW, 'breath', 0, None, -29, 1, 200), ('works', NEW, 'works', 0, None, -28, 1, 60),
    ('hole', NEW, 'hole', 0, None, -18, 1, 35),
] + [('step%d' % i, NEW, 'step', t, t + .24, -27, 0, 60) for i, t in enumerate((.66, 1.32, 1.99, 2.72))] + [
    # what the narrator of the film says, where it happens in the game
    ('say.robot', FILM, 'voice-3', 11.2, 14.5, -17, 0, 60), ('say.geologist', FILM, 'voice-3', 14.55, 16.7, -17, 0, 60),
    ('say.respect', FILM, 'voice-4', 0, 5.75, -17, 0, 60), ('say.crew', FILM, 'voice-5', 5.15, 8.9, -17, 0, 60),
    ('say.suit', FILM, 'voice-7', 2.7, 5.12, -17, 0, 60), ('say.cruise', FILM, 'voice-7', 5.15, 9.5, -17, 0, 60),
    ('say.earth', FILM, 'voice-8', 3.35, 6.0, -17, 0, 60),
]
STEPS = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767]
MOVE = [-1, -1, -1, -1, 2, 4, 6, 8]

def encode(x, last, k):
    out = []
    for s in x:
        step = STEPS[k]; d = s - last; c = 0
        if d < 0: c = 8; d = -d
        e = step >> 3
        if d >= step: c |= 4; d -= step; e += step
        if d >= step >> 1: c |= 2; d -= step >> 1; e += step >> 1
        if d >= step >> 2: c |= 1; e += step >> 2
        last = max(-32768, last - e) if c & 8 else min(32767, last + e)
        k = min(88, max(0, k + MOVE[c & 7])); out.append(c)
    return out, k

def clip(folder, name, a, b, level, goes_round, low):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(folder, name + '.mp3'), '-ac', '1', '-ar', str(RATE), '-af', f'highpass=f={low}', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)[int(a * RATE):None if b is None else int(b * RATE)].copy()
    if goes_round and name != 'music': # the end runs into the beginning
        n = int(.25 * RATE); w = np.linspace(0, 1, n); x[:n] = x[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); x = x[:-n]
    elif not goes_round:
        n, m = int(.004 * RATE), int(min(.12, len(x) / RATE / 4) * RATE); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m)
    w = min(len(x), RATE // 2); c = np.concatenate([[0], np.cumsum(x * x)])
    x *= 10 ** (level / 20) / np.sqrt((c[w:] - c[:-w]).max() / w)
    top = np.abs(x).max()
    if top > .8: x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .3 * np.tanh((np.abs(x) - .6) / .3)), x)
    print(f'{name:10s} {len(x) / RATE:6.2f} s  peak {np.abs(x).max():.2f}', file=sys.stderr)
    x = np.round(x * 32767).astype(int).tolist()
    if len(x) & 1: x.pop()
    k = encode(x[:2000], x[0], 20)[1] if goes_round else 0
    codes, _ = encode(x, x[0], k)
    c = np.array(codes, np.uint8)
    return len(x), x[0], k, (c[0::2] | c[1::2] << 4).tobytes()

head, data = b'', b''
for name, folder, file, a, b, level, goes_round, low in CLIPS:
    n, first, k, d = clip(folder, file, a, b, level, goes_round, low)
    head += struct.pack('<16sIIIi', name.encode(), 8 + 32 * len(CLIPS) + len(data), n, goes_round, k << 16 | first & 0xffff); data += d
with open(os.path.join(here, 'sounds.bank'), 'wb') as f: f.write(b'WYS1' + struct.pack('<I', len(CLIPS)) + head + data)
