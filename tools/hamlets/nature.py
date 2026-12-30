"""What grows in the towns, the snow, and the ground of their streets."""

import math

import numpy as np

import base  # noqa: F401
import kit
import shapes


def leaf(rng, c, out, size, long=1.0):
    n = np.array(out, float) + rng.normal(0, 0.42, 3)
    n /= np.linalg.norm(n)
    u = np.cross(n, (0, 0, 1)) + rng.normal(0, 0.3, 3)
    u -= n * (u @ n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    s = size * rng.uniform(0.7, 1.3)
    c = np.array(c, float)
    return [c - v * s * long, c + u * s * 0.75, c + v * s * long, c - u * s * 0.75]


def leaves(p, mat, some):
    if not some:
        return
    pts = [q for one in some for q in one]
    faces = []
    for i in range(len(some)):
        f = tuple(range(4 * i, 4 * i + 4))
        faces += [f, f[::-1]]
    p.mesh(mat, pts, faces)


def blades(p, rng, mat, n, high, spread, wide=0.1, bend=0.45):
    pts, faces = [], []
    for i in range(n):
        a, r = rng.uniform(0, 6.283), spread * math.sqrt(rng.random())
        c = np.array([r * math.cos(a), r * math.sin(a), -0.12])
        lean = np.array([math.cos(a), math.sin(a), 0]) * rng.uniform(0.1, bend)
        t = rng.uniform(0, 6.283)
        u = np.array([math.cos(t), math.sin(t), 0]) * wide * rng.uniform(0.7, 1.3)
        h = high * rng.uniform(0.5, 1)
        k = len(pts)
        pts += [c - u, c + u, c + lean * h * 0.4 + u * 0.7 + (0, 0, h * 0.6), c + lean * h * 0.4 - u * 0.7 + (0, 0, h * 0.6), c + lean * h + (0, 0, h)]
        for f in ((k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)):
            faces += [f, f[::-1]]
    p.mesh(mat, pts, faces)


def frond(some, c, a, long, drop, wide, n=6, up=0.5):
    """An arched leaf, as those of palms and ferns: pairs of quads."""
    d = np.array([math.cos(a), math.sin(a), 0])
    s = np.array([-d[1], d[0], 0])
    at = lambda t: np.array(c) + d * long * t + (0, 0, long * (up * t - drop * t * t))
    for i in range(n):
        t, u = i / n, (i + 1) / n
        w0, w1 = wide * math.sin(math.pi * (0.12 + 0.88 * t)), wide * math.sin(math.pi * min(1, 0.12 + 0.88 * u))
        p, q = at(t), at(u)
        for side in (1, -1):
            some.append([p, p + s * side * w0 - (0, 0, w0 * 0.45), q + s * side * w1 - (0, 0, w1 * 0.45), q])


def props(store):
    if "Tuft0" in store.props:
        return
    rng = np.random.default_rng(31)

    def new(name):
        return kit.prop(store, name).ghost()

    for i in range(3):
        blades(new(f"Tuft{i}"), rng, "weed", 16 + 5 * i, (2.0, 2.8, 1.5)[i], (0.7, 1.1, 1.5)[i])
        blades(new(f"Grass{i}"), rng, "weed_green", 18 + 5 * i, (2.2, 3.0, 1.6)[i], (0.8, 1.2, 1.6)[i])
    for i in range(3):
        p, some = new(f"Bush{i}"), []
        for j in range(8):
            a, t = j * 2.4, rng.uniform(0.3, 1.2)
            q = np.array([math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)]) * rng.uniform(1.8, 3.2)
            p.rod("bark_dead", (0, 0, -0.3), q, 0.11, 0.04, 4)
            for _ in range(9):
                some.append(leaf(rng, q * rng.uniform(0.4, 1.05) + rng.normal(0, 0.25, 3), q / 3, 0.45))
        leaves(p, ("ivy_dry", "ivy", "fern")[i], some)
    for i in range(3):  # Ferns and broad leaves of the jungle
        p, some = new(f"Fern{i}"), []
        for j in range(9 if i < 2 else 7):
            frond(some, (0, 0, 0.1), 2 * math.pi * j / (9 if i < 2 else 7) + rng.uniform(-0.2, 0.2), rng.uniform(2.4, 3.6) * (1 if i < 2 else 1.5), rng.uniform(0.7, 1.0), 0.5 if i < 2 else 1.15, 5, 1.0)
        leaves(p, "fern" if i != 1 else "ivy", some)
    for i in range(3):  # Palms
        p = new(f"Palm{i}")
        p.solid = True
        high, lean = (26, 32, 21)[i], (4, -3, 5)[i]
        prev = np.array([0, 0, -1.0])
        for j in range(8):
            t = (j + 1) / 8
            q = np.array([lean * t * t, lean * 0.4 * t * t, high * t])
            p.ghost().rod("bark", prev, q, 0.95 - 0.4 * (j / 8), 0.85 - 0.4 * (j / 8), 8, caps=False)
            prev = q
        green, dry = [], []
        for j in range(13):
            dead = j % 5 == 4 and i != 1
            frond(dry if dead else green, prev, 2 * math.pi * j / 13 + rng.uniform(-0.2, 0.2), rng.uniform(9, 12), 1.6 if dead else rng.uniform(0.75, 1.15), 1.5, 7, 0.1 if dead else rng.uniform(0.35, 0.8))
        leaves(p.ghost(), "palm_leaf", green)
        leaves(p.ghost(), "palm_dry", dry)
        for j in range(4):
            a = 1.6 * j
            p.ghost().ball("bark", prev[0] + math.cos(a) * 0.8, prev[1] + math.sin(a) * 0.8, prev[2] - 0.8, 0.55, 8, 5)
        p.collide(-0.9, -0.9, -1, 0.9, 0.9, high * 0.5)
    for i in range(3):  # Pines with snow and without it
        for snowy in (0, 1):
            p = new(f"Pine{'Snow' if snowy else ''}{i}")
            high = (38, 48, 30)[i]
            p.rod("bark", (0, 0, -1), (0, 0, high * 0.96), high * 0.021, 0.12, 7)
            tiers = 11
            for j in range(tiers):
                t = j / (tiers - 1)
                z, r, m = high * (0.17 + 0.76 * t), high * (0.2 * (1 - t) ** 0.85 + 0.018), 10
                pts, faces, turn = [(0, 0, z + high * (0.085 + 0.02 * (1 - t)))], [], rng.uniform(0, 6)
                for q in range(2 * m):
                    a = turn + math.pi * q / m
                    e = r * (rng.uniform(0.86, 1.14) if q % 2 == 0 else 0.52)
                    pts.append((math.cos(a) * e, math.sin(a) * e, z - high * (0.05 if q % 2 == 0 else 0) * (1.2 - t)))
                for q in range(2 * m):
                    faces += [(0, 1 + q, 1 + (q + 1) % (2 * m)), (0, 1 + (q + 1) % (2 * m), 1 + q)]
                p.mesh("pine_leaf", np.array(pts), faces)
                if snowy and rng.random() < 0.85:  # What lies on its branches
                    pts = np.array(pts)
                    axis = np.array([0, 0, pts[0][2]])
                    out = rng.uniform(0.55, 0.93, 2 * m) * np.where(np.arange(2 * m) % 2, 0.96, 0.9)
                    top = np.vstack([pts[:1] + (0, 0, 0.12), axis + (pts[1:] - axis) * out[:, None] + (0, 0, 0.16)])
                    p.mesh("snow", top, faces[::2])
            p.collide(-high * 0.02, -high * 0.02, -1, high * 0.02, high * 0.02, high * 0.6)
    for i in range(2):  # Broad trees of the dry lands, half alive
        p, some = new(f"Oak{i}"), []
        ends = []

        def branch(a, d, long, r, left):
            d = d / np.linalg.norm(d)
            b = a + d * long
            p.rod("bark_dead", a, b, r, r * 0.7, 7 if left > 2 else 5)
            if not left:
                ends.append(b)
                return
            for _ in range(3 if left > 1 else 2):
                branch(b - d * 0.05, d + rng.normal(0, 0.62, 3) + (0, 0, 0.1), long * rng.uniform(0.62, 0.84), r * 0.64, left - 1)
        branch(np.array([0, 0, -1.0]), np.array([0.05, 0.04, 1.0]), 11, 1.05, 3)
        for b in ends:
            if rng.random() < (0.85 if i == 0 else 0.35):
                for _ in range(11):
                    some.append(leaf(rng, b + rng.normal(0, 1.7, 3), rng.normal(0, 1, 3) + (0, 0, 0.6), 1.15))
        leaves(p, "ivy" if i == 0 else "ivy_dry", some)
        p.collide(-0.9, -0.9, -1, 0.9, 0.9, 11)
    for i in range(3):  # Corn, a bunch of plants of a row 6 long
        p, dry, stems = new(f"Corn{i}"), [], []
        for j in range(5):
            x, y, h = -2.4 + j * 1.2 + rng.uniform(-0.25, 0.25), rng.uniform(-0.3, 0.3), rng.uniform(5.5, 8)
            if i == 2 and rng.random() < 0.6:
                h *= 0.35
            top = (x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), h)
            p.rod("straw_old", (x, y, -0.2), top, 0.11, 0.05, 4, caps=False)
            for q in range(4 if h > 4 else 2):
                t = 0.25 + 0.2 * q
                c = np.array((x, y, 0)) * (1 - t) + np.array(top) * t
                frond(dry, c, rng.uniform(0, 6.28), rng.uniform(1.6, 2.6), rng.uniform(0.8, 1.4), 0.2, 3, 0.8)
        leaves(p, "corn", dry)


