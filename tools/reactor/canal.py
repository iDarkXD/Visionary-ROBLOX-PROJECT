"""The water of reactor 2: the pipes that bring it, the pump house, and the canal that takes it to the toxic lake.

The canal is dug: its water is at the level of the lake, five studs under the edge, so nothing falls and no step is
needed. A place in it is (s, v): how far from the outfall along its middle, and how far to its left. `Trench` knows the
shape of the cut at each s, for the land, the slabs, the water and what grows on it to agree.
"""

import math
import os

import numpy as np

import base
import kit
import parts
import plan
import shapes

LAKE = -4.1  # The top of ToxicLake, in the map.
HEAD = -363.0  # Where the wall of the outfall is.
HOLE = (-204, -540, -100, HEAD)  # What the ground of the plant leaves open; canal.py fills what is not canal.
BRIDGE = -495.0  # The trail of the map goes over here.
WALLS = (-420, -406)  # Under each of the two fences.
X = -160.0
X0, Y0, X1, Y1 = plan.FENCE[0] - plan.MARGIN, plan.FENCE[1] - plan.MARGIN, plan.FENCE[2] + plan.MARGIN, plan.FENCE[3] + plan.MARGIN


def ease(a, b, t):
    t = min(1, max(0, t))
    return a + (b - a) * t * t * (3 - 2 * t)


class Trench:
    def __init__(self):
        line = [np.array((X, HEAD - i), float) for i in range(0, 152, 2)]
        p = [np.array(q, float) for q in ((X, -513), (X, -588), (-132, -610), (-88, -668))]
        for i in range(1, 61):
            t = i / 60
            line.append((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t**3 * p[3])
        line = np.array([q for i, q in enumerate(line) if i == 0 or np.hypot(*(q - line[i - 1])) > 0.01])
        self.p = line
        self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
        self.long = float(self.s[-1])
        self.end = self.long - 34  # Where the concrete ends: from there on, mud and rocks.

    def at(self, s):
        s = min(self.long, max(0, s))
        p = np.array([np.interp(s, self.s, self.p[:, i]) for i in (0, 1)])
        a, b = (np.array([np.interp(s + e, self.s, self.p[:, i]) for i in (0, 1)]) for e in (-2, 2))
        d = (b - a) / np.hypot(*(b - a))
        return p, d, np.array((-d[1], d[0]))

    def cut(self, s):
        """Half width at the edge and at the bottom, and the height of both."""
        t = (s - self.long + 78) / 78
        return ease(17, 37, t), ease(17, 8, (s - 36) / 10) + ease(0, 18, t), 0.9 - ease(0, 3.0, t), -9.0

    def z(self, s, v):
        w, b, top, low = self.cut(s)
        v = abs(v)
        return low if v <= b else top if v >= w else low + (top - low) * (v - b) / (w - b)

    def on(self, s, v, up=0.0):
        """A point over the canal's own surface."""
        p, _, n = self.at(s)
        return (*(p + n * v), self.z(s, v) + up)

    def over(self, s, v, z):
        p, _, n = self.at(s)
        return (*(p + n * v), z)

    def where(self, x, y):
        """(s, v) of a place of the ground."""
        d = np.hypot(self.p[:, 0] - x, self.p[:, 1] - y)
        i = int(d.argmin())
        p, t, n = self.at(self.s[i])
        o = np.array((x, y)) - p
        return self.s[i] + float(o @ t), float(o @ n)


T = Trench()
_ground = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ground.npz"))["h"]


def natural(x, y):
    """The ground of the map, from its survey."""
    j, i = min(199.99, max(0, (x + 2000) / 20)), min(149.99, max(0, (1500 - y) / 20))
    a, b = int(j), int(i)
    u, v = j - a, i - b
    h = _ground
    z = float((h[b, a] * (1 - u) + h[b, a + 1] * u) * (1 - v) + (h[b + 1, a] * (1 - u) + h[b + 1, a + 1] * u) * v) - 0.15
    far = math.hypot(max(0, X0 - x, x - X1), max(0, Y0 - y, y - Y1))
    return ease(-0.04, z, far / (55 if z < 0 else 90))  # It meets the plant without a step.


def ground(x, y):
    """The ground that one sees: by the lake it has a shore of its own (basin.py)."""
    import basin

    return basin.get().ground(x, y) if basin.inside(x, y) else dug(x, y)


def dug(x, y):
    """What is left of the ground of the map when the canal is dug: smooth by its edges, and under its slabs."""
    return cut_land(x, y, natural(x, y))


def cut_land(x, y, z):
    if not (-290 < x < 30 and -760 < y < -340):
        return z
    s, v = T.where(x, y)
    if s < -6 or s > T.long + 40:
        return z
    w, b, top, low = T.cut(min(s, T.long))
    v = abs(v)
    if s > T.long:  # The fan of mud, that goes under the lake.
        return min(z, -7.2 - (s - T.long) * 0.1 + max(0, v - 30) * 0.35)
    if v < w + 2.2:
        return min(z, T.z(s, v) - (1.6 if s < T.end + 4 else 0.0) - (1.2 if v > w - 1 else 0))
    if s > T.end - 20:
        return min(z, top - 0.4 + (v - w) * 0.12)
    return z + (min(-0.25, z) - z) * max(0, 1 - (v - w) / 26)


# ------------------------------------------------------------------------------- Skins


def ragged(s, v, rs, rv, seed, rough=0.45, n=20):
    """A patch with an uneven edge, in the coordinates of the canal."""
    noise = shapes.Noise(seed, (3.1, 0.8), (1.1, 0.5), around=20)
    return [(s + math.cos(2 * math.pi * i / n) * rs * (1 + rough * noise(20 * i / n)), v + math.sin(2 * math.pi * i / n) * rv * (1 + rough * noise(20 * i / n))) for i in range(n)]


def skin(g, mat, s, v, rs, rv, seed, up=0.05, rough=0.45, n=20):
    """On the slope: rust, moss, damp. It bends with it."""
    ring = ragged(s, v, rs, rv, seed, rough, n)
    pts = [T.on(s, v, up)] + [T.on(s + (a - s) * q, v + (c - v) * q, up) for q in (0.5, 1) for a, c in ring]
    faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(i + 1, n + i + 1, n + (i + 1) % n + 1, (i + 1) % n + 1) for i in range(n)]
    g.mesh(mat, pts, faces)


def wet(s):
    """Half of the width of the water."""
    w, b, top, low = T.cut(s)
    return b + (w - b) * (LAKE - low) / (top - low)


def float_(g, mat, s, v, rs, rv, seed, z, rough=0.45, n=18, rim=None):
    """rim: the height of its edge, if it is a lump of foam and not a skin."""
    ring = ragged(s, v, rs, rv, seed, rough, n)
    side = 0 if mat == "water_deep" else max(0, max(abs(c) for _, c in ring) - wet(s) + 0.1) * (-1 if v > 0 else 1)  # It never leaves the water.
    v, ring = v + side, [(a, c + side) for a, c in ring]
    g.mesh(mat, [T.over(s, v, z)] + [T.over(a, c, z if rim is None else rim) for a, c in ring], [(0, i + 1, (i + 1) % n + 1) for i in range(n)])


