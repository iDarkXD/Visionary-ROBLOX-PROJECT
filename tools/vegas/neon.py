"""Signs of tubes, bulbs and letters. There is hardly any light left in the city: some tubes still work, from solar panels."""

import math

import numpy as np

import base
import kit

NEON = base.NEON


def tube(k, color, path, r=0.16, lit=True, closed=False, hold=0, frame=False):
    """A bent tube along points (x, z) in the plane y = 0, or (x, y, z). hold: how far behind is what carries it, by short rods.
    frame: with a bar behind that follows it, for those that are in the air."""
    pts = [p if len(p) == 3 else (p[0], 0, p[1]) for p in path]
    if closed:
        pts.append(pts[0])
    mat = NEON[color] if lit else "tube_off"
    for a, b in zip(pts, pts[1:]):
        k.ghost().rod(mat, a, b, r, sides=6, caps=True)
        if frame:
            k.ghost().rod("steel_dark", (a[0], a[1] + hold, a[2]), (b[0], b[1] + hold, b[2]), 0.14, sides=5)
    if hold:
        for i in range(0, len(pts), max(1, len(pts) // 8)):
            x, y, z = pts[i]
            k.ghost().rod("steel_dark", (x, y, z), (x, y + hold, z), 0.09, sides=4)


def bulbs(k, path, step=1.3, r=0.24, seed=0, alive=0.55, y=0.0):
    """Bulbs along points (x, z); some do not work."""
    rng = np.random.default_rng(abs(seed))
    g = k.ghost()
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, round(np.linalg.norm(b - a) / step))
        for i in range(n):
            x, z = a + (b - a) * i / n
            if rng.random() < 0.08:
                continue
            m = "bulb" if rng.random() < alive else "bulb_off"
            g.mesh(m, [(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r), (x, y - r * 1.3, z)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])


def rect(w, h, x=0, z=0):
    return [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h), (x - w / 2, z)]


def letters(k, words, x, z, size, color, font="COOPER", lit=1.0, seed=0, y=0.0, back=None, deep=0.5, root=0.3):
    """Words of light, letter by letter: lit is the share of them that works. They look to -y. Each one is a box of sheet that goes back to root behind y."""
    rng = np.random.default_rng(abs(seed) + len(words))
    for row, line in enumerate(words.split("\n")):
        wide = [advance(c, font) * size for c in line]
        at = x - sum(wide) / 2
        for c, w in zip(line, wide):
            if c != " ":
                on = rng.random() < lit
                k.text(NEON[color] if on else "tube_off", c, at, y, z - row * size * 1.15, size, align="LEFT", font=font, deep=deep)
                box(k, "steel_dark", c, at, y, z - row * size * 1.15, size, font, deep - 0.01, root)
                if back:
                    k.text(back, c, at + 0.05 * size, y + 0.1, z - row * size * 1.15 - 0.05 * size, size, align="LEFT", font=font, deep=deep - 0.12)
            at += w


def box(k, mat, c, x, y, z, size, font, deep, root):
    """The sides of a letter."""
    p, faces = kit.letters(c, font, "LEFT")
    ids = {}
    same = [ids.setdefault((round(float(a), 4), round(float(b), 4)), i) for i, (a, b) in enumerate(p)]
    edges = {(same[f[i - 1]], same[f[i]]) for f in faces for i in range(len(f))}
    rim = [(a, b) for a, b in edges if (b, a) not in edges and a != b]
    if not rim:
        return
    use = sorted({v for e in rim for v in e})
    at = {v: i for i, v in enumerate(use)}
    n = len(use)
    pts = [(x + p[v][0] * size, y - deep, z + p[v][1] * size) for v in use] + [(x + p[v][0] * size, y + root, z + p[v][1] * size) for v in use]
    k.ghost().mesh(mat, pts, [(at[a], n + at[a], n + at[b], at[b]) for a, b in rim])


_wide = {}


def advance(c, font):
    """How much the pen goes on after a letter, in sizes."""
    if (c, font) not in _wide:
        if c == " ":
            _wide[c, font] = 0.34
        else:
            p, _ = kit.letters(c, font, "LEFT")
            _wide[c, font] = float(p[:, 0].max()) + 0.07
    return _wide[c, font]


