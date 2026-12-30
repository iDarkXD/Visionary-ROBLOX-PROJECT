"""Trunks, boards and cloth. In the tile of the log wall there are five trunks, with mud between them: each piece here takes the
grain of one of them, so that no joint of the image cuts it."""

import math

import numpy as np

import kit
import mats

BARK = ("log", "log", "log_red", "log_grey", "log_dark")
WORN = ("board", "board_grey", "board", "board_dark", "board_red")


def _band(i):
    """The part of the tile that has only wood, for a piece: from, and how much."""
    return 0.2 * (i % 5) + 0.035, 0.13


def _frame(start, end, up=(0, 0, 1)):
    start, end = np.array(start, float), np.array(end, float)
    axis = end - start
    long = np.linalg.norm(axis)
    axis /= long
    side = np.cross(axis, up)
    if np.linalg.norm(side) < 1e-3:
        side = np.cross(axis, (0, 1, 0))
    side /= np.linalg.norm(side)
    return start, axis, side, np.cross(side, axis), long


def log(k, rng, mat, start, end, r0, r1=None, sides=8, tip=0.0, bend=0.0, ends=True, solid=False):
    """A trunk, a bit bent. tip: how long its point is, at the end. Its cut ends show the wood."""
    r1 = r0 * 0.86 if r1 is None else r1
    start, axis, side, top, long = _frame(start, end)
    turn, seed = rng.uniform(0, 2 * math.pi), int(rng.integers(100))
    way = rng.uniform(0, 2 * math.pi)
    lean = math.cos(way) * side + math.sin(way) * top
    n = 3 if bend else 1
    at = [i / n for i in range(n + 1)]
    if tip:
        at = [t * (1 - tip / long) for t in at]
    rings = []
    for t in at:
        r = r0 + (r1 - r0) * t
        centre = start + axis * long * t + lean * bend * math.sin(math.pi * t)
        rings.append((t * long, centre, r))
    if tip:
        rings.append((long, start + axis * long, 0.08))
    scale = mats.scale(mat)
    low, wide = _band(seed)
    points, vs = [], []
    lumps = 1 + rng.uniform(-0.07, 0.07, sides)
    for _, centre, r in rings:
        for j in range(sides):
            a = turn + 2 * math.pi * j / sides
            points.append(centre + (math.cos(a) * side + math.sin(a) * top) * r * lumps[j])
    faces, uv = [], []
    half = sides / 2
    v = lambda j: (low + wide * (1 - abs((j % sides) - half) / half)) * scale  # There and back, for it to join behind.
    shift = seed * 1.37
    for i in range(len(rings) - 1):
        for j in range(sides):
            q = (j + 1) % sides
            faces.append((i * sides + j, i * sides + q, (i + 1) * sides + q, (i + 1) * sides + j))
            a, b = rings[i][0] + shift, rings[i + 1][0] + shift
            uv.append([(a, v(j)), (a, v(j + 1)), (b, v(j + 1)), (b, v(j))])
    # Counterclockwise from outside: side, top and axis are a right-handed frame turned around.
    if np.dot(np.cross(side, top), axis) < 0:
        faces, uv = [f[::-1] for f in faces], [u[::-1] for u in uv]
    k.mesh(mat, points, faces, uv)
    if ends:
        for i, out in ((0, False), (len(rings) - 1, True)):
            if tip and out:
                continue
            ring = [tuple(points[i * sides + j]) for j in range(sides)]
            if (np.dot(np.cross(side, top), axis) > 0) != out:
                ring.reverse()
            c = seed * 0.61
            flat = [(c + math.cos(2 * math.pi * j / sides) * r0, c + math.sin(2 * math.pi * j / sides) * r0) for j in range(sides)]
            k.mesh("cut", ring, [tuple(range(sides))], [flat])
    if solid:
        block(k, start, start + axis * long, 2 * min(r0, r1) * 0.9)


def block(k, start, end, w, h=None, up=(0, 0, 1)):
    """Only the collider of a bar."""
    h = w if h is None else h
    start, axis, side, top, long = _frame(start, end, up)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = axis, -side, top, start
    k.collide(0, -w / 2, -h / 2, long, w / 2, h / 2, m)