def lobe(g, mat, s, v, rs, rv, h, z, seed, rough=0.4, n=18):
    """Mud that settled: its middle is out of the water."""
    ring = ragged(s, v, rs, rv, seed, rough, n)
    pts = [T.over(s, v, z + h)]
    for q, e in ((0.4, 0.86), (0.72, 0.5), (1, -0.4)):
        pts += [T.over(s + (a - s) * q, v + (c - v) * q, z + h * e) for a, c in ring]
    faces = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    for r in range(2):
        a, b = r * n + 1, (r + 1) * n + 1
        faces += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    g.mesh(mat, pts, faces)


def current(g, mat, rng, s, v, long, wide, z):
    """Foam drawn out by the water: many crumbs of it, close to one another in the middle."""
    for i in range(int(5 + long * 1.7)):
        r = min(0.62, wide * rng.uniform(0.08, 0.42))
        x = s + long * (0.5 + rng.normal(0, 0.24))
        float_(g, mat, x, v + rng.normal(0, 0.42) * wide, r * rng.uniform(1.0, 2.6), r, int(rng.integers(1 << 30)), z + 0.0015 * (i % 9), 0.38, 10)


def tuft(g, rng, x, y, z, high, mat="reeds", root=0.4):
    for i in range(rng.integers(5, 9)):
        a, l = rng.uniform(0, 6.28), high * rng.uniform(0.5, 1)
        d = np.array((math.cos(a), math.sin(a)))
        o = np.array((x, y)) + d * rng.uniform(0, 0.35)
        lean, w = d * l * rng.uniform(0.15, 0.5), np.array((-d[1], d[0])) * 0.09
        p = [(*(o - w), z - root), (*(o + w), z - root), (*(o + lean * 0.4 + w), z + l * 0.6), (*(o + lean), z + l), (*(o + lean * 0.4 - w), z + l * 0.6)]
        g.mesh(mat, p, [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)])


def dead_tree(k, rng, x, y, z, high):
    """Dry, with its bark gone."""
    g = k.ghost()

    def grow(p, d, l, r, left):
        q = p + d * l
        g.rod("bark_dead", tuple(p), tuple(q), r, r * 0.62, 7 if left > 1 else 5, caps=left == 0)
        if not left:
            return
        for _ in range(rng.integers(2, 4)):
            e = d + rng.normal(0, 0.5, 3) + (0, 0, 0.1)
            grow(q - d * l * rng.uniform(0, 0.3), e / np.linalg.norm(e), l * rng.uniform(0.5, 0.75), r * 0.55, left - 1)

    lean = np.array((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 1.0))
    grow(np.array((x, y, z - 0.8), float), lean / np.linalg.norm(lean), high * 0.42, high * 0.045, 3)
    for i in range(5):
        a = i * 1.257 + 0.3
        g.beam("bark_dead", (x, y, z + 0.6), (x + math.cos(a) * high * 0.13, y + math.sin(a) * high * 0.13, z - 0.4), high * 0.04)
    k.collide(x - 0.7, y - 0.7, z - 1, x + 0.7, y + 0.7, z + high * 0.5)


def rock(k, rng, x, y, z, size, solid=True):
    shapes.chunk(k, rng, "rock_wet" if rng.random() < 0.5 else "rock", x, y, z, size, solid, 0.25, 0.75)


# ------------------------------------------------------------------------------- The canal


def dig(k):
    """The land up to its edges, the slabs of its slopes, and what they stand."""
    g = k.ghost()
    hx0, hy0, hx1, hy1 = HOLE
    n = 44
    for i in range(n):  # The ground of the plant, from the hole of its tiles to the edge of the canal.
        y0, y1 = hy1 + (hy0 - hy1) * i / n, hy1 + (hy0 - hy1) * (i + 1) / n
        for side, x in ((1, hx1), (-1, hx0)):
            e = [np.interp(-y, -np.array([T.over(s, side * (T.cut(s)[0] + 1.4), 0)[1] for s in EDGE]), [T.over(s, side * (T.cut(s)[0] + 1.4), 0)[0] for s in EDGE]) for y in (y0, y1)]
            q = [(e[0], y0, 0), (x, y0, 0), (x, y1, 0), (e[1], y1, 0)]
            g.mesh("land", q, [(3, 2, 1, 0)] if side < 0 else [(0, 3, 2, 1)])
            k.collide(min(x, *e), y1, -2, max(x, min(e) if side > 0 else 0) if side > 0 else max(e), y0, 0)
    step = 6.0
    many = int(round(T.end / step))
    rng = np.random.default_rng(41)
    for i in range(many):
        s0, s1 = T.end * i / many, T.end * (i + 1) / many
        for side in (-1, 1):
            w0, b0, top0, low = T.cut(s0)
            w1, b1, top1, _ = T.cut(s1)
            wall = w0 - b0 < 1.5
            last = i > many - 4
            up = 0 if not last else -0.5 * (i - many + 4) * rng.uniform(0.3, 1.2)  # The last slabs sank.
            for za, zb, mat in ((LAKE - 0.9, None, "bank"), (LAKE - 0.9 - 9, LAKE - 0.9, "bank_wet")):
                q = []
                for s, w, b, top in ((s0, w0, b0, top0), (s1, w1, b1, top1)):
                    hi = top if zb is None else zb
                    lo = max(low, za)
                    f = lambda z: b + (w - b) * (z - low) / (top - low)
                    q.append([T.over(s, side * f(lo), lo + up), T.over(s, side * f(hi), hi + up)])
                p = [q[0][0], q[1][0], q[1][1], q[0][1]]
                g.mesh(mat, p, [(3, 2, 1, 0) if side < 0 else (0, 1, 2, 3)])
            # The edge: a beam of concrete that stands out of the grass.
            a, b_, c, d = (T.over(s, side * (w + o), 0) for s, w, o in ((s0, w0, -0.1), (s1, w1, -0.1), (s1, w1, 1.7), (s0, w0, 1.7)))
            lowr = [(*q_[:2], -2.2 + (up if last else 0)) for q_ in (a, b_, c, d)]
            high = [(*q_[:2], t + up) for q_, t in ((a, top0 + 0.02), (b_, top1 + 0.02), (c, top1 + 0.02), (d, top0 + 0.02))]
            if last and rng.random() < 0.3:
                continue
            pts = lowr + high
            faces = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            if side > 0:
                g.mesh("coping_old", pts, [f[::-1] for f in faces] if np.cross(np.subtract(b_, a)[:2], np.subtract(c, b_)[:2]) < 0 else faces)
            else:
                g.mesh("coping_old", pts, [f[::-1] for f in faces] if np.cross(np.subtract(b_, a)[:2], np.subtract(c, b_)[:2]) < 0 else faces)
            # What stops a player: the slope as a tilted block, and the edge.
            m0, m1 = np.array(T.over((s0 + s1) / 2, side * w0, top0)), np.array(T.over((s0 + s1) / 2, side * b0, low))
            _, t, nn = T.at((s0 + s1) / 2)
            x = np.array((*t, 0))
            across = (m0 - m1) / np.linalg.norm(m0 - m1)
            up_ = np.cross(x, across)
            if up_[2] < 0 or (abs(up_[2]) < 0.05 and up_[:2] @ nn * side > 0):
                up_ = -up_
            m = np.eye(4)
            m[:3, 0], m[:3, 1], m[:3, 2] = np.cross(across, up_), across, up_
            m[:3, 3] = (m0 + m1) / 2
            half, l = np.linalg.norm(m0 - m1) / 2, (s1 - s0) / 2 + 0.25
            k.collide(-l, -half, -1.2, l, half, 0, matrix=m)
            mid = T.over((s0 + s1) / 2, side * (w0 + 0.8), 0)
            k.to(mid[0], mid[1], 0, math.degrees(math.atan2(t[1], t[0]))).collide(-l, -0.9, -2, l, 0.9, top0)
    # The bed, with the mud that settled.
    for i in range(many + 5):
        s0, s1 = (T.long - 1) * i / (many + 5), (T.long - 1) * (i + 1) / (many + 5)
        q = [T.over(s, v * T.cut(s)[1], -9.0) for s, v in ((s0, -1), (s1, -1), (s1, 1), (s0, 1))]
        g.mesh("mud", q, [(3, 2, 1, 0) if np.cross(np.subtract(q[1], q[0])[:2], np.subtract(q[2], q[1])[:2]) < 0 else (0, 1, 2, 3)])
        mid, t, _ = T.at((s0 + s1) / 2)
        b = T.cut(s0)[1]
        k.to(*mid, 0, math.degrees(math.atan2(t[1], t[0]))).collide(-(s1 - s0) / 2 - 0.3, -b, -10.5, (s1 - s0) / 2 + 0.3, b, -9.0)