def ivy(k, long, high, seed=1, mat="ivy", much=1.0, y=-0.75):
    """A plant that climbs by a wall: x along it, its face at y, outside is -y."""
    rng = np.random.default_rng(seed)
    g, some = k.ghost(), []
    for i in range(max(3, int(long / 1.5))):
        x = rng.uniform(0.5, long - 0.5)
        h = high * rng.uniform(0.35, 1.0)
        pts, z = [(x, y - 0.04, -0.2)], 0
        while z < h:
            z += rng.uniform(1.0, 1.7)
            x = min(long - 0.2, max(0.2, x + rng.normal(0, 0.55)))
            pts.append((x, y - 0.06, min(z, high)))
        for a, b in zip(pts, pts[1:]):
            g.rod("bark_dead", a, b, 0.1, 0.08, 4, caps=False)
            for _ in range(int(6 * much)):
                t = rng.random()
                c = np.array(a) * (1 - t) + np.array(b) * t + (rng.normal(0, 0.55), 0, rng.normal(0, 0.3))
                some.append(leaf(rng, (min(long, max(0, c[0])), y - rng.uniform(0.08, 0.3), c[2]), (0, -1, 0.1), 0.72))
    leaves(g, mat, some)


def cover(k, x0, y0, x1, y1, z, seed=1, mat="ivy", n=60):
    """Leaves over a flat place: the edge of a roof, a wreck."""
    rng = np.random.default_rng(seed)
    leaves(k.ghost(), mat, [leaf(rng, (rng.uniform(x0, x1), rng.uniform(y0, y1), z + rng.uniform(0.05, 0.4)), (0, 0, 1), 0.65) for _ in range(n)])