def star(cx, cz, r, inner=0.42, points=5, turn=90):
    out = []
    for i in range(points * 2):
        a, q = math.radians(turn + 180 * i / points), r if i % 2 == 0 else r * inner
        out.append((cx + math.cos(a) * q, cz + math.sin(a) * q))
    return out


def arc(cx, cz, r, a0, a1, n=12, squash=1.0):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * r, cz + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r * squash) for i in range(n + 1)]


def panel(k, mat, outline, y0=0.0, y1=0.8):
    """A box of sheet of any outline (x, z), convex."""
    k.ghost().prism(mat, outline, "y", y0, y1)


def marquee(k, w, h, words, mat="enamel_cream", ink="paint_black", trim="enamel_red", seed=0, deep=1.2, size=None, alive=0.5):
    """A lit board with black letters and a line of bulbs around, that looks to -y. Its lower edge is z = 0."""
    k.ghost().box(trim, -w / 2 - 1, 0, -1, w / 2 + 1, deep, h + 1)
    k.ghost().box(mat, -w / 2, -0.12, 0, w / 2, 0.05, h)
    bulbs(k, rect(w + 1.1, h + 1.1, 0, -0.55), 1.4, 0.26, seed, alive, -0.02)
    rows = words.split("\n")
    size = size or min(h / len(rows) * 0.7, w * 1.45 / max(len(r) for r in rows))
    for i, r in enumerate(rows):
        k.text(ink, r, 0, -0.12, h * (1 - (i + 0.5) / len(rows)) - size * 0.36, size)


def blade(k, high, wide, words, mat, color, font="COOPER", seed=0, lit=0.8, thick=2.0, size=None, z=0.0, bulb=True):
    """An upright sign with a letter over another, seen from both sides (-y and +y). It stands from z, in the middle of x."""
    k.ghost().box(mat, -wide / 2, -thick / 2, z, wide / 2, thick / 2, z + high, 0.4)
    k.collide(-wide / 2, -thick / 2, z, wide / 2, thick / 2, z + high)
    n = len(words)
    step = (high - 3) / n
    size = size or min(step * 0.95, wide * 0.8)
    for yaw in (0, 180):
        s = k.to(0, 0, z, yaw).to(0, -thick / 2 - 0.05)
        for i, c in enumerate(words):
            if c != " ":
                letters(s, c, 0, high - 1.5 - (i + 1) * step + (step - size * 0.72) / 2, size, color, font, lit, seed + i * 5)
        if bulb:
            bulbs(s, rect(wide - 0.9, high - 0.9, 0, 0.45), 1.7, 0.24, seed + yaw, 0.45)


SPRITES = {  # Little pictures of the screens and of the signs, by dots.
    "rocket": ("...1...", "..111..", "..121..", "..111..", ".11111.", ".1.1.1.", "..333.."),
    "fish": (".......", "1..111.", "1111121", "1111111", "1..111.", ".......", "4..4..4"),
    "tree": ("...1...", "..111..", ".11111.", "...2...", "...2...", "4444444", "......."),
    "heart": (".33.33.", "3333333", "3333333", ".33333.", "..333..", "...3...", "......."),
    "star": ("...2...", "...2...", "2222222", ".22222.", "..222..", ".22.22.", "2.....2"),
    "car": (".......", "..333..", ".33433.", "3333333", "3333333", ".2...2.", "......."),
    "sun": ("2..2..2", ".2222..", "..2222.", "2222222", ".22222.", "..222..", "2..2..2"),
    "cactus": ("...1...", ".1.1...", ".1.1.1.", ".111.1.", "...111.", "...1...", "2222222"),
}
DOTS = {"1": "neon_lime", "2": "neon_amber", "3": "neon_pink", "4": "neon_cyan"}


def sprite(k, name, x, z, size, y=0.0, lit=True, gap=0.12):
    """A drawing of 7 by 7 dots on a panel that looks to -y; z is its lower edge."""
    d = size / 7
    for j, line in enumerate(SPRITES[name]):
        run = 0
        while run < 7:
            c = line[run]
            end = run
            while end < 7 and line[end] == c:
                end += 1
            if c != ".":
                a, b = x - size / 2 + run * d, x - size / 2 + end * d - d * gap
                t = z + size - (j + 1) * d
                k.ghost().mesh(DOTS[c] if lit else "tube_off", [(a, y, t), (b, y, t), (b, y, t + d * (1 - gap)), (a, y, t + d * (1 - gap))], [(0, 1, 2, 3)])
            run = end