EDGE = np.linspace(0, 230, 116)


def weather(k):
    """What sixty years without care, and that water, did to the concrete."""
    g = k.ghost()
    rng = np.random.default_rng(43)
    slope = lambda s, t: ease(0, 0, 0) + T.cut(s)[1] + (T.cut(s)[0] - T.cut(s)[1]) * t  # t: 0 at the bottom, 1 at the edge.
    level = lambda s, z: slope(s, (z + 9) / (T.cut(s)[2] + 9))
    n = 0
    for side in (-1, 1):
        for s in np.arange(48, T.end - 6, 12.0):  # The joints between slabs, and the weeds that live in them.
            for a, b in ((0.0, 0.5), (0.5, 1.0)):
                q = [T.on(s + e, side * slope(s, t), 0.03) for e, t in ((-0.12, a), (0.12, a), (0.12, b), (-0.12, b))]
                g.mesh("bank_joint", q, [(0, 1, 2, 3), (3, 2, 1, 0)])
            for _ in range(2):
                v = side * slope(s, rng.uniform(0.62, 0.98))
                tuft(g, rng, *T.on(s, v), rng.uniform(0.7, 1.8))
        for s in np.arange(1, T.end - 4, 3.1):  # The mark of the level: a dark band with an uneven edge, and moss over it.
            z = LAKE + 0.35 + rng.uniform(-0.1, 0.35)
            n += 1
            skin(g, "bank_mark", s, side * level(s, z), rng.uniform(2.2, 3.6), 0.62, 1000 + n, 0.04, 0.3, 14)
            if rng.random() < 0.75:
                skin(g, "moss", s + rng.uniform(-1, 1), side * level(s, z + rng.uniform(0.3, 1.1)), rng.uniform(0.8, 2.6), rng.uniform(0.3, 1.0), 1400 + n, 0.06, 0.6, 14)
        for i in range(int(T.end / 5)):  # Damp and rust that ran down.
            s = rng.uniform(46, T.end - 8)
            t = rng.uniform(0.62, 0.9)
            n += 1
            skin(g, ("bank_damp", "bank_damp", "rust_run")[i % 3], s, side * slope(s, t), rng.uniform(0.5, 3.4 if i % 3 != 2 else 0.8), rng.uniform(1.0, 2.6), 2000 + n, 0.045, 0.5, 16)
        for i in range(34):  # Cracks
            s, t = rng.uniform(47, T.end - 8), 1.0
            path = [(s, t)]
            while t > 0.45 and len(path) < 9:
                s, t = s + rng.uniform(-1.3, 1.3), t - rng.uniform(0.05, 0.12)
                path.append((s, t))
            for (a, b), (c, d) in zip(path, path[1:]):
                q = [T.on(e, side * slope(e, f), 0.055) for e, f in ((a - 0.07, b), (a + 0.07, b), (c + 0.07, d), (c - 0.07, d))]
                g.mesh("bank_joint", q, [(0, 1, 2, 3), (3, 2, 1, 0)])
        for i in range(9):  # Where a slab broke, one sees the earth, and its pieces are below.
            s = rng.uniform(70, T.end - 10)
            if abs(T.at(s)[0][1] - BRIDGE) < 17:
                continue
            n += 1
            skin(g, "mud_dry", s, side * slope(s, rng.uniform(0.75, 0.95)), rng.uniform(1.6, 3.8), rng.uniform(1, 2.2), 2600 + n, 0.065, 0.5, 18)
            for _ in range(4):
                e = s + rng.uniform(-3, 3)
                x, y, z = T.over(e, side * level(e, LAKE + 0.4), LAKE - 0.8)
                shapes.chunk(k, rng, "bank", x, y, z, rng.uniform(1, 2.8))
        for i in range(int(T.end / 9)):  # Mud by the feet of the slopes.
            s = rng.uniform(44, T.long - 6)
            n += 1
            r = rng.uniform(0.9, 2.4)
            v = side * (level(min(s, T.end), LAKE) - r * 0.5)
            lobe(g, "mud", s, v, rng.uniform(3, 9), r, rng.uniform(0.15, 0.55), LAKE, 3000 + n)
            if rng.random() < 0.6:
                for _ in range(3):
                    tuft(g, rng, *T.over(s + rng.uniform(-2.5, 2.5), v + side * rng.uniform(-0.2, 0.7), LAKE + 0.2), rng.uniform(1.4, 3.4))
        for i in range(90):  # Dry grass over the edge.
            s = rng.uniform(2, T.end - 4)
            if abs(T.at(s)[0][1] - BRIDGE) < 16:
                continue
            v = side * (T.cut(s)[0] + 1.8 + abs(rng.normal(0, 1.3)))
            x, y = T.over(s, v, 0)[:2]
            tuft(g, rng, x, y, 0 if y > -540 else ground(x, y), rng.uniform(0.8, 2.4))


WATER = ["water_0", "water_1", *[f"glow_canal_{i}" for i in range(3)]]  # The last ones shine a bit: under them is the lake.


