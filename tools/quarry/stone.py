"""Loose stones, crystals and lumps: what the minerals and the rubble are made of."""

import math

import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

import kit


def turned(rng):
    """Any turn at all."""
    q = rng.normal(size=4)
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def frame(axis, spin=0.0):
    """Three directions, the third one along the axis."""
    axis = np.array(axis, float)
    axis /= np.linalg.norm(axis)
    u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    c, s = math.cos(spin), math.sin(spin)
    return np.stack([u * c + v * s, v * c - u * s, axis], 1)


def hull(points):
    b = bmesh.new()
    for p in points:
        b.verts.new(p)
    out = bmesh.ops.convex_hull(b, input=list(b.verts))
    bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
    bmesh.ops.dissolve_limit(b, angle_limit=math.radians(9), verts=list(b.verts), edges=list(b.edges))
    b.normal_update()
    b.verts.index_update()
    p = np.array([v.co[:] for v in b.verts])
    f = [tuple(v.index for v in face.verts) for face in b.faces]
    b.free()
    middle = p.mean(0)
    good = []
    for face in f:
        q = p[list(face)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        good.append(face if n @ (q.mean(0) - middle) > 0 else face[::-1])
    return p, good


def chip(rng, size, many=13, square=0.55):
    """A broken piece of stone, with flat faces. square: 0 like a ball, 1 like a box."""
    p = rng.normal(size=(many, 3))
    p /= np.linalg.norm(p, axis=1)[:, None]
    q = p / np.abs(p).max(1)[:, None]
    p = p * (1 - square) + q * square
    p *= rng.uniform(0.78, 1, (many, 1))
    return hull(p * np.array(size, float) / 2)


_balls = {}


def ico(level):
    if level not in _balls:
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=level, radius=1)
        b.verts.index_update()
        _balls[level] = np.array([v.co[:] for v in b.verts]), [tuple(v.index for v in f.verts) for f in b.faces]
        b.free()
    return _balls[level]


def lump(rng, size, level=3, rough=0.22, cuts=9):
    """A whole stone: round, with flat places where it broke."""
    p, f = ico(level)
    p = p.copy()
    for _ in range(cuts):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        far = rng.uniform(0.62, 0.9)
        over = np.maximum(p @ n - far, 0)
        p -= n * over[:, None] * 0.92
    a = [rng.normal(size=3) * k for k in (2.2, 4.5, 8)]
    wave = sum(np.sin(p @ d + i) * w for i, (d, w) in enumerate(zip(a, (0.5, 0.3, 0.2))))
    p *= (1 + wave * rough * 0.5)[:, None]
    return p * np.array(size, float) / 2, f


