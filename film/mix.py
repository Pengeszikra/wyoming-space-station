#!/usr/bin/env python3
"""mix.py SOUND_SCRIPT WORK_FOLDER OUT.wav: mixes the film's sound by the shots the game reported.
It needs ffmpeg and numpy."""
import os, subprocess, sys
import numpy as np

RATE = 48000
LOUD, PEAK = -15.0, -1.5  # LUFS, dBTP

script, work, out = sys.argv[1:4]
sounds = os.path.join(os.path.dirname(os.path.abspath(script)), "sound")


def decode(*source):
    raw = subprocess.run(["ffmpeg", "-v", "error", *source, "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def give_way(bus, voice, most, attack=0.06, release=0.5):
    """Turns the bus down by up to `most` decibels while the voice speaks."""
    block = RATE // 100
    n = len(voice) // block
    level = np.sqrt((voice[:n * block, 0].reshape(n, block) ** 2).mean(1))
    gain, now = np.empty(n), 0.0
    for i, x in enumerate(level):
        want = 1.0 if x > 0.01 else 0.0
        now += (want - now) * min(1.0, 0.01 / (attack if want > now else release))
        gain[i] = now
    curve = np.interp(np.arange(len(bus)), (np.arange(n) + 0.5) * block, 10 ** (-most * gain / 20))
    return bus * curve[:, None].astype(np.float32)


start, end = {}, 0.0
for line in open(os.path.join(work, "shots.txt")):
    name, at, length = line.split()
    start[name] = float(at) / 1000
    end = max(end, (float(at) + float(length)) / 1000)

total = int(end * RATE)
bus = {k: np.zeros((total, 2), np.float32) for k in ("voice", "music", "rest")}
spoken, read = [], {}
for number, line in enumerate(open(script), 1):
    part = line.split("#")[0].split()
    if not part:
        continue
    file, a, b, shot, offset, level = part[0], float(part[1]), float(part[2]), part[3], float(part[4]), float(part[5])
    if shot not in start:
        sys.exit(f"{script}:{number}: no shot {shot}")
    if file not in read:
        read[file] = (decode("-f", "f32le", "-ar", "22050", "-ac", "1", "-i", os.path.join(work, "game.f32"))
                      if file == "game" else decode("-i", os.path.join(sounds, file)))
    x = read[file][int(a * RATE):int(b * RATE)] * 10 ** (level / 20)
    k = min(480, len(x) // 2)
    x[:k] *= np.linspace(0, 1, k)[:, None]
    x[-k:] *= np.linspace(1, 0, k)[:, None]
    at = int((start[shot] + offset) * RATE)
    x = x[:total - at]
    kind = "voice" if "voice" in part[6:] else "music" if file.startswith("music") else "rest"
    bus[kind][at:at + len(x)] += x
    if kind == "voice":
        spoken.append((at / RATE, at / RATE + b - a, file))

spoken.sort()
for (a, b, f), (c, _, g) in zip(spoken, spoken[1:]):
    if c < b:
        print(f"mix: {f} is cut {b - c:.2f} s after {g} begins", file=sys.stderr)
for k in bus:
    if np.any(bus[k]):
        loud = np.sqrt((bus[k][np.abs(bus[k]).max(1) > 0.005] ** 2).mean())
        print(f"mix: {k:5} {20 * np.log10(loud):6.1f} dB while it sounds", file=sys.stderr)

mixed = bus["voice"] + give_way(bus["music"], bus["voice"], 8) + give_way(bus["rest"], bus["voice"], 6)
fade = int(1.5 * RATE)
mixed[-fade:] *= np.linspace(1, 0, fade)[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-",
                "-af", f"loudnorm=I={LOUD}:TP={PEAK}:LRA=11", "-ar", str(RATE), out], input=mixed.tobytes(), check=True)
print(f"mix: {end:.1f} s, {len(spoken)} pieces of narration", file=sys.stderr)