def water(k):
    """Dark and still. It takes the colour of the lake little by little: each stretch ends in tongues over the next."""
    g = k.ghost()
    rng = np.random.default_rng(44)
    z = LAKE + 0.12  # Over the piece of the lake, that in the map reaches under this end of the canal.
    half = lambda s: T.cut(s)[1] + (T.cut(s)[0] - T.cut(s)[1]) * (LAKE - T.cut(s)[3]) / (T.cut(s)[2] - T.cut(s)[3])
    far = T.long + 16
    # In the lake it ends as a tongue: by its sides, where the rocks are, it hardly comes out.
    tongue = lambda s, u: s if s < T.long - 6 else T.long - 6 + (s - T.long + 6) * (1 - 0.86 * abs(u) ** 2.4)
    cols = np.linspace(-1, 1, 25)

    def place(s, u):
        if s <= T.long:
            return T.over(s, u * (half(s) + 0.05), z)
        p, d, m = T.at(T.long)
        o = s - T.long
        return (*(p + d * o * (1 - 0.12 * u * u) + m * u * (half(T.long) + o * 0.55)), z)

    starts = [0.4, 146, *np.linspace(T.long * 0.66, T.long * 0.93, 3)]
    edges = []
    for i, s in enumerate(starts):
        e = shapes.Noise(60 + i, (4.2, 0.7), (1.3, 0.35))
        edges.append([s if i == 0 else s + 11 * e(u * 6 + 9) - (0 if i < 2 else 9 * u * u) for u in cols])
    e = shapes.Noise(77, (4.0, 0.7), (1.1, 0.4))
    edges.append([far + 11 * e(u * 6 + 9) - 16 * u * u for u in cols])
    edges = [[tongue(s, u) for s, u in zip(row, cols)] for row in edges]
    for i, mat in [*enumerate(WATER), (-1, "water_film")]:  # And over those that shine, a film.
        a, b = np.array(edges[i]), np.maximum(edges[i], edges[(i + 1) % len(edges)])
        lift = -0.05 if i > 1 else 0
        if i < 0:
            a, b = np.array(edges[2]), np.maximum.accumulate(np.array(edges[2:]), axis=0)[-1]
        elif i > 1:
            a = np.maximum.accumulate(np.array(edges[2 : i + 1]), axis=0)[-1]
            b = np.maximum(a, edges[i + 1])
        rows = max(3, int((b - a).max() / 6))
        pts = [(*place(a[c] + (b[c] - a[c]) * r / rows, cols[c])[:2], z + lift) for r in range(rows + 1) for c in range(len(cols))]
        w = len(cols)
        faces = [(r * w + c, (r + 1) * w + c, (r + 1) * w + c + 1, r * w + c + 1) for r in range(rows) for c in range(w - 1)]
        g.mesh(mat, pts, faces)
    k.mark("Water", *T.over(T.long / 2, 0, LAKE), 0, level=LAKE, kind="toxic")
    # Darker water in the deep, and what floats: brown foam by the slopes, green only where it comes out of the pipes.
    for i in range(30):
        s = rng.uniform(40, T.long - 10)
        float_(g, "water_deep", s, rng.uniform(-0.45, 0.45) * half(s), rng.uniform(7, 16), rng.uniform(2, 4.5), 4000 + i, z + 0.012 + 0.0008 * i)
    for i in range(int(T.long / 2.0)):
        s = rng.uniform(26, T.long - 14)
        near = rng.random() < 0.72
        side = rng.choice((-1, 1))
        v = side * (half(s) - rng.uniform(0.3, 1.6)) if near else rng.uniform(-0.75, 0.75) * half(s)
        current(g, "foam_old" if rng.random() < 0.8 else "scum_dark", rng, s, v, rng.uniform(4, 15), rng.uniform(0.25, 1.1) * (1 if near else 0.6), z + 0.045 + 0.0002 * i)
    for i in range(34):
        s = 5 + abs(rng.normal(0, 13))
        current(g, "foam_green" if i % 3 else "foam_old", rng, s, rng.uniform(-14, 14) * ease(1, 0.72, (s - 34) / 10), rng.uniform(3, 9), rng.uniform(0.4, 1.5), z + 0.08 + 0.0002 * i)
    for v in (-10.4, 0, 10.4):  # Where each pipe falls.
        for i in range(70):
            r = rng.uniform(0.12, 0.6)
            float_(g, "foam_fall" if i % 5 < 2 else "foam_green" if i % 5 == 2 else "foam_old", 9.6 + abs(rng.normal(0, 2.2)) - 0.8, v + rng.normal(0, 1.7), r * rng.uniform(1, 1.6), r, 4200 + i + int(v * 90), z + 0.2 + 0.003 * i, 0.35, 10, z + 0.06 + 0.0005 * i)
        k.light(*T.over(2.6, v, 0.6), (0.62, 0.95, 0.28), 0.25, 14)
    # Rubbish against the bars, and a few drums half sunk.
    for i in range(16):
        a = rng.uniform(-9, 9)
        s = HEAD - WALLS[1] - 2.2 - rng.uniform(0, 1.5)
        p = np.array(T.over(s, a, LAKE + rng.uniform(0, 0.4) * 0.4))
        q = p + (rng.uniform(-2.6, 2.6), rng.uniform(-0.9, 1.2), rng.uniform(-0.1, 0.8))
        g.rod("bark_dead", tuple(p), tuple(q), rng.uniform(0.08, 0.2), 0.05, 5)
    lay = np.eye(4)
    lay[1:3, 1:3] = [[0, -1], [1, 0]]
    for s, v, a in ((60, 9, 20), (96, -8.6, 75), (152, 7, 140), (176, -9, 10)):
        x, y, _ = T.over(s, v, 0)
        k.to(x, y, LAKE - 0.15, a).tilt(lay).put("Barrel", 0, 0, -1.8)