def fill(rng, ends, side, floor, top, nx=20, ny=14, rough=0.12):
    """What fills a box up to its walls: a solid from its floor to a rough top, and the part of that top far from the walls.
    ends(z): its two x at a height. side(z): half of its width. floor(x), top(u, v): heights, u and v from 0 to 1."""
    up, down = [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = i / nx, j / ny
            z = top(u, v)
            if 0 < i < nx and 0 < j < ny:
                z += rng.uniform(-rough, rough)
            a, b = ends(z)
            up.append((a + (b - a) * u, side(z) * (2 * v - 1), z))
            a, b = ends(floor(a + (b - a) * u))
            x = a + (b - a) * u
            down.append((x, side(floor(x)) * (2 * v - 1), floor(x)))
    n, w = len(up), ny + 1
    cells = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(nx) for j in range(ny)]
    faces = [t for a, b, c, d in cells for t in ((a, b, c), (a, c, d))]
    faces += [tuple(q + n for q in c[::-1]) for c in cells]
    ring = [i * w for i in range(nx)] + [nx * w + j for j in range(ny)] + [i * w + ny for i in range(nx, 0, -1)] + [j for j in range(ny, 0, -1)]
    faces += [(a + n, b + n, b, a) for a, b in zip(ring, ring[1:] + ring[:1])]
    inner = [t for m, (a, b, c, d) in enumerate(cells) if 2 <= m // ny < nx - 2 and 2 <= m % ny < ny - 2 for t in ((a, b, c), (a, c, d))]
    p = np.array(up + down)
    return (p, faces), (p, inner)


def put(k, mat, shape, at=(0, 0, 0), turn=None):
    p, f = shape
    if turn is not None:
        p = p @ np.asarray(turn).T
    k.mesh(mat, p + np.array(at, float), f)


def groups(units):
    """Which solids of a prop hold each other: lists of their numbers. units: (points, faces)"""
    trees = [BVHTree.FromPolygons(p.tolist(), f) for p, f in units]
    low, high = np.array([p.min(0) for p, _ in units]), np.array([p.max(0) for p, _ in units])
    root = list(range(len(units)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    def within(i, j):  # One inside of the other does not cut its skin.
        q, n, _, _ = trees[j].find_nearest(units[i][0][0].tolist())
        return q is not None and (units[i][0][0] - np.array(q)) @ np.array(n) < 0 and ((low[i] >= low[j]) & (high[i] <= high[j])).all()

    for i in range(len(units)):
        for j in np.flatnonzero(((low <= high[i]) & (high >= low[i])).all(1)):
            if j > i and find(i) != find(int(j)) and (trees[i].overlap(trees[j]) or within(i, j) or within(j, i)):
                root[find(i)] = find(int(j))
    out = {}
    for i in range(len(units)):
        out.setdefault(find(i), []).append(i)
    return list(out.values())


def gather(entry, held=None, sink=0.12):
    """Moves what hangs in the air in a prop until it goes into the rest of it. held(points): whether something outside holds a solid;
    without it, the biggest group holds the others. Gives how many it moved."""
    where = [(mat, i) for mat, g in entry["solids"].items() for i in range(len(g))]
    get = lambda n: entry["solids"][where[n][0]][where[n][1]]
    parts_ = groups([(get(n)[1], get(n)[2]) for n in range(len(where))])
    if held is None:
        size = lambda g: np.prod(np.ptp(np.vstack([get(n)[1] for n in g]), 0))
        biggest = max(parts_, key=size)
        firm, loose = [biggest], [g for g in parts_ if g is not biggest]
    else:
        firm = [g for g in parts_ if any(held(get(n)[1]) for n in g)]
        loose = [g for g in parts_ if g not in firm]
    if not firm:
        return 0

    def tree(g):
        points, faces, m = [], [], 0
        for n in g:
            s = get(n)
            points.append(s[1])
            faces += [tuple(q + m for q in f) for f in s[2]]
            m += len(s[1])
        points = np.vstack(points)
        return points, BVHTree.FromPolygons(points.tolist(), faces)

    rest = [n for g in firm for n in g]
    moved = len(loose)
    while loose:
        points, whole = tree(rest)
        best = None
        for g in loose:
            mine_, own = tree(g)
            for p in mine_.tolist():
                q, _, _, d = whole.find_nearest(p)
                if best is None or d < best[0]:
                    best = d, np.array(q) - p, g
            close = points[((points >= mine_.min(0) - best[0]) & (points <= mine_.max(0) + best[0])).all(1)]
            for p in close.tolist():
                q, _, _, d = own.find_nearest(p)
                if d < best[0]:
                    best = d, p - np.array(q), g
        d, way, g = best
        way = way * (1 + sink / max(d, 1e-6)) if d > 1e-6 else way
        for n in g:
            mat, i = where[n]
            local, world, faces, uv = get(n)
            entry["solids"][mat][i] = (local + way, world + way, faces, uv)
        rest += g
        loose = [x for x in loose if x is not g]
    return moved


def crystal(k, mat, at, axis, long, r, rng, sides=6, tip=0.34, foot=0.75, flat=1.0):
    """A prism that ends in a point, a bit off its middle."""
    m = frame(axis, rng.uniform(0, 6.3))
    a = np.arange(sides) * 2 * math.pi / sides
    wide = r * rng.uniform(0.85, 1.12, sides) if sides > 4 else np.full(sides, r)
    ring = np.stack([np.cos(a) * wide, np.sin(a) * wide * flat], 1)
    high = long * (1 - tip) + r * rng.uniform(-0.25, 0.25, sides)
    p = [(*q * foot, 0) for q in ring] + [(*q, h) for q, h in zip(ring, high)] + [(*(rng.uniform(-0.18, 0.18, 2) * r), long)]
    f = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
    f += [(sides + i, sides + (i + 1) % sides, 2 * sides) for i in range(sides)]
    k.mesh(mat, np.array(p) @ m.T + np.array(at, float), f)


def double(k, mat, at, axis, long, r, rng):
    """Two pyramids by their base, with their points cut, as sulfur grows."""
    m = frame(axis, rng.uniform(0, 6.3))
    p, f = [], []
    levels = ((-0.5, 0.12), (-0.40, 0.34), (0, 1.0), (0.40, 0.34), (0.5, 0.12))
    for h, w in levels:
        p += [(math.cos(a) * r * w, math.sin(a) * r * w * 0.8, (h + 0.42) * long) for a in (0, math.pi / 2, math.pi, math.pi * 1.5)]
    for j in range(len(levels) - 1):
        f += [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for i in range(4)]
    n = len(p)
    f += [(3, 2, 1, 0), (n - 4, n - 3, n - 2, n - 1)]
    k.mesh(mat, np.array(p) @ m.T + np.array(at, float), f)


def cube(k, mat, at, size, turn, cut=0.08):
    p = np.empty((24, 3))
    for i, (sx, sy, sz, axis) in enumerate(kit.CHAMFER_KEYS):
        for a, s in enumerate((sx, sy, sz)):
            d = 1 if s else -1
            p[i, a] = d * size / 2 * (1 if axis == a else 1 - cut * 2)
    k.mesh(mat, p @ np.asarray(turn).T + np.array(at, float), kit.CHAMFER)


def bead(k, mat, at, r, level=2, squash=(1, 1, 1)):
    p, f = ico(level)
    k.mesh(mat, p * r * np.array(squash) + np.array(at, float), f)


def on(shape, rng, many, toward=(0, -1, 0), least=0.35, apart=0.0, at=(0, 0, 0)):
    """Points of the skin of a stone that look to some side, with the direction in which each one looks."""
    p, f = shape
    tri = np.array([(g[0], g[i], g[i + 1]) for g in f for i in range(1, len(g) - 1)])
    a, b, c = p[tri[:, 0]], p[tri[:, 1]], p[tri[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-9)[:, None]
    t = np.array(toward, float) / np.linalg.norm(toward)
    ok = n @ t > least
    if not ok.any():
        ok = n @ t > -1
    weight = area * ok
    out = []
    for _ in range(many * 12):
        i = rng.choice(len(tri), p=weight / weight.sum())
        u, v = sorted(rng.random(2))
        q = a[i] * u + b[i] * (v - u) + c[i] * (1 - v)
        if all(np.linalg.norm(q - o) > apart for o, _ in out):
            out.append((q, n[i]))
        if len(out) == many:
            break
    return [(q + np.array(at, float), d) for q, d in out]