def board(k, rng, mat, start, end, w, h, up=(0, 0, 1), solid=False, rough=0.0):
    """A plank from start to end, w wide and h thick, along the middle of it. rough: how uneven its ends are."""
    start, axis, side, top, long = _frame(start, end, up)
    a, b = w / 2, h / 2
    skew = rng.uniform(-rough, rough, 4) if rough else np.zeros(4)
    p = []
    for t, s0, s1 in ((0, skew[0], skew[1]), (long, skew[2], skew[3])):
        for u, v, e in ((-a, -b, s0), (a, -b, s1), (a, b, s1), (-a, b, s0)):
            p.append(start + axis * (t + e) + side * u + top * v)
    scale = mats.scale(mat)
    seed = int(rng.integers(100))
    low, wide = _band(seed)
    shift = seed * 0.83
    v0, v1 = low * scale, (low + min(wide, w / scale)) * scale
    e1 = v0 + min(h, v1 - v0)
    sides = [(0, 1, 5, 4, v0, v1), (2, 3, 7, 6, v1, v0), (1, 2, 6, 5, v0, e1), (3, 0, 4, 7, v0, e1)]
    faces, uv = [], []
    for i, j, q, r, x, y in sides:
        faces.append((i, j, q, r))
        uv.append([(shift, x), (shift, y), (shift + long, y), (shift + long, x)])
    faces += [(3, 2, 1, 0), (4, 5, 6, 7)]
    uv += [[(shift, v0), (shift + 0.3, v0), (shift + 0.3, e1), (shift, e1)]] * 2
    flip = np.dot(np.cross(side, top), axis) < 0
    if flip:
        faces, uv = [f[::-1] for f in faces], [u[::-1] for u in uv]
    k.mesh(mat, p, faces, uv)
    if solid:
        block(k, start, start + axis * long, w, h, up)


def deck(k, rng, x0, y0, x1, y1, z, mats_=WORN, w=1.25, thick=0.22, along="x", hole=None, solid=True, over=0.35):
    """A floor of boards, its top at z. hole: (x0, y0, x1, y1) that stays open."""
    n = max(1, round(((y1 - y0) if along == "x" else (x1 - x0)) / w))
    lo, hi = (y0, y1) if along == "x" else (x0, x1)
    step = (hi - lo) / n
    g = k.ghost()
    for i in range(n):
        a = lo + step * i
        spans = [((x0, x1) if along == "x" else (y0, y1))]
        if hole:
            h = hole if along == "x" else (hole[1], hole[0], hole[3], hole[2])
            if a + step * 0.5 > h[1] and a + step * 0.5 < h[3]:
                spans = [(spans[0][0], h[0]), (h[2], spans[0][1])]
        for s, e in spans:
            if e - s < 0.3:
                continue
            c, t = a + step / 2, z - thick / 2 + rng.uniform(-0.03, 0.0)
            s_, e_ = s - (rng.uniform(0, over) if s == spans[0][0] else 0), e + (rng.uniform(0, over) if e == spans[-1][1] else 0)
            p, q = ((s_, c, t), (e_, c, t)) if along == "x" else ((c, s_, t), (c, e_, t))
            board(g, rng, mats_[rng.integers(len(mats_))], p, q, step - rng.uniform(0.04, 0.12), thick)
    if solid:
        parts_ = [(x0, y0, x1, y1)]
        if hole:
            a, b, c, d = hole
            parts_ = [(x0, y0, x1, b), (x0, d, x1, y1), (x0, b, a, d), (c, b, x1, d)]
        for a, b, c, d in parts_:
            if c - a > 0.05 and d - b > 0.05:
                k.collide(a, b, z - thick, c, d, z)


def strap(k, at, axis, r, wide=0.32, mat="strap", sides=10):
    """An iron band around a trunk, where another one is held to it."""
    at, axis = np.array(at, float), np.array(axis, float)
    axis /= np.linalg.norm(axis)
    k.ghost().rod(mat, at - axis * wide / 2, at + axis * wide / 2, r, sides=sides, caps=True)


def joint(k, a, b, r, wide=0.5):
    """What holds two crossed trunks: a plate at each side with its bolts."""
    a, b = np.array(a, float), np.array(b, float)
    k.ghost().rod("strap", a, b, r, sides=6)


# ------------------------------------------------------------------------------- Cloth