# ------------------------------------------------------------------------------- The ground


def strip(k, mat, path, w, z=0.03, rough=1.2, seed=1, step=5.0):
    """A lane along a path, with uneven edges."""
    rng = np.random.default_rng(seed)
    pts = [np.array(path[0], float)]
    for a, b in zip(path, path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, round(np.linalg.norm(b - a) / step))
        pts += [a + (b - a) * (i + 1) / n for i in range(n)]
    out, m = [], len(pts)
    for i, p in enumerate(pts):
        d = pts[min(m - 1, i + 1)] - pts[max(0, i - 1)]
        d /= np.linalg.norm(d)
        s = np.array([-d[1], d[0]])
        a, b = (w / 2 + rng.uniform(-rough, rough) for _ in range(2))
        out += [(*(p + s * a), z), (*p, z + 0.004), (*(p - s * b), z)]
    faces = []
    for i in range(m - 1):
        q = 3 * i
        faces += [(q + 1, q + 4, q + 3, q), (q + 2, q + 5, q + 4, q + 1)]
    g, some = k.ghost(), 2 * max(8, int(90 / step))
    for i in range(0, len(faces), some):  # In stretches of 90: a block is not longer than that
        part = faces[i : i + some]
        a, b = min(min(f) for f in part), max(max(f) for f in part) + 1
        g.mesh(mat, out[a:b], [tuple(q - a for q in f) for f in part])