def outfall(k):
    """The wall under the pump house with the three pipes, and a walkway to look after them."""
    f = k.to(X, HEAD, 0, -90)  # Its x goes with the water; its y, to the east.
    g = f.ghost()
    f.box("bank", -2.6, -21, -10, 0, 21, 5.4, 0.15)
    g.box("coping_old", -3, -21.5, 5.4, 0.5, 21.5, 6.1)
    parts.rail(f, [(-0.6, -21), (-0.6, 21)], 6.1, 3.6)
    for s in (-1, 1):  # Wings, that hold the ground at both sides.
        f.box("bank", 0, s * 17, -10, 14, s * 19.6, 3.2, 0.12)
        g.box("coping_old", 0, s * 16.7, 3.2, 14.3, s * 19.9, 3.8)
    rng = np.random.default_rng(45)
    for i, v in enumerate((-10.4, 0, 10.4)):
        c = -0.1
        ring = [(math.cos(a) * r, math.sin(a) * r) for r in (3.5, 2.9) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
        for x0, x1, r in ((0, 4.6, 0), (0, 0.8, 0.7), (3.9, 4.6, 0.35)):  # The pipe, hollow, with its two flanges.
            pts = [(x, v + a * (1 + (r / 3.5 if j < 24 else 0)), c + b * (1 + (r / 3.5 if j < 24 else 0))) for x in (x0, x1) for j, (a, b) in enumerate(ring)]
            faces = []
            for j in range(24):
                n = (j + 1) % 24
                faces += [(j, n, 48 + n, 48 + j), (24 + n, 24 + j, 72 + j, 72 + n), (48 + j, 48 + n, 72 + n, 72 + j), (n, j, 24 + j, 24 + n)]
            g.mesh("rust", pts, faces)
        g.rod("pit_dark", (0.05, v, c), (0.1, v, c), 2.9, sides=24)
        f.collide(0, v - 3.3, c - 3.3, 4.6, v + 3.3, c + 3.3)
        # The water inside it, and how it falls: a sheet that opens, torn at its edges, with threads by its sides.
        g.box("water_1", 0.1, v - 2.5, c - 2.5, 4.6, v + 2.5, c - 1.35)
        if i == 2:  # This one hardly drips, behind its grate: it was closed too late.
            for a in np.arange(-2.6, 2.7, 0.65):
                h = math.sqrt(max(0, 2.95**2 - a * a))
                g.rod("steel_dark", (4.3, v + a, c - h), (4.3, v + a, c + h), 0.11, sides=6)
            for a in (-1.1, 1.1):
                h = math.sqrt(2.95**2 - a * a)
                g.rod("steel_dark", (4.3, v - h, c + a), (4.3, v + h, c + a), 0.11, sides=6)
        wide = (2.3, 2.3, 0.8)[i]
        for layer, (mat, o, few) in enumerate((("water_fall", 0, 1), ("foam_fall", 0.16, 0.55))):
            m = 14
            rows = [(4.55, c - 1.35), (5.9, c - 1.75), (7.2, c - 2.7), (8.2, LAKE + 0.6), (8.8, LAKE - 0.2)]
            for j in range(m):
                if rng.random() > few + 0.12:
                    continue
                a0, a1 = -1 + 2 * j / m, -1 + 2 * (j + 1) / m
                pts = []
                for r, (x, z_) in enumerate(rows):
                    s_ = wide * (1 + 0.05 * r)
                    pull = rng.uniform(0, 0.02) if r else 0
                    pts += [(x + o + rng.uniform(-0.05, 0.12) * (r > 0), v + s_ * a0 + pull, z_ + o * 0.5), (x + o + rng.uniform(-0.05, 0.12) * (r > 0), v + s_ * a1 - pull * 3 * r, z_ + o * 0.5)]
                g.mesh(mat, pts, [q for r in range(len(rows) - 1) for q in ((2 * r, 2 * r + 1, 2 * r + 3, 2 * r + 2), (2 * r + 2, 2 * r + 3, 2 * r + 1, 2 * r))])
        # Rust and slime under and around it.
        w = k.to(X, HEAD, 0, 0)
        face = f.to(0, v, 0, 90)  # Its -y looks with the water.
        noise = shapes.Noise(5000 + i, (3.1, 0.8), (1.1, 0.5), around=20)
        ringp = [(math.cos(6.283 * j / 26) * 4.6 * (1 + 0.3 * noise(20 * j / 26)), c - 0.4 + math.sin(6.283 * j / 26) * 4.4 * (1 + 0.25 * noise(20 * j / 26))) for j in range(26)]
        g.mesh("bank_damp", [(0.03, v, c - 0.4), *[(0.03, v + a, b) for a, b in ringp]], [(0, j + 1, (j + 1) % 26 + 1) for j in range(26)])
        for j in range(5):
            a = v + rng.uniform(-3.4, 3.4)
            g.box("rust_run" if j % 2 else "bank_mark", 0.02, a, LAKE, 0.06, a + rng.uniform(0.2, 0.7), rng.uniform(-2, 3))
    s = f.to(0.02, 0, 0, 90)
    parts.sign(s, "OUTFALL 2 - CONTAMINATED WATER", 0, 0, 4.4, 21, 1.5, 0, "steel_yellow", "paint_black")
    # The walkway, from bank to bank, before the fence.
    y = 25
    for a in (-1, 1):
        f.box("bank", y - 3.2, a * 17, -3, y + 3.2, a * 21, 1.3, 0.1)
        g.steel("rust", (y + a * 2.3, -17.5, 0.3), (y + a * 2.3, 17.5, 0.3), 0.9, 1.5, 0.3)
        parts.rail(f, [(y + a * 2.5, -20.5), (y + a * 2.5, 20.5)], 1.35, 3.6, mat="steel_yellow")
    f.box("grate", y - 2.6, -17.2, 1.1, y + 2.6, 17.2, 1.35)
    for a in (-1, 1):  # And how to get to it from the ground.
        f.box("bank", y - 2.6, a * 21, -1, y + 2.6, a * 23, 0.7)
    for a, u in ((-1, 12), (1, 12)):  # Ladders in the walls, for whoever fell.
        l = f.to(u + 5, a * 16.7, 0, 0 if a > 0 else 180)
        parts.ladder(l, 0, 0, -8.5, 1.0, 0, mat="steel_yellow")


def bars(k):
    """Under both fences: a wall across, with bars down to the bed. The fence stands on it."""
    for y in WALLS:
        f = k.to(X, y)
        g = f.ghost()
        f.box("bank", -21, -1.3, -1.4, 21, 1.3, 1.5, 0.1)
        g.box("coping_old", -21.4, -1.7, 1.5, 21.4, 1.7, 2.0)
        for s in (-1, 1):  # Its feet, on the slopes.
            f.prism("bank", [(s * 15.0, -1.3), (s * 21, -1.3), (s * 21, -4), (s * 13.2, -4)][:: 1 if s < 0 else -1], "y", -1.3, 1.3)
        for x in np.arange(-13.8, 13.9, 1.2):
            z = -9 if abs(x) < 8 else -9 + (abs(x) - 8) * 1.1
            g.rod("rust", (x, 0, z), (x, 0, -1.3), 0.17, sides=6, caps=False)
        for z in (-2.4, -5.2):
            h = 8 + (z + 9) / 1.1
            g.box("rust", -h, -0.2, z, h, 0.2, z + 0.4)
        f.collide(-15, -0.3, -9, 15, 0.3, -1.4)
        rng = np.random.default_rng(int(-y))
        for i in range(9):
            x = rng.uniform(-13, 13)
            for s in (-1, 1):
                g.box("rust_run" if i % 2 else "bank_mark", x, s * 1.33, -1.4, x + rng.uniform(0.15, 0.5), s * 1.36, rng.uniform(-0.6, 1.3))


def bridge(k):
    """Of the trail to the air base: two spans of concrete, wide enough for a truck."""
    f = k.to(X, BRIDGE)
    g = f.ghost()
    rng = np.random.default_rng(46)
    w = 9.5
    f.box("bank", -20.5, -w, -1.1, 20.5, w, 1.0)
    for s in (-1, 1):
        for y in (-6.5, 0, 6.5):  # Beams
            g.box("bank_wet", -17, y - 0.9, -2.7, 17, y + 0.9, -1.1)
        f.hexa("mud_dry", [(s * 20.5, -w, -1.2), (s * 33, -w - 1.5, -1.2), (s * 33, w + 1.5, -1.2), (s * 20.5, w, -1.2)][:: 1 if s > 0 else -1], [(s * 20.5, -w, 1.0), (s * 33, -w - 1.5, 0.03), (s * 33, w + 1.5, 0.03), (s * 20.5, w, 1.0)][:: 1 if s > 0 else -1])
        # The parapet: that of the north lost a piece, that somebody closed with a barrier.
        holes = [(-6, 5)] if s > 0 else []
        at = -20.5
        for a, b in [*holes, (20.5, None)]:
            f.box("bank", at, s * (w - 1.1), 1.0, a, s * w, 3.9, 0.1)
            g.box("coping_old", at, s * (w - 1.3), 3.9, a, s * (w + 0.2), 4.4)
            at = b
        for x in (-20.5, 20.5):
            f.box("bank", x - 1.3, s * (w - 1.6), -1, x + 1.3, s * (w + 0.5), 5.2, 0.15)
    for i in range(34):  # The trail that comes over it, beaten by feet and wheels.
        x = rng.uniform(22, 92)
        side = (-1) ** i
        r = rng.uniform(4, 8.5)
        y = 5 * math.sin(x / 23) * side * (x - 30) / 60 + rng.uniform(-3, 3)
        if x - r * 1.5 > 21.5:
            shapes.disc(f, "mud_dry" if i % 3 else "land_grey", side * x, y, r, 0.04 + 0.0012 * i, 5300 + i, 0.4, 24, 0.7)
    f.box("bank_wet", -1.2, -w - 0.6, -10, 1.2, w + 0.6, -1.1, 0.2)  # The pier, with its nose to the water.
    f.prism("bank_wet", [(-1.2, w + 0.5), (1.2, w + 0.5), (0, w + 2.6)], "z", -10, -1.6)
    for s in (-1, 1):
        f.box("bank_wet", s * 15.4, -w, -6, s * 20.5, w, -1.1)
    for i in range(5):  # The irons of the piece that fell, and the piece.
        x = -5 + i * 2.2
        g.pipe("rebar", [(x, w - 0.6, 1.0), (x + rng.uniform(-0.4, 0.4), w - 0.5 + rng.uniform(0, 0.8), 2 + rng.uniform(0, 0.9))], 0.08, 5)
    for x, y, s in ((-4, w + 3, 3.4), (2.5, w + 4.4, 2.6), (5, w + 2.6, 2.0)):
        shapes.chunk(k, rng, "bank", X + x, BRIDGE + y, LAKE - 1.4, s)
        shapes.footing(k, "bank_wet", X + x, BRIDGE + y, T.z(*T.where(X + x, BRIDGE + y)) - 0.3, LAKE - 1.1, s * 0.8, int(s * 10))
    f.put("Barrier", -0.4, w - 2.4, 1.0, 0)
    for i in range(16):  # Dirt that wheels left, and cracks.
        x, y = rng.uniform(-28, 28), rng.uniform(-6.5, 6.5)
        if abs(x) < 17:
            shapes.disc(f, "grime", x, y, rng.uniform(1.4, 3), 1.02 + 0.002 * i, 5200 + i, 0.5, 18)
    for s in (-1, 1):
        for i in range(8):
            x = rng.uniform(-17, 17)
            g.box("rust_run" if i % 2 else "bank_mark", x, s * (w + 0.01), 1 - rng.uniform(0.6, 2), x + rng.uniform(0.2, 0.6), s * (w + 0.05), 1.0 + rng.uniform(0, 1.6))
        g.box("steel_yellow", s * 20.5 - 0.9, -w - 0.56, 2.2, s * 20.5 + 0.9, -w - 0.5, 4.4)
        p = f.to(s * 22.8, -s * (w + 2.5), 0, 0 if s > 0 else 180)
        g_ = p.to(0, 0, 0, 90 if s > 0 else 90)
        p.ghost().rod("steel", (0, 0, 0), (0, 0, 7), 0.16, sides=8)
        shapes.plaque(p.to(0, 0, 0, 90), 0, -0.2, 6.2, 0, 1.5)


def ladders(k):
    """Irons in the slope, one side after the other, for whoever falls to get out."""
    g = k.ghost()
    for s in (50, 98, 170, T.end - 22):
        for side in (-1, 1):
            w, b, top, low = T.cut(s)
            n = 15
            for i in range(n):
                v = side * (b + (w - b) * (i + 0.5) / n)
                p, q = T.on(s - 1.2, v), T.on(s + 1.2, v)
                g.rod("steel_yellow" if i > 6 else "rust", (*p[:2], p[2] + 0.35), (*q[:2], q[2] + 0.35), 0.12, sides=6)
                for e in (p, q):
                    g.rod("rust", e, (*e[:2], e[2] + 0.35), 0.1, sides=5, caps=False)
            for e in (-1.4, 1.4):  # And something to hold at the top.
                a, c = T.on(s + e, side * (w - 0.6)), T.over(s + e, side * (w + 1.2), top)
                g.pipe("steel_yellow", [(*a[:2], a[2]), (*a[:2], top + 2.6), (*c[:2], top + 2.6), c], 0.12, 6)
            x, y, _ = T.over(s, side * (b + w) / 2, 0)
            k.mark("Ladder", x, y, low, 0, height=float(top - low), width=2.4)


def mouth(k):
    """Where it opens: the last slabs sank, and there are only rocks, mud, drums and dry trees."""
    g = k.ghost()
    rng = np.random.default_rng(47)
    slabs = shapes.over(k.store, "Canal", ("bank", "bank_wet", "coping_old"))  # As they sank.

    def bed(x, y):
        z = slabs(x, y)
        return ground(x, y) if z is None else max(z, ground(x, y))

    for i in range(150):  # Rocks: the big ones by the end of the slabs, fewer the farther.
        side = rng.choice((-1, 1))
        s = T.end - 16 + abs(rng.normal(0, 24))
        if s > T.long + 24:
            continue
        w = T.cut(min(s, T.long))[0]
        v = side * (w - 6 + rng.normal(0, 4.5))
        x, y, _ = T.over(min(s, T.long), v, 0)
        if s > T.long:
            _, d, _ = T.at(T.long)
            x, y = x + d[0] * (s - T.long), y + d[1] * (s - T.long)
        rock(k, rng, x, y, bed(x, y), rng.uniform(1.2, 5.4) * (1 if rng.random() < 0.4 else 0.6))
    for i in range(26):  # Mud, wet by the water and dry farther.
        side = rng.choice((-1, 1))
        s = rng.uniform(T.end - 18, T.long - 2)
        w = T.cut(s)[0]
        lobe(g, "mud" if i % 3 else "mud_dry", s, side * (w - rng.uniform(4, 13)), rng.uniform(4, 10), rng.uniform(2, 5), rng.uniform(0.2, 0.8), LAKE, 6000 + i, 0.5, 20)
    lay = np.eye(4)
    lay[1:3, 1:3] = [[0, -1], [1, 0]]
    for s, v, a, dz in ((T.end + 6, 21, 25, 0.8), (T.end + 13, 24, 70, 0.6), (T.end + 9, -20, 130, 0.7), (T.long - 6, -25, 40, 0.4), (T.long - 2, 12, 100, -0.3), (T.end + 2, -26, 10, 1.2)):
        x, y, _ = T.over(s, v, 0)
        k.to(x, y, LAKE + dz, a).tilt(lay).put("BarrelRust", 0, 0, -1.8)
    x, y, _ = T.over(T.end + 12, 27, 0)
    k.to(x, y, max(LAKE, ground(x, y)) - 0.7, 20).put("BarrelRust", 0, 0, 0)
    for s, v, h in ((T.end - 14, 34, 19), (T.end + 8, 42, 23), (T.end - 26, -33, 21), (T.end + 4, -43, 17), (T.long - 4, -47, 22), (T.end + 24, 48, 15), (T.end - 46, 31, 16)):
        x, y, _ = T.over(s, v, 0)
        dead_tree(k, rng, x, y, ground(x, y), h)
    for i in range(210):  # Reeds
        side = rng.choice((-1, 1))
        s = rng.uniform(T.end - 24, T.long)
        v = side * (T.cut(s)[0] + rng.normal(-2.5, 4))
        x, y, _ = T.over(s, v, 0)
        z = bed(x, y)
        if z > LAKE - 0.8:
            tuft(g, rng, x, y, z, rng.uniform(1.5, 4.4), root=1.2)
    for s in (T.end + 10,):
        k.mark("Shore", *T.over(s, 0, LAKE), 0)


# ------------------------------------------------------------------------------- Pump house


def house(k):
    """Of concrete, with the teal sheets of the plant. The water of reactor 2 enters by the north and leaves by the south."""
    _, _, cx, cy, w, d, h, _ = plan.BUILDINGS["pumps"]
    k = k.to(cx, cy, 0)
    hw, hd = w / 2, d / 2
    k.box("coping", -hw - 2, -hd - 2, -3, hw + 2, hd + 2, 0.6)
    f = k.to(0, 0, 0.6)
    g = f.ghost()
    rng = np.random.default_rng(48)
    row = lambda n, long, z0=11, wide=9, high=7: [(long * (i + 0.5) / n - wide / 2, long * (i + 0.5) / n + wide / 2, z0, z0 + high) for i in range(n)]
    sides = (((-hw, -hd), (hw, -hd), row(5, w)), ((hw, -hd), (hw, hd), [(7, 21, 0, 14), (30, 36, 0, 9.4), (40, 52, 11, 18)]), ((hw, hd), (-hw, hd), row(5, w)), ((-hw, hd), (-hw, -hd), row(3, d)))
    for a, b, holes in sides:
        u = f.wall("wall", a, b, 0, h - 3, 1.4, holes)
        q = u.ghost()
        long = math.dist(a, b)
        for x0, x1, z0, z1 in holes:
            if z0:
                parts.window(u.to((x0 + x1) / 2, 0, z0), x1 - x0, z1 - z0, 3, 2)
        low = [q_ for q_ in holes if q_[2] < 3]
        u.ghost().wall("stained_dark", (0, -0.85), (long, -0.85), -0.4, 3.4, 0.3, low, solid=False)
        at = 0
        q.box("clad", -0.5, -1.05, 19.6, long + 0.5, -0.7, h - 3)
        for x in np.arange(0, long + 1, long / max(1, round(long / 15))):  # Pillars
            if not any(x0 - 1 < x < x1 + 1 for x0, x1, *_ in holes):
                q.box("smooth", x - 0.9, -1.7, -0.4, x + 0.9, -0.7, h - 2.4)
        for i in range(int(long / 5)):
            x, z = rng.uniform(2, long - 2), rng.uniform(1, 18)
            if not any(x0 - 2.5 < x < x1 + 2.5 and z0 - 3 < z < z1 + 3 for x0, x1, z0, z1 in holes):
                shapes.stain(q, ("bank_damp", "stained_dark", "rust_run")[i % 3], x, z, rng.uniform(1, 4.5), rng.uniform(1, 4), 5400 + i + int(long) * 3, -0.74)
    f.box("coping", -hw - 1.6, -hd - 1.6, h - 3, hw + 1.6, hd + 1.6, h - 1.8)
    for a, b in (((-hw, -hd), (hw, -hd)), ((hw, -hd), (hw, hd)), ((hw, hd), (-hw, hd)), ((-hw, hd), (-hw, -hd))):
        f.wall("wall", a, b, h - 1.8, h + 0.4, 1.2)
    for x in (-26, 4, 28):
        g.box("vent", x - 4, 8, h - 1.8, x + 4, 16, h + 1.6, 0.15)
        g.lathe("steel_dark", x, 12, [(0, h + 1.6), (2.9, h + 1.6), (2.9, h + 2.2), (0, h + 2.2)][::1], 20)
    parts.sign(f, "PUMP HOUSE 2", 0, -hd - 1.05, 21.6, 26, 3, 0, "steel_navy")
    parts.sign(f.to(hw + 1.05, 0, 0, 90), "PUMP HOUSE 2", -16, 0, 21.6, 24, 3, 0, "steel_navy")
    e = f.to(hw, -hd + 14, 0, 90)  # The gate of the machines, half up, and the door.
    parts.frame(e, 14, 14, 1.8, "steel_yellow", 0.6, 0.3)
    e.box("steel_slate", -7, -0.3, 8.2, 7, 0.3, 14)
    for z in np.arange(8.4, 14, 0.8):
        e.ghost().box("steel_dark", -7, -0.42, z, 7, -0.3, z + 0.12)
    parts.doorway(f.to(hw, -hd + 33, 0, 90), 6, 9.4, 1.4, "DoorGrey", 84)
    # Inside: three pumps, each with its pipe to the outfall; the panels by the west wall.
    g.box("epoxy", -hw + 0.7, -hd + 0.7, 0, hw - 0.7, hd - 0.7, 0.05)
    g.box("ceiling_dark", -hw + 0.7, -hd + 0.7, h - 3.2, hw - 0.7, hd - 0.7, h - 3)
    for i, v in enumerate((-10.4, 0, 10.4)):
        f.put("FeedPump", v, -6, 0.05, -90)
        g.pipe("rust", [(v, -12, 3.1), (v, -20, 3.1), (v, -24, -0.7), (v, -hd - 3, -0.7)], 1.3, 14)
        g.pipe("pipe_white", [(v, -9.1, 7.4), (v, -9.1, 13), (v, 20, 13)], 0.85, 12)
        g.rod("steel_red", (v, 5, 13.7), (v, 5, 15.6), 0.16, sides=6)
        shapes.spokes(g, "steel_red", v, 5, 15.53, 1.3)
        g.lathe("steel_red", v, 5, [(1.3, 15.4), (1.5, 15.55), (1.3, 15.7), (1.1, 15.55), (1.3, 15.4)], 18)
    g.pipe("pipe_white", [(-30, 20, 13), (14, 20, 13)], 1.5, 16)
    for x in (-30, -22):
        g.pipe("rust", [(x, 20, 13), (x, 20, 17.4), (x, hd + 1, 17.4)], 1.6, 14)
    for i, name in enumerate(("PanelDials", "PanelMimicDead", "PanelSwitches", "PanelRecordersDead")):
        f.put(name, -hw + 0.7, -14 + i * 6.02, 0.05, 90)
    f.put("Lever", -hw + 1.6, 12, 0.05, 90)
    f.mark("Lever", -hw + 1.6, 12, 0.05, 90, does="pump house")
    f.put("PartsWall", 20, hd - 0.7, 0.05, 0)
    f.put("SupplyRack", 32, hd - 0.7, 0.05, 0)
    f.put("SupplyRack", -34, -hd + 0.7, 0.05, 180)
    f.put("ToolCart", 28, -hd + 2.4, 0.05, 180)
    f.mark("Container", 28, -hd + 2.4, 0.05, 180, prop="ToolCart")
    for i in range(3):
        f.put("Barrel", hw - 2.4, 12 + i * 2.8, 0.05)
    for x in (-24, 24):
        for y in (-12, 12):
            f.put("PanelLamp", x, y, h - 3.2)
    shapes.disc(g, "sludge", 4, -14, 7, 0.07, 71, 0.5, 26)
    # A lane from the car park of the visitors.
    k.box("gravel", hw + 2, -hd + 5, -1, 236, -hd + 23, 0.09)
    k.box("yard", hw + 2, -hd - 2, -1, hw + 26, hd + 2, 0.1)


# ------------------------------------------------------------------------------- Pipes


def pipes(k):
    """Two, from the cooling of reactor 2 to the pump house: over sleepers in the yard, and over the road on trestles."""
    g = k.ghost()
    rng = np.random.default_rng(49)
    xs = (-190, -182)
    r = 1.6
    start, low, high, road, end = 84, 3.4, 18.0, (-158, -238), -299
    broken = (-96, -78)
    k.box("bank", -200, start - 6, -2, -172, start + 10, 2.4, 0.2)  # They come out of the ground by here, from the ruin.
    k.ghost().box("coping_old", -200.4, start - 6.4, 2.4, -171.6, start + 10.4, 3.0)
    for i, x in enumerate(xs):
        path = [(x, start + 2, 2.6), (x, start + 2, 8), (x, start - 9, 8), (x, start - 9, low), (x, road[0], low), (x, road[0], high), (x, end, high)]
        for a, b in zip(path, path[1:]):
            if i == 0 and a[2] == low and b[2] == low:  # The one that burst.
                g.rod("rust", a, (x, broken[1], low), r, sides=16)
                g.rod("rust", (x, broken[0], low), b, r, sides=16)
                continue
            g.rod("rust" if i == 0 else "pipe_old", a, b, r, sides=16)
        for p in path[1:-1]:
            g.ball("rust" if i == 0 else "pipe_old", *p, r * 1.18, sides=14, rings=8)
        for y in range(-150, start - 14, 26):  # Flanges
            if not broken[0] - 2 < y < broken[1] + 2 or i:
                g.rod("steel_dark", (x, y, low), (x, y + 0.7, low), r + 0.45, sides=16)
        for y in range(-290, road[0] - 3, 26):
            g.rod("steel_dark", (x, y, high), (x, y + 0.7, high), r + 0.45, sides=16)
        if i:
            k.collide(x - r, road[0], low - r, x + r, start - 9, low + r)
        else:
            k.collide(x - r, road[0], low - r, x + r, broken[0], low + r)
            k.collide(x - r, broken[1], low - r, x + r, start - 9, low + r)
    x = xs[0]
    for y, d in ((broken[1], -1), (broken[0], 1)):  # Its ends: open, with petals of torn sheet, dark inside.
        g.rod("pit_dark", (x, y + d * 0.03, low), (x, y + d * 0.06, low), r * 0.9, sides=16)
        for j in range(9):
            a0, a1 = 2 * math.pi * j / 9, 2 * math.pi * (j + 0.8) / 9
            out, l = rng.uniform(1.0, 1.8), rng.uniform(1.0, 3.2)
            am = (a0 + a1) / 2
            p = [(x + math.cos(a) * r, y, low + math.sin(a) * r) for a in (a0, a1)] + [(x + math.cos(am) * r * out, y + d * l, low + math.sin(am) * r * out)]
            g.mesh("rust", p, [(0, 1, 2), (2, 1, 0)])
    m = np.eye(4)
    m[1:3, 1:3] = [[0.98, -0.17], [0.17, 0.98]]
    k.to(x - 7, broken[0] + 4, 1.7, 63).ghost().rod("rust", (-5, 0, 0), (5, 0, 0), r, sides=16)  # The piece that jumped.
    k.collide(x - 11, broken[0] - 1, 0, x - 3.4, broken[0] + 9, 3)
    c = (broken[0] + broken[1]) / 2
    for i, (mat, q) in enumerate((("spill_dry", 21), ("spill_dry", 17), ("spill", 13.5), ("spill", 9))):  # What came out, that nobody cleaned.
        shapes.disc(k, mat, x + 1, c - 2, q, 0.17 + i * 0.012, 5600 + i, 0.42, 40, 0.85)
    for i in range(40):
        shapes.disc(k, "foam_green" if i % 3 == 0 else "foam_old", x + rng.normal(0, 3.4), c + rng.normal(-1, 3.6), rng.uniform(0.15, 0.7), 0.215 + 0.001 * i, 5700 + i, 0.35, 12)
    g.mesh("water_fall", [(x - 1, broken[1] - 0.2, low - 1.0), (x + 1, broken[1] - 0.2, low - 1.0), (x + 1.1, broken[1] - 1.7, 1.2), (x - 1.1, broken[1] - 1.7, 1.2), (x + 1.2, broken[1] - 2.2, 0.2), (x - 1.2, broken[1] - 2.2, 0.2)], [(0, 1, 2, 3), (3, 2, 4, 5), (3, 2, 1, 0), (5, 4, 2, 3)])
    k.mark("Hazard", x, c, 0, 0, kind="radiation", radius=14)
    k.light(x, broken[1] + 1.5, low, (0.62, 0.95, 0.28), 0.3, 16)
    mid = sum(xs) / 2
    for y in range(-150, start - 14, 13):  # Sleepers
        if broken[0] - 1 < y < broken[1] + 1:
            continue
        k.box("bank", mid - 7, y - 0.9, -0.4, mid + 7, y + 0.9, low - r - 0.1, 0.08)
    for y in (road[0] + 0.0, -183, -218, road[1], -268):  # Trestles; those of the road stand off it.
        for s in (-1, 1):
            k.block("coping", mid + s * 6.6, y, -0.3, 2.4, 2.4, 0.9, 0.12)
            g.beam("rust", (mid + s * 6.6, y, 0.6), (mid + s * 5.2, y, high - r - 1.1), 0.9)
            k.collide(mid + s * 6 - 0.8, y - 0.6, 0, mid + s * 6 + 0.8, y + 0.6, high - 2)
        g.steel("rust", (mid - 7, y, high - r - 0.6), (mid + 7, y, high - r - 0.6), 0.9, 1.1, 0.3)
        for a, b in ((-1, 1), (1, -1)):
            g.beam("rust", (mid + a * 6.5, y, 1.6), (mid + b * 5.4, y, high - 4), 0.35)


def build(k):
    import controls
    import floors
    import lib

    controls.props(k.store)
    floors.props(k.store)
    lib.load(k.store, "ToolCart", "Lever")
    c = k.of("Canal")
    if "BarrelRust" not in k.store.props:
        p, q = k.store.props["Barrel"], kit.prop(k.store, "BarrelRust")
        new = k.store.props["BarrelRust"]
        for mat, group in p["solids"].items():
            new["solids"]["rust"] += list(group)
        new["colliders"] += list(p["colliders"])
    dig(c)
    weather(k.of("Canal suciedad"))
    water(k.of("Canal agua"))
    outfall(c)
    bars(c)
    bridge(k.of("Puente del canal"))
    ladders(c)
    mouth(k.of("Desembocadura"))
    house(k.of("Casa de bombas"))
    pipes(k.of("Tuberías del canal"))
