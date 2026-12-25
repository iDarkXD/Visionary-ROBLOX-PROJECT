"""The toxic lake: its shore, its water and what people left around it. The shape of its ground is in basin.py.

Its water is the piece ToxicWater of the map, that stays: what is here goes over it.
"""

import math
from collections import defaultdict

import numpy as np

import base
import basin
import canal
import fences
import floors
import kit
import lib
import parts
import plan
import response
import shapes

B = None  # The basin, once build() needs it.
LEVEL = canal.LAKE
FILM = LEVEL + 0.045  # Over the piece of the map, and under the water of the canal.
MOUTH = tuple(canal.T.p[-1])
_, FLOW, _ = canal.T.at(canal.T.long)  # Where the canal pushes its water to.


# ------------------------------------------------------------------------------- Skins that follow a line of the ground


def clip(poly, k, value, sign):
    """The part of a polygon of (x, y, z, v...) where its number k is over a value, or under it."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        u, w = (a[k] - value) * sign, (b[k] - value) * sign
        if u >= 0:
            out.append(a)
        if u * w < 0:
            t = u / (u - w)
            out.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
    return out


class Skin:
    """Triangles that share their corners, by material and by quarter of the lake."""

    def __init__(self, k):
        self.k, self.parts = k, defaultdict(lambda: ({}, []))

    def add(self, mat, poly, up=0.0):
        if len(poly) < 3:
            return
        cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
        where, faces = self.parts[mat, int((cx - basin.WINDOW[0]) // 145), int((cy - basin.WINDOW[1]) // 145)]
        ids = []
        for p in poly:
            key = (round(p[0], 2), round(p[1], 2), round(p[2] + up, 3))
            i = where.setdefault(key, len(where))
            if i not in ids:
                ids.append(i)
        if len(ids) > 2:
            faces.append(tuple(ids))

    def done(self):
        g = self.k.ghost()
        for (mat, _, _), (where, faces) in sorted(self.parts.items()):
            if faces:
                g.mesh(mat, list(where), faces)


def bands(skin, tri, cuts):
    """A triangle of (x, y, z, v), in one piece for each stretch of v. cuts: (up to, material), the last one up to anything."""
    low = -1e9
    v0, v1 = min(p[3] for p in tri), max(p[3] for p in tri)
    for high, mat in cuts:
        if v1 > low and v0 < high and mat:
            poly = tri
            if v0 < low:
                poly = clip(poly, 3, low, 1)
            if v1 > high and len(poly) > 2:
                poly = clip(poly, 3, high, -1)
            skin.add(mat, poly)
        low = high


def grid(step, field, z, x0=None, y0=None, x1=None, y1=None):
    """Triangles over the ground, with a number at each corner."""
    a, b, c, d = basin.WINDOW
    xs, ys = np.arange(x0 or a + 2, (x1 or c - 2) + 0.1, step), np.arange(y0 or b + 2, (y1 or d - 2) + 0.1, step)
    p = [[(float(x), float(y), z(x, y), field(x, y)) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            q = p[i][j], p[i + 1][j], p[i + 1][j + 1], p[i][j + 1]
            yield from ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if (i + j) % 2 else ((q[0], q[1], q[3]), (q[1], q[2], q[3]))


# ------------------------------------------------------------------------------- The shore


def shore(k):
    """From the grass to under the water: bare earth, dry mud, the lines where the water stood, the crust that it left, and wet mud."""
    k = k.of("Lago orilla")
    n = lambda seed, step: (lambda x, y: float(basin.noise(seed, x, y, step)))
    wide, fine, tiny = n(511, 21), n(512, 7), n(513, 3)
    d = lambda x, y: B.far(x, y)

    def field(x, y):
        v = d(x, y)
        return v + (wide(x, y) * 2.4 + fine(x, y) * 1.3 + tiny(x, y) * 0.5) * min(1, max(0.15, v / 16))

    def edge(x, y):  # Where the skin ends, the ground of the map takes over: with an uneven line, and going down.
        c = B._at(B.canal, x, y)  # By the slabs of the canal it gets narrower, until there is none.
        return (basin.OUT - 7 + wide(x + 77, y) * 4 + fine(x, y + 50) * 3) * (1 - 0.86 * c) - 2 * c

    def own(x, y):
        """Not what the canal has already: its slabs."""
        s, v = canal.T.where(x, y)
        return s > canal.T.end + 3 or abs(v) > canal.T.cut(s)[0] + 1.0

    def z(x, y):
        out = d(x, y) - edge(x, y)
        return B.ground(x, y) - 0.9 * float(basin.smooth(-4, 1.5, out)) + 0.12 * float(basin.smooth(-12, -5, out))

    skin = Skin(k)
    lines = [(-0.8, "silt"), (0.9, "silt_wet"), (2.0, "crust"), (4.6, "silt_wet"), (5.2, "tide"), (5.9, "crust_old"), (9.6, "mud"), (10.3, "tide"), (11.1, "crust_old"), (15.6, "mud"), (16.3, "tide"), (17.0, "crust_old"), (26.6, "mud_dry"), (1e9, "land_grey")]

    def cut_at(x, y):  # The lines are wide here and there, and in between they are lost.
        thin = {"crust": 0.35 + 0.9 * wide(x, y + 300), "tide": -0.25 + 1.4 * fine(x + 90, y) + 0.6 * wide(x + 90, y), "crust_old": -0.2 + 1.3 * fine(x, y + 190) + 0.8 * wide(x, y + 700)}
        out, low = [], -1e9
        for high, mat in lines:
            if mat in thin:
                high = max(low, low + (high - low) * min(1.3, max(0, thin[mat] + 0.35)))
            out.append((high, mat))
            low = high
        return out

    step = 2.5
    for tri in grid(step, field, z):
        x, y = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
        if d(x, y) < -basin.IN or not own(x, y):
            continue
        out = [d(p[0], p[1]) - edge(p[0], p[1]) for p in tri]
        cuts = cut_at(x, y)
        if min(out) > 0:
            continue
        if max(out) > 0:  # Its outer edge follows a line, not the squares of the grid.
            q = clip([(*p, o) for p, o in zip(tri, out)], 4, 0, -1)
            for i in range(1, len(q) - 1):
                bands(skin, [q[0][:4], q[i][:4], q[i + 1][:4]], cuts)
        else:
            bands(skin, tri, cuts)
    skin.done()
    # What stops a player: tilted blocks, as the slopes are soft.
    s = 9.0
    x0, y0, x1, y1 = basin.WINDOW
    for x in np.arange(x0 + s, x1 - s, s):
        for y in np.arange(y0 + s, y1 - s, s):
            if -basin.IN - 5 < d(x, y) < min(basin.OUT - 2, edge(x, y) + 3) and own(x, y):
                a = np.array((s, 0, B.ground(x + s / 2, y) - B.ground(x - s / 2, y)))
                b = np.array((0, s, B.ground(x, y + s / 2) - B.ground(x, y - s / 2)))
                u = np.cross(a, b)
                u /= np.linalg.norm(u)
                a /= np.linalg.norm(a)
                m = np.eye(4)
                m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = a, np.cross(u, a), u, (x, y, B.ground(x, y) + 0.04)
                k.collide(-s / 2 - 0.2, -s / 2 - 0.2, -1.2, s / 2 + 0.2, s / 2 + 0.2, 0, matrix=m)
    plates(k)


def plates(k):
    """Mud that dried and broke: each plate is apart from the next, with its edges up."""
    g = k.ghost()
    rng = np.random.default_rng(520)
    s = 3.3
    x0, y0, x1, y1 = basin.WINDOW
    xs, ys = np.arange(x0, x1, s), np.arange(y0, y1, s)
    at = np.stack(np.meshgrid(xs, ys, indexing="ij"), 2) + rng.uniform(-0.42, 0.42, (len(xs), len(ys), 2)) * s
    groups = defaultdict(lambda: ([], []))
    for i in range(2, len(xs) - 2):
        for j in range(2, len(ys) - 2):
            c = at[i, j]
            d = B.far(*c)
            if not 5 < d < 25 or basin.noise(521, c[0], c[1], 26) < -0.12 + 0.5 * (d < 8) or B._at(B.canal, *c) > 0.1:
                continue
            poly = [(c[0] + a * s * 2, c[1] + b * s * 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for u in range(-2, 3):
                for v in range(-2, 3):
                    if (u or v) and len(poly) > 2:  # The half that is nearer to this one than to its neighbour.
                        o = at[i + u, j + v]
                        e, m = o - c, (o + c) / 2
                        poly = [q[:2] for q in clip([(*q, float((np.array(q) - m) @ e)) for q in poly], 2, 0, -1)]
            if len(poly) < 3:
                continue
            gap, curl = rng.uniform(0.05, 0.13), rng.uniform(0.02, 0.2)
            ring = [c + (np.array(q) - c) * (1 - gap) for q in poly]
            n = len(ring)
            pts, faces = groups["mud_plate" if d < 14 else "mud_dry", int(c[0] // 130), int(c[1] // 130)]
            o = len(pts)
            pts += [(*c, B.ground(*c) + 0.1)]
            pts += [(*(c + (q - c) * 0.62), B.ground(*q) + 0.1 + curl * 0.25) for q in ring]
            pts += [(*q, B.ground(*q) + 0.1 + curl) for q in ring] + [(*q, B.ground(*q) - 0.25) for q in ring]
            for a in range(n):
                b = (a + 1) % n
                faces += [(o, o + 1 + a, o + 1 + b), (o + 1 + a, o + 1 + n + a, o + 1 + n + b, o + 1 + b), (o + 1 + n + a, o + 1 + 2 * n + a, o + 1 + 2 * n + b, o + 1 + n + b)]
    for (mat, _, _), (pts, faces) in sorted(groups.items()):
        g.mesh(mat, pts, faces)


# ------------------------------------------------------------------------------- The water


def plume(x, y):
    """Where the canal pours: 0 at its mouth, 1 where one no longer sees it."""
    p = np.array((x, y)) - MOUTH
    a, b = float(p @ FLOW), float(p @ (-FLOW[1], FLOW[0]))
    b += 9 * math.sin(a / 31)  # It turns to one side and to the other.
    far = max(a, 0) / 150 + max(-a, 0) / 34
    return math.sqrt(far * far + (b / (30 + max(0, a) * 0.42)) ** 2) + 0.16 * float(basin.noise(530, x, y, 24)) + 0.09 * float(basin.noise(531, x, y, 9))


def water(k):
    """Over the light of the piece of the map: a film, darker the deeper, the stain of the canal, foam by the shore and scum that turns."""
    k = k.of("Lago agua")
    g = k.ghost()
    rng = np.random.default_rng(540)
    skin = Skin(k)
    flat = lambda up: (lambda x, y: FILM + up)
    a, b, c, e = basin.WATER
    box = (a + 4, b + 4, c - 4, e - 4)
    # One layer and not many, each number darker than the one before: the game puts transparent things one over the other in any order.
    top = len(base.LAKE) - 1

    def dark(x, y):
        v = 6.6 * float(basin.smooth(2, 66, -B.far(x, y))) + 1.3 * float(basin.noise(545, x, y, 37)) * min(1, max(0, -B.far(x, y) / 20)) + 0.7 * float(basin.noise(546, x, y, 12)) + 0.4 * float(basin.noise(547, x, y, 6))
        return min(top + 0.9, max(0.01, max(v, 0) + 7.5 * max(0, 1 - plume(x, y))))

    cuts = [(i + 1, f"lake_{i}") for i in range(top)] + [(1e9, f"lake_{top}")]
    for tri in grid(5.0, dark, flat(0), *box):
        far = [B.far(p[0], p[1]) - 9 * B._at(B.canal, p[0], p[1]) for p in tri]  # By the canal, up to its slabs.
        if min(far) > 1.4:
            continue
        if max(far) > 1.4:
            q = clip([(*p, o) for p, o in zip(tri, far)], 4, 1.4, -1)
            for i in range(1, len(q) - 1):
                bands(skin, [q[0][:4], q[i][:4], q[i + 1][:4]], cuts)
        else:
            bands(skin, tri, cuts)
    skin.done()
    z = FILM + 0.05

    def crumb(mat, x, y, r, up, long=1.0, turn=0.0, n=9):
        e = shapes.Noise(int(rng.integers(1 << 30)), (3.1, 0.8), (1.1, 0.5), around=20)
        c_, s_ = math.cos(turn), math.sin(turn)
        ring = []
        for i in range(n):
            q = 2 * math.pi * i / n
            u, v = math.cos(q) * r * long * (1 + 0.4 * e(20 * i / n)), math.sin(q) * r * (1 + 0.4 * e(20 * i / n))
            ring.append((x + u * c_ - v * s_, y + u * s_ + v * c_, z + up))
        g.mesh(mat, [(x, y, z + up), *ring], [(0, i + 1, (i + 1) % n + 1) for i in range(n)])

    # Foam that the wind of the plant pushes against the shore: more at the south and the east, close to it, in lines.
    line = B.line(-1.1, 0.8)
    for i, (x, y) in enumerate(line):
        if B._at(B.canal, x, y) > 0.3:
            continue
        thick = 0.5 + 0.5 * float(basin.noise(560, x, y, 28)) + 0.2 * ((x - 70) / 230 - (y + 720) / 190)
        for _ in range(rng.poisson(max(0, thick) * 1.9)):
            o = B.away(x, y) * (0.9 - abs(rng.normal(0, 1.5))) + rng.normal(0, 0.4, 2)
            t = math.atan2(*B.away(x, y)[::-1]) + math.pi / 2
            crumb(("foam_old", "foam_old", "foam_green", "scum_dark")[rng.integers(4)], x + o[0], y + o[1], rng.uniform(0.2, 0.75), 0.0012 * (i % 40), rng.uniform(1, 2.6), t)
    # Threads of scum that turn slowly around the middle.
    for i in range(46):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.25, 0.86)
        x0, y0 = 85 + math.cos(a) * r * 190, -720 + math.sin(a) * r * 128
        long = rng.uniform(0.12, 0.42)
        for j in range(int(26 * long / 0.3)):
            t = a + long * rng.normal(0, 0.45)
            q = r + 0.03 * math.sin(t * 5 + i) + rng.normal(0, 0.006)
            x, y = 85 + math.cos(t) * q * 190, -720 + math.sin(t) * q * 128
            if B.far(x, y) < -4:
                crumb("scum_dark" if i % 3 else "foam_old", x, y, rng.uniform(0.25, 0.8), 0.0012 * (j % 40), rng.uniform(1.5, 4.5), math.atan2(math.cos(t) * 128, -math.sin(t) * 190))
    # What comes up from the bottom: rings of clear bubbles, over the drums that leak.
    for x, y in LEAKS:
        for i in range(16):
            a, r = rng.uniform(0, 6.28), abs(rng.normal(0, 1.7))
            crumb("foam_green" if i % 3 else "glow_toxic", x + math.cos(a) * r, y + math.sin(a) * r, rng.uniform(0.1, 0.45), 0.006 + 0.0012 * i, 1, 0, 8)
        k.light(x, y, LEVEL + 1.4, (0.62, 0.95, 0.28), 0.25, 14)
    a, b, c, e = basin.WATER
    x, y = plan.LAKE[0], plan.LAKE[1]
    k.mark("Water", x, y, LEVEL, 0, level=LEVEL, kind="toxic", width=c - a, depth=e - b, piece="ToxicWater")


LEAKS = ((6, -668), (52, -640), (-28, -742), (118, -628), (206, -742), (92, -806))


def fan(k):
    """The mud that the canal brought, dropped as its water stopped: fingers that open from its mouth, some out of the water."""
    k = k.of("Lago orilla")
    g = k.ghost()
    rng = np.random.default_rng(550)
    side = np.array((-FLOW[1], FLOW[0]))
    for i, (turn, start, long, wide) in enumerate(((-58, 16, 44, 5.5), (-41, 24, 40, 5), (-24, 30, 52, 6), (-7, 40, 38, 5), (10, 30, 56, 6.5), (27, 26, 42, 5), (43, 20, 48, 6), (60, 15, 36, 5))):
        a = math.radians(turn)
        u = FLOW * math.cos(a) + side * math.sin(a)
        v = np.array((-u[1], u[0]))
        bend = shapes.Noise(570 + i, (14, 1.0), (5, 0.4))
        rag = shapes.Noise(590 + i, (7, 0.6), (2.6, 0.5))
        rows, n = [], int(long / 2)
        for j in range(n + 1):
            t = j / n
            p = np.array(MOUTH) + u * (start + long * t) + v * bend(j * 2) * 2.2
            w = wide * math.sin(math.pi * min(1, 0.12 + t * 0.88)) ** 0.7 * (1 + 0.3 * rag(j * 2)) + 0.3
            h = LEVEL + 0.62 * math.sin(math.pi * min(1, 0.1 + t)) ** 0.8 * (0.75 + 0.5 * rag(j * 2 + 60)) - 0.12
            rows.append([(*(p + v * w * e), LEVEL - 0.75 if abs(e) == 1 else LEVEL - 0.06 + (h - LEVEL) * f) for e, f in ((-1, 0), (-0.72, 0.1), (-0.35, 0.8), (0, 1), (0.35, 0.8), (0.72, 0.1), (1, 0))])
        m = 7
        faces = [(r * m + c, (r + 1) * m + c, (r + 1) * m + c + 1, r * m + c + 1) for r in range(n) for c in range(m - 1)]
        g.mesh("silt_wet" if i % 2 else "mud", [q for r in rows for q in r], faces)
        for r in rows[2:-1:2]:  # Reeds that lived on it for a time.
            if rng.random() < 0.6:
                x, y, z = r[3]
                canal.tuft(g, rng, x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), z, rng.uniform(1.2, 3.0), root=0.7)


# ------------------------------------------------------------------------------- What grew there


def around(rng, d0, d1, many, angle=None):
    """Places at some distance from the water."""
    line = B.line(0, 2.0)
    n = 0
    while n < many:
        x, y = line[rng.integers(len(line))]
        d = rng.uniform(d0, d1)
        x, y = np.array((x, y)) + B.away(x, y) * d + rng.uniform(-3, 3, 2)
        if B._at(B.canal, x, y) > 0.05 or not d0 - 3 < B.far(x, y) < d1 + 3 or any(math.hypot(x - a, y - b) < r for a, b, r in KEEP):
            continue
        n += 1
        yield float(x), float(y)


def lying(k, rng, x, y, yaw, high, z, tilt=84):
    """A dry tree that fell."""
    m = np.eye(4)
    m[:3, :3] = base.breakage.rotation((0, 1, 0), tilt)
    f = k.to(x, y, z, yaw).tilt(m)
    colliders = len(k.store.colliders)
    canal.dead_tree(f, rng, 0, 0, 0, high)
    del k.store.colliders[colliders:]
    k.to(x, y, z, yaw).collide(0, -0.6, -0.5, high * 0.5, 0.6, 0.7)


def growth(k):
    """Dead trees, on the shore and in the water that rose around them; reeds, rocks and drums."""
    k = k.of("Lago vegetación")
    g = k.ghost()
    rng = np.random.default_rng(600)
    spots = []
    for d0, d1, many, low, high in ((12, 38, 26, 13, 25), (-16, -4, 15, 11, 19)):
        for x, y in around(rng, d0, d1, many * 6):
            if len(spots) >= (26 if d0 > 0 else 41):
                break
            if all(math.hypot(x - a, y - b) > 15 for a, b in spots):
                spots.append((x, y))
                canal.dead_tree(k, rng, x, y, B.ground(x, y), rng.uniform(low, high))
    for x, y, yaw, high, up in ((-112, -768, 20, 21, 0.4), (150, -852, 100, 19, 0.3), (248, -775, 200, 22, 0.3), (60, -596, -80, 18, 0.2), (-30, -826, 70, 17, 0.4)):  # Those that fell, their tops in the water.
        lying(k, rng, x, y, yaw, high, B.ground(x, y) + up)
    beds = [(-70, -752), (-96, -716), (-60, -818), (22, -850), (110, -866), (200, -838), (262, -762), (276, -700), (212, -622), (182, -596), (128, -588), (44, -590), (-14, -612), (240, -650)]
    for i, (x, y) in enumerate(beds):  # Reeds: beds of them, all dry, and some alone.
        for _ in range(46):
            a, r = rng.uniform(0, 6.28), abs(rng.normal(0, 7.5))
            p, q = x + math.cos(a) * r * 1.5, y + math.sin(a) * r
            if -5 < B.far(p, q) < 7 and not any(math.hypot(p - a, q - b) < r * 0.7 for a, b, r in KEEP):
                canal.tuft(g, rng, p, q, B.ground(p, q), rng.uniform(2.2, 5.2) + max(0, LEVEL - B.ground(p, q)), root=0.6)
    for x, y in around(rng, -3, 34, 230):
        canal.tuft(g, rng, x, y, B.ground(x, y), rng.uniform(0.7, 2.4), root=0.5)
    for x, y in around(rng, -5, 9, 130):
        s = rng.uniform(0.8, 4.6) * (1 if rng.random() < 0.3 else 0.5)
        shapes.chunk(k, rng, "rock_wet" if B.far(x, y) < 3 else "rock", x, y, B.ground(x, y), s, s > 1.6, 0.25, 0.75, 0.3)
    for x, y in around(rng, 14, 38, 46):
        shapes.chunk(k, rng, "rock", x, y, B.ground(x, y), rng.uniform(0.5, 2.2), False, 0.25, 0.7, 0.3)
    drums(k, rng)


DRUMS = (  # x, y, turn, how it lies: s standing half sunk, l lying, f floating.
    (6, -668, 30, "f"), (10, -671, 120, "f"), (52, -640, 75, "f"), (-28, -742, 10, "f"), (118, -628, 160, "f"), (206, -742, 60, "f"), (92, -806, 95, "f"), (96, -802, 20, "f"),
    (-104, -742, 40, "l"), (-101, -738, 95, "l"), (-106, -734, 0, "s"), (-72, -806, 15, "l"), (-68, -811, 0, "s"), (34, -860, 60, "l"), (163, -853, 130, "l"), (166, -847, 0, "s"), (170, -851, 20, "l"), (258, -782, 80, "l"), (244, -642, 35, "l"), (238, -637, 0, "s"), (24, -603, 110, "l"),
)


def drums(k, rng):
    lay = np.eye(4)
    lay[1:3, 1:3] = [[0, -1], [1, 0]]
    for i, (x, y, a, how) in enumerate(DRUMS):
        name = "BarrelRust" if i % 3 else "Barrel"
        z = B.ground(x, y)
        if how == "f":
            k.to(x, y, LEVEL - 0.35 + 0.1 * (i % 3), a).tilt(lay).put(name, 0, 0, -1.8)
        elif how == "l":  # In the mud up to a third of it.
            k.to(x, y, z + 0.55, a).tilt(lay).put(name, 0, 0, -1.8)
        else:
            m = np.eye(4)
            m[:3, :3] = base.breakage.rotation((1, 0.4, 0), 14)
            k.to(x, y, z - 1.3, a).tilt(m).put(name, 0, 0, 0)
    for x, y, r in ((-103, -738, 4.5), (-70, -808, 4), (166, -850, 5), (241, -640, 4)):  # What came out of them.
        n = 24
        e = shapes.Noise(int(x * 3 + 900), (r * 0.7, 0.6), (r * 0.22, 0.4), around=2 * math.pi * r)
        ring = [(math.cos(6.283 * i / n) * (1 + 0.4 * e(6.283 * i / n * r)) * r, math.sin(6.283 * i / n) * (1 + 0.4 * e(6.283 * i / n * r)) * r) for i in range(n)]
        pts = [(x, y, B.ground(x, y) + 0.09)] + [(x + a * t, y + b * t, B.ground(x + a * t, y + b * t) + 0.09) for t in (0.5, 1) for a, b in ring]
        k.ghost().mesh("spill", pts, [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(i + 1, n + i + 1, n + (i + 1) % n + 1, (i + 1) % n + 1) for i in range(n)])
        k.mark("Hazard", x, y, B.ground(x, y), 0, kind="radiation", radius=round(r * 2))


# ------------------------------------------------------------------------------- What people left


def props(store):
    if "LakeBuoy" in store.props:
        return
    floors.props(store)
    response.props(store)
    fences.props(store)
    lib.load(store, "Locker", "Truck_1")
    p = kit.prop(store, "LakeBuoy")  # It floats at z = 0. Its number says which sample was taken there.
    g = p.ghost()
    g.lathe("plastic_orange", 0, 0, [(0, -1.1), (1.0, -0.9), (1.75, -0.2), (1.75, 0.5), (0.9, 1.0), (0, 1.0)], 14)
    g.lathe("steel_dark", 0, 0, [(1.72, 0.02), (1.95, 0.02), (1.95, 0.26), (1.72, 0.26)], 14)
    for i in range(3):
        a = 2 * math.pi * i / 3
        g.rod("rust", (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.95), (math.cos(a) * 0.2, math.sin(a) * 0.2, 4.3), 0.09, sides=6)
    g.rod("steel_yellow", (0, 0, 4.2), (0, 0, 4.9), 0.3, sides=8)
    g.rod("glass_dark", (0, 0, 4.9), (0, 0, 5.4), 0.22, 0.16, 8)
    shapes.plaque(p.to(0, 0, 2.6), 0, -0.52, 0, 0, 0.62)
    g.rod("rust", (0, 0, -1.0), (0.4, 0.2, -5.0), 0.08, sides=5)
    p.collide(-1.3, -1.3, -1, 1.3, 1.3, 1)
    p = kit.prop(store, "LakeFloat").ghost()  # A length of the boom: 3.4 long, with its skirt under the water.
    p.rod("plastic_orange", (-1.6, 0, 0), (1.6, 0, 0), 0.5, sides=10)
    for x in (-1.6, 1.6):
        p.rod("steel_dark", (x - 0.06, 0, 0), (x + 0.06, 0, 0), 0.54, sides=10)
    p.box("rubber", -1.6, -0.03, -1.5, 1.6, 0.03, -0.3)
    for name, words, mat, ink, high in (
        ("LakeSignWater", "TOXIC WATER\nDO NOT ENTER", "steel_yellow", "paint_black", 6.2), ("LakeSignMud", "DEEP MUD\nNO VEHICLES", "steel_red", "paint_white", 5.4), ("LakeSignFish", "NO FISHING\nNO DRINKING\nNO BATHING", "steel_yellow", "paint_black", 6.6),
    ):
        p = kit.prop(store, name)  # On two legs that go into the mud. It looks to -y.
        for x in (-2.5, 2.5):
            p.ghost().box("rust", x - 0.16, -0.1, -2.2, x + 0.16, 0.22, high + 1.6)
        parts.sign(p, words, 0, -0.1, high, 6.6, 3.0 if words.count("\n") < 2 else 3.6, 0, mat, ink)
        p.collide(-3.1, -0.3, -1, 3.1, 0.3, high + 1.4)
    p = kit.prop(store, "SampleRack")  # Bottles of the water, each with its colour: nobody took them to the laboratory.
    g = p.ghost()
    g.box("plastic_dark", -1.3, -0.6, 0, 1.3, 0.6, 0.25, 0.04)
    for x in (-1.25, 1.25):
        g.box("plastic_dark", x - 0.05, -0.6, 0.2, x + 0.05, 0.6, 0.8)
    for i in range(5):
        for j in range(2):
            x, y = -0.96 + i * 0.48, -0.28 + j * 0.56
            if (i, j) in ((3, 0), (1, 1)):
                continue
            g.rod(("spill", "lake_5", "glow_toxic", "lake_1")[(i * 3 + j) % 4], (x, y, 0.24), (x, y, 0.72), 0.15, sides=8)
            g.rod("glass_clear", (x, y, 0.72), (x, y, 1.0), 0.15, 0.08, 8)
            g.rod("plastic_white", (x, y, 1.0), (x, y, 1.12), 0.09, sides=8)
    p = kit.prop(store, "LakeBoat")  # A flat boat of aluminium, 13 long, its bow to -y. The bottom is at z = 0.
    g = p.ghost()
    rings = []
    for y, w, low, high in ((-6.6, 0.9, 1.5, 2.5), (-4.6, 1.9, 0.5, 2.2), (-1.5, 2.3, 0.05, 1.9), (6.2, 2.2, 0.0, 1.8)):
        rings.append([(-w, y, high), (-w * 0.78, y, low), (w * 0.78, y, low), (w, y, high)])
    pts = [q for r in rings for q in r]
    quads = [(r * 4 + i, r * 4 + i + 1, r * 4 + i + 5, r * 4 + i + 4) for r in range(3) for i in range(3)] + [(0, 1, 2, 3), (15, 14, 13, 12)]
    g.mesh("steel_light", pts, quads)
    g.mesh("steel_light", [(x * 0.95, y * 0.985, z + 0.07) for x, y, z in pts], [q[::-1] for q in quads])
    for a, b in zip(rings, rings[1:]):
        for i in (0, 3):
            g.rod("steel_grey", a[i], b[i], 0.12, sides=6)
    g.rod("steel_grey", rings[0][0], rings[0][3], 0.12, sides=6)
    g.rod("steel_grey", rings[3][0], rings[3][3], 0.12, sides=6)
    for y in (-3.2, 0.6, 4.2):
        g.box("wood", -2.0, y - 0.5, 1.15, 2.0, y + 0.5, 1.3)
    p.collide(-2.1, -5.6, 0, 2.1, 6.2, 1.4)


def pier(k):
    """Of steel and planks, where the liquidators took their samples. The mud gave way under its second half."""
    k = k.of("Muelle del lago")
    props(k.store)
    x, y = PIER
    root = np.array((x, y)) + B.away(x, y) * 13
    yaw = math.degrees(math.atan2(-B.away(x, y)[1], -B.away(x, y)[0])) + 8  # Its x goes into the lake.
    f = k.to(*root, 0, yaw)
    g = f.ghost()
    rng = np.random.default_rng(610)
    at = lambda u, v: (f.m @ (u, v, 0, 1))[:2]
    deck = LEVEL + 2.9
    w = 3.6
    first = 40  # What still stands.
    ramp = B.ground(*at(-5.5, 0)) + 0.1
    g.hexa("planks_old", [(-6, -w, ramp - 0.8), (0.3, -w, ramp - 0.8), (0.3, w, ramp - 0.8), (-6, w, ramp - 0.8)], [(-6, -w, ramp), (0.3, -w, deck), (0.3, w, deck), (-6, w, ramp)])
    m = np.eye(4)
    a = math.atan2(deck - ramp, 6.3)
    m[:3, :3] = [[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]
    m[:3, 3] = (-6, 0, ramp)
    f.collide(-0.1, -w, -0.6, 6.4, w, 0, matrix=m)

    def leg(u, v, top, lean=0.0):
        z = B.ground(*at(u, v))
        g.rod("rust", (u, v, z - 1.2), (u + lean, v, top), 0.34, sides=10)
        g.lathe("bank_mark", u + lean * 0.4, v, [(0.37, LEVEL - 0.5), (0.4, LEVEL + 0.2), (0.37, LEVEL + 0.8)], 10)

    for u in (1.0, 11, 21, 31, 40):
        for v in (-w + 0.5, w - 0.5):
            leg(u, v, deck - 0.3)
        g.steel("rust", (u, -w, deck - 0.75), (u, w, deck - 0.75), 0.6, 0.7, 0.2)
        if B.ground(*at(u, 0)) < LEVEL - 1:
            g.beam("rust", (u, -w + 0.5, LEVEL + 0.3), (u, w - 0.5, deck - 0.9), 0.2)
    for v in (-w + 0.5, w - 0.5):
        g.steel("rust", (0, v, deck - 0.36), (first + 0.6, v, deck - 0.36), 0.4, 0.42, 0.14)
    gone, short = {13, 22}, {27, 28, 29}
    for i in range(int(first / 1.02)):  # Planks across.
        u = 0.4 + i * 1.02
        if i in gone:
            continue
        s = rng.uniform(-0.12, 0.12)
        far = rng.uniform(0.3, 1.0) if i in short else w + s + rng.uniform(-0.3, 0)  # Some broke by their middle.
        g.box("planks_old", u, -w + s, deck - 0.16, u + 0.92, far, deck + rng.uniform(-0.01, 0.05))
    for u0, u1, v in ((0, 0.4 + 27 * 1.02, w), (0.4 + 27 * 1.02, 0.4 + 30 * 1.02, 0.6), (0.4 + 30 * 1.02, first + 0.6, w)):  # Nobody falls by a plank that is missing.
        f.collide(u0, -w, deck - 0.5, u1, v, deck)
    parts.rail(f, [(0.6, w - 0.2), (12.4, w - 0.2)], deck, 3.4, mat="steel_yellow")
    parts.rail(f, [(21, w - 0.2), (39.6, w - 0.2)], deck, 3.4, mat="steel_yellow")
    parts.rail(f, [(0.6, -w + 0.2), (24, -w + 0.2)], deck, 3.4, mat="steel_yellow")
    # The half that gave way: its near end hangs from the last beam, and the far one is on the bottom.
    long = 26
    end = np.array((first + 1.2, 0))
    low = B.ground(*at(first + 1 + long * 0.96, 0)) + 0.3
    drop = math.asin(max(-0.47, (low - deck) / long))
    c, s_, r = math.cos(drop), math.sin(drop), math.radians(5)
    m = np.eye(4)
    m[:3, :3] = np.array([[c, 0, -s_], [0, 1, 0], [s_, 0, c]]) @ np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]])
    m[:3, 3] = (end[0] - 0.9, 0, deck - 0.12)
    t = f.tilt(m)
    h = t.ghost()
    for v in (-w + 0.5, w - 0.5):
        h.steel("rust", (0, v, -0.36), (long, v, -0.36), 0.4, 0.42, 0.14)
    for i in range(int(long / 1.02)):
        if rng.random() < 0.8:
            h.box("planks_old", 0.2 + i * 1.02, -w + rng.uniform(-0.2, 0.2), -0.16, 1.12 + i * 1.02, w, rng.uniform(0, 0.06))
    for u in (0.8, 9, 17, 25):
        h.steel("rust", (u, -w, -0.75), (u, w, -0.75), 0.6, 0.7, 0.2)
    parts.rail(t, [(1, w - 0.2), (15, w - 0.2)], 0, 3.4, mat="steel_yellow", solid=False)
    t.collide(0, -w, -0.6, long, w, 0)  # Whoever is in the water gets out by it, as by a ramp.
    k.mark("Shore", *at(first + 14, 0), LEVEL, yaw + 180)
    # Of the samples: the arm with its winch, the table, and the bottles.
    a = f.to(39.1, w - 0.9, deck)
    q = a.ghost()
    q.box("steel_dark", -0.5, -0.5, 0, 0.5, 0.5, 0.2)
    q.rod("steel_yellow", (0, 0, 0.1), (0, 0, 5.2), 0.24, sides=8)
    q.beam("steel_yellow", (0, -0.4, 5.1), (0, 5.2, 6.0), 0.3)
    q.beam("steel_yellow", (0, 0, 3.4), (0, 2.6, 5.5), 0.2)
    q.rod("steel_dark", (-0.5, 0.0, 2.4), (0.5, 0.0, 2.4), 0.5, sides=12)
    q.rod("steel_light", (0, 0.45, 2.6), (0, 5.0, 5.9), 0.04, sides=4)
    q.rod("steel_light", (0, 5.0, 5.95), (0, 5.0, LEVEL - deck + 1.1), 0.04, sides=4)
    q.rod("steel_grey", (0, 5.0, LEVEL - deck + 1.2), (0, 5.0, LEVEL - deck - 0.6), 0.3, sides=10)
    f.put("FieldTable", 34.6, 1.7, deck + 0.05, 2)
    f.put("SampleRack", 33.4, 1.7, deck + 2.98, 8)
    f.put("Dosimeter", 35.9, 1.6, deck + 2.98, 30)
    f.put("MilitaryCrate", 24.4, 1.9, deck + 0.05, 4)
    f.mark("Container", 24.4, 1.9, deck + 0.05, 4, prop="MilitaryCrate")
    f.put("SampleRack", 18.6, 1.6, deck + 0.05, -20)
    f.put("GasMask", 8.6, 1.7, deck + 0.05, 70)
    f.put("LakeSignWater", -7.5, -w - 3.6, B.ground(*at(-7.5, -w - 3.6)), -90)
    # How high the water was: a staff with a mark at each foot, and it is far under the highest.
    u, v = 6.5, -w - 4
    z = B.ground(*at(u, v))
    g.box("paint_white", u - 0.35, v - 0.1, z - 1, u + 0.35, v + 0.1, 2.2)
    for i in range(int((2.0 - LEVEL + 1) / 0.5)):
        e = LEVEL - 1 + i * 0.5
        if e > z:
            g.box("paint_black" if i % 2 else "paint_red", u - 0.36, v - 0.12, e, u + (0.36 if i % 2 == 0 else 0), v - 0.09, e + 0.25)
    PLACES.append(("the end of the pier", (*at(37, -1.6), deck), k.zone))
    PLACES.append(("the middle of the pier", (*at(18, -1), deck), k.zone))
    # The boat, sunk by its stern.
    m = np.eye(4)
    m[:3, :3] = base.breakage.rotation((1, 0, 0), 11) @ base.breakage.rotation((0, 1, 0), 7)
    x, y = at(20, w + 5.4)
    k.to(x, y, LEVEL - 0.9, yaw + 74).tilt(m).put("LakeBoat", 0, 0, 0)
    g.pipe("rope", [(21, w - 0.2, deck + 0.4), (20.6, w + 1.2, deck - 1.6), (20.4, w + 2.2, LEVEL + 0.9)], 0.07, 5)


def station(k):
    """Where they measured the lake: one room on a slab, with what they did not take."""
    k = k.of("Estación de medición")
    props(k.store)
    x, y = PIER
    out = B.away(x, y)
    c = np.array((x, y)) + out * 34 + np.array((-out[1], out[0])) * -20
    yaw = math.degrees(math.atan2(out[1], out[0])) - 90  # Its front, -y, looks to the water.
    e = [B.ground(*((k.to(*c, 0, yaw).m @ (u, v, 0, 1))[:2])) for u in (-12, 0, 12) for v in (-9, 0, 9)]
    z = max(e) + 0.35
    KEEP.append((*c, 21))
    f = k.to(*c, z, yaw)
    g = f.ghost()
    W, D, H = 11.0, 7.5, 10.0
    f.box("bank", -W - 1.5, -D - 4.5, min(e) - z - 1.2, W + 1.5, D + 1.5, 0, 0.12)
    foot = min(B.ground(*((f.m @ (u, -D - 13, 0, 1))[:2])) for u in (-3, 0, 3)) - z - 0.1
    lean, low = math.atan2(-foot, 8.6), min(foot, min(e) - z) - 1.2
    f.hexa("bank", [(-3, -D - 13, low), (3, -D - 13, low), (3, -D - 4.4, low), (-3, -D - 4.4, low)], [(-3, -D - 13, foot), (3, -D - 13, foot), (3, -D - 4.4, 0), (-3, -D - 4.4, 0)], solid=False)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(lean), -math.sin(lean)], [math.sin(lean), math.cos(lean)]]
    m[:3, 3] = (0, -D - 13, foot)
    f.collide(-3, 0, -0.6, 3, 8.6 / math.cos(lean), 0, matrix=m)
    door, big = (W - 2.6, W + 2.8, 0, 8.8), (W - 9.4, W - 4.2, 3.6, 8)
    walls = (((-W, -D), (W, -D), [door, big]), ((W, -D), (W, D), [(4.5, 10.5, 3.8, 8)]), ((W, D), (-W, D), []), ((-W, D), (-W, -D), [(5, 10, 3.8, 8)]))
    for a, b, holes in walls:
        u = f.wall("clad_light", a, b, 0, H, 0.7, holes)
        long = math.dist(a, b)
        u.ghost().wall("steel_yellow", (0, -0.42), (long, -0.42), 0.9, 1.8, 0.14, [h for h in holes if h[2] < 2], solid=False)
        for x0, x1, z0, z1 in holes:
            if z0:
                parts.window(u.to((x0 + x1) / 2, 0, z0), x1 - x0, z1 - z0, 2, 2, solid=False)
        for i in range(int(long / 3.4)):
            shapes.stain(u.ghost(), ("bank_damp", "rust_run", "stained_dark")[i % 3], 1 + (long - 2) * (i + 0.5) / int(long / 3.4), 0.6 if i % 2 else H - 0.9, 1.6 + 0.5 * (i % 3), 1.4 + 0.5 * (i % 2), 6400 + i + int(long) * 7 + len(holes) * 40, -0.37)
    parts.doorway(f.to(0.1, -D), 5.4, 8.8, 0.7, "DoorGrey", 96)
    f.box("coping", -W - 0.9, -D - 2.6, H, W + 0.9, D + 0.9, H + 0.6)
    g.box("steel_dark", -W - 1.0, -D - 2.7, H + 0.12, W + 1.0, -D - 2.58, H + 0.62)
    for s in (-1, 1):  # What carries the eave.
        g.beam("steel_dark", (s * (W - 0.6), -D - 0.3, H - 2.2), (s * (W - 0.6), -D - 2.4, H - 0.05), 0.25)
    g.box("epoxy", -W + 0.35, -D + 0.35, 0, W - 0.35, D - 0.35, 0.05)
    g.box("ceiling_dark", -W + 0.35, -D + 0.35, H - 0.12, W - 0.35, D - 0.35, H)
    parts.sign(f, "LAKE MONITORING STATION", -6.9 + 0.0, -D - 0.35, 9.05, 7.6, 1.0, 0, "steel_navy")
    # Inside.
    f.put("FieldTable", -6.4, -D + 2.3, 0.05, 0)
    f.put("FieldRadio", -7.6, -D + 2.4, 2.98, 180)
    f.put("SampleRack", -5.0, -D + 2.2, 2.98, 12)
    f.put("Chair", -6.3, -D + 5.7, 0.05, 24)
    f.put("FieldTable", W - 2.3, 0.2, 0.05, 90)
    f.put("SampleRack", W - 2.4, -1.0, 2.98, 84)
    f.put("Dosimeter", W - 2.5, 1.4, 2.98, 110)
    f.put("Chair", W - 5.6, 0.0, 0.05, -70)
    for u, name in ((-4.2, "GearShelf"), (4.2, "Locker"), (6.6, "Locker")):
        v = D - 0.45 if name == "GearShelf" else D - 1.9
        f.put(name, u, v, 0.05, 0)
        f.mark("Container", u, v, 0.05, 0, prop=name)
    f.put("MapSheet", 1.2, 1.4, 0.06, 24)
    f.put("BoxOpen", -1.0, -1.2, 0.05, 40)
    f.put("GasMask", 2.2, -3.2, 0.05, 130)
    f.put("PanelLamp", 0, 0, H - 0.12)
    f.mark("Flicker", 0, 0, H - 0.12, prop="PanelLamp")
    shapes.disc(g, "grime", 0.6, -2.4, 3.6, 0.07, 641, 0.5, 22)
    shapes.disc(g, "spill_dry", W - 4.4, 0.4, 1.7, 0.08, 642, 0.5, 20)
    for name, u, v in (("the station, inside", 0, 0), ("the station, its table", -6, -1.5), ("the station, its east side", 6.5, 3)):
        PLACES.append((name, (*(f.m @ (u, v, 0, 1))[:2], z), k.zone))
    # Outside: the mast of the wind, the generator that ran out, and the drums that they filled.
    m = f.to(-W + 1.2, D - 1.2, H + 0.6)
    q = m.ghost()
    q.box("steel_dark", -0.6, -0.6, 0, 0.6, 0.6, 0.2)
    q.rod("steel_light", (0, 0, 0.1), (0, 0, 11), 0.16, 0.1, 8)
    q.beam("steel_light", (-1.6, 0, 9.4), (1.6, 0, 9.4), 0.12)
    for s in (-1, 1):
        q.rod("steel_dark", (s * 1.6, 0, 9.4), (s * 1.6, 0, 10.1), 0.07, sides=6)
    for i in range(3):
        a = 2 * math.pi * i / 3
        q.rod("steel_dark", (-1.6, 0, 10.05), (-1.6 + math.cos(a) * 0.7, math.sin(a) * 0.7, 10.05), 0.04, sides=5)
        q.ball("plastic_dark", -1.6 + math.cos(a) * 0.8, math.sin(a) * 0.8, 10.05, 0.2, 8, 4)
    q.box("plastic_orange", 1.2, -0.04, 9.95, 2.5, 0.04, 10.35)
    for a, b in ((-0.9, -5.0), (6.0, -0.6), (3.4, -9.2)):
        q.rod("steel_light", (0, 0, 7.2), (a if a > 0 else -0.2, b, 0.02), 0.035, sides=4)
    f.put("WasteDrum", W - 1.0 + 1.6 - 1.4, -D - 2.6, 0, 20)
    f.put("WasteDrum", W - 3.5, -D - 2.9, 0, 80)
    f.put("Jerrycan", -W + 1.6, -D - 2.4, 0, 70)
    f.put("AmmoBox", -W + 4.4, -D - 2.2, 0, 10)
    f.mark("Container", -W + 4.4, -D - 2.2, 0, 10, prop="AmmoBox")
    f.mark("Station", 0, -D - 3, 0, 0, title="LAKE MONITORING STATION")


def stuck(k):
    """The truck of the liquidators that came to pour what stops the dust: it went through the fence, and the mud kept it."""
    k = k.of("Camión del lago")
    x, y = TRUCK
    out = B.away(x, y)
    yaw = math.degrees(math.atan2(out[0], -out[1])) + 180 + 7  # Its front, -y, to the water.
    props(k.store)
    z = B.ground(x, y)
    m = np.eye(4)
    m[:3, :3] = base.breakage.rotation((1, 0, 0), 8.5) @ base.breakage.rotation((0, 1, 0), -5.5)
    f = k.to(x, y, z - 1.15, yaw)
    f.tilt(m).put("Truck_1", 0, 0, 0)
    f.mark("Vehicle", 0, 0, 1, 0, model="Truck_1", state="stuck")
    KEEP.append((x, y, 26))
    g = k.ghost()
    rng = np.random.default_rng(620)
    at = lambda u, v: (f.m @ (u, v, 0, 1))[:2]
    B_ = lambda u, v: B.ground(*at(u, v))

    def ridge(mat, path, wide, high, seed):
        """Mud that the wheels pushed to a side."""
        e = shapes.Noise(seed, (4, 0.8), (1.7, 0.5))
        rows = []
        for i, (u, v) in enumerate(path):
            d = np.subtract(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)])
            d = d / np.linalg.norm(d)
            s = math.sin(math.pi * min(1, max(0.06, i / (len(path) - 1)))) ** 0.4
            h, w = high * s * (1 + 0.4 * e(i * 1.2)), wide * (0.7 + 0.3 * s) * (1 + 0.25 * e(i * 1.2 + 40))
            rows.append([(*at(u - d[1] * w * q, v + d[0] * w * q), B_(u - d[1] * w * q, v + d[0] * w * q) + a) for q, a in ((-1, -0.3), (-0.5, h * 0.75), (0, h), (0.5, h * 0.7), (1, -0.3))])
        faces = [(r * 5 + c, (r + 1) * 5 + c, (r + 1) * 5 + c + 1, r * 5 + c + 1) for r in range(len(rows) - 1) for c in range(4)]
        up = np.cross(np.subtract(rows[1][0], rows[0][0]), np.subtract(rows[0][1], rows[0][0]))[2]
        g.mesh(mat, [q for r in rows for q in r], [q if up > 0 else q[::-1] for q in faces])

    for s in (-1, 1):  # The ruts, from the fence: two each wheel, with the mud between them pressed and wet.
        wave = lambda v: s * 3.7 + 1.4 * math.sin(v / 15) * min(1, max(0, (v - 12) / 14))
        for o, seed in ((-1.25, 1), (1.25, 2)):
            ridge("mud", [(wave(v) + o, v) for v in np.arange(9 if o * s < 0 else 1, 37, 1.6)], 0.62, 0.5, 6500 + seed + s)
        path = [(wave(v), v) for v in np.arange(8, 37, 1.6)]
        pts = [(*at(u + e, v), B_(u + e, v) + 0.07) for u, v in path for e in (-0.8, 0.8)]
        g.mesh("silt_wet", pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)] + [(2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i) for i in range(len(path) - 1)])
        # What it threw at both sides while its wheels turned, and the mud that shut around it.
        ridge("silt_wet", [(s * 5.5, v) for v in np.arange(-13, 13, 1.6)], 1.7, 1.5, 6520 + s)
        for j in range(2):  # Planks under the wheels: it did not work.
            q = f.to(s * 3.8 + rng.uniform(-0.3, 0.3), 14.4 + j * 3.4, 0, rng.uniform(-9, 9))
            b = q.m[:2, 3]
            q.ghost().box("planks_old", -1.7, -0.5, B.ground(*b) + 0.12, 1.7, 0.5, B.ground(*b) + 0.42)
    ridge("silt_wet", [(u, -13.6) for u in np.arange(-6, 6.4, 1.5)], 1.6, 1.2, 6530)
    # The cable of another that tried to pull it out, still tied to a stump.
    u, v = -13.0, 33.0
    zt = B_(u, v)
    a = at(u, v)
    g.rod("bark_dead", (*a, zt - 1), (*a, zt + 2.2), 1.25, 1.0, 9)
    k.collide(a[0] - 0.9, a[1] - 0.9, zt - 1, a[0] + 0.9, a[1] + 0.9, zt + 2.2)
    g.lathe("steel_light", a[0], a[1], [(1.12, zt + 0.8), (1.28, zt + 0.9), (1.28, zt + 1.1), (1.1, zt + 1.2)], 12)
    rear = (f.m @ np.vstack([np.hstack([m[:3, :3], np.zeros((3, 1))]), (0, 0, 0, 1)]) @ (0, 11.6, 2.4, 1))[:3]
    mid = [(*(np.array(rear[:2]) * (1 - t) + np.array(a) * t),) for t in (0.3, 0.55, 0.8)]
    path = [tuple(rear), *[(*q, B.ground(*q) + 0.1) for q in mid], (a[0] + 0.9, a[1] - 0.6, zt + 1.0)]
    g.pipe("steel_light", path, 0.08, 5)
    PLACES.extend((name, (*at(u, v), B_(u, v)), k.zone) for name, u, v in (("behind the truck", 0, 18), ("beside the truck", 10.5, 4)))
    # What they took down from it before they left on foot.
    for u, v, name, turn in ((10.5, 15, "MilitaryCrate", 25), (12.2, 19.5, "WoodenCrate", -14), ):
        b = at(u, v)
        f_ = k.to(*b, B.ground(*b) + 0.03, yaw + turn)
        f_.put(name, 0, 0, 0)
        f_.mark("Container", 0, 0, 0, prop=name)
    for u, v, name in ((7.2, 26.5, "HardHat0"), (8.4, 23, "GasMask"), (-9.4, 21, "Jerrycan")):
        b = at(u, v)
        k.put(name, *b, B.ground(*b) + 0.04, rng.uniform(0, 360))


def boom(k):
    """The floats with which they wanted to stop the stain. It broke in the middle: one half went to the shore."""
    k = k.of("Boyas del lago")
    props(k.store)
    rng = np.random.default_rng(630)
    g = k.ghost()
    lines = ([(-27, -620), (-14, -640), (-6, -662), (-7, -684), (-16, -700)], [(-93, -766), (-78, -757), (-66, -760), (-56, -772), (-52, -788), (-58, -800)])
    for line in lines:
        p = np.array(line, float)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        n = int(s[-1] / 3.75)
        last = None
        for i in range(n + 1):
            t = s[-1] * i / n
            a = np.array([np.interp(t, s, p[:, j]) for j in (0, 1)])
            b = np.array([np.interp(min(s[-1], t + 0.5), s, p[:, j]) - np.interp(max(0, t - 0.5), s, p[:, j]) for j in (0, 1)])
            z = max(LEVEL + 0.02, B.ground(*a) + 0.42)
            if last is not None:
                g.rod("rope", (*last[:2], last[2]), (*a, z), 0.07, sides=5)
            last = (*a, z)
            if rng.random() < 0.93:
                k.put("LakeFloat", *a, z, math.degrees(math.atan2(b[1], b[0])) + rng.uniform(-5, 5))
    for x, y, a, tilt in ((46, -700, 20, 6), (148, -668, -30, 10), (214, -706, 80, 5), (184, -786, 200, 12), (108, -752, 140, 7), (22, -792, 260, 9), (-52, -716, 10, 16)):
        m = np.eye(4)
        m[:3, :3] = base.breakage.rotation((math.cos(a), math.sin(a), 0), tilt)
        k.to(x, y, LEVEL + 0.05, a).tilt(m).put("LakeBuoy", 0, 0, 0)
    x, y = B.line(6.0, 2.0)[380 % len(B.line(6.0, 2.0))]  # One broke its chain.
    m = np.eye(4)
    m[:3, :3] = base.breakage.rotation((1, 0, 0), 68)
    k.to(x, y, B.ground(x, y) + 1.2, 200).tilt(m).put("LakeBuoy", 0, 0, 0)


def fence(k):
    """What the army put around it, with posts that go into the mud. There are ways through it, some on purpose."""
    k = k.of("Cerca del lago")
    props(k.store)
    g = k.ghost()
    rng = np.random.default_rng(640)
    line = B.line(37.0, 0.5)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    n = int(s[-1] / 9.0)
    spots = [np.array([np.interp(s[-1] * i / n, s, line[:, j]) for j in (0, 1)]) for i in range(n)]
    tx, ty = TRUCK
    sx, sy = np.array(PIER) + B.away(*PIER) * 34
    high = 6.4

    def state(p):
        """0: there is none, 1: it stands, 2: it fell."""
        x, y = p
        if B._at(B.canal, x, y) > 0.02 or math.hypot(x - sx, y - sy) < 44 or y > -536:
            return 0
        if abs(x - tx) < 15 and y > -620:
            return 2 if abs(x - tx) > 6 else 0
        v = float(basin.noise(641, x, y, 52))
        north = y > -650
        return 0 if v < (-0.55 if north else -0.02) else 2 if v < (-0.42 if north else 0.12) else 1

    kinds = [state(p) for p in spots]
    tops = []
    for p, how in zip(spots, kinds):
        z = B.ground(*p)
        out = B.away(*p)
        lean = out * (rng.normal(0, 0.28) if how == 1 else rng.uniform(4.6, 5.8) * rng.choice((-1, 1)))
        top = (*(p + lean), z + (high if how == 1 else rng.uniform(0.7, 2.0)))
        tops.append((np.array((*p, z)), np.array(top)))
        if how:
            f = (tops[-1][0] - tops[-1][1]) / np.linalg.norm(tops[-1][0] - tops[-1][1])
            g.rod("rust", tuple(tops[-1][0] + f * 1.6), top, 0.2, sides=6)
            if how == 1:
                k.collide(p[0] - 0.3, p[1] - 0.3, z - 1, p[0] + 0.3, p[1] + 0.3, z + high)
    for i in range(n):
        j = (i + 1) % n
        if kinds[i] != 1 or kinds[j] != 1:
            if kinds[i] and kinds[j]:  # Between one that stands and one that fell, only a wire.
                for t in (0.35, 0.95):
                    a, b = (tops[q][0] * (1 - t) + tops[q][1] * t for q in (i, j))
                    m = (a + b) / 2
                    m[2] = max(B.ground(m[0], m[1]) + 0.06, m[2] - 0.8)
                    g.rod("rust", tuple(a), tuple(m), 0.045, sides=4)
                    g.rod("rust", tuple(m), tuple(b), 0.045, sides=4)
            continue
        a0, a1, b0, b1 = *tops[i], *tops[j]
        for t in (0.04, 0.5, 0.97):
            g.rod("rust", tuple(a0 + (a1 - a0) * t), tuple(b0 + (b1 - b0) * t), 0.07, sides=4)
        q = [tuple(a0 + (a1 - a0) * 0.03), tuple(b0 + (b1 - b0) * 0.03), tuple(b0 + (b1 - b0) * 0.97), tuple(a0 + (a1 - a0) * 0.97)]
        l = float(np.linalg.norm(b0 - a0))
        g.mesh("wire_mesh", q, [(0, 1, 2, 3), (3, 2, 1, 0)], [[(0, 0), (l, 0), (l, high), (0, high)], [(0, high), (l, high), (l, 0), (0, 0)]])
        c, d = (a0 + b0) / 2, b0 - a0
        k.to(c[0], c[1], min(a0[2], b0[2]), math.degrees(math.atan2(d[1], d[0]))).collide(-l / 2, -0.15, 0, l / 2, 0.15, high)
        if i % 7 == 3:  # A sign on it, that looks to who comes.
            e = B.away(c[0], c[1])
            m = np.eye(4)  # It leans as the mesh does.
            u, up = d / np.linalg.norm(d), (a1 - a0) + (b1 - b0)
            u = u if np.cross(e, u[:2]) > 0 else -u
            up = up - u * (up @ u)
            up /= np.linalg.norm(up)
            m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = u, np.cross(up, u), up, (a0 + b0) / 2 - up * 2.0
            f = k.to(0, 0, 0, 0).tilt(m)
            f.put("SignZone", 0, 0, -0.2)
    for x, y, name in ((-128, -770, "LakeSignWater"), (-30, -868, "LakeSignFish"), (92, -882, "LakeSignWater"), (236, -852, "LakeSignFish"), (302, -772, "LakeSignWater"), (24 + 14, -566, "LakeSignMud"), (120, -560, "LakeSignFish"), (-74, -596, "LakeSignMud")):
        e = B.away(x, y)
        x, y = np.array((x, y)) + e * (43 - B.far(x, y))  # Out of the fence.
        e = B.away(x, y)
        k.put(name, x, y, B.ground(x, y), math.degrees(math.atan2(e[1], e[0])) + 90)


PLACES = []  # What walk.py has to reach: name, (x, y, height), zone.
PIER = (266, -680)  # Where it leaves the shore.
TRUCK = (8, -603)
KEEP = []


def build(k):
    global B
    B = basin.get()
    KEEP[:] = []
    PLACES[:] = []
    shore(k)
    water(k)
    fan(k)
    pier(k)
    station(k)
    stuck(k)
    boom(k)
    fence(k)
    growth(k)