def patch(k, mat, x, y, r, z, seed=1, rough=0.45, stretch=1.0):
    shapes.disc(k, mat, x, y, r, z, seed, rough, 28, stretch)


def drift(k, x, y, rx, ry, high, seed=1, mat="snow", z=0.0):
    """A heap of snow with soft edges."""
    n = shapes.Noise(seed, (4, 0.5), (1.7, 0.3))
    shapes.heap(k, mat, (x - rx, y - ry, x + rx, y + ry), lambda a, b: max(-0.5, high * (1 - ((a - x) / rx) ** 2 - ((b - y) / ry) ** 2) * (1 + 0.35 * n(a + b + 99)) - 0.02), max(1.1, min(rx, ry) / 3.2), seed, 0.06, z - 0.02)


def street(k, half=210, w=16, seed=1, kind="farm"):
    """The main street: old asphalt with patches, cracks, holes and what is left of its paint. Along x."""
    rng = np.random.default_rng(seed)
    g = k.ghost()
    n = 14
    for i in range(n):
        x0, x1 = -half + 2 * half * i / n, -half + 2 * half * (i + 1) / n
        k.box("road_bad" if rng.random() < 0.3 else "road", x0, -w, -1.0, x1, w, 0.02)
    x = -half + 3
    while x < half - 8:
        if rng.random() < 0.72:
            l = rng.uniform(4, 8)
            for y in (-0.55, 0.55) if kind != "mine" else (0,):
                g.box("road_paint", x, y - 0.18, 0.02, x + l, y + 0.18, 0.035)
        x += 11
    for s in (-1, 1):
        x = -half + 1
        while x < half - 12:
            l = rng.uniform(8, 26)
            if rng.random() < 0.5:
                g.box("road_white", x, s * (w - 1.4) - 0.17, 0.02, min(half, x + l), s * (w - 1.4) + 0.17, 0.035)
            x += l + rng.uniform(1, 8)
        strip(k, {"snow": "snow_dirty", "farm": "dirt", "mine": "dirt_dark"}[kind], [(-half, s * (w + 0.3)), (half, s * (w + 0.3))], 3.4, 0.045, 0.9, seed + s)
    for i in range(16):
        x, y = rng.uniform(-half + 8, half - 8), rng.uniform(-w + 3, w - 3)
        r = rng.uniform(1.2, 3.4)
        patch(k, "tar" if i % 3 else "road_bad", x, y, r * 1.3, 0.028, seed * 40 + i, 0.4, rng.uniform(0.6, 1.2))
        if i % 3 == 1:
            patch(k, {"snow": "ice", "farm": "dirt", "mine": "dirt_dark"}[kind], x, y, r * 0.75, 0.034, seed * 50 + i, 0.4)