def cloth(k, mat, grid, thick=0.09, uv=None, back=None, flip=False):
    """A sheet over a grid of points, [i][j]. It is seen from both sides. uv: in studs, or its own lengths. back: material of the other side."""
    p = np.asarray(grid, float)
    n, m = p.shape[:2]
    du, dv = np.gradient(p, axis=0), np.gradient(p, axis=1)
    normal = np.cross(du, dv)
    normal /= np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-9)
    if flip:
        normal = -normal
    if uv is None:
        a = np.concatenate([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=2), 0)])
        b = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), 1)], axis=1)
        uv = np.dstack([a.mean(1, keepdims=True).repeat(m, 1), b.mean(0, keepdims=True).repeat(n, 0)])
    at = lambda i, j: i * m + j
    q = [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for i in range(n - 1) for j in range(m - 1)]
    flat = np.asarray(uv, float).reshape(-1, 2)
    look = [[tuple(flat[v]) for v in f] for f in q]
    turn = lambda fs: [tuple(f[::-1]) for f in fs]
    outer, inner = p.reshape(-1, 3), (p - normal * thick).reshape(-1, 3)
    if flip:
        k.mesh(mat, outer, turn(q), turn(look))
        k.mesh(back or mat, inner, q, look)
    else:
        k.mesh(mat, outer, q, look)
        k.mesh(back or mat, inner, turn(q), turn(look))
    # The hem, all around.
    line = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    c = len(line)
    pts = np.vstack([[p[i, j] for i, j in line], [p[i, j] - normal[i, j] * thick for i, j in line]])
    faces = [(i, c + i, c + (i + 1) % c, (i + 1) % c) for i in range(c)]
    around = [(tuple(uv[i][j])) for i, j in line]
    look = [[around[i], around[i], around[(i + 1) % c], around[(i + 1) % c]] for i in range(c)]
    if not flip:
        faces, look = faces, look
    else:
        faces, look = turn(faces), turn(look)
    k.mesh(mat, pts, faces, look)


def drape(k, rng, mat, a, b, z0, z1, tie=None, folds=5, deep=0.35, squeeze=0.45, side=0.0, n=None, back=None):
    """A curtain that hangs from the line a-b, given as (x, y), between the heights z1 and z0. tie: height where it is gathered, towards a or b by side."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    out = np.array([d[1], -d[0]]) / max(np.linalg.norm(d), 1e-6)
    n = n or folds * 4 + 1
    phase = rng.uniform(0, 6)
    rows = 9
    grid = []
    for i in range(n):
        t = i / (n - 1)
        line = []
        for j in range(rows):
            h = j / (rows - 1)
            z = z0 + (z1 - z0) * h
            near = math.exp(-(((z - tie) / ((z1 - z0) * 0.3)) ** 2)) if tie is not None else 0
            s = 1 - squeeze * near
            u = (t - 0.5 - side / 2) * s + 0.5 + side / 2 if tie is not None else t
            f = deep * (0.35 + 0.65 * (1 - h)) * math.sin(2 * math.pi * folds * t + phase) * (1 + 0.6 * near)
            q = a + d * u + out * f
            line.append((q[0], q[1], z))
        grid.append(line)
    cloth(k, mat, grid, 0.07, back=back)


def rope(k, a, b, r=0.05, sag=0.0, mat="rope", n=5):
    """A straight cord, or one that hangs. It never makes a loop."""
    a, b = np.array(a, float), np.array(b, float)
    if not sag:
        k.ghost().rod(mat, a, b, r, sides=5, caps=False)
        return
    p = [a + (b - a) * t - np.array((0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, n + 1)]
    for q, s in zip(p, p[1:]):
        k.ghost().rod(mat, q, s, r, sides=5, caps=False)


def tilt(degrees, axis="x"):
    a, m = math.radians(degrees), np.eye(4)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        m[1:3, 1:3] = [[c, -s], [s, c]]
    else:
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    return m


def beam(k, rng, mat, x0, y0, z0, x1, y1, z1, solid=False):
    """A box of wood, with its grain along its longest side."""
    low, high = np.minimum((x0, y0, z0), (x1, y1, z1)), np.maximum((x0, y0, z0), (x1, y1, z1))
    size, c = high - low, (low + high) / 2
    a = int(np.argmax(size))
    p, q = c.copy(), c.copy()
    p[a], q[a] = low[a], high[a]
    b, d = [i for i in range(3) if i != a]
    if size[b] < size[d]:
        b, d = d, b
    up = np.zeros(3)
    up[d] = 1
    board(k, rng, mat, p, q, size[b], size[d], tuple(up), solid)
