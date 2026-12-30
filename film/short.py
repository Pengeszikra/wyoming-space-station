#!/usr/bin/env python3
"""short.py PICTURE.mp4 OUT.mp4 [--still T,T,.. FOLDER] | --cover OUT.png: the upright short, "three days of Blood".
It puts the cards, the stamps and the letters, in the look of the Blood language, over the shots of film/short.film.
It needs ffmpeg, numpy, Pillow and the fonts of macOS."""
import math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, RATE = 1080, 1920, 30
END = 40.0
GAME = 8.5          # the game's pictures begin here
CARD = 36.5         # and the last card here
RED, BLACK, WHITE, GREY = (220, 31, 58), (9, 9, 9), (255, 255, 255), (138, 138, 138)
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "short")
BIG = "/System/Library/Fonts/Supplemental/Impact.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"

# FROM TO WORDS: *starred* words are stamped, a / breaks the line
LETTERS = [
    (5.15, 8.45, "I ported my *3D renderer* / to Blood, with Claude."),
    (9.70, 11.15, "I had a *space station.*"),
    (11.25, 13.40, "And a crew that / *doesn't trust me.*"),
    (16.95, 18.75, "A *flying* company car."),
    (18.90, 21.35, "*Every known moon* / of the Solar System."),
    (21.50, 23.00, "And, of course..."),
    (23.05, 25.30, "*a black hole.*"),
    (32.65, 33.75, "Three days."),
    (33.85, 35.20, "One new language."),
    (35.30, 36.45, "*Zero gravity.*"),
]
STAMPS = [  # the big ones: FROM TO WORDS SIZE Y
    (4.1, 8.5, "DAY 1", 120, 250), (8.7, 15.6, "DAY 2", 120, 250), (15.75, 25.4, "DAY 3", 120, 250),
    (25.6, 27.8, "8,000 LINES/OF BLOOD", 136, 1290), (27.85, 28.95, "NO GAME/ENGINE", 136, 1290),
    (29.0, 30.55, "NO GARBAGE/COLLECTOR", 136, 1290), (30.65, 32.55, "RUNS IN/YOUR BROWSER", 136, 1290),
]


def noise(h, w, cell, seed):
    g = np.random.default_rng(seed).uniform(-1, 1, (h // cell + 3, w // cell + 3)).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize((w + 2 * cell, h + 2 * cell), Image.Resampling.BICUBIC))[cell:cell + h, cell:cell + w]


def rough(mask, by, seed, cell=14):
    """The edge of cut lino: the mask, drawn at twice its size, is pushed about by a soft noise."""
    a = np.asarray(mask)
    h, w = a.shape
    y, x = np.mgrid[0:h, 0:w]
    dx = noise(h, w, cell * 2, seed) * by * 2 + noise(h, w, cell, seed + 1) * by
    dy = noise(h, w, cell * 2, seed + 2) * by * 2 + noise(h, w, cell, seed + 3) * by
    a = a[np.clip(y + dy, 0, h - 1).astype(int), np.clip(x + dx, 0, w - 1).astype(int)]
    return Image.fromarray(a).resize((w // 2, h // 2), Image.Resampling.LANCZOS)


def tinted(mask, colour):
    out = Image.new("RGBA", mask.size, colour + (0,))
    out.putalpha(mask)
    return out


def font(path, size, bold=False):
    return ImageFont.truetype(path, size, index=1 if bold else 0)


def drop_shape(d, cx, top, tall, fill=255):
    r = tall * 0.335
    cy = top + tall - r
    pts = []
    for i in range(121):  # the point above, the round belly below
        a = math.pi * 2 * i / 120
        x, y = math.sin(a), -math.cos(a)
        k = max(0.0, -y)
        pts.append((cx + r * x * (1 - 0.62 * k ** 1.5), cy + r * y * (1 + 0.985 * k ** 3)))
    d.polygon(pts, fill=fill)


def drop(tall, seed=3):
    m = Image.new("L", (int(tall * 1.6), int(tall * 2.2)), 0)
    drop_shape(ImageDraw.Draw(m), tall * 0.8, tall * 0.1, tall * 2)
    return tinted(rough(m, 1.6, seed), RED)


def lettering(words, size, seed=5):
    f = font(BIG, size * 2)
    x0, y0, x1, y1 = f.getbbox(words)
    m = Image.new("L", (x1 - x0 + 40, y1 - y0 + 40), 0)
    ImageDraw.Draw(m).text((20 - x0, 20 - y0), words, font=f, fill=255)
    return tinted(rough(m, 3.4, seed, 34), RED)


def stamp(words, size, seed, face=BIG):
    """Black words cut out of a red block."""
    lines = words.split("/")
    f = font(face, size * 2, face == MONO)
    up, pad = int(size * 0.24), int(size * 0.5)
    boxes = [f.getbbox(q) for q in lines]
    rows = [b[2] - b[0] + pad * 2 for b in boxes]
    if face == BIG:
        tall = boxes[0][3] - boxes[0][1] + up * 3
    else:
        tall = int(size * 2 * 1.32)
    m = Image.new("L", (max(rows) + 40, tall * len(lines) + 40), 0)
    d = ImageDraw.Draw(m)
    for i, w in enumerate(rows):
        x = 20 + (max(rows) - w) // 2
        d.rectangle((x, 20 + i * tall, x + w, 20 + (i + 1) * tall - 1), fill=255)
    block = rough(m, 5.0 if face == BIG else 3.0, seed)
    ink = Image.new("L", m.size, 0)
    d = ImageDraw.Draw(ink)
    for i, (q, b, w) in enumerate(zip(lines, boxes, rows)):
        x = 20 + (max(rows) - w) // 2 + pad - b[0]
        y = 20 + i * tall + (int(up * 1.5) - b[1] if face == BIG else int(size * 0.14))
        d.text((x, y), q, font=f, fill=255)
    out = tinted(block, RED)
    out.paste(BLACK, (0, 0), rough(ink, 1.2, seed + 9))
    out.putalpha(block)
    return out


def caption(words, size=58):
    """White typewriter letters on black strips; the starred words are red stamps."""
    f = font(MONO, size, True)
    step, tall = f.getlength("M"), int(size * 1.62)
    lines = [q.strip() for q in words.split("/")]
    out = Image.new("RGBA", (W, tall * len(lines) + 20), (0, 0, 0, 0))
    for i, q in enumerate(lines):
        parts = [(k % 2 == 1, p) for k, p in enumerate(q.split("*")) if p]
        wide = sum(len(p) for _, p in parts) * step
        x, y = (W - wide) / 2, 10 + i * tall
        m = Image.new("L", (int(wide + 56) * 2, int(size * 1.5) * 2), 0)
        ImageDraw.Draw(m).rectangle((12, 10, m.width - 12, m.height - 10), fill=255)
        out.alpha_composite(tinted(rough(m, 3, 40 + i), BLACK), (int(x - 28), y))
        for hot, p in parts:
            w = len(p) * step
            if hot:
                m = Image.new("L", (int(w + 28) * 2, int(size * 1.34) * 2), 0)
                ImageDraw.Draw(m).rectangle((10, 10, m.width - 10, m.height - 10), fill=255)
                out.alpha_composite(tinted(rough(m, 3, 60 + i), RED), (int(x - 14), y + int(size * 0.08)))
            ImageDraw.Draw(out).text((x, y + size * 0.15), p, font=f, fill=BLACK if hot else WHITE)
            x += w
    return out


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Short:
    def __init__(self):
        self.kept = {}
        self.code = open(os.path.join(HERE, "code.txt")).read().split("\n")
        self.runs = noise(1, W, 60, 11)[0] * 170 + noise(1, W, 22, 12)[0] * 60

    def keep(self, key, make):
        if key not in self.kept:
            self.kept[key] = make()
        return self.kept[key]

    def put(self, im, q, cx, cy, scale=1.0, alpha=1.0):
        if scale != 1.0:
            q = q.resize((max(1, int(q.width * scale)), max(1, int(q.height * scale))), Image.Resampling.BILINEAR)
        if alpha < 1.0:
            q = q.copy()
            q.putalpha(q.getchannel("A").point(lambda v: int(v * alpha)))
        im.paste(q, (int(cx - q.width / 2), int(cy - q.height / 2)), q)

    def slam(self, im, q, cx, cy, age):
        k = min(1.0, max(0.0, age / 0.13))
        self.put(im, q, cx, cy, 1.0 + 0.35 * (1 - k) ** 2, min(1.0, 0.35 + k))

    def typed(self, im, words, cx, y, size, colour, n=10 ** 6, bold=True):
        f = self.keep(("f", size, bold), lambda: font(MONO, size, bold))
        x = cx - f.getlength(words) / 2
        ImageDraw.Draw(im).text((x, y), words[:int(n)], font=f, fill=colour)

    def logo(self, im, y, fall=1.0, age=9.0):
        """The drop and the word; `fall` brings the drop down to its place."""
        word = self.keep("word", lambda: lettering("BLOOD", 300))
        d = self.keep("drop", lambda: drop(290))
        left = (W - word.width - 215) / 2
        x = left + 100
        self.put(im, word, left + 215 + word.width / 2, y)
        squash = math.exp(-age * 9) * math.cos(age * 30) * 0.22 if age >= 0 else 0.0
        q = d.resize((int(d.width * (1 + squash)), int(d.height * (1 - squash))), Image.Resampling.BILINEAR) if abs(squash) > 0.005 else d
        self.put(im, q, x, y - (1 - fall) * 900 + d.height * squash / 2)
        if 0 <= age < 0.5:  # what splashes from it
            rng = np.random.default_rng(4)
            pen = ImageDraw.Draw(im)
            for _ in range(26):
                a, v, r = rng.uniform(-2.9, -0.25), rng.uniform(300, 1100), rng.uniform(4, 15) * (1 - age * 1.8)
                sx, sy = x + math.cos(a) * v * age, y + 120 + math.sin(a) * v * age + 1900 * age * age
                if r > 1:
                    pen.ellipse((sx - r, sy - r * 1.2, sx + r, sy + r * 1.2), fill=RED)

    def program(self, im, t):
        """The ray tracer's own source runs by."""
        f = self.keep("code", lambda: font(MONO, 27))
        d = ImageDraw.Draw(im)
        up = (t - 3.9) * 90
        for i, q in enumerate(self.code * 2):
            y = 60 + i * 44 - up
            if -40 < y < H:
                x = 44.0
                for k, p in enumerate(q.split(" ")):
                    hot = p.strip("(){},") in ("let", "fn", "if", "else", "loop", "for", "in", "while", "return", "continue", "break")
                    d.text((x, y), p, font=f, fill=(150, 24, 42) if hot else (62, 62, 62))
                    x += f.getlength(p + " ")

    def day_one(self, im, t):
        self.program(im, t)
        i = min(2, int((t - 3.9) / 1.534))
        k = (t - 3.9) / 1.534 - i
        q = self.keep(("one", i), lambda: Image.open(os.path.join(HERE, f"day-one-{i + 1}.png")).convert("RGB").resize((1493, 840), Image.Resampling.LANCZOS))
        x = 60 + 190 * (k if i % 2 == 0 else 1 - k)
        im.paste(q.crop((int(x), 0, int(x) + W, 840)), (0, 390))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 384, W, 390), fill=RED)
        d.rectangle((0, 1230, W, 1236), fill=RED)

    def pour(self, im, t, middle):
        """Blood runs down over the picture until `middle`, and off it afterwards."""
        u = (t - middle) / 0.42
        if abs(u) >= 1:
            return
        a = np.asarray(im).copy()
        y = np.arange(H)[:, None]
        run = self.runs[None, :]
        if u < 0:
            wet = y < ease(u + 1) * (H + 520) - 260 + run
        else:
            wet = y > ease(u) * (H + 520) - 260 + run
        a[wet] = RED
        im.paste(Image.fromarray(a))

    def cover(self):
        """The picture that stands for the short: blood runs down from above, black words are cut out of it."""
        im = Image.open(os.path.join(HERE, "cover-car.png")).convert("RGB")
        m = Image.new("L", (W * 2, H * 2), 0)
        pen = ImageDraw.Draw(m)
        pen.rectangle((0, 0, W * 2, 1240), fill=255)
        for x, r, y in ((70, 50, 1700), (250, 34, 1420), (420, 58, 1560), (640, 30, 1390), (1420, 36, 1430), (1640, 60, 1640), (1850, 32, 1400), (2060, 54, 1900)):
            pen.rectangle((x - r, 1200, x + r, y), fill=255)
            pen.ellipse((x - r * 1.18, y - r * 1.5, x + r * 1.18, y + r * 1.3), fill=255)
            for side in (-1, 1):  # where the run leaves the edge it is rounded
                k = 46
                a = x + side * r
                pen.rectangle((min(a, a + side * k), 1239, max(a, a + side * k), 1239 + k), fill=255)
                pen.ellipse((a + side * k - k, 1240, a + side * k + k, 1240 + 2 * k), fill=0)
                pen.rectangle((x - r, 1200, x + r, y), fill=255)
        im.paste(RED, (0, 0), rough(m, 3, 77, 40))
        ink = Image.new("L", (W * 2, H * 2), 0)
        pen = ImageDraw.Draw(ink)
        for words, face, wide, y in (("i tried the", MONO, 860, 215), ("BLOOD", BIG, 1900, 380), ("programming language", MONO, 1560, 1060)):
            f = font(face, 200, face == MONO)
            f = font(face, int(200 * wide / f.getlength(words)), face == MONO)
            box = f.getbbox(words)
            pen.text((W - (box[2] + box[0]) / 2, y - box[1]), words, font=f, fill=255)
        im.paste(BLACK, (0, 0), rough(ink, 2, 78, 34))
        self.put(im, stamp("FOR 3 DAYS", 190, 21), W / 2, 1455)
        return im

    def frame(self, t, game):
        im = Image.new("RGB", (W, H), BLACK)
        if t < 3.9:
            self.logo(im, 640, min(1.0, (t / 0.27) ** 2), t - 0.27)
            self.typed(im, "i tried the blood", W / 2, 900, 68, WHITE, max(0, (t - 0.45) * 22))
            self.typed(im, "programming language", W / 2, 1000, 68, WHITE, max(0, (t - 1.2) * 22))
            if t > 2.45:
                self.slam(im, self.keep("three", lambda: stamp("FOR 3 DAYS", 170, 21)), W / 2, 1240, t - 2.45)
        elif t < GAME:
            self.day_one(im, t)
        elif t < CARD:
            im.paste(Image.fromarray(game))
        else:
            self.logo(im, 640)
            self.typed(im, "written in blood.", W / 2, 900, 68, WHITE, max(0, (t - 37.05) * 18))
            if t > 38.15:
                self.slam(im, self.keep("play", lambda: stamp("PLAY IT IN YOUR BROWSER", 84, 31)), W / 2, 1130, t - 38.15)
                self.typed(im, "pengeszikra.github.io", W / 2, 1230, 54, WHITE)
                self.typed(im, "/wyoming-space-station", W / 2, 1300, 54, WHITE)
        for a, b, words, size, y in STAMPS:
            if a <= t < b:
                q = self.keep(words, lambda: stamp(words, size, len(words) * 7))
                self.slam(im, q, W / 2 if y > 600 else 60 + q.width / 2, y, t - a)
        for a, b, words in LETTERS:
            if a <= t < b:
                q = self.keep(words, lambda: caption(words))
                self.put(im, q, W / 2, 1350, 1.0, min(1.0, 0.3 + (t - a) / 0.1))
        self.pour(im, t, 3.9)
        self.pour(im, t, CARD)
        return im


def piece(job):
    """Frames FROM..TO into one file."""
    picture, a, b, out = job
    s = Short()
    write = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(RATE), "-i", "-",
                              "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    first, last = round(GAME * RATE), round(CARD * RATE)
    read = None
    for i in range(a, b):
        game = None
        if first <= i < last:
            if read is None:
                read = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{(i - first) / RATE:.4f}", "-i", picture, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            raw = read.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                sys.exit(f"short: {picture} has no frame {i - first}")
            game = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        write.stdin.write(s.frame(i / RATE, game).tobytes())
    if read:
        read.stdout.close()
        read.terminate()
    write.stdin.close()
    if write.wait():
        sys.exit("short: ffmpeg could not write " + out)
    return out


if __name__ == "__main__":
    picture, out = sys.argv[1:3]
    if picture == "--cover":
        Short().cover().save(out)
        sys.exit()
    if len(sys.argv) > 4:
        s = Short()
        for x in sys.argv[4].split(","):
            t = float(x)
            game = None
            if GAME <= t < CARD:
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t - GAME:.3f}", "-i", picture, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
                game = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
            s.frame(t, game).save(os.path.join(sys.argv[5], f"{t:05.2f}.png"))
        sys.exit()
    n, k = round(END * RATE), 4
    cuts = [n * i // k for i in range(k + 1)]
    with ProcessPoolExecutor(k) as pool:
        parts = list(pool.map(piece, [(picture, cuts[i], cuts[i + 1], f"{out}.{i}.mp4") for i in range(k)]))
    with open(out + ".txt", "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out], check=True)
    for p in parts + [out + ".txt"]:
        os.remove(p)
